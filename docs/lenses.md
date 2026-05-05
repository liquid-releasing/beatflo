# beatflo — lens architecture

beatflo is a single shell that hosts a swappable **lens**. Every lens
reuses the same shell pieces and differs only in:

1. The widget that occupies the right-side panel.
2. What it exports and to what format.

This document is the design contract for the lens model. Code in
`src/beatflo/lenses/` should never go beyond what this doc describes; if
something doesn't fit, this doc gets revised first.

---

## What the shell provides (every lens gets this)

- File-open dialog for media (video / audio).
- `forge_timeline.VideoPanel` — libmpv-backed video preview.
- `forge_timeline.TimelineWidget` in `canvas` mode — the precision timeline.
- `forge_timeline.BatonSync` — bidirectional baton ↔ video coupling.
- HH:MM:SS.mmm precision time display at the baton and in a status bar.
- Click anywhere on the timeline → baton jumps; the lens decides whether
  the click also has a side-effect (events lens: inserts the current
  ms-precise time into the capture).
- Save dialog with the lens-supplied default extension.

## What a lens provides

```python
class Lens(Protocol):
    name: str                              # "events" | "chapters" | "segments"
    default_extension: str                 # ".events.yml", ".chapters.json", ...

    def right_panel(self) -> QWidget: ...  # the lens's editing surface

    def on_timeline_clicked(self, ms: int) -> None: ...
    """Hook so the lens can react to clicks (events lens uses this)."""

    def export(self, media_path: Path, output_path: Path) -> None: ...
    """Write the lens-specific artifact for the current state."""
```

The shell handles file IO; the lens handles its own state (capture
buffer, chapter list, segment selection).

---

## v0.1 — events lens

Output: `<stem>.events.yml` matching edger's funscript-tools format —

```yaml
# <stem>.events.yml
events:
  - { time: "00:01:23.456", event: "edge_hold" }
  - { time: "00:02:45.000", event: "accent" }
  - { time: "00:03:11.250", event: "climax_candidate" }
```

Right-side panel: a table editor with two columns, **time** and
**event**. Click the timeline → a new row gets the current ms-precise
time prefilled, ready for the user to type the event name. An event-name
combo box uses the available names from `funscript-tools`'s
`config.event_definitions.yml`.

Why this lens first: it solves an immediate authoring pain (today the
user copy-pastes timestamps across multiple apps and a notepad file)
and it has the smallest feature surface — no detector, no FFMETADATA1
mux, no intent vocabulary. It validates the entire shell + forge-timeline
+ VideoPanel stack on a tiny problem.

## v0.2 — chapters lens

Output: `<stem>.chapters.json` + chaptered `<stem>.mp4` (ffmpeg metadata
mux, no transcode) + optional `<stem>.timeline.png`.

Right-side panel: chapter table (start, end, name, content_type chip,
exclude toggle). Click the timeline → drop a boundary at that ms.
Chapter-level Render button → calls
`videoflow.mux_chapters_into_mp4(media_path, chapters, output_path)`.

## MVP — segments lens

Output: a cut-list (format TBD) for the assembly pipeline.

Right-side panel: segment table with selection markers, drag-to-reorder,
preview-on-hover. Range-drag on the timeline waveform → segment
selection. Saves to a manifest the assembler consumes.

---

## Out of scope for this repo

- The detector engine (lives in `videoflow`, future module
  `videoflow.moments`).
- The events bake step (lives in `funscript-tools/processing/event_processor.py`,
  edger's project — beatflo only authors; baking happens elsewhere).
- The FFMETADATA1 mux helper (lives in `videoflow`,
  `videoflow.mux_chapters_into_mp4`).
- Funscript editing — that's FunscriptForge.

beatflo is an authoring shell. The work happens in `videoflow` and
`funscript-tools`; beatflo is what lets the user point at exact
millisecond positions on a video and tell the toolchain what to do.
