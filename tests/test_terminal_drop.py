import os
import queue
import shlex
import sys

import pytest
from PySide6.QtCore import QMimeData, QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent
from PySide6.QtWidgets import QApplication, QWidget

from app.terminal.bridge import Terminal, dropped_paths


def mime_for(*paths):
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(str(path)) for path in paths])
    return mime


def reference(path):
    path = os.path.abspath(path)
    return '"' + path + '"' if os.name == "nt" else shlex.quote(path)


def test_absolute_references_with_spaces_unicode_and_multiple_paths(tmp_path):
    file = tmp_path / "Grüße and notes.txt"
    folder = tmp_path / "Reference folder"
    file.write_text("not pasted", encoding="utf-8")
    folder.mkdir()
    assert dropped_paths(mime_for(file, folder)) == f"{reference(file)} {reference(folder)} "
    assert dropped_paths(mime_for("relative.txt")) == reference("relative.txt") + " "


@pytest.mark.parametrize("url", ["https://example.com/file", "file:///notes%0Acommand", "file:///notes%1Bcommand"])
def test_reject_remote_urls_and_control_characters(url, tmp_path):
    mime = mime_for(tmp_path / "valid.txt")
    mime.setUrls(mime.urls() + [QUrl(url)])
    assert dropped_paths(mime) == ""


def test_text_is_not_a_file_drop():
    mime = QMimeData()
    mime.setText("some text")
    assert dropped_paths(mime) == ""


class LiveProcess:
    def alive(self):
        return True

    def resize(self, cols, rows):
        pass


@pytest.fixture
def terminal(qtbot):
    widget = Terminal()
    qtbot.addWidget(widget)
    widget.resize(800, 450)
    widget.show()
    qtbot.waitUntil(lambda: widget.ready_state, timeout=15000)
    # Keep the real WebEngine/xterm/input queue, without starting an agent or
    # consuming the queue on a writer thread.
    widget.process = LiveProcess()
    yield widget
    widget.process = None
    widget.close()


def send_drop(target, mime):
    enter = QDragEnterEvent(QPoint(30, 30), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    QApplication.sendEvent(target, enter)
    move = QDragMoveEvent(QPoint(30, 30), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    QApplication.sendEvent(target, move)
    drop = QDropEvent(QPointF(30, 30), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    QApplication.sendEvent(target, drop)
    return enter, move, drop


@pytest.mark.parametrize("render_widget", [False, True])
def test_native_drop_uses_xterm_paste_and_preserves_terminal_page(terminal, qtbot, tmp_path, render_widget):
    file = tmp_path / "ä notes.txt"
    folder = tmp_path / "Folder with spaces"
    expected = f"{reference(file)} {reference(folder)} "
    url = terminal.url()
    # Enable bracketed paste as an actual TUI would.
    done = []
    terminal.page().runJavaScript("terminal.write('\u001b[?2004h', () => window.pasteModeReady = true)")

    def paste_ready():
        terminal.page().runJavaScript("window.pasteModeReady === true", done.append)
        return bool(done and done[-1])

    qtbot.waitUntil(paste_ready, timeout=5000)
    target = terminal.focusProxy() if render_widget else terminal
    assert target is not None
    assert all(event.isAccepted() for event in send_drop(target, mime_for(file, folder)))
    qtbot.waitUntil(lambda: not terminal.input_queue.empty(), timeout=5000)
    pasted = terminal.input_queue.get_nowait()
    assert pasted == "\x1b[200~" + expected + "\x1b[201~"
    assert "\r" not in pasted and "\n" not in pasted
    assert terminal.input_queue.empty()
    assert terminal.url() == url
    focus = []
    terminal.page().runJavaScript("document.activeElement.classList.contains('xterm-helper-textarea')", focus.append)
    qtbot.waitUntil(lambda: bool(focus))
    assert focus == [True]


def test_drop_after_reparenting_and_repeated_drop(terminal, qtbot, tmp_path):
    host = QWidget()
    qtbot.addWidget(host)
    terminal.setParent(host)
    host.show()
    terminal.show()
    for name in ("first.txt", "second.txt"):
        path = tmp_path / name
        assert all(event.isAccepted() for event in send_drop(terminal.focusProxy(), mime_for(path)))
        qtbot.waitUntil(lambda: not terminal.input_queue.empty(), timeout=5000)
        assert terminal.input_queue.get_nowait() == reference(path) + " "
    terminal.setParent(None)


@pytest.mark.parametrize("running", [False, True])
def test_rejected_drop_does_not_navigate_or_send(terminal, qtbot, tmp_path, running):
    if not running:
        terminal.process = None
    mime = mime_for(tmp_path / "note.txt")
    if running:
        mime.setUrls([QUrl("https://example.com/")])
    url = terminal.url()
    assert not any(event.isAccepted() for event in send_drop(terminal.focusProxy(), mime))
    qtbot.wait(100)
    assert terminal.url() == url
    with pytest.raises(queue.Empty):
        terminal.input_queue.get_nowait()


def test_drop_reaches_real_pty_only_submits_after_enter(qtbot, tmp_path):
    widget = Terminal()
    qtbot.addWidget(widget)
    widget.resize(800, 450)
    widget.show()
    output = []
    widget.output_ready.connect(output.append)
    widget.start([sys.executable, "-u", "-m", "app", "--terminal-probe"], os.getcwd())
    try:
        qtbot.waitUntil(lambda: widget.ready_state and "PTY_READY True" in "".join(output), timeout=15000)
        path = tmp_path / "notes with spaces.txt"
        assert all(event.isAccepted() for event in send_drop(widget.focusProxy(), mime_for(path)))
        qtbot.wait(300)
        assert "PTY_ECHO:" not in "".join(output)
        widget.input("\r")
        qtbot.waitUntil(lambda: "PTY_ECHO:" in "".join(output), timeout=5000)
        assert "PTY_ECHO:" + reference(path) + " " in "".join(output)
        qtbot.waitUntil(lambda: not widget.running, timeout=5000)
    finally:
        if widget.running:
            widget.force_stop()
            qtbot.waitUntil(lambda: not widget.running, timeout=5000)
        widget.close()
