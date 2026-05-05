"""Tests for EventsLens — capture-as-you-watch + autosave to file{N}.txt."""

from __future__ import annotations

from pathlib import Path


def test_right_panel_returns_widget(qtbot) -> None:
    from beatflo.lenses.events import EventsLens

    lens = EventsLens()
    panel = lens.right_panel()
    qtbot.addWidget(panel)

    assert panel is not None
    assert lens.right_panel() is panel  # cached


def test_notify_position_tracks_current_ms(qtbot) -> None:
    from beatflo.lenses.events import EventsLens

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())

    lens.notify_position(1_500)
    assert lens._current_ms == 1_500
    lens.notify_position(60_000)
    assert lens._current_ms == 60_000


def test_notify_position_clamps_negative(qtbot) -> None:
    from beatflo.lenses.events import EventsLens

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())

    lens.notify_position(-10)
    assert lens._current_ms == 0


def test_on_media_loaded_picks_next_file(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    (tmp_path / "file1.txt").write_text("existing")
    (tmp_path / "file2.txt").write_text("existing")
    media = tmp_path / "video.mp4"
    media.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media)

    assert lens._output_path == tmp_path / "file3.txt"


def test_insert_appends_row_and_autosaves(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    media = tmp_path / "video.mp4"
    media.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media)

    lens.notify_position(1_500)
    lens._edit.setText("edge")
    lens.insert()

    lens.notify_position(30_000)
    lens._edit.setText("cum")
    lens.insert()

    expected = "00:00:01.500\tedge\n00:00:30.000\tcum\n"
    assert lens._output_path.read_text(encoding="utf-8") == expected
    assert lens._log.count() == 2


def test_insert_clears_edit_box(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    media = tmp_path / "video.mp4"
    media.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media)

    lens.notify_position(1_000)
    lens._edit.setText("edge")
    lens.insert()

    assert lens._edit.text() == ""


def test_insert_with_empty_text_is_noop(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    media = tmp_path / "video.mp4"
    media.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media)

    lens.notify_position(1_000)
    lens._edit.setText("   ")
    lens.insert()

    assert lens._log.count() == 0
    assert not lens._output_path.exists()


def test_on_media_loaded_resets_state(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    media1 = tmp_path / "a.mp4"; media1.touch()
    media2 = tmp_path / "b.mp4"; media2.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media1)
    lens.notify_position(1_000)
    lens._edit.setText("edge")
    lens.insert()

    lens.on_media_loaded(media2)

    assert lens._rows == []
    assert lens._log.count() == 0


def test_export_writes_to_explicit_path(qtbot, tmp_path: Path) -> None:
    from beatflo.lenses.events import EventsLens

    media = tmp_path / "video.mp4"
    media.touch()

    lens = EventsLens()
    qtbot.addWidget(lens.right_panel())
    lens.on_media_loaded(media)

    lens.notify_position(2_000)
    lens._edit.setText("accent")
    lens.insert()

    out = tmp_path / "manual_export.txt"
    lens.export(media, out)

    assert out.read_text(encoding="utf-8") == "00:00:02.000\taccent\n"


def test_lens_protocol_conformance() -> None:
    from beatflo.lenses import EventsLens, Lens

    lens = EventsLens()
    assert isinstance(lens, Lens)
    assert lens.name == "events"
