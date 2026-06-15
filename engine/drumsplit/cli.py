"""Command-line entry point: ``drumsplit loop.wav -o out/``.

This is what the Max for Live device shells out to (via Node for Max).  It
prints the manifest path on the last line of stdout, prefixed with
``MANIFEST=``, so the device can locate the result deterministically.
"""

from __future__ import annotations

import argparse
import sys

from .pipeline import separate_loop


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="drumsplit",
        description="Split a drum loop into individual drums (kick/snare/hihat/tom/cymbal).",
    )
    p.add_argument("input", help="input drum loop (WAV)")
    p.add_argument("-o", "--out", required=True, help="output directory")
    p.add_argument(
        "--backend",
        choices=["auto", "dsp", "neural"],
        default="auto",
        help="separation backend (default: auto -> neural if available, else dsp)",
    )
    p.add_argument(
        "--model",
        choices=["larsnet", "demucs"],
        default="larsnet",
        help="neural model when backend is neural/auto",
    )
    p.add_argument(
        "--mapping",
        choices=["chromatic", "gm"],
        default="chromatic",
        help="note layout (chromatic = Drum Rack pads from C1; gm = General MIDI)",
    )
    p.add_argument("--bpm", type=float, default=None, help="override detected tempo")
    p.add_argument(
        "--quantize",
        type=float,
        default=None,
        help="snap groove to a grid in beats (e.g. 0.25 = 16th notes)",
    )
    p.add_argument(
        "--onset-floor",
        type=float,
        default=0.2,
        help="drop onsets quieter than this fraction of a stem's loudest hit "
        "(trims separation bleed; default 0.2)",
    )
    p.add_argument(
        "--no-stems",
        action="store_true",
        help="skip writing full-length stems (one-shots + MIDI only)",
    )
    p.add_argument("--device", default=None, help="torch device for neural backend")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = separate_loop(
        args.input,
        args.out,
        backend=args.backend,
        model=args.model,
        mapping_scheme=args.mapping,
        bpm=args.bpm,
        quantize=args.quantize,
        onset_floor=args.onset_floor,
        write_stems=not args.no_stems,
        device=args.device,
    )

    print(f"backend     : {result.backend}")
    print(f"tempo       : {result.bpm} BPM")
    print(f"duration    : {result.duration}s @ {result.samplerate} Hz")
    for drum, info in result.drums.items():
        print(f"  {info['label']:8s} note {info['note']:3d}  {info['hits']:3d} hits")
    print(f"MANIFEST={result.manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
