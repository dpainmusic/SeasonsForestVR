"""End-to-end pipeline: loop in -> stems, one-shots, MIDI groove, manifest."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict, field

import numpy as np

from . import audioio, oneshots
from .mapping import DRUMS, LABELS, default_mapping
from .midi import build_midi, notes_for_live
from .onsets import detect, estimate_tempo, Onset
from .separator import get_separator


@dataclass
class PipelineResult:
    input: str
    out_dir: str
    samplerate: int
    duration: float
    bpm: float
    backend: str
    mapping_scheme: str
    drums: dict = field(default_factory=dict)  # category -> {note,label,stem,oneshot,onsets}
    midi: str = ""
    manifest: str = ""

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


def separate_loop(
    input_path: str,
    out_dir: str,
    *,
    backend: str = "auto",
    mapping_scheme: str = "chromatic",
    bpm: float | None = None,
    quantize: float | None = None,
    onset_floor: float = 0.2,
    write_stems: bool = True,
    model: str = "larsnet",
    device: str | None = None,
) -> PipelineResult:
    """Run the full split and write all artefacts under ``out_dir``."""

    os.makedirs(out_dir, exist_ok=True)
    stems_dir = os.path.join(out_dir, "stems")
    shots_dir = os.path.join(out_dir, "oneshots")
    os.makedirs(stems_dir, exist_ok=True)
    os.makedirs(shots_dir, exist_ok=True)

    audio, sr = audioio.read(input_path)
    duration = audio.shape[1] / sr
    mono = audioio.to_mono(audio)

    sep = get_separator(backend, model=model, device=device)
    stems = sep.separate(audio, sr)

    mapping = default_mapping(mapping_scheme)

    onsets_by_drum: dict[str, list[Onset]] = {}
    drums_info: dict[str, dict] = {}

    for drum in DRUMS:
        stem = stems[drum]
        onsets = detect(stem, sr, min_rel_strength=onset_floor)
        onsets_by_drum[drum] = onsets

        stem_path = os.path.join(stems_dir, f"{drum}.wav")
        if write_stems:
            audioio.write(stem_path, stem, sr)

        shot = oneshots.extract(stem, sr)
        shot_path = os.path.join(shots_dir, f"{drum}.wav")
        audioio.write(shot_path, shot, sr)

        drums_info[drum] = {
            "label": LABELS[drum],
            "note": mapping.note(drum),
            "stem": os.path.relpath(stem_path, out_dir) if write_stems else None,
            "oneshot": os.path.relpath(shot_path, out_dir),
            "hits": len(onsets),
            "onsets": [round(o.time, 4) for o in onsets],
        }

    # Tempo: union of all onsets for a stable estimate.
    all_onsets = sorted(
        (o for lst in onsets_by_drum.values() for o in lst), key=lambda o: o.time
    )
    tempo = bpm if bpm else estimate_tempo(all_onsets, duration)

    midi_file = build_midi(onsets_by_drum, mapping, tempo, quantize=quantize)
    midi_path = os.path.join(out_dir, "pattern.mid")
    midi_file.save(midi_path)

    result = PipelineResult(
        input=os.path.abspath(input_path),
        out_dir=os.path.abspath(out_dir),
        samplerate=sr,
        duration=round(duration, 4),
        bpm=tempo,
        backend=sep.name,
        mapping_scheme=mapping_scheme,
        drums=drums_info,
        midi=os.path.relpath(midi_path, out_dir),
    )

    # The manifest is what the Max device reads to build the rack + clip.
    manifest = {
        **json.loads(result.to_json()),
        "live_notes": notes_for_live(onsets_by_drum, mapping, tempo, quantize=quantize),
    }
    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w") as fh:
        json.dump(manifest, fh, indent=2)
    result.manifest = os.path.abspath(manifest_path)
    return result
