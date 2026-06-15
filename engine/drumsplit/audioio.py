"""Minimal WAV I/O built on scipy, so we avoid a libsndfile dependency.

Audio is represented as ``float32`` numpy arrays in the range [-1, 1] with
shape ``(channels, samples)``.  Mono is ``(1, samples)``.
"""

from __future__ import annotations

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

_INT_DTYPES = {
    np.dtype("int16"): 32768.0,
    np.dtype("int32"): 2147483648.0,
    np.dtype("uint8"): 128.0,  # unsigned, offset handled below
}


def read(path: str) -> tuple[np.ndarray, int]:
    """Read a WAV file as ``(channels, samples)`` float32 and its samplerate."""

    sr, data = wavfile.read(path)
    data = np.asarray(data)

    if data.dtype == np.uint8:
        audio = (data.astype(np.float32) - 128.0) / 128.0
    elif data.dtype in _INT_DTYPES:
        audio = data.astype(np.float32) / _INT_DTYPES[data.dtype]
    elif np.issubdtype(data.dtype, np.floating):
        audio = data.astype(np.float32)
    else:
        raise ValueError(f"unsupported WAV sample format: {data.dtype}")

    if audio.ndim == 1:
        audio = audio[np.newaxis, :]
    else:
        # wavfile returns (samples, channels) -> transpose to (channels, samples)
        audio = audio.T
    return audio, int(sr)


def write(path: str, audio: np.ndarray, sr: int) -> None:
    """Write ``(channels, samples)`` float32 audio to a 24-bit-safe WAV.

    We store as 32-bit float WAV to avoid quantisation on the rendered
    stems; DAWs (incl. Ableton) read float WAV happily.
    """

    audio = np.atleast_2d(audio).astype(np.float32)
    # clip just in case separation overshoots
    audio = np.clip(audio, -1.0, 1.0)
    wavfile.write(path, int(sr), audio.T.copy())


def to_mono(audio: np.ndarray) -> np.ndarray:
    """Down-mix ``(channels, samples)`` to a 1-D mono array."""

    audio = np.atleast_2d(audio)
    return audio.mean(axis=0)


def resample(audio: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    """Resample ``(channels, samples)`` or 1-D audio to ``sr_out``."""

    if sr_in == sr_out:
        return audio
    from math import gcd

    g = gcd(sr_in, sr_out)
    up, down = sr_out // g, sr_in // g
    if audio.ndim == 1:
        return resample_poly(audio, up, down).astype(np.float32)
    return np.stack([resample_poly(ch, up, down) for ch in audio]).astype(np.float32)


def normalize(audio: np.ndarray, peak: float = 0.97) -> np.ndarray:
    """Peak-normalise to ``peak`` (no-op for silence)."""

    m = float(np.max(np.abs(audio))) if audio.size else 0.0
    if m < 1e-9:
        return audio
    return (audio * (peak / m)).astype(np.float32)
