# Prüfstand – 26.10.2026

## Terminal-Datei-Drag-&-Drop · 30.11.2026 · Windows

Dateien und Ordner lassen sich als absolute, quotierte Pfade in laufende eingebettete Terminals einfügen. Mehrfachauswahl ist unterstützt; die Eingabe wird nicht automatisch mit Enter abgeschickt. Qt-Drop-Events werden auch auf Chromiums internem Render-Widget abgefangen, ohne Datei-Navigation auszulösen. Die Einfügung nutzt xterms Paste-Verarbeitung einschließlich des vom Agent aktivierten Bracketed-Paste-Modus. Remote-URLs, Steuerzeichen und Drops auf beendete Terminals werden abgewiesen. Dateien werden weder gelesen noch kopiert.

**Geprüft:** elf neue Tests bestanden, darunter native Qt-Drag-/Move-/Drop-Events auf View und Render-Widget, Leerzeichen/Unicode, mehrere Pfade, erneute Drops nach Reparenting, Bracketed Paste und Fokus. Ein echter Windows-PTY-Probeprozess erhält den Pfad und verarbeitet die Zeile erst nach explizitem Enter. Erweiterter Lauf mit Agents-, Canvas- und Windows-Feedback-Tests: **69 bestanden, ein bereits oben dokumentierter Skill-Discovery-Fehler** (`test_opencode_shared_flat_configured_and_linked_skills`, lokale geerbte Skills). Ruff für die geänderten Python-Dateien und `git diff --check` erfolgreich. Qt meldet veraltete Test-Event-Konstruktoren; ein bestehender Agents-Test meldet einen bereits gelöschten Signal-Absender beim Reader-Thread-Ende.

**Prüfgrenzen:** Drops sind automatisiert als native Qt-Events geprüft, nicht durch manuelles Ziehen aus Explorer. Kein echter Agent-Prompt versendet, kein neuer EXE-Build und kein macOS-Lauf durchgeführt.

## Screenshot-Feedback · 06.11.2026 · Windows 11 / Python 3.12.10

Alle sieben Punkte umgesetzt: native Notifications trotz Windows-`get_Setting`-Fehler `0x80070490`; erledigte Todos bleiben bis zum expliziten Cleanup durchgestrichen sichtbar; direkter Lösch-Button rechts; neue Punkte standardmäßig eingeklappt; Plus-Zeile erst beim Aufklappen sichtbar und vollständig anklickbar; begrenzte Wiederholungen bei Windows-Dateisperren; zwei unterschiedliche Clipboard-Icons für Titel allein bzw. Punkt samt allen Unterpunkten.

Cleanup blendet ausschließlich aus Open aus und löscht keine Aufgaben, Notizen oder Session-Links. Der Zustand bleibt nach Neustarts erhalten; Completed / All zeigen die Punkte weiterhin. Erneutes Öffnen und Erledigen hebt alte Cleanup-Markierungen auf. Löschaktionen verwenden die vorhandene Bestätigung für Unterbäume/Session-Links. Checkbox-Änderungen werden nach dem nativen Qt-Row-Update verarbeitet, um einen reproduzierten Windows-Zugriffsfehler durch sofortigen Tree-Rebuild zu vermeiden.

**Geprüft:** 86 relevante Tests bestanden, ein kostenpflichtiger Live-Agent-Test übersprungen. Zwölf neue Tests in `tests/test_screenshot_feedback.py` und `tests/test_screenshot_workflow.py` prüfen u. a. echte Main-Window-Aktionen, Clipboard-Inhalte einschließlich eingeklappter/erledigter Enkelpunkte, Klick am rechten Zeilenrand und im Einrückungsbereich, Cleanup/Persistenz, Abbruch/Bestätigung beim Löschen, Wiederholungen bei Dateisperren, dauerhafte Fehler ohne Datenverlust und externe Änderungen während eines Wiederholungsversuchs. Ein echter Windows-`CreateFileW`-Handle ohne Delete-Sharing reproduziert die temporäre Backup-Sperre; Speichern gelingt nach Freigabe ohne verlorene Daten. Ruff und `git diff --check` erfolgreich. Die gerenderte Task-Oberfläche wurde per Screenshot geprüft.

**Native Notification-Prüfung:** mit `GETITDONE_NATIVE_NOTIFICATIONS=1` ein echter Toast gesendet und sein eindeutiger Text im Windows Notification Center über WinRT-History verifiziert. Test-Toast und COM-Referenzen werden gezielt freigegeben. Berechtigungsblockaden und Fehler-/Klickcallbacks sind zusätzlich mit Test-Doubles geprüft. Quellstart mit isoliertem Datenverzeichnis, `--smoke-terminal --test-notification`: `NOTIFICATION_RESULT` mit `accepted: true` und `TERMINAL_SMOKE_OK`. Windows-PyInstaller-Build erfolgreich; die gebaute EXE mit isoliertem Datenverzeichnis, `--smoke --test-notification` gestartet, reguläres Ende mit Exit 0 und neuer Toast im Notification Center verifiziert. Installer, macOS-Build, sichtbare Banner bei unterschiedlichen Fokusmodi und echte Nutzerklicks wurden nicht geprüft.

