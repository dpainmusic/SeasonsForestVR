"""Extract a clean one-shot sample from a separated stem.

A Drum Rack pad wants a single, tidy hit rather than the whole stem.  We
pick the strongest onset in the stem, cut from just before it to where the
hit decays, and apply short fades so the pad sample loops/retriggers
cleanly.
"""

from __future__ import annotations

import numpy as np

from . import audioio
from .onsets import detect


def extract(
    stem: np.ndarray,
    sr: int,
    *,
    pre_ms: float = 5.0,
    max_len_ms: float = 900.0,
    decay_db: float = 40.0,
    fade_out_ms: float = 8.0,
) -> np.ndarray:
    """Return a normalised one-shot extracted from ``stem`` (mono float32).

    Empty / silent stems return a short slice of silence so downstream code
    always has a valid sample to write.
    """

    stem = np.asarray(stem, dtype=np.float32)
    if stem.size == 0 or float(np.max(np.abs(stem))) < 1e-5:
        return np.zeros(int(0.05 * sr), dtype=np.float32)

    onsets = detect(stem, sr)
    if onsets:
        # use the *strongest* onset as the representative hit
        strongest = max(onsets, key=lambda o: o.strength)
        start = max(0, strongest.sample - int(pre_ms * 1e-3 * sr))
    else:
        start = int(np.argmax(np.abs(stem)))
        start = max(0, start - int(pre_ms * 1e-3 * sr))

    max_len = int(max_len_ms * 1e-3 * sr)
    seg = stem[start:start + max_len].copy()
    if seg.size == 0:
        return np.zeros(int(0.05 * sr), dtype=np.float32)

    # Trim to where the hit has decayed by ``decay_db`` from its peak.
    peak = float(np.max(np.abs(seg)))
    if peak > 0:
        thresh = peak * (10.0 ** (-decay_db / 20.0))
        env = np.abs(seg)
        # smooth the envelope a little before thresholding
        k = max(1, int(0.005 * sr))
        env = np.convolve(env, np.ones(k) / k, mode="same")
        below = np.where(env < thresh)[0]
        # first sustained run below threshold after the peak
        peak_idx = int(np.argmax(env))
        tail = below[below > peak_idx]
        if tail.size:
            seg = seg[: tail[0] + int(fade_out_ms * 1e-3 * sr)]

    # Fades.
    fo = min(int(fade_out_ms * 1e-3 * sr), seg.size)
    if fo > 1:
        seg[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    fi = min(int(1.0 * 1e-3 * sr), seg.size)
    if fi > 1:
        seg[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)

    return audioio.normalize(seg, peak=0.97)
