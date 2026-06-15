/**
 * engine.js -- framework-independent runner for the drumsplit Python engine.
 *
 * This module has NO Ableton/Max dependency, so it is identical whether it's
 * driven by the Max for Live device or by an Ableton Extension.  It runs the
 * `drumsplit` CLI, then parses and returns the resulting manifest.
 *
 * It is exercised by extension/test/run.mjs against the real installed engine.
 */

import { spawn } from "node:child_process";
import { readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

/**
 * @typedef {Object} SeparateOptions
 * @property {string} [python]     interpreter to use (default python3/python)
 * @property {string} [engineDir]  path to the `engine/` folder (set as PYTHONPATH)
 * @property {string} [outDir]     base output dir (default: OS temp)
 * @property {"chromatic"|"gm"} [mapping]
 * @property {number} [quantize]   grid in beats, e.g. 0.25
 * @property {number} [bpm]        force tempo
 */

/**
 * Run the engine on a WAV file and return its manifest.
 * @param {string} inputWav absolute path to a drum loop
 * @param {SeparateOptions} [opts]
 * @returns {Promise<{manifest: object, manifestPath: string, outDir: string}>}
 */
export async function separate(inputWav, opts = {}) {
  const python = opts.python || (process.platform === "win32" ? "python" : "python3");
  const outDir = join(opts.outDir || tmpdir(), `drumsplit_${Date.now()}`);

  const args = [
    "-m", "drumsplit.cli",
    inputWav,
    "-o", outDir,
    "--mapping", opts.mapping || "chromatic",
  ];
  if (opts.quantize) args.push("--quantize", String(opts.quantize));
  if (opts.bpm) args.push("--bpm", String(opts.bpm));

  const env = { ...process.env };
  if (opts.engineDir) env.PYTHONPATH = opts.engineDir;

  const { stdout } = await run(python, args, { env, cwd: opts.engineDir });

  const match = stdout.match(/MANIFEST=(.+)\s*$/m);
  if (!match) throw new Error("engine produced no manifest line");
  const manifestPath = match[1].trim();
  const manifest = JSON.parse(await readFile(manifestPath, "utf8"));
  return { manifest, manifestPath, outDir };
}

/** Promisified spawn that collects stdout/stderr and rejects on non-zero exit. */
function run(cmd, args, options) {
  return new Promise((resolve, reject) => {
    const proc = spawn(cmd, args, options);
    let stdout = "";
    let stderr = "";
    proc.stdout.on("data", (d) => (stdout += d.toString()));
    proc.stderr.on("data", (d) => (stderr += d.toString()));
    proc.on("error", (err) =>
      reject(new Error(`cannot start ${cmd}: ${err.message}`))
    );
    proc.on("close", (code) => {
      if (code === 0) resolve({ stdout, stderr });
      else reject(new Error(`engine exited ${code}: ${stderr.split("\n")[0] || ""}`));
    });
  });
}
