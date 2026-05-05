"""QApplication wiring and lens selection.

For v0.1 the app defaults to forgeplayer's big_buck_bunny test video if no
media path is given on the command line; file selection UI comes later.

See ``docs/lenses.md`` for the lens architecture contract.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from beatflo.lenses.events import EventsLens
from beatflo.shell.window import ShellWindow

_DEFAULT_VIDEO = Path(
    r"C:\Users\bruce\Projects\_lqr\forgeplayer\test_media\big_buck_bunny_1080p_h264.mov"
)


def main() -> int:
    app = QApplication(sys.argv)
    window = ShellWindow(lens=EventsLens())
    window.show()

    if len(sys.argv) > 1:
        window.open_media(sys.argv[1])
    elif _DEFAULT_VIDEO.exists():
        window.open_media(_DEFAULT_VIDEO)

    return app.exec()
