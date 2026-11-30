"""Bounded in-memory output queue and strict local-only WebEngine bridge."""

import codecs
import json
import os
import queue
import shlex
import threading
from collections import deque
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QColor
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineSettings,
    QWebEngineUrlRequestInterceptor,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QWidget


def dropped_paths(mime):
    """Format local URLs as absolute path references, never terminal controls."""
    paths = []
    for url in mime.urls():
        if not url.isLocalFile():
            return ""
        path = url.toLocalFile()
        if not path or any(ord(char) < 32 or ord(char) == 127 for char in path):
            return ""
        path = os.path.abspath(path)
        if os.name == "nt":
            # Quotes keep whitespace and shell metacharacters inside the reference.
            if '"' in path:
                return ""
            paths.append('"' + path + '"')
        else:
            paths.append(shlex.quote(path))
    return " ".join(paths) + " " if paths else ""


class Activity:
    """Streaming ECMA-48 control stripping, including split CSI/OSC sequences."""

    def __init__(self):
        self.state = "text"

    def feed(self, text):
        visible = False
        for c in text:
            if self.state == "text":
                if c == "\x1b":
                    self.state = "esc"
                elif c.isprintable() and not c.isspace():
                    visible = True
            elif self.state == "esc":
                self.state = {"[": "csi", "]": "string", "P": "string", "^": "string", "_": "string"}.get(
                    c, "text"
                )
            elif self.state == "csi":
                if "@" <= c <= "~":
                    self.state = "text"
            elif self.state == "string":
                if c == "\x07":
                    self.state = "text"
                elif c == "\x1b":
                    self.state = "string_esc"
            elif self.state == "string_esc":
                self.state = "text" if c == "\\" else "string"
        return visible


