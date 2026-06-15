"""Synthesize a simple, known drum loop for testing/demoing the engine.

One bar of 4/4 at 120 BPM (2 seconds):

* kick  on beats 1 and 3
* snare on beats 2 and 4
* hi-hat on every 8th note
* a single crash cymbal on beat 1

Because we know exactly where every hit is and what frequency band it
lives in, the tests can assert that separation routed energy correctly.
"""

from __future__ import annotations

import numpy as np


def _env(n: int, sr: int, attack_ms: float, decay_ms: float) -> np.ndarray:
    a = max(1, int(attack_ms * 1e-3 * sr))
    d = max(1, int(decay_ms * 1e-3 * sr))
    env = np.zeros(n, dtype=np.float32)
    env[:a] = np.linspace(0, 1, a, dtype=np.float32)
    rest = n - a
    env[a:] = np.exp(-np.linspace(0, 6, rest, dtype=np.float32))
    # decay-length shaping
    if d < rest:
        env[a:a + d] *= np.linspace(1, 0.2, d, dtype=np.float32)
    return env


def kick(sr: int, dur=0.25) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = 110 * np.exp(-t * 30) + 45  # pitch drop
    sig = np.sin(2 * np.pi * np.cumsum(f) / sr)
    return (sig * _env(n, sr, 1, 120)).astype(np.float32)


def snare(sr: int, dur=0.2) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n) / sr
    body = 0.6 * np.sin(2 * np.pi * 200 * t)
    noise = np.random.default_rng(0).standard_normal(n).astype(np.float32)
    # crude band emphasis around 1.5-7 kHz for the noise
    from scipy.signal import butter, sosfilt
    sos = butter(2, [1500, 7000], btype="band", fs=sr, output="sos")
    noise = sosfilt(sos, noise).astype(np.float32)
    return ((body + 1.2 * noise) * _env(n, sr, 1, 90)).astype(np.float32)


def hihat(sr: int, dur=0.06) -> np.ndarray:
    n = int(dur * sr)
    noise = np.random.default_rng(1).standard_normal(n).astype(np.float32)
    from scipy.signal import butter, sosfilt
    sos = butter(2, 7000, btype="high", fs=sr, output="sos")
    noise = sosfilt(sos, noise).astype(np.float32)
    return (noise * _env(n, sr, 0.2, 40)).astype(np.float32)


def cymbal(sr: int, dur=1.2) -> np.ndarray:
    n = int(dur * sr)
    noise = np.random.default_rng(2).standard_normal(n).astype(np.float32)
    from scipy.signal import butter, sosfilt
    sos = butter(2, 5000, btype="high", fs=sr, output="sos")
    noise = sosfilt(sos, noise).astype(np.float32)
    env = np.exp(-np.linspace(0, 4, n, dtype=np.float32))  # long sustain
    return (noise * env).astype(np.float32)


def make_loop(sr: int = 44100, bpm: float = 120.0) -> tuple[np.ndarray, int]:
    beat = 60.0 / bpm
    bar = 4 * beat
    n = int(bar * sr)
    mix = np.zeros(n, dtype=np.float32)

    def place(sig: np.ndarray, t: float, gain: float = 1.0):
        i = int(t * sr)
        end = min(n, i + sig.size)
        mix[i:end] += gain * sig[: end - i]

    for b in (0, 2):
        place(kick(sr), b * beat, 0.9)
    for b in (1, 3):
        place(snare(sr), b * beat, 0.7)
    for e in range(8):
        place(hihat(sr), e * (beat / 2), 0.5)
    place(cymbal(sr), 0.0, 0.4)

    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
    return mix.astype(np.float32), sr


if __name__ == "__main__":
    import sys
    from drumsplit import audioio

    out = sys.argv[1] if len(sys.argv) > 1 else "test_loop.wav"
    loop, sr = make_loop()
    audioio.write(out, loop, sr)
    print(f"wrote {out} ({loop.size / sr:.2f}s @ {sr} Hz)")
