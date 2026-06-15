"""Build a MIDI groove that reconstructs the loop from the separated stems.

Each stem's onsets become notes on that drum's mapped pad, so playing the
clip through the Drum Rack (or the Max device) re-performs the original
loop -- and you can now edit, quantise or swap any individual drum.
"""

from __future__ import annotations

import mido

from .mapping import NoteMapping
from .onsets import Onset


def _velocity(strength: float) -> int:
    return int(max(1, min(127, round(20 + 107 * strength))))


def build_midi(
    onsets_by_drum: dict[str, list[Onset]],
    mapping: NoteMapping,
    bpm: float,
    *,
    ticks_per_beat: int = 480,
    note_len_s: float = 0.05,
    quantize: float | None = None,
) -> mido.MidiFile:
    """Return a single-track :class:`mido.MidiFile` of the groove.

    ``quantize`` optionally snaps note starts to a grid given in beats
    (e.g. ``0.25`` for 16th notes).  ``None`` keeps the exact detected
    timing for a more human feel.
    """

    mf = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    mf.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))

    sec_per_beat = 60.0 / bpm

    def to_ticks(seconds: float) -> int:
        beats = seconds / sec_per_beat
        if quantize:
            beats = round(beats / quantize) * quantize
        return int(round(beats * ticks_per_beat))

    # Flatten to (tick, type, note, velocity) events, then sort by time.
    events: list[tuple[int, int, int, int]] = []  # (tick, on/off, note, vel)
    note_len_ticks = max(1, to_ticks(note_len_s))
    for drum, onsets in onsets_by_drum.items():
        note = mapping.note(drum)
        for o in onsets:
            on = to_ticks(o.time)
            events.append((on, 1, note, _velocity(o.strength)))
            events.append((on + note_len_ticks, 0, note, 0))

    # Sort: by tick, note-offs before note-ons at the same tick.
    events.sort(key=lambda e: (e[0], e[1]))

    prev = 0
    for tick, kind, note, vel in events:
        delta = tick - prev
        prev = tick
        if kind == 1:
            track.append(mido.Message("note_on", note=note, velocity=vel, time=delta))
        else:
            track.append(mido.Message("note_off", note=note, velocity=0, time=delta))
    return mf


def notes_for_live(
    onsets_by_drum: dict[str, list[Onset]],
    mapping: NoteMapping,
    bpm: float,
    *,
    note_len_beats: float = 0.25,
    quantize: float | None = None,
) -> list[dict]:
    """Return notes as Live-friendly dicts (time/duration in beats).

    The Max device feeds these straight into ``clip.set_notes`` so the
    groove lands on the device's own track.
    """

    sec_per_beat = 60.0 / bpm
    out: list[dict] = []
    for drum, onsets in onsets_by_drum.items():
        note = mapping.note(drum)
        for o in onsets:
            beats = o.time / sec_per_beat
            if quantize:
                beats = round(beats / quantize) * quantize
            out.append(
                {
                    "pitch": note,
                    "start": round(beats, 6),
                    "duration": note_len_beats,
                    "velocity": _velocity(o.strength),
                    "drum": drum,
                }
            )
    out.sort(key=lambda n: (n["start"], n["pitch"]))
    return out
