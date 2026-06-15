/**
 * drumsplit.host.js -- Node for Max host for the DrumSplitter device.
 *
 * Runs inside Live via a [node.script drumsplit.host.js] object.  It shells
 * out to the Python `drumsplit` engine, then streams the results back into
 * the Max patch:
 *
 *   - "status <text>"                progress for the UI
 *   - "bpm <float>"                  detected/!forced tempo
 *   - "sample <drum> <note> <path>"  one one-shot per drum -> loaded into a buffer~
 *   - "ready <manifestPath>"         done; manifest written for the clip builder
 *   - "error <text>"                 something went wrong
 *
 * Configure paths once from the patch with:
 *   "config python /usr/bin/python3 engine /abs/path/to/engine"
 *
 * Messages:
 *   "separate <wavPath> [chromatic|gm] [quantize] [bpm]"
 */

"use strict";

const { spawn } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

// max-api is provided by the Node for Max runtime.  Guard the require so the
// file can be linted / syntax-checked outside Max.
let max;
try {
  max = require("max-api");
} catch (e) {
  max = {
    post: (...a) => console.log("[post]", ...a),
    outlet: (...a) => console.log("[outlet]", ...a),
    addHandler: () => {},
    MESSAGE_TYPES: { ALL: "all" },
  };
}

const cfg = {
  python: process.platform === "win32" ? "python" : "python3",
  // Default assumes the engine sits next to the device folder; override via
  // the "config" message from the patch.
  engine: path.resolve(__dirname, "..", "..", "engine"),
  outDir: path.join(os.tmpdir(), "drumsplit"),
};

function status(text) {
  max.outlet("status", text);
  max.post(text);
}

max.addHandler("config", (...args) => {
  for (let i = 0; i + 1 < args.length; i += 2) {
    const key = String(args[i]);
    const val = String(args[i + 1]);
    if (key in cfg) cfg[key] = val;
  }
  status("config updated");
});

max.addHandler("separate", (wavPath, mapping, quantize, bpm) => {
  if (!wavPath) {
    max.outlet("error", "no file -- drop a drum loop first");
    return;
  }
  const input = String(wavPath);
  if (!fs.existsSync(input)) {
    max.outlet("error", `file not found: ${input}`);
    return;
  }

  const out = path.join(cfg.outDir, `job_${Date.now()}`);
  const args = [
    "-m",
    "drumsplit.cli",
    input,
    "-o",
    out,
    "--mapping",
    mapping ? String(mapping) : "chromatic",
  ];
  if (quantize && Number(quantize) > 0) args.push("--quantize", String(quantize));
  if (bpm && Number(bpm) > 0) args.push("--bpm", String(bpm));

  status("separating drums...");
  const env = Object.assign({}, process.env, { PYTHONPATH: cfg.engine });
  const proc = spawn(cfg.python, args, { cwd: cfg.engine, env });

  let stdout = "";
  let stderr = "";
  proc.stdout.on("data", (d) => (stdout += d.toString()));
  proc.stderr.on("data", (d) => (stderr += d.toString()));

  proc.on("error", (err) =>
    max.outlet("error", `cannot start python (${cfg.python}): ${err.message}`)
  );

  proc.on("close", (code) => {
    if (code !== 0) {
      max.outlet("error", `engine failed (${code}): ${stderr.split("\n")[0] || ""}`);
      max.post(stderr);
      return;
    }
    const match = stdout.match(/MANIFEST=(.+)\s*$/m);
    if (!match) {
      max.outlet("error", "engine produced no manifest");
      return;
    }
    emitManifest(match[1].trim());
  });
});

function emitManifest(manifestPath) {
  let manifest;
  try {
    manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  } catch (e) {
    max.outlet("error", `cannot read manifest: ${e.message}`);
    return;
  }

  max.outlet("bpm", manifest.bpm);

  const dir = path.dirname(manifestPath);
  for (const [drum, info] of Object.entries(manifest.drums)) {
    const abs = path.resolve(dir, info.oneshot);
    // one message per pad: drum name + absolute sample path (the pad's note
    // is fixed by the voice that owns it, so it isn't needed here)
    max.outlet("sample", drum, abs);
    max.outlet("note", drum, info.note);
  }

  // Hand the reconstructed groove to the clip builder via a Max dict.
  if (max.setDict) {
    max.setDict("drumsplit_notes", { notes: manifest.live_notes, bpm: manifest.bpm });
  }
  max.outlet("notes_count", manifest.live_notes.length);
  status(`done -- ${manifest.live_notes.length} hits, ${manifest.bpm} BPM`);
  max.outlet("ready", manifestPath);
}

status("drumsplit host ready");
