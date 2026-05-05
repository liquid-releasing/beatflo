"""ShellWindow — the precision-timeline + video-preview shell that hosts a lens.

Composes ``forge_timeline.VideoPanel`` + ``TimelineWidget`` (canvas mode) +
``PrecisionTimeLabel`` on the left, the lens-supplied right panel on the right.
Wires keyboard nav (±1s, ±5s, frame step, play/pause) to the VideoPanel and
broadcasts every position update to the lens via duck-typed
``notify_position(ms)`` / ``on_media_loaded(path)`` hooks.

See ``docs/lenses.md`` for the lens architecture contract.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from forge_timeline import (
    BatonSync,
    PrecisionTimeLabel,
    TimelineWidget,
    VideoPanel,
)

from beatflo.audio import PeakExtractor
from beatflo.lenses.base import Lens

_VIDEO_FILTER = "Video files (*.mp4 *.mkv *.mov *.webm *.avi);;All files (*.*)"


class ShellWindow(QMainWindow):
    def __init__(self, lens: Lens, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lens = lens
        self._media_path: Path | None = None
        self._extractor: PeakExtractor | None = None

        self.setWindowTitle(f"beatflo — {lens.name} lens")
        self.setStatusBar(QStatusBar())
        self._build_menu()

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(self._splitter)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)

        self._video = VideoPanel()
        self._timeline = TimelineWidget(duration_ms=1, mode="canvas")
        self._time_label = PrecisionTimeLabel(ms=0)
        self._time_label.setStyleSheet(
            "padding: 6px; color: #dddddd; background: #222222; font-size: 14px;"
        )

        left_layout.addWidget(self._video, stretch=3)
        left_layout.addWidget(self._timeline, stretch=2)
        left_layout.addWidget(self._time_label)
        self._splitter.addWidget(left)
        self._splitter.addWidget(lens.right_panel())
        self._splitter.setStretchFactor(0, 3)
        self._splitter.setStretchFactor(1, 1)

        self._sync = BatonSync(self._timeline, self._video)
        self._sync.sync()

        self._video.position_changed.connect(self._time_label.set_ms)
        self._timeline.position_clicked.connect(self._time_label.set_ms)
        self._timeline.position_dragged.connect(self._time_label.set_ms)

        self._timeline.position_clicked.connect(lens.on_timeline_clicked)
        self._timeline.frame_step_requested.connect(self._handle_frame_step)
        if hasattr(lens, "notify_position"):
            self._video.position_changed.connect(lens.notify_position)
            self._timeline.position_clicked.connect(lens.notify_position)
            self._timeline.position_dragged.connect(lens.notify_position)

        self._wire_shortcuts()

        self.resize(1280, 800)
        self.statusBar().showMessage("File → Open Video to begin")

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&File")

        open_action = file_menu.addAction("&Open Video...")
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_media_dialog)

        save_action = file_menu.addAction(f"&Save {self._lens.name} as...")
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.export_dialog)

        file_menu.addSeparator()
        quit_action = file_menu.addAction("&Quit")
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)

    def _wire_shortcuts(self) -> None:
        # Space: play/pause
        sc(self, "Space", self._toggle_play)
        # Arrow keys: ±1s and ±5s
        sc(self, "Right", lambda: self._video.seek_relative(1.0))
        sc(self, "Left", lambda: self._video.seek_relative(-1.0))
        sc(self, "Shift+Right", lambda: self._video.seek_relative(5.0))
        sc(self, "Shift+Left", lambda: self._video.seek_relative(-5.0))
        # mpv-style frame step
        sc(self, ".", self._video.frame_step_forward)
        sc(self, ",", self._video.frame_step_back)

    def open_media_dialog(self) -> None:
        def picker() -> None:
            path, _ = QFileDialog.getOpenFileName(
                self, "Open a video", "", _VIDEO_FILTER
            )
            if path:
                self.open_media(path)

        QTimer.singleShot(0, picker)

    def open_media(self, path: str | Path) -> None:
        self._media_path = Path(path)
        self.setWindowTitle(
            f"beatflo — {self._lens.name} lens — {self._media_path.name}"
        )
        self._video.load(str(path))
        self._video.play()

        if self._extractor is not None:
            self._extractor.wait(0)
        self._extractor = PeakExtractor(str(path), parent=self)
        self._extractor.finished_with_peaks.connect(
            lambda peaks: self._timeline.set_data(waveform=peaks)
        )
        self._extractor.start()

        if hasattr(self._lens, "on_media_loaded"):
            self._lens.on_media_loaded(self._media_path)

        self.statusBar().showMessage(f"Loaded {self._media_path.name}")

    def export_dialog(self) -> None:
        if self._media_path is None:
            self.statusBar().showMessage("No media loaded — open a video first")
            return
        default = (
            self._media_path.with_suffix("").as_posix()
            + self._lens.default_extension
        )
        path, _ = QFileDialog.getSaveFileName(
            self,
            f"Save {self._lens.name}",
            default,
            f"*{self._lens.default_extension}",
        )
        if path:
            self._lens.export(self._media_path, Path(path))
            self.statusBar().showMessage(f"Saved → {path}")

    def _toggle_play(self) -> None:
        if self._video.is_paused():
            self._video.play()
        else:
            self._video.pause()

    def _handle_frame_step(self, direction: int) -> None:
        if direction > 0:
            self._video.frame_step_forward()
        elif direction < 0:
            self._video.frame_step_back()


def sc(parent: QWidget, key: str, callback) -> QShortcut:
    """Tiny helper that creates a QShortcut and returns it."""
    shortcut = QShortcut(QKeySequence(key), parent)
    shortcut.activated.connect(callback)
    return shortcut
