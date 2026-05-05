"""Lens — protocol every right-side panel + export pair conforms to.

See `docs/lenses.md` for the lens architecture contract.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from PySide6.QtWidgets import QWidget


@runtime_checkable
class Lens(Protocol):
    name: str
    default_extension: str

    def right_panel(self) -> QWidget: ...
    def on_timeline_clicked(self, ms: int) -> None: ...
    def export(self, media_path: Path, output_path: Path) -> None: ...