**Bestehende Prüfprobleme außerhalb dieses Auftrags:** vier Fehler auch auf einem separat extrahierten, unveränderten `HEAD` reproduziert: `test_parallel_terminals_and_ctrl_c` (Windows-Ctrl+C beendet den Probeprozess nicht rechtzeitig), `test_real_process_output_inbox_and_persistence` (Windows-Python-Prozessausgabe nicht UTF-8) sowie zwei Kontexttests, die lokale Benutzer-/Skill-Dateien aus übergeordneten Verzeichnissen mitlesen (`test_config_values_never_displayed_and_nested_skills_found`, `test_opencode_shared_flat_configured_and_linked_skills`). Diese Tests/Implementierungen wurden nicht zur Erzwingung eines grünen Gesamtlaufs geändert. Frühere Prüfstände unten bleiben als historische Ergebnisse erhalten.

Abschließender Einprozess-Gesamtlauf: **250 bestanden, 2 übersprungen, genau diese 4 bestehenden Fehler**. Zusätzlich zu Qt-DeprecationWarnings melden die Terminaltests beim Beenden teilweise bereits gelöschte Signalquellen aus Reader-Threads. Kein durchgehend grüner Gesamtlauf wird behauptet; alle sieben Feedback-Punkte und die zwölf neuen Regressionstests sind erfolgreich geprüft.

## Windows-Feedback · 28.10.2026

Umgesetzt: Wissensdateien nach Bestätigung dauerhaft löschen; Name/Änderungsdatum sortieren und Sortierung speichern; TXT-/Markdown-Titel und Inhalt rechts bearbeiten; mehrzeilige Todo-Titel-Pastes als Geschwister anlegen; einheitliche reguläre Todo-Schrift; eigenes SVG/ICO/ICNS-Icon; Autostart bei Benutzeranmeldung; `gid`-Entry-Point mit pipx-/PATH-Anleitung und sicherer Agent-Update-Anleitung in der README.

Terminal: Der bisherige Wert `backend=1` bezeichnet tatsächlich **WinPTY**, nicht ConPTY. Der Windows-Adapter nutzt jetzt `Backend.ConPTY`. Hintergrundabfragen starten unter Windows mit `CREATE_NO_WINDOW`. xterm erhält eine volle Containerhöhe, nachgeführte Größenänderungen, zwischengespeicherte Startdimensionen sowie Shift+PageUp/PageDown bzw. Shift+Mausrad zum Scrollen des verfügbaren Scrollbacks. Fullscreen-/Alternate-Screen-Verlauf innerhalb eines Agents bleibt dessen eigene Funktion.

Skill-Suche: OpenCode-Kompatibilitätsverzeichnisse `.claude/skills`/`.agents/skills`, flache Markdown-Skills, symlinkbasierte Quellen und zusätzliche lokale `skills`-Pfade aus direkten und `.opencode`-Konfigurationen werden berücksichtigt. Die Anzeige bleibt eine Quellen-/Registry-Inspektion, kein Nachweis tatsächlich geladener Skills in einem Modellkontext.

Windows-Benachrichtigungen: neue WinRT-/Windows-Toasts-Anbindung statt Qt-Tray-Balloons, feste AUMID `de.getitdone.notebook`, HKCU-Registrierung mit Anzeigename/Icon und identische Startmenü-Verknüpfung. Die native Einstellung wird vor Versand geprüft; erfolgreiche Übergabe garantiert kein sichtbares Banner. Windows kann den Absender erst nach dem ersten Toast in seinen Einstellungen aufführen. Klickzuordnung ist für die laufende App vorgesehen, kein Neustart per COM-Aktivierungsserver.

**Prüfgrenzen:** Es stand kein Windows-System zur Verfügung. ConPTY-Interaktion mit echtem OpenCode, Toast-Anzeige/-Klick und Benachrichtigungseinstellungen, Installer sowie Autostart nach echtem Ab-/Anmelden müssen dort abgenommen werden. Registrierung und native APIs sind lokal nur über Test-Doubles geprüft. Auch die neuen `gid`-/pipx-Installationsschritte wurden hier nicht in einer frischen Windows-/macOS-Installation ausgeführt.

