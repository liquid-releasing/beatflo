"""ShellWindow — the precision-timeline + video-preview shell that hosts a lens.

See `docs/lenses.md` for the lens architecture contract.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow, QSplitter, QStatusBar, QWidget

from beatflo.lenses.base import Lens


class ShellWindow(QMainWindow):
    def __init__(self, lens: Lens, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lens = lens
        self.setWindowTitle(f"beatflo — {lens.name} lens")
        self.setStatusBar(QStatusBar())

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(self._splitter)

        self.resize(1280, 800)

    def open_media(self, path: str) -> None:
        raise NotImplementedError

    def export(self, output_path: str) -> None:
        raise NotImplementedError
