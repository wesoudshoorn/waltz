# The mill plays the type

Nine original scores for the Waltz Work motion studies. Every loop runs at 150 BPM. One beat lasts 12 frames, or 19,200 samples at 48 kHz. A loop contains 12 beats, 144 frames, and 230,400 samples per channel.

The rolling mill supplies a common pitch and a clock. A 50 Hz motor turns through 20 electrical cycles on each beat. A short fall in pitch gives the ram its weight. Its bed strikes a few milliseconds later and the flanges ring after contact. The same press taps out very different rhythms as the camera changes scale. Listen for the pause after the question in Stomp and the missing step just before 1000 in Scale.

## How the letters sound

The scan in `press.py` measures ink in every row and column of a glyph at a selected variation setting. It adds a little empty space on either side, removes the average level, retains the first 16 complex Fourier coefficients and gently rolls off the highest ones. These measurements determine the harmonic balance of an oscillator. The score controls pitch, duration and loudness independently.

In Curve, thirteen real O shapes supply successive tones as the handle moves from RNDS 0 to 60. Adjacent spectra mix in phase, following the same cosine easing as the on-screen handle. In Joint, the three registration clicks have a different K behind each one. The middle gesture uses the current K throughout, changing its weight with the two control handles.

| Score | Picture cue in frames | Listening cue |
| --- | --- | --- |
| Section | Dimensions at 30 and 36, I at 72, IN at 84, TYPE at 96 | Pencil taps become press strokes. The barred I uses cv09. |
| Timeline | Rail and beam locks at 24, 36, 60 and 96 | Ruler ticks and a resonating ss11 A lead into one held chord. |
| Stomp | Three opening words, TON at 36, STEEL at 48, answer at 84–96 | The opening three-note gesture turns down on the answer. A single key clicks down. |
| Scale | Steps through 100–900, impact at 96 | Each leading figure sets its own timbre at its printed weight. |
| Roll | Contact at 48, stamps through 84, release at 90, lock at 108 | One continuous motor under a seven-stroke die rhythm and WALTZ chord. |
| Width | Ten notches at 12, 24, 42, 48, 60, 66, 72, 78, 84, 96 | Voices at weights 185, 540 and 915 spread in stereo across widths 80–125. |
| Fold | Creases at 24–48, W at 60, punch at 84, return at 120 | Four wire-like notes follow the W, then three echoes recede. |
| Joint | Registers at 12, 24, 30, handle drag at 57–84, word at 120 | K versions 0.60, 0.80, 0.86 give way to 0.88, wght 385–950, then KRÓL. |
| Curve | Orbit, nodes at 54 and 60, rounding at 60–84, solid O at 96 | The O plays its own curves at wght 780 and wdth 117. |

## Render and check

The supplied `scan.json` contains 96 measurements, including both directions of each scan. It is sufficient to render all nine scores offline. The WAVs are signed 16-bit stereo PCM. With Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and FFmpeg 7.1.6, the following commands render the masters beside these scripts and check their duration, sample format, loudness, true peak, stereo correlation and seam.

```sh
python press.py
python check.py
```

To render a selection, pass one or more score names. To check the sound in encoded videos, give the checker a directory containing the nine matching MP4 filenames. With WAVs present it also tests the decoded audio against the corresponding master. This step uses ffprobe.

```sh
python press.py joint curve
python check.py ../web
```

For a fresh scan, use Pillow with RAQM and FreeType support. The reference run used Pillow 13.0.0. Set `WALTZ_FONT` to the path of the current Display TTF. Place the 0.6 VF file next to it. Set `WALTZ_HISTORY` to the directory holding the 0.80 and 0.86 TTFs. Running `python press.py --scan` regenerates the nine masters and replaces `scan.json`.

## Provenance

All composition, programming, sound effects, room responses and instruments were synthesised for Waltz Work. The DSP utilities in `mix.py` build on the earlier Waltz Work motion experiments. Each cue has its own sequence and a fixed random seed. There are no sampled recordings, borrowed tracks or external sound libraries.

Two creative references informed the approach. [Motionographer’s analysis of Don’t Blink](https://motionographer.com/2016/09/14/4-ways-dont-blink-is-a-masterclass-of-type-and-rhythm/) suggested making the pauses count as much as the accents. [Pentagram’s MUBI sonic ident](https://www.pentagram.com/work/mubi-sonic-ident) suggested translating a graphic form into sound. The synthesis here uses the Waltz Work letterforms.

SHA-256 fingerprints of the inputs and archived measurements follow.

```text
283d6cdb9c187ff0748100a8540724f36e11b3054d06fd1d4a93770609965338  WaltzWork-Display.ttf
adc26810a801bbc8d7abe974572ccab30a0b340e7fd32e6d017a7f12181f1d12  WaltzWork-0.6-VF.ttf
9f2cded2c619c0f590d5f839d7a4536ace47942939e198ea1d1167d29ea33d91  WaltzWork-Display-0.80.ttf
bde10b47db15dc3336f17972807ced91815cfe4e37edd9e3c95609496ec49240  WaltzWork-Display-0.86.ttf
15059a8250cec4cce872ccadf5157dfe78513916d8847ceccb8c2b88f784d95e  scan.json
```
