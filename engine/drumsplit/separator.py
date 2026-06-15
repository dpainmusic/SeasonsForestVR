"""Drum separation backends.

Two interchangeable backends are provided behind a common interface:

* :class:`DSPSeparator` -- an offline, dependency-light separator based on
  per-drum frequency templates combined into an energy-conserving soft
  mask, with a transient/sustain gate to split hi-hats from cymbals.  It
  needs only numpy + scipy and therefore always runs.
* :class:`NeuralSeparator` -- a thin wrapper that defers to a pretrained
  drum-separation network (LarsNet, or Demucs as a coarse fall-back) when
  the optional ``torch`` dependencies are installed.

Both return a ``dict`` mapping each :data:`drumsplit.mapping.DRUMS`
category to a mono float32 stem the same length as the input.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.signal import stft, istft

from .mapping import DRUMS
from . import audioio


# --------------------------------------------------------------------------
# Frequency templates
# --------------------------------------------------------------------------
@dataclass
class Band:
    """A smooth band-pass weight on a frequency axis (Hz)."""

    lo: float
    hi: float
    edge: float = 0.5  # transition width as a fraction of an octave

    def weights(self, freqs: np.ndarray) -> np.ndarray:
        # Work in log-frequency so the transition is musically symmetric.
        f = np.maximum(freqs, 1.0)
        lo = np.log2(self.lo)
        hi = np.log2(self.hi)
        lf = np.log2(f)
        rise = _logistic((lf - lo) / self.edge)
        fall = _logistic((hi - lf) / self.edge)
        return rise * fall


def _logistic(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-4.0 * x))


def _frame_smoothstep(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Hermite smoothstep mapping [lo, hi] -> [0, 1] with clamping."""

    t = np.clip((x - lo) / max(hi - lo, 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# Per-drum spectral templates.  A drum may stack several bands (the snare
# has a tonal body plus a broadband noise burst).  Tuned for 44.1 kHz but
# expressed in Hz so they scale to any samplerate.
TEMPLATES: dict[str, list[Band]] = {
    "kick":   [Band(30, 110, edge=0.6)],
    "tom":    [Band(90, 260, edge=0.5)],
    "snare":  [Band(170, 430, edge=0.5), Band(1500, 7000, edge=0.6)],
    "hihat":  [Band(6500, 20000, edge=0.5)],
    "cymbal": [Band(4000, 20000, edge=0.6)],
}


def _template_weights(freqs: np.ndarray) -> dict[str, np.ndarray]:
    out: dict[str, np.ndarray] = {}
    for drum, bands in TEMPLATES.items():
        w = np.zeros_like(freqs)
        for b in bands:
            w = np.maximum(w, b.weights(freqs))
        out[drum] = w
    return out


@dataclass
class SeparationConfig:
    n_fft: int = 2048
    hop: int = 512
    # How sharply hi-hat (transient) is divided from cymbal (sustained).
    transient_gamma: float = 2.0
    # Small floor so silent bins don't blow up the normalisation.
    eps: float = 1e-8
    extra: dict = field(default_factory=dict)


class DSPSeparator:
    """Offline frequency-template soft-mask drum separator.

    The magnitude spectrogram is divided between drum categories by their
    frequency templates, normalised so the masks sum to one (energy
    preserving).  Hi-hats and cymbals share a high band and are split in
    time by a transient/sustain gate derived from high-band spectral flux.
    """

    name = "dsp"

    def __init__(self, config: SeparationConfig | None = None):
        self.cfg = config or SeparationConfig()

    def separate(self, audio: np.ndarray, sr: int) -> dict[str, np.ndarray]:
        cfg = self.cfg
        mono = audioio.to_mono(audio)
        n = mono.shape[0]

        f, _, Z = stft(
            mono,
            fs=sr,
            nperseg=cfg.n_fft,
            noverlap=cfg.n_fft - cfg.hop,
            window="hann",
            boundary="zeros",
            padded=True,
        )
        mag = np.abs(Z)
        phase = Z / np.maximum(mag, cfg.eps)

        templates = _template_weights(f)  # freq weight per drum
        tmpl = np.stack([templates[d] for d in DRUMS], axis=0)  # (D, F)

        # Energy-conserving frequency split: at each freq bin the drum
        # templates are normalised to sum to one.
        tmpl_sum = tmpl.sum(axis=0, keepdims=True)
        tmpl_norm = tmpl / np.maximum(tmpl_sum, cfg.eps)  # (D, F)

        # Base masks: broadcast freq weights across time -> (D, F, T)
        masks = np.repeat(tmpl_norm[:, :, None], mag.shape[1], axis=2)

        # Split hi-hat vs cymbal in time using a high-band transient gate.
        gate = self._transient_gate(mag, f, sr)  # (T,) in [0,1], 1 == attack
        hi_idx = DRUMS.index("hihat")
        cy_idx = DRUMS.index("cymbal")
        share = masks[hi_idx] + masks[cy_idx]  # combined high-band weight
        masks[hi_idx] = share * gate[None, :]
        masks[cy_idx] = share * (1.0 - gate[None, :])

        # The broadband click of a snare/hat leaks low-frequency energy into
        # the (only) low-band category, the kick.  A real kick is a
        # *sustained* low tone (~100 ms) whereas the leaked click is a 2-3 ms
        # spike, so gate the kick by a median-smoothed low-band envelope.
        # This rejects phantom kicks without depending on coincident highs.
        masks[DRUMS.index("kick")] *= self._sustain_gate(mag, f, 150.0)[None, :]

        # Symmetrically, a kick's low partials leak into the snare's tonal
        # body band.  A real snare always fires a noise burst in 1.5-7 kHz,
        # which a kick lacks, so gate the snare by that noise-band presence.
        masks[DRUMS.index("snare")] *= self._band_presence_gate(mag, f, 1500.0, 7000.0)[None, :]

        stems: dict[str, np.ndarray] = {}
        for i, drum in enumerate(DRUMS):
            spec = masks[i] * mag * phase
            _, x = istft(
                spec,
                fs=sr,
                nperseg=cfg.n_fft,
                noverlap=cfg.n_fft - cfg.hop,
                window="hann",
                boundary=True,
            )
            stems[drum] = x[:n].astype(np.float32)
        return stems

    def _sustain_gate(self, mag: np.ndarray, f: np.ndarray, cutoff: float) -> np.ndarray:
        """Per-frame gate ~1 where low-band energy is *sustained*, not a spike.

        A median filter over ~5 frames removes the 2-3 frame low-frequency
        spike left by a broadband transient (snare/hat click) while keeping
        the sustained body of a real kick.  The result is normalised to its
        own peak and softly thresholded.
        """

        from scipy.signal import medfilt

        low = f < cutoff
        env = mag[low].sum(axis=0)
        if env.max() <= self.cfg.eps:
            return np.ones_like(env, dtype=np.float32)
        smoothed = medfilt(env, kernel_size=5)
        norm = smoothed / (smoothed.max() + self.cfg.eps)
        return _frame_smoothstep(norm, 0.04, 0.18).astype(np.float32)

    def _band_presence_gate(
        self, mag: np.ndarray, f: np.ndarray, lo: float, hi: float
    ) -> np.ndarray:
        """Per-frame gate ~1 where the [lo, hi] band carries real energy.

        Used to keep a drum's stem from opening on frames that lack its
        signature band (e.g. the snare's 1.5-7 kHz noise burst).
        """

        band = (f >= lo) & (f < hi)
        env = mag[band].sum(axis=0)
        if env.max() <= self.cfg.eps:
            return np.ones_like(env, dtype=np.float32)
        norm = env / (env.max() + self.cfg.eps)
        return _frame_smoothstep(norm, 0.03, 0.15).astype(np.float32)

    def _transient_gate(self, mag: np.ndarray, f: np.ndarray, sr: int) -> np.ndarray:
        """Per-frame gate: ~1 just after a high-band attack, ~0 in sustain.

        Built from the ratio of (rectified) high-band spectral flux to
        high-band energy, so percussive ticks read as transients (-> hat)
        and washes of sound read as sustained (-> cymbal).
        """

        hi = f >= 4000.0
        if not np.any(hi):
            return np.ones(mag.shape[1], dtype=np.float32)
        band = mag[hi]
        energy = band.sum(axis=0) + self.cfg.eps
        flux = np.diff(band, axis=1, prepend=band[:, :1])
        flux = np.maximum(flux, 0.0).sum(axis=0)
        ratio = flux / energy
        # Normalise and shape.
        r = ratio / (np.percentile(ratio, 95) + self.cfg.eps)
        r = np.clip(r, 0.0, 1.0) ** (1.0 / self.cfg.transient_gamma)
        return r.astype(np.float32)


class NeuralSeparator:
    """Pretrained-network backend (LarsNet preferred, Demucs fall-back).

    This class only imports ``torch`` lazily inside :meth:`separate`, so the
    package keeps working with no heavyweight dependencies installed.  If
    the requested model is unavailable an :class:`ImportError` /
    :class:`RuntimeError` is raised and callers fall back to the DSP
    backend.
    """

    name = "neural"

    def __init__(self, model: str = "larsnet", device: str | None = None):
        self.model = model
        self.device = device

    def separate(self, audio: np.ndarray, sr: int) -> dict[str, np.ndarray]:
        if self.model == "larsnet":
            return self._larsnet(audio, sr)
        if self.model == "demucs":
            return self._demucs(audio, sr)
        raise ValueError(f"unknown neural model: {self.model!r}")

    def _larsnet(self, audio: np.ndarray, sr: int) -> dict[str, np.ndarray]:
        # LarsNet emits kick / snare / toms / hihat / cymbals -- a perfect
        # match for our categories.  Integrated via its package API when
        # installed; see docs/INSTALL.md.
        try:
            from larsnet import LarsNet  # type: ignore
        except Exception as exc:  # pragma: no cover - optional dep
            raise ImportError(
                "LarsNet is not installed; see docs/INSTALL.md"
            ) from exc
        net = LarsNet.pretrained(device=self.device)  # pragma: no cover
        out = net.separate(audio, sr)               # pragma: no cover
        # LarsNet uses 'toms'/'hihat'/'cymbals' naming; remap to ours.
        alias = {"toms": "tom", "hihat": "hihat", "cymbals": "cymbal"}
        return {alias.get(k, k): np.atleast_2d(v).mean(0) for k, v in out.items()}

    def _demucs(self, audio: np.ndarray, sr: int) -> dict[str, np.ndarray]:
        # Demucs only isolates a single 'drums' stem from a full mix; it
        # cannot split kick from snare.  We therefore run Demucs to clean
        # the loop, then hand the drum stem to the DSP separator to obtain
        # the individual drums.  This is the documented coarse fall-back.
        try:
            import torch  # noqa: F401  # pragma: no cover
            from demucs.pretrained import get_model  # type: ignore
            from demucs.apply import apply_model      # type: ignore
        except Exception as exc:  # pragma: no cover - optional dep
            raise ImportError(
                "Demucs is not installed; see docs/INSTALL.md"
            ) from exc
        import torch  # pragma: no cover
        model = get_model("htdemucs")               # pragma: no cover
        wav = torch.tensor(np.atleast_2d(audio), dtype=torch.float32)
        ref = wav.mean(0)
        wav = (wav - ref.mean()) / (ref.std() + 1e-8)
        sources = apply_model(model, wav[None], device=self.device)[0]
        drums = sources[model.sources.index("drums")].cpu().numpy()
        return DSPSeparator().separate(drums, sr)


def get_separator(backend: str = "auto", **kwargs):
    """Return a separator for ``backend``.

    ``auto`` tries the neural backend and silently falls back to DSP if its
    dependencies are missing.  ``dsp`` / ``neural`` force a backend.
    """

    if backend == "dsp":
        return DSPSeparator(kwargs.get("config"))
    if backend == "neural":
        return NeuralSeparator(kwargs.get("model", "larsnet"), kwargs.get("device"))
    if backend == "auto":
        try:
            import torch  # noqa: F401
            return NeuralSeparator(kwargs.get("model", "larsnet"), kwargs.get("device"))
        except Exception:
            return DSPSeparator(kwargs.get("config"))
    raise ValueError(f"unknown backend: {backend!r}")
