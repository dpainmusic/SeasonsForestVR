# Install & setup

## 1. The Python engine (required)

The engine needs Python 3.9+ and three small libraries.

```bash
cd engine
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -e .                                     # numpy, scipy, mido + the `drumsplit` command
```

Verify:

```bash
python -m drumsplit.cli --help
# or, after `pip install -e .`:
drumsplit --help
```

Make a test loop and run it (no external audio needed):

```bash
python tests/make_fixture.py /tmp/loop.wav
drumsplit /tmp/loop.wav -o /tmp/out
ls /tmp/out            # stems/  oneshots/  pattern.mid  manifest.json
```

## 2. The optional neural backend (much cleaner separation)

The default DSP backend works with zero extra dependencies but is
approximate. For studio-quality kick/snare/tom/hi-hat/cymbal separation,
install a pretrained drum-separation model.

### LarsNet (recommended — splits a drum bus into 5 stems)

LarsNet is purpose-built for exactly our five categories.

```bash
pip install "torch>=2.0"
# Follow the LarsNet project to fetch its pretrained weights, then make the
# `larsnet` package importable. See: https://github.com/polimi-ispl/larsnet
```

Then force it:

```bash
drumsplit my_loop.wav -o out --backend neural --model larsnet
```

`drumsplit.separator.NeuralSeparator._larsnet` is the single integration
point — adjust the import/`separate()` call there to match the exact LarsNet
API version you install. The categories it returns are remapped to
`kick / snare / hihat / tom / cymbal` automatically.

### Demucs (coarse fall-back)

Demucs only isolates one "drums" stem from a full mix; it can't split kick
from snare. We therefore run Demucs to clean the loop and then hand its drum
stem to the DSP separator:

```bash
pip install "torch>=2.0" "demucs>=4.0"
drumsplit my_loop.wav -o out --backend neural --model demucs
```

This mostly helps when your "drum loop" still has non-drum bleed in it.

## 3. The Max for Live device

Prerequisites: **Ableton Live 10.0.6+ with Max for Live** (Live 11/12
recommended), which bundles Max 8 and Node for Max.

1. Copy the `device/` folder somewhere stable (e.g. your User Library).
2. In Live, drop a **Max Instrument** onto a MIDI track and click the **edit**
   (pencil) button to open the Max editor.
3. Build the device from the provided patch — see
   [../device/README.md](../device/README.md) for the two-minute assembly
   (it's just opening `DrumSplitter.maxpat` and saving it as `.amxd`).
4. The first time you run it, point the Node host at your Python install and
   the engine folder by sending this message into the patch (or set it in the
   `config` box):

   ```
   config python /full/path/to/python  engine /full/path/to/repo/engine
   ```

   On macOS a venv python is typically
   `/Users/you/.../engine/.venv/bin/python`; on Windows use the `python.exe`
   from your environment.

That's it — drop a loop on the device, hit **Separate**, and the pads load
with the separated drums while the groove drops in as a clip.

### Troubleshooting

- **"cannot start python"** — the `python` path in the `config` message is
  wrong, or that interpreter doesn't have the engine installed. Run
  `drumsplit --help` with that exact interpreter to confirm.
- **No audio from a pad** — open the Max editor and check that
  `buffer~ ds_<drum>` received a `replace` (the engine writes one-shots to a
  temp folder; the path is shown in the status line).
- **No clip appears** — `makeclip.js` needs an empty clip slot on the
  device's track; free one and hit Separate again.
