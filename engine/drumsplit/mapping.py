"""Drum categories and their note mapping.

The five categories below are what both the DSP separator and the LarsNet
neural model emit.  They are mapped to consecutive MIDI notes starting at
C1 (note 36) so they land on the first five pads of an Ableton Drum Rack
("chromatic map").  A General-MIDI mapping is also provided for users who
want the stems to line up with a standard GM drum kit.
"""

from __future__ import annotations

from dataclasses import dataclass

# Canonical order.  The order matters: it defines pad order on the rack.
DRUMS = ("kick", "snare", "hihat", "tom", "cymbal")

# Human readable labels for UI / manifest.
LABELS = {
    "kick": "Kick",
    "snare": "Snare",
    "hihat": "Hi-Hat",
    "tom": "Toms",
    "cymbal": "Cymbals",
}

# Ableton Drum Rack: pad C1 == MIDI note 36, ascending chromatically.
DRUM_RACK_BASE_NOTE = 36

# General MIDI percussion notes (subset we care about).
GM_NOTES = {
    "kick": 36,    # Bass Drum 1
    "snare": 38,   # Acoustic Snare
    "hihat": 42,   # Closed Hi-Hat
    "tom": 45,     # Low Tom
    "cymbal": 49,  # Crash Cymbal 1
}


@dataclass(frozen=True)
class NoteMapping:
    """Maps drum categories to MIDI note numbers."""

    notes: dict  # category -> midi note

    def note(self, category: str) -> int:
        return self.notes[category]

    def category(self, note: int) -> str | None:
        for cat, n in self.notes.items():
            if n == note:
                return cat
        return None


def default_mapping(scheme: str = "chromatic") -> NoteMapping:
    """Return the note mapping for ``scheme``.

    ``chromatic`` (default) lays the drums on consecutive pads from C1 so
    they match an Ableton Drum Rack.  ``gm`` uses General-MIDI note
    numbers so the result lines up with a standard drum-kit instrument.
    """

    if scheme == "gm":
        return NoteMapping(dict(GM_NOTES))
    if scheme == "chromatic":
        notes = {d: DRUM_RACK_BASE_NOTE + i for i, d in enumerate(DRUMS)}
        return NoteMapping(notes)
    raise ValueError(f"unknown mapping scheme: {scheme!r}")
