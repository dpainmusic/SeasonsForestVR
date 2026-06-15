/**
 * run.mjs -- proves the framework-independent core works end to end against
 * the REAL Python engine, using a fake Live adapter in place of the SDK.
 *
 *   node test/run.mjs
 *
 * Requires the engine installed (cd ../engine && pip install -e .) and
 * python3 on PATH.  Generates a synthetic loop with the engine's fixture.
 */

import { spawn } from "node:child_process";
import { tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";

import { runSplit } from "../src/index.js";
import { LiveAdapter } from "../src/live-adapter.js";
import { config } from "../src/config.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const engineDir = resolve(__dirname, "..", "..", "engine");

/** Fake adapter: captures what the extension would do to Live. */
class FakeAdapter extends LiveAdapter {
  constructor() {
    super(null);
    this.messages = [];
    this.clip = null;
  }
  notify(m) {
    this.messages.push(m);
  }
  async tryLoadDrumRack() {
    return false; // simulate "SDK can't load samples" -> manual fallback path
  }
  async createGrooveClip(opts) {
    this.clip = opts;
  }
}

function makeFixture(wavPath) {
  return new Promise((res, rej) => {
    const p = spawn(config.python, ["tests/make_fixture.py", wavPath], {
      cwd: engineDir,
      env: { ...process.env, PYTHONPATH: engineDir },
    });
    let err = "";
    p.stderr.on("data", (d) => (err += d));
    p.on("error", rej);
    p.on("close", (c) => (c === 0 ? res() : rej(new Error(err))));
  });
}

async function main() {
  const wav = join(tmpdir(), `drumsplit_fixture_${Date.now()}.wav`);
  await makeFixture(wav);

  const adapter = new FakeAdapter();
  const result = await runSplit({ inputWav: wav, adapter, options: { quantize: 0.25 } });

  // The engine ran and produced a groove + pads.
  assert.ok(result.notes > 0, "expected reconstructed groove notes");
  assert.equal(result.pads.length, 5, "expected 5 drum pads");
  assert.ok(result.bpm > 0, "expected a tempo");

  // The adapter received a clip to build, with sane note objects.
  assert.ok(adapter.clip, "createGrooveClip was not called");
  assert.equal(adapter.clip.notes.length, result.notes);
  assert.ok(adapter.clip.lengthBeats >= 4, "clip should be at least one bar");
  for (const n of adapter.clip.notes) {
    assert.ok(n.pitch >= 36 && n.pitch <= 40, "pad notes are C1..E1");
    assert.ok(n.velocity >= 1 && n.velocity <= 127);
  }

  // Pads map to the chromatic layout with resolved one-shot paths.
  const kick = result.pads.find((p) => p.drum === "kick");
  assert.equal(kick.note, 36, "kick should be C1 (36)");
  assert.ok(kick.oneshot.endsWith("kick.wav"));

  // Fallback guidance was shown (since the fake adapter can't load a rack).
  assert.ok(
    adapter.messages.some((m) => m.includes("Drag the one-shots")),
    "expected manual drag-in guidance"
  );

  console.log(
    `PASS — ${result.notes} notes, ${result.bpm} BPM, ` +
      `${result.pads.length} pads, clip ${adapter.clip.lengthBeats} beats`
  );
}

main().catch((e) => {
  console.error("FAIL —", e.message);
  process.exit(1);
});
