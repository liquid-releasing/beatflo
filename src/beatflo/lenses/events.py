"""Events lens — beatflo v0.1.

Capture-as-you-watch UX:

* Type a name in the edit box.
* Press Enter (or click Insert).
* The current playhead time + your text become a row in the log.
* Each row appends to ``<video_dir>/file{N}.txt`` (next available number),
  written immediately so a crash never loses captures.

File format is "just rows" — tab-separated ``HH:MM:SS.mmm<TAB>text``,
one per line. Lossless, friendly to grep / awk / spreadsheet import.
A future commit can transform these rows into edger's events.yml shape.

See ``docs/lenses.md`` for the lens architecture contract.
"""

from __future__ import annotations

from pathlib import Path

from forge_timeline import format_time
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class EventsLens:
    name = "events"
    default_extension = ".txt"

    def __init__(self) -> None:
        self._panel: QWidget | None = None
        self._edit: QLineEdit | None = None
        self._log: QListWidget | None = None
        self._status: QLabel | None = None
        self._rows: list[tuple[int, str]] = []
        self._current_ms: int = 0
        self._output_path: Path | None = None

    def right_panel(self) -> QWidget:
        if self._panel is not None:
            return self._panel

        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)

        input_row = QHBoxLayout()
        self._edit = QLineEdit()
        self._edit.setPlaceholderText("type a name and press Enter")
        self._edit.returnPressed.connect(self.insert)
        insert_btn = QPushButton("Insert")
        insert_btn.clicked.connect(self.insert)
        input_row.addWidget(self._edit, stretch=1)
        input_row.addWidget(insert_btn)
        layout.addLayout(input_row)

        self._log = QListWidget()
        self._log.setStyleSheet(
            "font-family: Consolas, 'Courier New', monospace; font-size: 12px;"
        )
        layout.addWidget(self._log, stretch=1)

        self._status = QLabel("(no media loaded)")
        self._status.setStyleSheet("color: #888888; font-size: 11px;")
        self._status.setWordWrap(True)
        layout.addWidget(self._status)

        self._panel = panel
        return panel

    def notify_position(self, ms: int) -> None:
        """Receive every playhead update so insert() can capture the latest time."""
        self._current_ms = max(0, int(ms))

    def on_timeline_clicked(self, ms: int) -> None:
        # Click-on-timeline is handled by BatonSync (seeks the video). The
        # video.position_changed callback then drives notify_position. No
        # extra work for this lens.
        return

    def on_media_loaded(self, path: Path) -> None:
        """Pick the next available file{N}.txt next to the video and reset state."""
        path = Path(path)
        directory = path.parent
        n = 1
        while (directory / f"file{n}.txt").exists():
            n += 1
        self._output_path = directory / f"file{n}.txt"
        self._rows = []
        if self._log is not None:
            self._log.clear()
        if self._status is not None:
            self._status.setText(f"writes to: {self._output_path}")

    def insert(self) -> None:
        if self._edit is None:
            return
        text = self._edit.text().strip()
        if not text:
            return
        ms = self._current_ms
        self._rows.append((ms, text))
        if self._log is not None:
            # Visible separator for the QListWidget (tabs render flush in Qt
            # list views). The on-disk file still uses a real tab — see _write.
            self._log.addItem(f"{format_time(ms)}    {text}")
            self._log.scrollToBottom()
        self._edit.clear()
        self._save()

    def export(self, media_path: Path, output_path: Path) -> None:
        """Write the current rows to a specific path (manual export). Same format as autosave."""
        self._write(Path(output_path))

    def _save(self) -> None:
        if self._output_path is None:
            return
        self._write(self._output_path)

    def _write(self, path: Path) -> None:
        with path.open("w", encoding="utf-8") as f:
            for ms, text in self._rows:
                f.write(f"{format_time(ms)}\t{text}\n")
