# How it works

The pipeline is four stages: **separate → detect onsets → extract one-shots →
reconstruct the groove**, then everything is written to disk with a
`manifest.json` the Max device reads.

```
loop.wav
   │
   ▼  separator.py        kick / snare / hihat / tom / cymbal stems
   ▼  onsets.py           onset times + strengths per stem
   ▼  oneshots.py         one clean hit per drum  ──▶ Drum Rack pads
   ▼  midi.py             notes on C1.. that re-perform the loop
   ▼  pipeline.py         stems/  oneshots/  pattern.mid  manifest.json
```

## 1. Separation (`separator.py`)

Two interchangeable backends share one interface
(`separate(audio, sr) -> {category: stem}`):

### Neural backend (`NeuralSeparator`)

A thin wrapper around a pretrained drum-separation network. **LarsNet** is the
preferred model because it emits exactly our five categories. **Demucs** is a
coarse fall-back: it only isolates a single "drums" stem, so we run it to
clean the loop and then split that stem with the DSP separator below. Torch is
imported lazily, so the package has no heavyweight dependency unless you opt
in.

### DSP backend (`DSPSeparator`) — always available

A spectral, model-free separator. The steps:

1. **STFT** of the mono loop (2048-pt window, 512 hop).
2. **Frequency templates.** Each drum has a smooth band-pass weight on a
   log-frequency axis (the snare gets two bands: a 170–430 Hz body plus a
   1.5–7 kHz noise burst). See `TEMPLATES` in `separator.py`.
3. **Energy-conserving soft mask.** At every frequency bin the templates are
   normalised to sum to one, so each bin's energy is *divided* between drums
   by template weight rather than duplicated. Summing all five stems
   reconstructs the input (a property the tests check).
4. **Hi-hat vs cymbal split in time.** Both share the high band, so they're
   separated by a *transient/sustain gate* built from the ratio of high-band
   spectral flux to high-band energy — sharp ticks read as hi-hat, sustained
   washes as cymbal.
5. **Two clean-up gates** that fix the failure mode of pure spectral masking,
   where a broadband attack smears across bands:
   - **Kick sustain gate** — a real kick is a *sustained* low tone (~100 ms),
     while a snare/hat click leaves only a 2–3 ms low-frequency spike. A
     median filter on the low-band envelope keeps the kick and rejects the
     spike, independent of what's happening up top.
   - **Snare noise-band gate** — a real snare always fires a 1.5–7 kHz noise
     burst that a kick lacks, so the snare stem is gated by the presence of
     that band, removing phantom snares under kick partials.

The DSP backend is honest about being *approximate*: kick and hi-hat isolate
well, mids (snare/toms) bleed more, and empty categories (e.g. a loop with no
toms) still receive some spill. The neural backend is the quality path; the
DSP backend guarantees the tool runs with nothing but numpy + scipy.

## 2. Onset detection (`onsets.py`)

A log-compressed **spectral-flux novelty** curve with adaptive peak picking
(local-mean threshold + minimum inter-onset gap). Each onset carries a
`strength` in 0..1 used as MIDI velocity.

`min_rel_strength` drops onsets quieter than a fraction of a stem's loudest
hit — the pipeline default is `0.2`, which trims the weak cross-bleed an
approximate separator leaves behind without losing real downbeat hits.

A light **tempo estimate** blends two cues: the loop length assuming a whole
number of bars (reliable for loops) and the median inter-onset interval. Pass
`--bpm` to override.

## 3. One-shot extraction (`oneshots.py`)

For each stem we take the **strongest** onset as the representative hit, cut
from just before the attack to where it decays 40 dB, and apply short fades.
The result is peak-normalised — a tidy pad sample rather than the whole stem.

## 4. Groove reconstruction (`midi.py`)

Every stem's onsets become notes on that drum's mapped pad
(`mapping.py`: chromatic from C1 = note 36, or General MIDI). Two outputs:

- **`pattern.mid`** — a standard MIDI file (via `mido`) you can drag straight
  onto a track.
- **`live_notes`** in the manifest — the same groove as beat-relative dicts
  that `makeclip.js` feeds to `clip.set_notes` so the device drops the clip on
  its own track.

Optional `--quantize` snaps note starts to a beat grid (e.g. `0.25` = 16ths).

## 5. The manifest

`manifest.json` ties it together: per-drum note number, label, stem path,
one-shot path and onset list, plus the tempo and the `live_notes` groove. The
Node host reads it, loads each one-shot into the matching `buffer~`, and hands
the path to `makeclip.js`.
