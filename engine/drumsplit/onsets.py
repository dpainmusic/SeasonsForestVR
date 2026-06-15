"""Onset detection and a light tempo estimate.

Used to (a) place notes in the reconstructed MIDI groove and (b) find the
cleanest hit in each stem for one-shot extraction.  Implemented with a
spectral-flux novelty function plus adaptive peak picking -- no librosa
dependency.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import stft


@dataclass
class Onset:
    time: float       # seconds
    sample: int       # sample index in the source signal
    strength: float   # 0..1 novelty at the peak (proxy for velocity)


def novelty(signal: np.ndarray, sr: int, n_fft: int = 1024, hop: int = 256):
    """Return (times, novelty_curve) using half-wave-rectified spectral flux."""

    f, t, Z = stft(
        signal,
        fs=sr,
        nperseg=n_fft,
        noverlap=n_fft - hop,
        window="hann",
        boundary="zeros",
        padded=True,
    )
    mag = np.abs(Z)
    # Log compression emphasises onsets over steady-state energy.
    logmag = np.log1p(10.0 * mag)
    flux = np.diff(logmag, axis=1, prepend=logmag[:, :1])
    flux = np.maximum(flux, 0.0).sum(axis=0)
    if flux.max() > 0:
        flux = flux / flux.max()
    return t, flux


def detect(
    signal: np.ndarray,
    sr: int,
    *,
    hop: int = 256,
    n_fft: int = 1024,
    threshold: float = 0.12,
    min_gap_s: float = 0.03,
    min_rel_strength: float = 0.0,
) -> list[Onset]:
    """Detect onsets in a mono signal.

    A frame is an onset if its novelty is a local maximum, exceeds a
    moving-average + ``threshold`` floor, and is at least ``min_gap_s`` after
    the previous onset.

    ``min_rel_strength`` (0..1) additionally drops onsets quieter than that
    fraction of the strongest onset in the signal -- handy for trimming the
    weak cross-bleed an approximate separator leaves in a stem.
    """

    times, nov = novelty(signal, sr, n_fft=n_fft, hop=hop)
    if nov.size == 0:
        return []

    # Adaptive threshold: local mean over ~150 ms.
    win = max(1, int(0.15 * sr / hop))
    kernel = np.ones(win) / win
    local_mean = np.convolve(nov, kernel, mode="same")
    floor = local_mean + threshold

    onsets: list[Onset] = []
    min_gap = min_gap_s
    last_t = -1e9
    for i in range(1, len(nov) - 1):
        if nov[i] <= floor[i]:
            continue
        if not (nov[i] >= nov[i - 1] and nov[i] >= nov[i + 1]):
            continue
        t = float(times[i])
        if t - last_t < min_gap:
            # keep the stronger of the two
            if onsets and nov[i] > onsets[-1].strength:
                onsets[-1] = Onset(t, int(t * sr), float(nov[i]))
                last_t = t
            continue
        onsets.append(Onset(t, int(t * sr), float(nov[i])))
        last_t = t

    if min_rel_strength > 0.0 and onsets:
        peak = max(o.strength for o in onsets)
        floor = min_rel_strength * peak
        onsets = [o for o in onsets if o.strength >= floor]
    return onsets


def estimate_tempo(
    onsets: list[Onset],
    duration: float,
    *,
    lo: float = 60.0,
    hi: float = 200.0,
) -> float:
    """Rough tempo (BPM) for the loop.

    First tries to read the tempo from the loop length assuming it is a
    whole number of bars (common for loops); otherwise falls back to the
    median inter-onset interval folded into the [lo, hi] range.
    """

    # Guess from loop length assuming 1, 2 or 4 bars of 4/4.
    best = None
    for bars in (1, 2, 4, 8):
        if duration <= 0:
            break
        bpm = bars * 4 * 60.0 / duration
        while bpm < lo:
            bpm *= 2
        while bpm > hi:
            bpm /= 2
        # Prefer tempi near the "musical" middle of the range.
        score = abs(np.log2(bpm / 120.0))
        if best is None or score < best[0]:
            best = (score, bpm)
    length_bpm = best[1] if best else 120.0

    if len(onsets) < 2:
        return round(length_bpm, 2)

    iois = np.diff([o.time for o in onsets])
    iois = iois[iois > 1e-3]
    if iois.size == 0:
        return round(length_bpm, 2)
    beat = float(np.median(iois))
    bpm = 60.0 / beat
    while bpm < lo:
        bpm *= 2
    while bpm > hi:
        bpm /= 2
    # Blend: length estimate is usually more reliable for clean loops.
    return round(0.5 * (bpm + length_bpm), 2)
