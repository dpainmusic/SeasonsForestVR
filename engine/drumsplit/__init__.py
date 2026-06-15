"""drumsplit -- split a drum loop into its individual drums.

The package exposes a small, dependency-light pipeline that takes a drum
loop and produces:

* separated stems (kick / snare / toms / hi-hat / cymbals),
* a clean one-shot per drum for loading onto Drum Rack pads,
* a MIDI groove that re-triggers those one-shots to reconstruct the loop,
* a ``manifest.json`` describing the note mapping and file locations.

Separation backends are pluggable (:mod:`drumsplit.separator`).  A neural
backend (LarsNet / Demucs) is used when available; otherwise a fully
offline DSP template-mask separator is used so the tool always runs.
"""

from .mapping import DRUMS, default_mapping
from .pipeline import separate_loop, PipelineResult

__all__ = ["DRUMS", "default_mapping", "separate_loop", "PipelineResult"]
__version__ = "0.1.0"
