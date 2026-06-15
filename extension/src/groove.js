/**
 * groove.js -- pure transforms from an engine manifest to clip data.
 *
 * No Ableton/Max dependency; fully unit-testable.  The Live-specific code
 * (actually creating the clip) lives in live-adapter.js.
 */

/**
 * @typedef {Object} ClipNote
 * @property {number} pitch     MIDI note (C1 == 36 for the chromatic map)
 * @property {number} start     start time in beats
 * @property {number} duration  length in beats
 * @property {number} velocity  1..127
 */

/**
 * Extract the reconstructed groove from a manifest as clip notes.
 * @param {object} manifest parsed manifest.json
 * @returns {ClipNote[]}
 */
export function notesFromManifest(manifest) {
  const notes = Array.isArray(manifest?.live_notes) ? manifest.live_notes : [];
  return notes
    .map((n) => ({
      pitch: int(n.pitch),
      start: num(n.start),
      duration: num(n.duration),
      velocity: clamp(int(n.velocity), 1, 127),
    }))
    .sort((a, b) => a.start - b.start || a.pitch - b.pitch);
}

/**
 * Clip length in beats: round the last note end up to a whole bar so the
 * clip loops musically.
 * @param {ClipNote[]} notes
 * @param {number} [beatsPerBar=4]
 */
export function loopLengthBeats(notes, beatsPerBar = 4) {
  let end = 0;
  for (const n of notes) end = Math.max(end, n.start + n.duration);
  return Math.max(beatsPerBar, Math.ceil(end / beatsPerBar) * beatsPerBar);
}

/**
 * Pad descriptors (note + one-shot path) for loading onto a Drum Rack.
 * @param {object} manifest
 * @param {string} baseDir directory the manifest lives in (for resolving paths)
 * @returns {{drum:string,label:string,note:number,oneshot:string}[]}
 */
export function padsFromManifest(manifest, baseDir) {
  const drums = manifest?.drums || {};
  return Object.entries(drums).map(([drum, info]) => ({
    drum,
    label: info.label,
    note: int(info.note),
    oneshot: baseDir ? joinPath(baseDir, info.oneshot) : info.oneshot,
  }));
}

function joinPath(base, rel) {
  const sep = base.includes("\\") ? "\\" : "/";
  return base.replace(/[\\/]+$/, "") + sep + rel;
}
function int(x) {
  return Math.trunc(Number(x)) || 0;
}
function num(x) {
  return Number(x) || 0;
}
function clamp(x, lo, hi) {
  return Math.max(lo, Math.min(hi, x));
}
