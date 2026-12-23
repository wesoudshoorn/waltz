# Waltz Work · Demonstration score

Each cue works on its own. Together the nine proofs form 29 bars of music at 150 BPM. A beat lasts 12 picture frames at 30 fps. The 50 Hz motor tone that first appeared in the rolling mill study supplies the common tuning.

The score uses the rendered letters themselves as instruments. At each selected variation setting, the scan counts ink along rows and columns. Fourteen harmonics capture the two measurements on a field of constant width. Changing the glyph width affects those harmonics. The written notes supply pitch, rhythm and phrasing.

| Start in seconds | Cue | Frames | What to listen for |
| --- | --- | --- | --- |
| 0.0 | Mark | 72 | Shutter, registration and wipe. The Beam A rings into the next shot. |
| 2.4 | Alphabet | 168 | The alphabet plays from A to Z during the hold. Ź and Ż get separate attacks. |
| 8.0 | Axes | 192 | The springs under the slider play the divisions of its scale. The stereo field broadens with the width. |
| 14.4 | Choose | 192 | Focus plays a low note. The variants answer higher with timbres drawn from the selected OpenType features. |
| 20.8 | Fox | 192 | The six switches play across the stereo field. The hand setting loosens up the last phrase. |
| 27.2 | Cover | 144 | Paper fibres, the hands of a watch and two notes for the issue number 28. |
| 32.0 | Night | 144 | A record cut from the letters NIGHT plays backwards under the moving title. The drum part leaves space for the spin. |
| 36.8 | Split | 144 | Three sets of footfalls. Twenty tenth-second ticks lead from 08.08 to 10.08. |
| 41.6 | Fold | 144 | Paper scratches across the field, then four wire-like notes trace the W. |

## Render

The seven new stereo cues use Python 3.12, NumPy, SciPy and FFmpeg. Keep this directory in the film tree next to the Press and Story sources, or set `PRESS_SCORE` to the existing Press score directory. All file writes remain beside the demo scripts.

```sh
python demo.py
python audit.py
```

The first command renders the seven WAVs using the 102 measurements in `timbres.json`. To regenerate a selection, run e.g. `python demo.py night split`. An optional `python demo.py --scan` rebuilds all measurements and masters with the 0.88 Display TTF at `WALTZ_FONT` and a RAQM-enabled Pillow installation.

The audit checks exact frame lengths, PCM format, seam samples, stereo correlation, integrated loudness and true peak. Fox and Fold come from the approved Story proofs. To include those in the audit, pass the directory with their WAVs as an argument. With all nine WAV masters present, concatenation in the order above totals 2,227,200 stereo samples, 46.4 seconds. The original renders measured −16.9 LUFS integrated and −2.9 dBTP together.

## Provenance

Original music and sound design for the Waltz Work demonstration. All sources are synthesised from the score, seeded noise, mathematical oscillators and glyph measurements. No outside sound recordings. The Night record and its scratches are generated from the NIGHT letterforms within the script. Fox and Fold retain their original Story soundtracks.
