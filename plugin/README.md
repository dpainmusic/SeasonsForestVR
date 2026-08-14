# Forest Utility — AU / VST3 plugin

A small **stereo-utility / gain-staging** plugin for the SeasonsForest project,
built with [JUCE](https://juce.com). One C++ codebase compiles to **Audio Unit
(AU)**, **VST3** and a **Standalone** app.

Where the `engine/` DrumSplitter separates a loop *offline*, this is the
real-time counterpart for the mixer channel: gain, stereo image and mono
compatibility on any track.

## Features

| Control | What it does |
|---------|--------------|
| **Input Gain** | −60 … +24 dB, applied before everything else. |
| **High-Pass / Low-Pass** | 2nd-order Butterworth (TPT state-variable) filters. Each has an *Off* position at the end of its range. |
| **Width** | 0 – 200 % stereo width via Mid/Side. 0 % = mono, 100 % = unchanged, 200 % = doubled Side. |
| **Pan** | Balance control (100 L … C … 100 R). Linear taper — attenuates the opposite side, like a mixer balance knob. |
| **Invert L / Invert R** | Per-channel polarity (phase) inversion, applied at the input. Flip one side to fix a mis-wired stereo pair or cancel correlated content. |
| **Mono Maker** | Sums everything **below** the chosen frequency (20–500 Hz) to mono by high-passing the Side channel — keeps bass phase-coherent while the highs stay wide. On/off + frequency. |
| **Fold to Mono** | One click collapses the signal to mono (Side = 0). |
| **Mode (M/S)** | Monitor / channel selector: **Stereo · Mid · Side · Left · Right · Swap L/R**. Solo the Mid or Side to check your image. |
| **Mix** | Dry/wet blend (0–100 %). Dry = the untouched input, so it doubles as a parallel-processing control. |
| **Output Gain** | −60 … +24 dB, applied last. |

State is saved/restored with the host session, and all controls are automatable.

### Metering

Between the knobs and the switches is a live meter strip:

- **L / R peak meters** — output peak level with fast-attack / slow-release
  ballistics, green up to −12 dB, amber to −3 dB, red near clipping.
- **Correlation meter** (⌀) — the phase relationship between the channels:
  **+1** = mono / perfectly in phase, **0** = wide / uncorrelated, **−1** =
  anti-phase (will cancel in mono). Watch this while using Width and the Mono
  Maker to keep the mix mono-compatible.

### Signal flow

```
in → Input Gain → Polarity (Invert L/R) → HP → LP → [M/S encode]
                                                          │
                                              Mono Maker (HP the Side)
                                                          │
                                                   Width (scale Side)
                                                          │
                                                 Fold-to-Mono (Side = 0)
                                                          │
                            [M/S decode] → Mode → Pan → Output Gain → Mix (dry/wet) → out
```

Meters read the final output (post-mix), so they show exactly what leaves the plugin.

## Build

Requires **CMake ≥ 3.22** and a C++17 compiler. JUCE 8.0.8 is fetched
automatically at configure time (or point `-DJUCE_DIR=` at a local checkout to
build offline).

```bash
cd plugin
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

Build products land in `build/ForestUtility_artefacts/Release/`:

- `VST3/Forest Utility.vst3`
- `AU/Forest Utility.component`  *(macOS only)*
- `Standalone/Forest Utility`

### macOS (AU **and** VST3)

AU only compiles on macOS. With Xcode command-line tools installed, the command
above produces both formats. To install them for your DAW:

```bash
cp -R "build/ForestUtility_artefacts/Release/AU/Forest Utility.component" \
      ~/Library/Audio/Plug-Ins/Components/
cp -R "build/ForestUtility_artefacts/Release/VST3/Forest Utility.vst3" \
      ~/Library/Audio/Plug-Ins/VST3/
```

Then rescan plugins in Logic / Ableton / your DAW. If Logic rejects the AU,
reset the cache with `killall -9 AudioComponentRegistrar` and reopen.

> The plugin is unsigned. On first load macOS Gatekeeper may block it —
> right-click → Open, or `xattr -dr com.apple.quarantine "<bundle>"`.

### Windows / Linux (VST3)

The same commands build the VST3 (and Standalone). On Linux you need the JUCE
dev packages first:

```bash
sudo apt install libx11-dev libxext-dev libxrandr-dev libxinerama-dev \
     libxcursor-dev libxrender-dev libasound2-dev libfreetype6-dev \
     libfontconfig1-dev libgl1-mesa-dev
```

Copy `Forest Utility.vst3` to your VST3 folder
(`%CommonProgramFiles%\VST3` on Windows, `~/.vst3` on Linux).

## Layout

```
plugin/
├── CMakeLists.txt          # juce_add_plugin, FORMATS AU VST3 Standalone
└── Source/
    ├── PluginProcessor.{h,cpp}   # DSP + parameters (APVTS)
    └── PluginEditor.{h,cpp}      # UI
```

Verified building the VST3 with clang/gcc on Linux (JUCE 8.0.8).