Der gemeinsame lokale pytest-Lauf unter Python 3.14/Qt 6.12 stürzte bei nativer `QProcess`-Bereinigung mit SIGSEGV ab; ein zusätzlicher Offscreen-Gesamtlauf überschritt das Zeitlimit. Deshalb darf dieser Stand nicht als durchgehend grüner Einprozess-Gesamtlauf gelten. **Abschließender modulweise isolierter Lauf: alle 16 Testmodule erfolgreich, insgesamt 161 Tests bestanden, ein kostenpflichtiger Live-Test übersprungen.** Die GUI-Shortcut-Fixture aktiviert ihr Qt-Fenster explizit, statt nur auf asynchrone Cocoa-Aktivierung zu vertrauen; Qt 6.12 meldet dafür eine DeprecationWarning. Ruff und `git diff --check` sind erfolgreich. Ein separater Quellstart mit isoliertem Datenverzeichnis und `--smoke-terminal` meldet `TERMINAL_SMOKE_OK`.

Die zwölf neuen Regressionstests decken Sortierung, Umbenennen/Kollisionen/externe Änderungen, Markdown-Bearbeitung, Abbruch/Bestätigung beim Dateilöschen, Paste in beide Titel-Editoren, reguläre Schrift, OpenCode-Quellen, ConPTY-Auswahl, Autostart-Registrierung und Windows-Toast-Status/Klickzuordnung ab. Die Terminalprüfung verwendet echtes WebEngine/xterm und prüft Flächennutzung, Größenänderung und Scrollback, nicht nur Quelltext-Muster.

Implementiert aus `productivity-tool-spec-mit-wissensbereich.md`. Die Spec ist unverändert. Diese Datei unterscheidet lokale Testergebnisse von noch nötiger Zielsystem-Abnahme.

## Lokal automatisiert (macOS, Apple Silicon, Python 3.14.5 / Qt 6.12)

- 39 Tests erfolgreich: Hierarchie, Checkbox-Regeln, Reaktivierung, Reihenfolge, Suche mit Elternkontext und Kategorienentfernung.
- JSON-Roundtrip, letzte gültige Sicherung, beschädigte/zu neue Datenversionen, doppelte IDs und Zyklen.
- TXT-Neuanlage/Bearbeitung, Unicode, reservierte Dateinamen, case-insensitive Konflikte, externe Änderungen und gelöschte Dateien, Symlink-Erhalt, Größen-/Kodierungsfehler.
- Dateiliste mit unterstützten Formaten und nichtrekursivem Scan; Word-Text und Tabellen mit HTML-Escaping.
- GUI-Roundtrip, Markdown-Vorschau, echte zweitseitige PDF-Ansicht und PDF-Seitenrendering.
- Echtes PTY im eingebetteten WebEngine/xterm-Terminal: Unicode, isatty, Eingabe, Größenänderung, Prozessende und Ungelesen-Zustand. Verbergen der App lässt den Prozess laufen und markiert neuen Output; Anzeigen setzt ihn zurück.
- Agent-Kommandos sind Argumentlisten mit exakter Resume-ID. Fehlende CLIs sind Fehler. Kontext-Tests zeigen Servernamen ohne Geheimnisse und melden keine erfundene Aktivität.
- Reminder: einmalige Benachrichtigungsmarkierung, erledigte Punkte, verpasste Termine nach Neustart und neu gesetzter Zeitpunkt.
- Zusätzliche GUI-Tests: Enter/Tab, parallele Terminals, Ctrl+C, Erledigungsbestätigung ohne Prozessabbruch, fehlgeschlagener Start ohne Tab/Verknüpfung, Dateikonflikt ohne Editorverlust sowie Instanzsperre und Schreibfehler.
- Ruff-Prüfung erfolgreich. Quellstart mit `--smoke` und `--smoke-terminal` erfolgreich. macOS-App-Bundle erstellt und mit `--smoke` gestartet (Exit 0). Office-Ansicht visuell per Screenshot geprüft.

## Lokale Agent-Startproben (keine Prompts versendet)

| Agent | Installierte Version | Ergebnis |
|---|---|---|
| OpenCode | 2.0.27 | Start im PTY aktiv, ANSI-/Unicode-Output, Größenänderung, Ctrl+C und Ende geprüft |
| Codex | 0.164.0-alpha.11.1 | Start im PTY aktiv, ANSI-/Unicode-Output, Größenänderung, Ctrl+C und Ende geprüft |
| pi | 0.79.10 | Start im PTY aktiv, ANSI-/Unicode-Output; Ende über Ctrl+C geprüft |
| Claude Code | nicht installiert | Verständliche Fehlermeldung geprüft; tatsächlicher Start auf diesem Rechner nicht möglich |

Die Startprobe prüft Prozess und Terminaltransport; eine Modellantwort, alle TUI-Bedienfolgen oder ein authentifizierter Resume sind damit nicht nachgewiesen. Automatische ID-Erkennung wird ausdrücklich als nicht verfügbar angezeigt. Die Spec erlaubt dafür die manuelle Zuordnung; es gibt keine heuristische Zuordnung.

## Zielsystem-Abnahme vor öffentlicher Auslieferung

