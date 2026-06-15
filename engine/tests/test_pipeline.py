"""Tests for the drumsplit engine.

These validate the parts that run anywhere (the DSP backend): that energy
is routed to the right frequency bands, that onsets are found where the
fixture put them, and that the pipeline writes all expected artefacts with
a coherent manifest.
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from drumsplit import audioio
from drumsplit.mapping import DRUMS, default_mapping
from drumsplit.onsets import detect
from drumsplit.separator import DSPSeparator
from drumsplit.pipeline import separate_loop
from tests.make_fixture import make_loop


SR = 44100


def _band_energy(x, sr, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    mask = (f >= lo) & (f < hi)
    return float(np.sum(np.abs(X[mask]) ** 2))


@pytest.fixture(scope="module")
def loop():
    return make_loop(SR)


def test_separation_routes_bands(loop):
    mix, sr = loop
    stems = DSPSeparator().separate(mix[np.newaxis, :], sr)

    assert set(stems) == set(DRUMS)
    for d in DRUMS:
        assert stems[d].shape[0] == mix.shape[0]

    # Kick should dominate low band; hi-hat should dominate the top band.
    low = {d: _band_energy(stems[d], sr, 30, 120) for d in DRUMS}
    high = {d: _band_energy(stems[d], sr, 8000, 20000) for d in DRUMS}
    assert max(low, key=low.get) == "kick"
    assert max(high, key=high.get) == "hihat"


def test_reconstruction_preserves_energy(loop):
    mix, sr = loop
    stems = DSPSeparator().separate(mix[np.newaxis, :], sr)
    summed = sum(stems.values())
    # Soft masks are energy-conserving, so the sum reconstructs the input
    # closely (allowing for STFT edge effects).
    err = np.sqrt(np.mean((summed - mix) ** 2))
    rms = np.sqrt(np.mean(mix ** 2))
    assert err / rms < 0.1


def test_onsets_match_fixture(loop):
    mix, sr = loop
    stems = DSPSeparator().separate(mix[np.newaxis, :], sr)
    # With the default groove floor, only the prominent (real) hits remain.
    kick_onsets = detect(stems["kick"], sr, min_rel_strength=0.2)
    snare_onsets = detect(stems["snare"], sr, min_rel_strength=0.2)
    hihat_onsets = detect(stems["hihat"], sr, min_rel_strength=0.2)

    # Two kicks (beats 1,3), two snares (beats 2,4), eight hats (every 8th).
    assert len(kick_onsets) == 2
    assert len(snare_onsets) == 2
    assert len(hihat_onsets) == 8

    # Kicks land near 0.0s and 1.0s at 120 BPM.
    ktimes = sorted(o.time for o in kick_onsets)
    assert abs(ktimes[0] - 0.0) < 0.05
    assert abs(ktimes[1] - 1.0) < 0.05
    # Snares land near 0.5s and 1.5s.
    stimes = sorted(o.time for o in snare_onsets)
    assert abs(stimes[0] - 0.5) < 0.05
    assert abs(stimes[1] - 1.5) < 0.05


def test_pipeline_writes_artifacts(tmp_path, loop):
    mix, sr = loop
    in_path = tmp_path / "loop.wav"
    audioio.write(str(in_path), mix, sr)

    out = tmp_path / "out"
    result = separate_loop(str(in_path), str(out), backend="dsp")

    # One-shots + stems + midi + manifest all present.
    for d in DRUMS:
        assert (out / "oneshots" / f"{d}.wav").exists()
        assert (out / "stems" / f"{d}.wav").exists()
    assert (out / "pattern.mid").exists()
    manifest = json.loads((out / "manifest.json").read_text())

    assert manifest["mapping_scheme"] == "chromatic"
    mapping = default_mapping("chromatic")
    assert manifest["drums"]["kick"]["note"] == mapping.note("kick") == 36
    assert manifest["drums"]["snare"]["note"] == 37
    # Tempo should be in a sane range for a 2s one-bar loop.
    assert 90 <= manifest["bpm"] <= 130
    # live_notes drive the Max device's clip creation.
    assert manifest["live_notes"], "expected reconstructed groove notes"
    assert all("pitch" in n and "start" in n for n in manifest["live_notes"])


def test_oneshots_are_clean(tmp_path, loop):
    mix, sr = loop
    out = tmp_path / "out"
    in_path = tmp_path / "loop.wav"
    audioio.write(str(in_path), mix, sr)
    separate_loop(str(in_path), str(out), backend="dsp")

    kick, ksr = audioio.read(str(out / "oneshots" / "kick.wav"))
    # A one-shot should be a short, normalised single hit.
    assert ksr == sr
    assert 0.02 < kick.shape[1] / sr < 1.0
    assert np.max(np.abs(kick)) > 0.5
