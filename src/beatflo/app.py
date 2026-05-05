"""QApplication wiring and lens selection.

See `docs/lenses.md` for the lens architecture contract.
"""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from beatflo.lenses.events import EventsLens
from beatflo.shell.window import ShellWindow


def main() -> int:
    app = QApplication(sys.argv)
    window = ShellWindow(lens=EventsLens())
    window.show()
    return app.exec()