- Windows: den vorbereiteten CI-Test-/Buildlauf und Installer auf echtem Windows ausführen; ConPTY mit allen vier Agenten, Paste/Ctrl+C/Resize, parallelen Tabs und Unterprozessen prüfen. In dieser Sitzung stand kein Windows-System zur Verfügung.
- Beide Plattformen: je eine bekannte echte native Session-ID manuell zuordnen und die korrekte Session fortsetzen; parallele Starts dürfen sich nicht beeinflussen.
- Paketierte App: native Reminder mit erteilter und verweigerter Berechtigung, Fokusmodus, Klickzuordnung sowie Tray-/Menüleisten-Betrieb prüfen. Der Quellstart ersetzt keinen Test der nativen Berechtigungen eines App-Bundles.
- Word-/PDF-Varianten mit Bildern, Passwortschutz und defekten Dateien sowie Zugriffsfehler im realen Benutzerverzeichnis prüfen. Netzwerk-/Wechsellaufwerke und konkurrierendes Schreiben anderer Programme separat prüfen.
- Notarisierte/signierte öffentliche Artefakte benötigen eigene Signierzertifikate. Die lokale Test-App ist ad-hoc-signiert.

## Kurzer manueller Durchlauf

1. Zwei Aufgaben mit Unterpunkt und mehrzeiliger Notiz anlegen. Elternpunkt bei offenem Kind abhaken: muss ablehnen. Kind und Elternpunkt erledigen, im Filter „Alle“ das Kind wieder öffnen: beide werden offen.
2. Kategorie anlegen, zuweisen, über Legende filtern, Kategorie löschen: Aufgaben bleiben erhalten.
3. Session aus einem Punkt starten: Clipboard enthält genau dessen Text. Zweite Session starten und zwischen Tabs wechseln. Fenster schließen; Sessions bleiben aktiv. Über Tray öffnen, neue Ausgabe prüfen.
4. Bekannte native Session-ID unter Details eintragen, Agent beenden und über Fortsetzen neu starten. App komplett beenden und erneut öffnen: Verknüpfung bleibt, Output nicht.
5. Reminder kurz in die Zukunft setzen und Benachrichtigung zulassen. Eine weitere Erinnerung bei beendeter App verstreichen lassen: nach Neustart nur „Überfällig“.
6. Wissen: Ordner mit TXT, MD, DOCX und PDF auswählen; alle Vorschauen öffnen. Neue TXT-Notiz mit Unicode-Titel erstellen und extern prüfen. Geöffnete TXT extern ändern, dann im Editor speichern: Konflikt, kein stilles Überschreiben. Als neue Notiz sichern.
7. App neu starten: Aufgaben, Kategorien, Sessions, Wissensordner und Dateiauswahl bleiben erhalten.


## UI- und OpenCode-End-to-End-Prüfung · 26.10.2026

Aktueller Quellstand auf macOS / OpenCode 2.0.27:

- Gesamte lokale Suite: **42 bestanden**, ein kostenpflichtiger Live-Test standardmäßig übersprungen.
- Separater Lauf mit echtem OpenCode und echter Modellantwort: **3 End-to-End-Tests bestanden** (inklusive der beiden UI-/Ordner-Tests).
- In der gerenderten Oberfläche über Plus-Button einen Punkt angelegt, Text bearbeitet und über den Kategorie-Dialog zugewiesen. Die tatsächliche Hintergrundfarbe per Screenshot-Pixel geprüft; Kategorie und Erledigt-Zustand nach dem Speichern erneut eingelesen.
- Checkbox per Klick betätigt und im Erledigt-Filter wiedergefunden.
- Standardordner im Session- und Einstellungsdialog geprüft. Ohne Konfiguration entsteht `~/Documents/GetItDone/Sessions`; ein leeres Session-Feld verwendet den konfigurierten Standard.
- OpenCode über den Session-Button und echten Startdialog im integrierten PTY gestartet; Prompt über dieselbe Bridge wie die Terminal-Tastatur gesendet. „Agent läuft“ sowohl an der Aufgabe als auch an der Session geprüft.
- Nach der Modellantwort: „Bereit“ trotz weiter laufender TUI, „Neue Agent-Nachricht“ an Aufgabe und Session. Antwortmarker zusätzlich im tatsächlichen Assistant-Nachrichtenobjekt der lokalen API geprüft (kein bloßer Prompt-Echo-Abgleich).
- Hinweis bleibt über weitere Statusabfragen bestehen, wird durch „Öffnen“ bestätigt und erscheint bei unveränderter Antwort nicht erneut. Native Session-ID bleibt gespeichert; Antworttext landet nicht in notebook.json.
- Screenshots: `build/e2e/01-category.png`, `02-ready.png`, `03-agent-running.png`, `04-new-message.png`.
- Ruff erfolgreich. Dieser Durchlauf prüft den Quellstart; Windows und das paketierte App-Bundle wurden dabei nicht erneut geprüft.

Wiederholen:

