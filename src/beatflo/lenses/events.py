"""Events lens — beatflo v0.1.

Captures `time, event` records keyed off click-on-timeline gestures and
exports them as `<stem>.events.yml` in edger's funscript-tools format.

See `docs/lenses.md` for the lens architecture contract.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QWidget


class EventsLens:
    name = "events"
    default_extension = ".events.yml"

    def __init__(self) -> None:
        self._captures: list[tuple[int, str]] = []

    def right_panel(self) -> QWidget:
        raise NotImplementedError

    def on_timeline_clicked(self, ms: int) -> None:
        raise NotImplementedError

    def export(self, media_path: Path, output_path: Path) -> None:
        raise NotImplementedError
