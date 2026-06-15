/**
 * makeclip.js -- build the reconstructed groove as a MIDI clip in Live.
 *
 * Lives in a [js makeclip.js] object in the DrumSplitter device.  When it
 * receives "build <manifestPath>" it reads the engine's manifest, finds the
 * first empty clip slot on the device's own track, creates a clip the length
 * of the loop, and writes the notes so the groove plays back through the
 * device's sampler (notes C1.. = the Drum Rack chromatic map).
 *
 * Uses the long-standing set_notes message sequence (Live 10/11/12) rather
 * than add_new_notes so it works across versions.
 */

autowatch = 1;
inlets = 1;
outlets = 1;

function bang() {
  post("makeclip: send 'build <manifestPath>'\n");
}

function build(manifestPath) {
  if (!manifestPath) {
    outlet(0, "error", "no manifest path");
    return;
  }
  var d = new Dict();
  try {
    d.import_json(manifestPath);
  } catch (e) {
    outlet(0, "error", "cannot read manifest");
    return;
  }

  var notes = d.get("live_notes"); // array of {pitch,start,duration,velocity}
  if (!notes || !notes.length) {
    outlet(0, "error", "no notes in manifest");
    return;
  }

  var lengthBeats = loopLength(notes);
  var slot = firstEmptySlot();
  if (!slot) {
    outlet(0, "error", "no empty clip slot on this track");
    return;
  }

  slot.call("create_clip", lengthBeats);
  var clip = new LiveAPI(slot.unquotedpath + " clip");

  clip.call("set_notes");
  clip.call("notes", notes.length);
  for (var i = 0; i < notes.length; i++) {
    var n = notes[i];
    clip.call(
      "note",
      toInt(n.pitch),
      toFloat(n.start),
      toFloat(n.duration),
      toInt(n.velocity),
      0 // muted
    );
  }
  clip.call("done");
  outlet(0, "built", notes.length, lengthBeats);
}

function loopLength(notes) {
  var end = 0;
  for (var i = 0; i < notes.length; i++) {
    var e = toFloat(notes[i].start) + toFloat(notes[i].duration);
    if (e > end) end = e;
  }
  // round up to a whole bar (4 beats) so the clip loops musically
  var bars = Math.max(1, Math.ceil(end / 4));
  return bars * 4;
}

function deviceTrackPath() {
  var dev = new LiveAPI("this_device");
  var p = dev.unquotedpath; // e.g. "live_set tracks 2 devices 0"
  return p.replace(/ devices .*$/, "");
}

function firstEmptySlot() {
  var trackPath = deviceTrackPath();
  var track = new LiveAPI(trackPath);
  var slots = track.get("clip_slots"); // flat list: id <n> id <n> ...
  var count = slots.length / 2;
  for (var i = 0; i < count; i++) {
    var slot = new LiveAPI(trackPath + " clip_slots " + i);
    if (Number(slot.get("has_clip")) === 0) return slot;
  }
  return null;
}

function toInt(x) {
  return parseInt(x, 10) || 0;
}
function toFloat(x) {
  return parseFloat(x) || 0;
}