```sh
QT_QPA_PLATFORM=offscreen QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/pytest -q
GETITDONE_LIVE_OPENCODE=1 QTWEBENGINE_DISABLE_SANDBOX=1 .venv/bin/pytest tests/test_e2e.py -q
```

Der Live-Test benötigt ein angemeldetes OpenCode v2 und sendet einen kurzen echten Modellprompt. Testdaten und Session-Arbeitsverzeichnis liegen in einem temporären Verzeichnis; OpenCode verwaltet seinen eigenen Session-Verlauf.


## Animiertes Erledigen und Wiederherstellen · 26.10.2026

- Lokale Suite: **45 bestanden**, ein Live-OpenCode-Test standardmäßig übersprungen; Ruff und Formatprüfung erfolgreich.
- Echter Checkbox-Klick: Erledigung wird gespeichert, die sichtbare Zeile einschließlich Notiz blendet aus und die folgenden Zeilen rücken innerhalb von 340 ms nach.
- Wiederherstellen per Button geprüft: ursprüngliche ID, Kategorie und Notiz bleiben erhalten; der offene Zustand wird wieder gespeichert.
- Mehrere Erledigungen haben unabhängige Hinweise. Wiederherstellen des ersten lässt den zweiten erledigt; dessen Hinweis verschwindet nach fünf Sekunden.
- Abgelehnte Erledigung bei offenem Kind erzeugt weder Animation noch Wiederherstellen-Hinweis.
- Animation und Ergebnis visuell geprüft: `build/e2e/completion-fading.png`, `completion-collapsing.png`, `completion-undo.png`, `completion-restored.png`.

## Update: zuverlässiger Start und Versionswechsel

- Der bisherige Fehler war eine weiterlaufende alte Instanz: Die Instanzsperre verhinderte den neuen Quellstart. Ein Neubau allein ersetzt keinen bereits laufenden Prozess.
- `run.command` fordert nun einen kontrollierten Instanzwechsel an. Die vorhandene App speichert über ihren normalen Beenden-Ablauf; Konflikte und Bestätigungen für laufende Sessions bleiben erhalten.
- Ein normaler zweiter Start desselben Stands aktiviert das vorhandene Fenster. Bei einem anderen Stand wird ein kontrollierter Wechsel angefragt. Ein bereits laufendes App-Bundle erkennt einen Neubau beim erneuten Aktivieren.
- Eine Fingerprint-Kennung steht im Fenstertitel und in `--version`; paketierte Builds enthalten die Kennung ihrer tatsächlichen Quellen.
- 51 Tests erfolgreich, 1 optionaler Modelltest übersprungen. Dazu gehören echte Prozessübergabe, Aktivierung, abgebrochener Wechsel und Erkennung einer erneuerten App.
- Der Starter wurde zusätzlich mit den normalen Benutzerdaten zweimal gestartet: Der alte Prozess endete sauber, der neue meldete den erwarteten aktuellen Stand. Ein App-Start per `open` aktivierte denselben Stand. Die gespeicherten Benutzerdaten wurden zuvor zusätzlich gesichert.
- Paketierter Terminal-Smoke-Test erfolgreich (`TERMINAL_SMOKE_OK`); macOS-Codesign-Struktur geprüft. Der Qt-WebEngine-Helfer wird im Build explizit neben der tatsächlichen Framework-Version abgelegt.

## UX update: colors, reminders, hierarchy and English UI

- App-owned UI text, errors, status labels, agent-context labels and notification text are English. Existing user content and custom category names are preserved. The spec includes a binding UX amendment and README now documents the English controls.
- Color is a 56-pixel column opening a direct 16-swatch palette. No naming or confirmation step. Real rendered pixels are checked in every column for every palette color, including widget backgrounds. Text/icons adapt contrast; clearing a color and keeping child categories independent are tested.
- Parent groups have colored rails, larger bold root rows, separators, deeper indentation and connector lines. Three levels and a second root are covered by UI tests and visual inspection. Icon-only actions have tooltips and accessible names.
- Session rows provide Resume and a details icon; no duplicate Open action. Resume focuses a running tab or resumes the exact stored session without an extra confirmation.
- Reminder root cause: a new reminder's enable checkbox defaulted to off, so Save returned null. The checkbox is removed. Save always creates the selected timezone-aware timestamp; Remove reminder is explicit. An actual dialog test clicks Save, checks the visible cell and JSON persistence, advances processing and verifies exactly one delivery request, then removes the reminder. OS-native delivery still depends on the previously documented platform permissions.
- 55 automated tests passed, 1 optional model-call test skipped. The Office-style view was rendered and visually inspected with full row colors, three hierarchy levels and compact icon actions.


## Follow-up: completion undo, selection, autosave, notes and native reminders

