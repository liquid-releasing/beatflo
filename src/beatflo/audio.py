"""Audio peak extraction — for the timeline waveform overlay.

Spawns ffmpeg via imageio-ffmpeg's bundled binary, decodes mono PCM at
a low sample rate, and downsamples to a fixed bucket count for display.
Runs inside a QThread so the UI does not block on long files.
"""

from __future__ import annotations

import struct
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal


def _ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def extract_audio_peaks(
    video_path: str | Path,
    sample_rate: int = 200,
    target_buckets: int = 2000,
) -> list[float]:
    """Mono audio peaks across the file, normalised to ``[0, 1]``."""
    cmd = [
        _ffmpeg_exe(),
        "-loglevel", "error",
        "-i", str(video_path),
        "-ac", "1",
        "-ar", str(sample_rate),
        "-f", "s16le",
        "pipe:1",
    ]
    result = subprocess.run(cmd, capture_output=True, check=True)
    raw = result.stdout
    sample_count = len(raw) // 2
    if sample_count == 0:
        return []
    samples = struct.unpack(f"<{sample_count}h", raw)
    if sample_count <= target_buckets:
        return [abs(s) / 32768.0 for s in samples]
    bucket_size = sample_count / target_buckets
    peaks: list[float] = []
    for i in range(target_buckets):
        start = int(i * bucket_size)
        end = int((i + 1) * bucket_size)
        if end > start:
            peaks.append(max(abs(s) for s in samples[start:end]) / 32768.0)
        else:
            peaks.append(0.0)
    return peaks


class PeakExtractor(QThread):
    finished_with_peaks = Signal(list)

    def __init__(self, video_path: str | Path, parent=None) -> None:
        super().__init__(parent)
        self._video_path = str(video_path)

    def run(self) -> None:
        try:
            peaks = extract_audio_peaks(self._video_path)
        except Exception as exc:
            print(f"[beatflo.audio] peak extraction failed: {exc}", file=sys.stderr)
            peaks = []
        self.finished_with_peaks.emit(peaks)
