# DrumSplitter — Ableton Extension (scaffold)

A second front-end for DrumSplitter built as an [Ableton Live Extension](https://www.ableton.com/en/live/extensions/)
(Live 12.4.5+ Suite, Node.js/JavaScript). Right-click a drum loop → **Split
Drums** → it runs the separation engine, drops the reconstructed groove as a
MIDI clip, and points you at the separated one-shots for a Drum Rack.

## Status: core working, SDK bindings stubbed

Extensions are an early/closed beta and the SDK's exact API isn't public yet,
so this is scaffolded against Ableton's **published capabilities**. The split
is deliberate:

| File | What it does | Status |
|------|--------------|--------|
| `src/engine.js` | Runs the Python `drumsplit` engine, returns the manifest | ✅ Tested against the real engine |
| `src/groove.js` | Manifest → clip notes / pad list (pure functions) | ✅ Tested |
| `src/index.js` `runSplit()` | Orchestrates engine → groove → adapter | ✅ Tested with a fake adapter |
| `src/live-adapter.js` | The **only** SDK-dependent code | 🔌 Stubbed — fill in 3 methods |
| `src/index.js` `activate()` | Command registration | 🔌 Stubbed — confirm against SDK |
| `manifest.json` | Extension manifest | ⚠️ Best-guess schema |

```bash
cd extension
npm test     # runs the core end-to-end against the real engine (needs ../engine installed)
```

The test prints something like `PASS — 25 notes, 127.12 BPM, 5 pads, clip 4 beats`.

## What's reusable vs. new

Because Extensions are Node.js and the Max for Live device's orchestration was
already a Node script, the engine-runner and groove logic port over directly.
What's new is `live-adapter.js` (SDK calls) and `manifest.json`.

## Finishing it once you have the SDK

1. Join the beta and download the SDK (Live → Settings → Extensions;
   docs at https://ableton.github.io/extensions-sdk/).
2. Replace `manifest.json` with the SDK's documented manifest format.
3. Fill in `src/live-adapter.js`:
   - `notify()` — the SDK's toast/log call.
   - `createGrooveClip()` — create a MIDI track + clip and add the notes
     (squarely supported: Extensions are built for clip/note editing).
   - `tryLoadDrumRack()` — attempt to load the one-shots onto a Drum Rack;
     return `false` if the SDK can't, and the extension automatically tells the
     user to drag them in.
4. Wire `activate()` to register the **Split Drums** context-menu command.

## The two open questions (answerable from the SDK)

1. **Can the Node runtime spawn a child process / read files?** `engine.js`
   uses `child_process` to run Python. If the Extensions sandbox forbids it,
   the engine needs to run as a small local helper the extension talks to
   (e.g. over a local socket) instead of being spawned directly.
2. **Can it load a sample into a Drum Rack pad?** If not (likely — Max for
   Live's LOM can't either), the one-shots are loaded by drag-and-drop; the
   groove clip and all the analysis are still fully automated.

## Configuration

`src/config.js` (or env vars `DRUMSPLIT_PYTHON`, `DRUMSPLIT_ENGINE`) tells the
extension which Python has `drumsplit` installed and where the `engine/`
folder is. Same engine as the Max for Live device — install it once per the
[main README](../README.md).