- Completing a parent now completes every descendant. Undo restores each previous done state, including previously completed children, and keeps later text edits. Running descendant sessions participate in the normal hide warning.
- Task actions and typed item/note text save immediately to atomic JSON. The permanent save indicator reflects actual success or failure. Knowledge TXT files retain their separate automatic file-save/conflict behavior.
- The blank selected row was reproduced with zero active text editors: the delegate retained a white paint brush when drawing its selection rectangle, covering the text. The brush is now explicitly non-filling, and focused selection uses a subtle outline. A regression test checks rendered text pixels before/after a real single click and double-click editing separately.
- Task notes span all columns and have a Delete note icon. Deletion has no confirmation; its independent Undo notice restores the text and persists it. UI tests verify actual editor width, trash clicks and disk contents.
- macOS native notification probe initially reported authorization denied. System Settings confirmed GetItDone notifications were Off. At the user's request for system-wide reminders, notifications were enabled (desktop banners, Notification Center and sound). A second real probe returned `accepted: true`, and `getDeliveredNotifications` confirmed the test was present in the system Notification Center (`NOTIFICATION_IN_SYSTEM_CENTER True`). This verifies actual OS delivery, not only a mocked send call.
- The macOS launcher now uses the real .app bundle and automatically rebuilds stale source revisions. Native permission and banner state are reported; the development-only Python process no longer silently relies on Qt's tray fallback. No additional service was installed.
- 61 automated tests passed; 1 optional model-call test skipped. Native notification and normal bundled terminal smoke tests are additional checks. Remaining Windows target-system validation is unchanged.

## Follow-up: independent agent context inspector

- The right panel now works without a selected session: installed CLI selector, independent folder picker, Skills/MCPs/Instructions tabs with counts, source scope/status and read-only text preview. Session selection follows that agent and working directory. Refresh rechecks installations; settings changes refresh profiles. Stale asynchronous responses are discarded.
- Codex's read-only app-server skills/list returned 15 registered skills here, including plugin skills. Its local configuration contained two MCP definitions; these are shown as configured, not connected. OpenCode v2 skill.list and mcp.list were queried read-only and returned empty registries here. No model turn or MCP connection was initiated by the inspector. Full skill content in an existing conversation is not exposed by these integrations.
- Local sources include global/inherited/project instructions. Codex override precedence is tested; JSONC comments/trailing commas preserve quoted strings. Configuration credentials are never previewed. Instruction and skill documents are displayed as plain text without external resources. Custom profiles explicitly report unsupported discovery.
- 65 tests passed, 1 optional real model-call test skipped. Added coverage for global/inherited overrides, nested skills, JSONC/credential exclusion, use without sessions and stale-response handling. The row-selection pixel test now samples empty text-cell background rather than an action icon whose position changes with inspector width.
- The inspector and full window were rendered and visually inspected. The macOS bundle built successfully, passed strict deep signature verification and printed TERMINAL_SMOKE_OK from its bundled PTY smoke test. The DMG was rebuilt. The old app had no active child session, closed through its regular IPC shutdown, and the new bundle is running with revision 96511e5c6293 matching source.
- Remaining limits: CLI presence does not verify authentication. Extra CLI flags, imports, extension resources, trust decisions and some version-specific instruction rules are not fully reproduced; running sessions can retain old instructions. Windows runtime verification remains pending.

## Follow-up: compact task rows

- Main item rows reduced from 40 to 28 px, nested items from 34 to 26 px. Reduced action-button size, checkbox indicators, table-header padding and Add item row. Multiline status retains sufficient height.
- Measured actual rendered parent/child rows at 28/26 px and visually inspected a rendered hierarchy. 65 tests passed, 1 optional model-call test skipped.

## Follow-up: agent context workspace tab

- Moved the complete inspector to the top-level Agent context tab beside Tasks and Knowledge. Tasks now spans the available width above its terminal panel. Removed the obsolete inspector visibility toggle; session/folder synchronization and Knowledge's unsaved-change guard are retained.
- Verified tab labels, widget ownership and task layout in a rendered window, then visually inspected the new tab. 65 tests passed, 1 optional model-call test skipped.

## Feedback-Überarbeitung · 27.10.2026

