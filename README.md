# beatflo

The lqr forge editor. A multi-lens precision-timeline tool that shares one
shell across editing tasks. Each lens reuses the same precision timeline,
video preview, and file IO; only the right-side panel and the export format
differ.

## Status

Pre-alpha. Skeleton only. The first real feature is the **events lens**
(see ship order below).

## Why this exists

Authoring funscript events today means copy-pasting timestamps across
multiple apps and a notepad file. Authoring chapter boundaries means
guessing pause points by ear. Authoring segment ranges for assembly is
button-grids in a Streamlit dialog. None of those tasks have a precision
timeline you can click on.

beatflo is that timeline, with a video preview locked to it, and the
right-side panel swapped per task.

## The lenses

| Lens | What it produces | Status |
| --- | --- | --- |
| **Events** | `<stem>.events.yml` (edger format) — list of `time, event_name` records to bake into a funscript via funscript-tools | v0.1 — first ship |
| **Chapters** | `<stem>.chapters.json` + chaptered `<stem>.mp4` (FFMETADATA1 mux, no transcode) + optional `<stem>.timeline.png` | v0.2 |
| **Segments** | Cut-list / assembly UX (selection + rearrange of video and audio segments) | MVP — later |

All lenses share:

- HH:MM:SS.mmm precision time display at the baton and in the status bar.
- Click anywhere on the timeline → baton jumps + (events lens) inserts the
  current ms-precise time into the right-side capture.
- Video preview synced bidirectionally with the timeline baton.
- File-open dialog for media import.

## Architecture

```
beatflo/
├── main.py                    Top-level shim (`python main.py`)
└── src/beatflo/
    ├── __main__.py            Module entry point (`python -m beatflo`)
    ├── app.py                 QApplication wiring
    ├── shell/window.py        The shell — precision timeline, video panel, lens host
    └── lenses/
        ├── base.py            Lens protocol — `name`, `right_panel()`, `export()`
        └── events.py          Events lens (v0.1)
```

The shell owns:

- `forge_timeline.TimelineWidget` (canvas mode)
- `forge_timeline.VideoPanel`
- `forge_timeline.BatonSync`
- File-open / save dialogs

A lens contributes:

- Its right-side panel widget
- An `export(media_path, captures)` method that writes the lens-specific
  sidecar / artifact

## Install

beatflo depends on two sibling repos that are not yet on PyPI:

- [`forge-timeline`](https://github.com/liquid-releasing/forge-timeline)
- [`videoflow`](https://github.com/liquid-releasing/videoflow)

Until those publish or a tag-based git URL is wired up, install editable
from local clones:

```bash
# from a parent directory containing all three checkouts:
python -m venv .venv
.venv\Scripts\activate            # Windows; or source .venv/bin/activate

pip install -e ../forge-timeline
pip install -e ../videoflow[audio]
pip install -e .[dev]
```

## Run

```bash
python main.py            # double-click style
python -m beatflo         # module entry point
beatflo                   # console script (after `pip install -e .`)
```

## License

MIT — see [LICENSE](LICENSE).