class LocalRequests(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        if info.requestUrl().scheme() not in ("file", "qrc", "data"):
            info.block(True)


class Page(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, main):
        return url.scheme() in ("file", "qrc")

    def javaScriptConsoleMessage(self, level, message, line, source):
        # Terminal output is deliberately not persisted or logged.
        pass


class Bridge(QObject):
    """Expose only the three terminal operations, never QWidget's public slots."""

    output_ready = Signal(str)

    def __init__(self, terminal):
        super().__init__(terminal)
        self.terminal = terminal
        terminal.output_ready.connect(self.output_ready.emit)

    @Slot()
    def ready(self):
        self.terminal.ready()

    @Slot(str)
    def input(self, text):
        self.terminal.input(text)

    @Slot(int, int)
    def resize_terminal(self, cols, rows):
        self.terminal.resize_terminal(cols, rows)


class Terminal(QWebEngineView):
    changed = Signal()
    output_ready = Signal(str)
    ended = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        # Isolate WebEngine's GPU surface in this child, as in Canvas. The first
        # terminal must not recreate (and briefly hide) the visible main window.
        self.setAttribute(Qt.WA_DontCreateNativeAncestors)
        self.setAttribute(Qt.WA_NativeWindow)
        self.process = None
        self.dimensions = (100, 28)
        self.unread = False
        self.seen = False
        self.ready_state = False
        self.ending = False
        self.disposed = False
        self.activity = Activity()
        self.pending = deque()
        self.pending_size = 0
        self.incoming = queue.Queue(maxsize=128)
        self.exited = None
        self.input_queue = queue.Queue(maxsize=128)
        # An off-the-record profile shared by terminals outlives every page.
        # Parent it to QApplication rather than a view (Qt destroys children in creation order).
        from PySide6.QtWidgets import QApplication

        application = QApplication.instance()
        self.setAcceptDrops(True)
        # Chromium receives drops on its internal render widget, not necessarily
        # this view. Scope the filter to this terminal and its descendants so it
        # also survives render-widget replacement and terminal reparenting.
        application.installEventFilter(self)
        if not hasattr(application, "_terminal_profile"):
            application._terminal_profile = QWebEngineProfile(application)
            application._terminal_interceptor = LocalRequests(application._terminal_profile)
            application._terminal_profile.setUrlRequestInterceptor(application._terminal_interceptor)
        self.profile = application._terminal_profile
        self.setPage(Page(self.profile, self))
        self.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        self.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, False)
        self.channel = QWebChannel(self.page())
        self.bridge = Bridge(self)
        self.channel.registerObject("bridge", self.bridge)
        self.page().setWebChannel(self.channel)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.drain)
        self.timer.start(25)
        self.ended.connect(self.on_end)
        self.apply_theme()
        self.setUrl(QUrl.fromLocalFile(str(Path(__file__).parent / "web/index.html")))

    def apply_theme(self):
        from app.ui.theme import EVERFOREST, is_dark

        if self.disposed:
            return
        theme = dict(background="#18202b", foreground="#e1e6ef", cursor="#e1e6ef", selectionBackground="#42536b")
        if is_dark():
            theme.update(
                background=EVERFOREST["base"], foreground=EVERFOREST["text"],
                cursor=EVERFOREST["accent"], selectionBackground=EVERFOREST["selection"],
                black="#343f44", red="#e67e80", green="#a7c080", yellow="#dbbc7f",
                blue="#7fbbb3", magenta="#d699b6", cyan="#83c092", white="#d3c6aa",
                brightBlack="#859289", brightRed="#e67e80", brightGreen="#a7c080",
                brightYellow="#dbbc7f", brightBlue="#7fbbb3", brightMagenta="#d699b6",
                brightCyan="#83c092", brightWhite="#e4dccb",
            )
        self.page().setBackgroundColor(QColor(theme["background"]))
        if self.ready_state:
            self.page().runJavaScript("window.setTerminalTheme(" + json.dumps(theme) + ")")

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.DragEnter, QEvent.DragMove, QEvent.Drop):
            if isinstance(watched, QWidget) and (watched is self or self.isAncestorOf(watched)):
                text = dropped_paths(event.mimeData())
                if text and self.ready_state and not self.disposed and self.running:
                    event.setDropAction(Qt.CopyAction)
                    event.accept()
                    if event.type() == QEvent.Drop:
                        self.setFocus()
                        # Use xterm's paste handling, including bracketed paste
                        # when requested by the agent. Never append Enter.
                        self.page().runJavaScript("window.pasteTerminalText(" + json.dumps(text) + ")")
                else:
                    event.ignore()
                # Never let Chromium navigate to or open a dropped file/URL.
                return True
        return super().eventFilter(watched, event)

    @Slot()
    def ready(self):
        self.ready_state = True
        self.apply_theme()
        while self.pending:
            self.output_ready.emit(self.pending.popleft())
        self.pending_size = 0

    @Slot(str)
    def input(self, text):
        if self.running:
            try:
                self.input_queue.put_nowait(text)
            except queue.Full:
                pass

    @Slot(int, int)
    def resize_terminal(self, cols, rows):
        if 1 <= cols <= 1000 and 1 <= rows <= 1000:
            self.dimensions = (cols, rows)
        if self.running and 1 <= cols <= 1000 and 1 <= rows <= 1000:
            try:
                self.process.resize(cols, rows)
            except OSError:
                pass

    @property
    def running(self):
        return self.process is not None and self.process.alive()

    def start(self, command, cwd):
        if not Path(cwd).is_dir():
            raise ValueError("The working directory is unavailable.")
        if os.name == "nt":
            from app.terminal.windows import Process
        else:
            from app.terminal.macos import Process
        self.process = Process(command, cwd, *self.dimensions)
        self.ending = False
        self.exited = None
        self.reader = threading.Thread(target=self.read_loop, daemon=True)
        self.writer = threading.Thread(target=self.write_loop, daemon=True)
        self.reader.start()
        self.writer.start()
        self.changed.emit()

    def read_loop(self):
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        try:
            while True:
                chunk = self.process.read()
                if not chunk:
                    break
                self.incoming.put(decoder.decode(chunk))
            tail = decoder.decode(b"", final=True)
            if tail:
                self.incoming.put(tail)
        except (OSError, EOFError):
            pass
        finally:
            self.exited = self.process.wait()
            self.ended.emit(self.exited)

    def write_loop(self):
        while self.running:
            try:
                text = self.input_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            try:
                self.process.write(text)
            except (OSError, EOFError):
                return

    def drain(self):
        chunks = []
        for _ in range(32):
            try:
                chunks.append(self.incoming.get_nowait())
            except queue.Empty:
                break
        if not chunks:
            return
        text = "".join(chunks)
        if self.activity.feed(text) and not self.seen and not self.unread:
            self.unread = True
            self.changed.emit()
        if self.ready_state:
            self.output_ready.emit(text)
        else:
            self.pending.append(text)
            self.pending_size += len(text)
            while self.pending_size > 2 * 1024 * 1024:
                self.pending_size -= len(self.pending.popleft())

    def mark_visible(self, visible):
        self.seen = visible
        if visible and self.unread:
            self.unread = False
            self.changed.emit()

    def on_end(self, code):
        self.drain()
        self.display(f"\r\n[Process ended · Exit {code}]\r\n")
        self.changed.emit()

    def display(self, text):
        if self.ready_state:
            self.output_ready.emit(text)
        else:
            self.pending.append(text)
            self.pending_size += len(text)

    def stop(self):
        if self.running and not self.ending:
            self.ending = True
            self.process.terminate()
            QTimer.singleShot(1600, self.force_stop)

    def force_stop(self):
        if self.process:
            self.process.terminate(force=True)

    def closeEvent(self, event):
        if self.running:
            event.ignore()
            return
        self.timer.stop()
        if not self.disposed:
            self.disposed = True
            self.page().deleteLater()
        event.accept()