- Aufgabenbaum: globale Icon-Buttons zum Ein-/Ausklappen; keine farbigen linken Rails; kompakte Plus-Zeile unter jedem geöffneten Punkt einschließlich Blättern; kein „Check to complete“-Hinweis. Sichtbarkeit und Erstellung eines echten Unterpunkts per Klick geprüft.
- Individuelle Aufklappzustände und Titel-/Notizansichten werden sofort mitgespeichert. JSON direkt nach dem Klick eingelesen und mit neuem Tasks-Widget wiederhergestellt; eingeklappte Übersicht mit genau einer Zeile pro Parent geprüft.
- Notizen: `.txt` als Standard, `.md` wählbar, überschreibbarer Titel `Note_YYYY-MM-DD_HH-MM`, Fokus im Inhalt, Enter zum Speichern und Shift+Enter für Zeilenumbruch. Dateiinhalte und Kollisionsschutz geprüft.
- Command/Ctrl+T und Command/Ctrl+N aus allen vier Tabs über echte Qt-Tastaturereignisse geprüft; neue Parent-Zeile unten, direkter Eingabefokus und sofortige Persistenz. Todo-Shortcut auch aus dem Terminal-Popout geprüft. Help → Keyboard shortcuts ergänzt.
- Scheduled tasks: Erstellen, Bearbeiten, Pausieren, manuelles Starten, Löschen, persistierte Inbox, Output-Auswahl und Session-Navigation per GUI geprüft. Datum/Uhrzeit lokal; einmalig oder alle N Minuten/Stunden/Tage/Wochen/Monate. Sommer-/Winterzeit und Monatsende getestet.
- Scheduler mit echten lokalen Prozessen: Ausgabe/Unicode, abgeschlossene und wiederkehrende Runs, keine doppelten Starts, Schreibfehler vor Start, fehlendes Programm, Abbruch und Wiederanlauf nach Unterbrechung. Run wird vor Prozessstart gespeichert; unterbrochene Runs werden nicht automatisch erneut gestartet. Unterprozesse werden beim Stoppen mit beendet.
- Echter Codex-Modelllauf über den Scheduler: `SCHEDULE_OK` empfangen, Exit 0, native Thread-ID und Output in der Inbox gespeichert. Claude ist lokal nicht installiert; dessen Argumentaufbau ist automatisiert geprüft. Live-Modellläufe für Claude, pi und OpenCode sind in dieser Änderung nicht nachgewiesen. Windows-Ausführung bleibt auf einem Windows-System zu prüfen.
- Screenshots visuell geprüft: `build/feedback/tasks-expanded.png`, `tasks-collapsed.png`, `new-note.png`, `scheduled-inbox.png`.
- Scheduler benötigt die geöffnete App (auch versteckt im Tray). Verpasste Ausführungen werden einmal nachgeholt; danach folgt der nächste zukünftige Termin. Pro Run bleiben maximal 1 MB Prozessausgabe erhalten.

Abschluss dieses Durchlaufs: **107 Tests bestanden, 1 optionaler Live-Test übersprungen**; `ruff check app tests` und `git diff --check` erfolgreich. PyInstaller-macOS-Bundle erfolgreich gebaut, `bundle_current(...) == True`; das fertige Bundle mit isoliertem Notebook und `--smoke-terminal` gestartet: **Exit 0, TERMINAL_SMOKE_OK**.

## UX-Abnahme · 27.10.2026

- Shift+Enter fügt in aufgeklappten Aufgabentiteln einen Zeilenumbruch ein; Enter erstellt weiterhin die nächste Aufgabe. Escape entfernt leere neue Entwürfe, ohne bestehende Aufgaben mit Inhalt zu entfernen. Persistenz durch einen zusätzlichen Qt-Test geprüft.
- Zeitplan-Aktionen folgen Auswahl und Laufstatus; Pause/Enable sind eindeutig beschriftet, Stop besitzt ein eigenes Symbol.
- Ohne offene Sessions bleibt der Terminalbereich kompakt. Knowledge bietet ohne Ordner einen zentralen Einstieg; Save as new note und Open externally tragen Beschriftungen.
- Vollständige Qt-Suite mit `QT_QPA_PLATFORM=offscreen`: **108 bestanden, 1 optionaler Live-Test übersprungen**. Nach der letzten Layoutkorrektur zusätzlich **33 betroffene Tests bestanden**. Native Fokusprüfungen waren in dieser Sitzung durch die macOS-Fensteraktivierung unzuverlässig; deshalb wird der vollständige Lauf ausdrücklich als Offscreen-Lauf ausgewiesen.
- Ruff und Diff-Prüfung erfolgreich. Neues macOS-Bundle gebaut und mit isolierten Daten gestartet: **TERMINAL_SMOKE_OK**, Exit 0, `bundle_current(...) == True`.
- Sechs Screenshots mit separaten Beispieldaten unter `build/ux-audit/screenshots/` visuell geprüft; Nutzer hat den Stand abgenommen. Keine persönlichen Notizbuchdaten verändert.

## Datensicherheit und übertragene Notebooks – 27.10.2026

