"""Smoke tests — package layout and Lens protocol conformance."""

from __future__ import annotations


def test_package_imports() -> None:
    from beatflo import __version__

    assert __version__


def test_events_lens_conforms_to_protocol() -> None:
    from beatflo.lenses import EventsLens, Lens

    lens = EventsLens()
    assert isinstance(lens, Lens)
    assert lens.name == "events"
    assert lens.default_extension == ".events.yml"
