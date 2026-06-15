/**
 * index.js -- DrumSplitter Ableton Extension entry point.
 *
 * Architecture:
 *   engine.js   runs the Python separation engine  (tested, no SDK)
 *   groove.js   manifest -> clip notes             (tested, no SDK)
 *   live-adapter.js  the only SDK-dependent code    (stubbed for beta)
 *
 * runSplit() is the reusable orchestration and is exercised by the test
 * harness with a fake adapter.  activate() is the SDK registration glue and
 * is the part to confirm against the real Extensions SDK.
 */

import { dirname } from "node:path";
import { separate } from "./engine.js";
import { notesFromManifest, loopLengthBeats, padsFromManifest } from "./groove.js";
import { LiveAdapter, NotImplemented } from "./live-adapter.js";
import { config } from "./config.js";

/**
 * The actual "Split Drums" action.  Runs the engine on a loop, then asks the
 * Live adapter to create the groove clip and (if possible) load the pads.
 *
 * @param {object} args
 * @param {string} args.inputWav absolute path to a drum loop
 * @param {LiveAdapter} args.adapter
 * @param {object} [args.options] overrides for config (mapping/quantize/bpm)
 * @returns {Promise<{notes:number, bpm:number, pads:object[], loadedRack:boolean, outDir:string}>}
 */
export async function runSplit({ inputWav, adapter, options = {} }) {
  adapter.notify("Splitting drums…");

  const { manifest, manifestPath, outDir } = await separate(inputWav, {
    python: config.python,
    engineDir: config.engineDir,
    mapping: options.mapping || config.mapping,
    quantize: options.quantize ?? config.quantize,
    bpm: options.bpm,
  });

  const notes = notesFromManifest(manifest);
  const pads = padsFromManifest(manifest, dirname(manifestPath));
  const length = loopLengthBeats(notes);

  // Try to load the one-shots onto a Drum Rack; fall back to guidance.
  const loadedRack = await adapter.tryLoadDrumRack(pads);

  await adapter.createGrooveClip({
    name: "DrumSplit Groove",
    lengthBeats: length,
    notes,
  });

  if (!loadedRack) {
    adapter.notify(
      `Groove ready (${notes.length} hits, ${manifest.bpm} BPM). ` +
        `Drag the one-shots in ${outDir}/oneshots onto a Drum Rack ` +
        `(C1 Kick · C#1 Snare · D1 Hi-Hat · D#1 Toms · E1 Cymbals).`
    );
  } else {
    adapter.notify(`Done — ${notes.length} hits at ${manifest.bpm} BPM.`);
  }

  return { notes: notes.length, bpm: manifest.bpm, pads, loadedRack, outDir };
}

/**
 * SDK registration.  The exact shape of `extension` and how commands attach to
 * right-click context menus comes from the Extensions SDK -- TODO confirm.
 * @param {object} extension the object the SDK hands to an extension on load
 */
export function activate(extension) {
  // TODO(sdk): register a context-menu command on audio clips / files.
  //   extension.commands.register({
  //     id: "drumsplit.split",
  //     title: "Split Drums",
  //     contexts: ["audioClip", "browserFile"],
  //     run: async (ctx) => {
  //       const adapter = new LiveAdapter(extension.live);
  //       const inputWav = ctx.filePath;          // path of the chosen audio
  //       await runSplit({ inputWav, adapter });
  //     },
  //   });
  void extension;
  void NotImplemented; // referenced by the adapter; surfaced here for clarity
  throw new NotImplemented(
    "activate(): wire up command registration against the Extensions SDK"
  );
}

export default { activate, runSplit };
