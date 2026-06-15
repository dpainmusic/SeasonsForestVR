/**
 * config.js -- where the extension finds Python and the engine.
 *
 * Edit these defaults, or override them per-user once the SDK exposes a
 * settings UI.  Values can also come from environment variables so the same
 * code works in CI / the test harness.
 */

import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));

export const config = {
  // Python interpreter that has `drumsplit` installed (a venv python is ideal).
  python: process.env.DRUMSPLIT_PYTHON || (process.platform === "win32" ? "python" : "python3"),

  // Path to the repo's engine/ folder (used as PYTHONPATH if drumsplit isn't
  // installed system-wide).  Defaults to ../../engine relative to this file.
  engineDir: process.env.DRUMSPLIT_ENGINE || resolve(__dirname, "..", "..", "engine"),

  // Default note layout and grid.
  mapping: "chromatic",
  quantize: 0, // 0 = keep human timing; 0.25 = snap to 16ths
};
