# DrumSplitter — Max for Live device

This folder is the Max for Live device that drives the `drumsplit` engine.

```
device/
├── DrumSplitter.maxpat   # the device patch (UI + orchestration + sampler)
├── ds_voice.maxpat       # one drum-pad voice (instantiated 5×)
├── node/
│   ├── drumsplit.host.js  # Node for Max: runs the engine, returns results
│   └── package.json
└── js/
    └── makeclip.js        # LiveAPI: writes the reconstructed groove as a clip
```

> **Why `.maxpat` and not a ready-made `.amxd`?** A Max for Live device can
> only be finalised and saved from inside Live's Max editor (the `.amxd`
> container also embeds machine/version-specific data). The `.maxpat` is the
> real source; turning it into an `.amxd` is a one-time, ~2-minute step below,
> and is also where you verify audio on your own machine.

## Assemble the `.amxd` (one time)

1. In Live, drag a **Max Instrument** onto a MIDI track. Click its **edit**
   (pencil) button — the Max editor opens with an empty instrument patch.
2. Bring in this patch. Either:
   - **File ▸ Open** `DrumSplitter.maxpat`, select-all (Cmd/Ctrl-A), copy,
     switch to the empty device patcher, and paste; **or**
   - open `DrumSplitter.maxpat`, then **File ▸ Save As…** into your User
     Library as `DrumSplitter.amxd` (choose the *Max Instrument* type).
3. Keep `ds_voice.maxpat`, the `node/` folder and the `js/` folder **next to**
   the device so Max can find the abstraction and scripts (the Project window
   makes this easy — add them as project files).
4. Send the device a one-time config message pointing at your Python and the
   engine folder (see [../docs/INSTALL.md](../docs/INSTALL.md)):

   ```
   config python /path/to/python engine /path/to/repo/engine
   ```

5. **Save.** You now have a working device.

## Signal flow

```
 live.drop ─▶ prepend separate ─▶ zl reg ─▶ append chromatic ─▶ node.script
                                    ▲                                │
                              Separate button                        ▼
                                                         route status bpm sample note ready …
   buffer~ ds_kick  ◀── replace ◀── route kick … ◀───────────────────┤ (sample)
   buffer~ ds_snare ◀── …                                            │
        …                                                            ▼ (ready)
   ds_voice 36 ds_kick ─┐                                   js makeclip.js ─▶ MIDI clip
   ds_voice 37 ds_snare ─┤─▶ plugout~  (audio out)
        …               ─┘
```

- `node.script` runs `drumsplit.cli`, parses its `MANIFEST=` line, and emits
  `status / bpm / sample / note / ready` messages.
- Each `sample <drum> <path>` loads a one-shot into `buffer~ ds_<drum>`.
- `ds_voice <note> <buffer>` plays that buffer when its MIDI note arrives,
  scaled by velocity (a `line~ ▸ play~` one-shot). The five voices sum into
  `plugout~`.
- `ready <manifestPath>` triggers `makeclip.js`, which finds the first empty
  clip slot on the device's track and writes the groove with `set_notes`.

## Notes / limits

- Built and JSON/lint-validated here, but **not run inside Live** in this
  environment — verify audio and clip creation on your machine and tweak box
  wiring if your Max version differs. The `.maxpat` files are plain JSON and
  easy to inspect/diff.
- The device is self-contained for playback (its own sampler). If you prefer a
  stock **Drum Rack**, skip the device and drag `oneshots/*.wav` +
  `pattern.mid` in by hand — same result (see the main README).
- `node.script` requires Max 8 / Live 11+ (Node for Max). On older Live you
  can swap the `node.script` box for a `[shell]` external calling the same CLI.
