# How this compares to Logic Pro's sampler

Logic Pro can take a drum loop and give you back the individual drums in a
couple of related ways. This project targets the same end result inside
Ableton / Max for Live.

## What Logic does

- **Stem Splitter / drum separation** — ML separation of a performance into
  components (and, for drums, into kick/snare/etc.). Model-based, offline.
- **Quick Sampler + Drum Machine Designer** — drop a loop and it auto-maps
  hits to pads so each drum is independently playable.

The request this project implements is the first one: *AI source separation*
into the individual drums, laid out on a Drum Rack chromatic map.

## What DrumSplitter does

| Logic | DrumSplitter |
|-------|--------------|
| ML separates the loop into drum components | `--backend neural` (LarsNet) separates into kick/snare/toms/hi-hat/cymbals |
| Drums become playable on a sampler/pads | One-shots load onto a Drum Rack chromatic map, C1 ↑ |
| Region/groove preserved | `pattern.mid` re-performs the loop through those pads |
| Runs inside the DAW | Max for Live device drives a Python engine via Node for Max |

## Key differences & honest caveats

- **Separation runs out-of-process.** Live/Max can't host the ML model, so a
  Python engine does the work and the device orchestrates it. The upside: the
  same engine is scriptable from the command line and CI-testable.
- **The built-in fallback is DSP, not AI.** With no model installed you still
  get a result via frequency-template separation — good for kick and hi-hat,
  looser in the mids. Install LarsNet for Logic-comparable quality.
- **Five fixed categories.** kick / snare / toms / hi-hat / cymbals. Logic's
  models may resolve more nuance (e.g. ride vs crash, ghost notes).
- **One representative one-shot per drum.** Like Logic's pad mapping, each pad
  holds one clean hit and the MIDI groove retriggers it. If you'd rather keep
  the *full* separated performance, the engine also writes the complete stems
  to `stems/` — drop those onto audio tracks instead.
- **Timing comes from onset detection**, so very dense rolls or heavily
  overlapping hits can merge. `--quantize` tidies the groove to a grid.

## When to use which

- **Cleanest separation, closest to Logic:** install LarsNet and use
  `--backend neural`.
- **Zero setup, "good enough" for sketching:** the default DSP backend.
- **You only want the playable result, no Max:** run the CLI and drag the
  one-shots + `pattern.mid` into a stock Drum Rack (see the main README).
