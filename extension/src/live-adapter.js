/**
 * live-adapter.js -- the ONLY file that touches the Ableton Extensions SDK.
 *
 * Everything else in this extension is framework-independent and tested.
 * The SDK is in closed/early beta (Live 12.4.5+ Suite) and its exact API
 * surface isn't public yet, so the methods below are written against the
 * *documented capabilities* and marked TODO where a real SDK call goes.
 *
 * When you have the SDK (https://ableton.github.io/extensions-sdk/), wire up
 * the four methods here and the rest of the extension works unchanged.
 *
 * Capability notes (from Ableton's public docs):
 *   - tracks / clips / MIDI notes / devices / tempo / Set  -> supported
 *   - audio processing & instrument/sample playback        -> NOT supported
 *     (that stays in Max for Live or a stock Drum Rack)
 */

export class LiveAdapter {
  /**
   * @param {object} live the SDK handle the extension command receives.
   */
  constructor(live) {
    this.live = live;
  }

  /**
   * Show a status / toast message to the user.
   * @param {string} message
   */
  notify(message) {
    // TODO(sdk): replace with the SDK's notification/log call.
    if (this.live?.log) this.live.log(message);
    else console.log("[drumsplit]", message);
  }

  /**
   * Create a new MIDI track and write the reconstructed groove into a clip.
   * This is squarely within what Extensions are for (creating/editing clips
   * and notes), so it should map cleanly to the SDK.
   *
   * @param {object} opts
   * @param {string} opts.name        track/clip name
   * @param {number} opts.lengthBeats clip length in beats
   * @param {import("./groove.js").ClipNote[]} opts.notes
   * @returns {Promise<void>}
   */
  async createGrooveClip({ name, lengthBeats, notes }) {
    // TODO(sdk): the real sequence will look roughly like:
    //   const track = await this.live.song.createMidiTrack();
    //   track.name = name;
    //   const clip = await track.clipSlots[0].createClip(lengthBeats);
    //   clip.addNotes(notes.map(n => ({
    //     pitch: n.pitch, startTime: n.start, duration: n.duration, velocity: n.velocity,
    //   })));
    // Until then, fail loudly so it's obvious this needs wiring.
    void name; void lengthBeats; void notes;
    throw new NotImplemented(
      "createGrooveClip: connect to the Extensions SDK clip/notes API"
    );
  }

  /**
   * Best-effort: load the separated one-shots onto a Drum Rack's pads.
   *
   * UNCONFIRMED capability: loading a sample file into a Simpler/Drum Rack pad
   * may not be exposed by the SDK (it isn't via Max for Live's LOM either).
   * If unavailable, fall back to telling the user where the one-shots are so
   * they can drag them onto a Drum Rack -- see index.js.
   *
   * @param {{drum:string,note:number,oneshot:string}[]} pads
   * @returns {Promise<boolean>} true if loaded, false if not supported
   */
  async tryLoadDrumRack(pads) {
    void pads;
    // TODO(sdk): attempt programmatic sample loading; return false if the SDK
    // can't do it so the caller can use the manual fallback.
    return false;
  }
}

export class NotImplemented extends Error {
  constructor(message) {
    super(message);
    this.name = "NotImplemented";
  }
}