- Gesamte Python-Suite: **138 bestanden, 1 übersprungen**; Ruff und `git diff --check` erfolgreich.
- Übertragenes Notebook mit fremdem Windows-Arbeitsordner, fehlendem Wissensordner und fremder nativer Session-ID öffnet sich; Aufgaben und Notizen lassen sich weiter bearbeiten und speichern, Session-Verknüpfungen bleiben erhalten.
- Fehlende lokale Agent-Historien, ungültige Zeitstempel und beschädigte Historien-Einträge blockieren das Notebook nicht. Resume meldet einen fehlenden Arbeitsordner, ohne Daten zu entfernen.
- Erster Save erzeugt Hauptdatei und Backup; unveränderte Saves rotieren keine Backups; drei Vorversionen geprüft.
- Wiederherstellung bei fehlender Hauptdatei, leerer Datei, defektem JSON, ungültiger Kodierung und ungültiger Struktur; beschädigtes Original bleibt bytegenau separat erhalten. Defekte Backups werden übersprungen. Ohne gültigen Stand kein leerer Ersatz; zukünftige Schemaversionen bleiben unangetastet.
- Simulierte Schreib-/Flush-/Replace-Fehler sowie Unterbrechungen unmittelbar vor und nach dem Hauptdatei-Replace: vollständiger alter oder neuer Zustand bleibt lesbar. Externe Änderung/Löschung und Änderung während der Backup-Phase blockieren das Überschreiben. Fehlgeschlagene Sicherung des beschädigten Originals blockiert die Wiederherstellung.
- macOS-App-Bundle neu gebaut; paketierter `--smoke`-Start in isoliertem temporärem Datenordner mit Exit 0, Hauptdatei und Backup vorhanden und danach erneut ladbar.
- Dies sind Software-Fehlersimulationen auf macOS, keine physische Stromausfall- oder Windows-Abnahme. Backups im selben Ordner ersetzen keine unabhängige Sicherung gegen Datenträgerausfall oder Ordnerlöschung.

### Saved agent replies (2026-10-27)

- Latest assistant text is stored per session in the notebook, including capture time and persistent unread state. Reading it does not launch an agent or require its working folder/history.
- Codex, Claude and pi history readers require exact native session identity and working directory. OpenCode uses assistant text from its local API. Thinking/tool content is excluded; unavailable sources preserve the saved reply. Local history parsing uses a 2 MiB tail; exceptionally large single messages outside that window may not be captured.
- Added tests cover exact session matching, Codex completion, Claude/pi text extraction, exclusion of thinking/tool content, save/reload without agent launch, acknowledgement persistence and notification deduplication. Historical first imports are quiet.
- `QT_QPA_PLATFORM=offscreen .venv/bin/pytest -q --disable-warnings`: **143 passed, 1 skipped**. `ruff check app tests` and `git diff --check` passed. Task controls and saved-reply dialog were rendered and visually inspected with disposable data.
- No new authenticated live-agent run or native notification delivery test was performed for this change. Explicit permission/question states remain unavailable; no waiting-for-user state is inferred from terminal activity. Packaged installers were not rebuilt.

### Scheduled tasks layout (2026-10-27)

- Schedules, per-schedule run history and selected-run output now have separate regions. Sidebar entries expose state/count/next date; numbered history rows expose local start/end, duration and result. Current schedule details and original per-run prompt/folder are available separately.
- UI tests exercise older-run selection, switching schedules, preserving selection during refresh, original prompt snapshots, empty history and scheduling a finished one-time job again. Existing create/edit/pause/run/delete/session-navigation tests still pass.
- `QT_QPA_PLATFORM=offscreen QTWEBENGINE_CHROMIUM_FLAGS='--disable-gpu --disable-gpu-compositing' QT_QUICK_BACKEND=software QT_OPENGL=software .venv/bin/pytest -q --disable-warnings --maxfail=1`: **146 passed, 1 skipped**. An initial offscreen run crashed in QtWebEngine's GPU thread; the software-rendered rerun completed. Ruff and `git diff --check` passed.
- Rendered and inspected layouts at 1360×900 and 1000×800 using clearly labeled example histories. Reopened the earlier real OpenCode scheduled run from its saved test notebook and verified its output (5017) in the new viewer without starting an agent. No additional model call was required for this layout change. Installers were not rebuilt.

### Unified agent executions (2026-10-27)

- Added a notebook-wide Agent executions tab with active-first ordering, All/Running/History filters, origin/state/start/end columns, saved output preview and exact session/run links. A persistent status-bar button and tab counts expose scheduled and interactive process activity from all tabs. Idle terminals remain distinguishable from agents known to be working.
- Manual terminal launches/resumes now retain separate validated `process_runs` records on their session, including end status and the last assistant reply captured for that launch. Orphaned running records become Interrupted on startup. Legacy session links remain visible without guessing past outcomes. Scheduled execution history continues to use the existing per-job runs without duplicate session rows.
- Running scheduled links in both Tasks and Executions navigate to their live inbox, rather than starting a second CLI. Tasks display scheduled process state instead of Disconnected. Reading saved output never launches an agent.
- New tests exercise concurrent real local PTY/QProcess jobs, global counts and tab navigation, precise scheduled-run navigation, terminal completion, saved output/history reload, legacy metadata, filtering, recovery and selection preservation during output updates. Preview screenshots use clearly labeled local demo processes, plus the previously saved real OpenCode result. Demo processes were stopped after capture.
- Full software-rendered suite: **149 passed, 1 skipped**. Ruff and `git diff --check` passed. No additional authenticated model call, installer rebuild or push was performed for this feature.
