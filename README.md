# DrumSplitter

Drop a drum loop in, get the **individual drums** back — kick, snare, hi-hat,
toms and cymbals — laid out across a Drum Rack (C1 ↑) together with a MIDI
groove that re-performs the original loop. It's the Ableton/Max for Live
answer to Logic Pro's sampler "split the drums" workflow.

```
   ┌──────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
   │  drum loop   │ ──▶ │  drumsplit engine     │ ──▶ │  • 5 separated drums │
   │  (.wav)      │     │  (AI / DSP separation)│     │  • 5 one-shots (pads)│
   └──────────────┘     └──────────────────────┘     │  • pattern.mid groove│
                                                      └─────────────────────┘
```

There are two pieces:

| Piece | What it is | Status |
|-------|-----------|--------|
| **`engine/`** | A Python engine that does the actual separation, onset detection, one-shot extraction and MIDI reconstruction. | Implemented & unit-tested. |
| **`device/`** | The Max for Live device: drop a loop, hit **Separate**, and it loads each drum onto a pad and writes the groove as a clip. | Patch + Node/JS glue provided; assemble & verify in Live (see [`device/README.md`](device/README.md)). |
| **`extension/`** | An [Ableton Live Extension](https://www.ableton.com/en/live/extensions/) front-end (Live 12.4.5+ Suite, Node.js): right-click a loop → **Split Drums**. | Scaffold — framework-independent core tested; SDK bindings stubbed pending beta access (see [`extension/README.md`](extension/README.md)). |
| **`plugin/`** | **Forest Utility** — a real-time AU/VST3 stereo-utility plugin (JUCE): input/output gain, HP/LP filters, stereo width, pan, per-channel polarity invert, a mono maker, M/S monitor modes, fold-to-mono, dry/wet mix, and L/R + phase-correlation metering. | Implemented; VST3 build verified. Compiles to AU + VST3 + Standalone (see [`plugin/README.md`](plugin/README.md)). |

> **Why two pieces?** AI source separation can't run natively inside Max for
> Live, so the heavy lifting lives in a Python engine the device drives via
> [Node for Max](https://docs.cycling74.com/). The engine also works
> standalone from the command line.

## Quick start (command line)

```bash
cd engine
pip install -e .                 # numpy + scipy + mido
drumsplit my_loop.wav -o out/    # writes stems, one-shots, pattern.mid, manifest.json
```

Then in Ableton, the **no-Max workflow that always works**:

1. Drag `out/oneshots/*.wav` onto the pads of an empty **Drum Rack**
   (kick → C1, snare → C#1, hi-hat → D1, toms → D#1, cymbals → E1).
2. Drag `out/pattern.mid` onto the track — it plays the loop back through
   those pads, and now every drum is independently editable.

That's the whole Logic-style result, using only stock Ableton devices. The
Max for Live device in `device/` automates steps 1–2.

## Separation backends

| Backend | Quality | Requirements |
|---------|---------|--------------|
| `dsp` (default fallback) | Approximate — frequency-template masking with transient/sustain gating. Good kick/hi-hat isolation; some bleed in the mids. Runs anywhere. | numpy, scipy |
| `neural` (`--backend neural`) | Clean, model-based stem separation (LarsNet → kick/snare/toms/hi-hat/cymbals). | PyTorch + a model — see [docs/INSTALL.md](docs/INSTALL.md) |

`--backend auto` (the default) uses the neural model when it's installed and
silently falls back to DSP otherwise.

## Documentation

- [docs/INSTALL.md](docs/INSTALL.md) — installing the engine, the optional neural model, and wiring up the device.
- [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) — the separation, onset and reconstruction algorithms.
- [docs/LOGIC_COMPARISON.md](docs/LOGIC_COMPARISON.md) — how this maps onto Logic's sampler feature, and where it differs.
- [device/README.md](device/README.md) — turning the patch into a finished `.amxd`.

## Tests

```bash
cd engine && pip install pytest && pytest -q
```

The suite synthesises a known one-bar loop and checks that energy is routed
to the right drums, that onsets land on the beat, and that the pipeline
writes a coherent manifest.
