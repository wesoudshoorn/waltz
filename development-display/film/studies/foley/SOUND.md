# How the letters sound

The twelve 30 fps studies have independent stereo scores. Every sound comes from the code in this folder, including the guitar, shutters and voices. No microphones, sample packs, licensed recordings or external music models enter the mix. Each soundtrack uses a separate random seed so it can be regenerated on its own.

## Rebuilding

Run from within the full project checkout. Production used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13 and FFmpeg 7.1 with ffprobe. The renderer looks for the 0.88 Display TTF in dist and the Huta 5.1 TTF in dist/specimen/assets. It reads the intermediate 0.80 font from the history directory prepared for the film, the archaeology study or the original Git revision. Set WALTZ_FONT and WALTZ_080 to explicit paths if necessary.

    python score.py
    python check.py
    python check.py ../web

To render one or more scores, pass their filenames without extensions. The optional earlier pinwheel uses the name register. The published close-up study uses register-lock.

    python score.py register-lock opor

The masters are 48 kHz, stereo, 16-bit PCM. Each picture frame takes 1,600 samples per channel. The check script compares decoded AAC against the corresponding WAV when both are present, verifies picture and sound durations, measures integrated programme loudness and true peak, and checks mono compatibility and sample discontinuities at the seam.

## Hearing the shapes

In OPÓR, horizontal and vertical ink totals from each glyph become two single-cycle waveforms. The synthesizer keeps sixteen Fourier partials and changes the balance between the two directions in flight. O, P, Ó and R use exactly the weight, width and roundness of the visual study. A foreground breath passes the lens every 1.2 seconds. A 5 ms taper at either end of the score keeps the sound clean on players that pause between loops.

The three K stamps use the same technique at weight 710. Huta 5.1, Waltz Work 0.80 and Waltz Work 0.88 enter in turn at 0.86, 1.45 and 2.00 seconds. At 2.80 seconds all three become a single chord. The original letter supplies the timbre. The pitches and harmony are composed.

In Gauge, the handle crosses 83 vertical positions. Each crossing excites the mechanism. The width sweep from 80% to 125% plays 45 intervals with the same speed curve as the picture.

## Cue sheet

| Study | Duration | Central gesture |
| --- | --- | --- |
| Pull | 4.0 s | A shrinking delay between dry taps makes the chain strain. The heaviest impact lands at frame 65. |
| Temper | 4.6 s | Plucked, driven strings with a short tape echo answer the paper slaps. The paper peels back in three gestures. |
| OPÓR | 4.8 s | Four ink waveforms pass through four apertures. |
| Pleat | 4.4 s | Bowing steel stiffens, latches, pivots and opens. |
| Relief | 4.8 s | An A drone, bowed partials and two fine metallic grazes follow the change in reflected light. |
| Detent | 4.0 s | Five tuned ratchets stop individually, then all together. |
| Palimpsest | 4.8 s | A focusing ring, six accelerating shutter pairs, tearing fibres and a final press. |
| Register lock | 4.2 s | Three historical letterforms become the notes of one chord. |
| Turbine | 4.0 s | Twelve clicks fan out into a bass figure. Three latches set up a pulse, then the rotor overtakes it. |
| Ricochet | 4.8 s | A travelling dot plays ten rounded mallet notes, panned to the bounce positions. |
| Gauge | 4.0 s | The width control becomes a stepped sequencer. |
| Arc | 4.5 s | One aperture, an electric arc, a swelling synthetic choir and 271 individual sparks. Power cuts at 3.45 seconds. |

## Process references

Written case studies informed these experiments. No audio was extracted from the references.

- [Pentagram, MUBI Sonic Ident](https://www.pentagram.com/work/mubi-sonic-ident) inspired using the actual visual material as a source for the instrument.
- [Device, Spatial](https://www.devicers.com/project/spatial/) informed the changing relationship between frequency and distance.
- [Antfood, The Magic of Foley Recording](https://www.antfood.com/labs/magic-of-foley-first-step) informed the choice of a distinct material sound for each gesture.
- [Motionographer, Boomerang Mono](https://motionographer.com/2016/02/02/boomerang-mono-the-collaborative-birth-of-an-animated-typeface/) prompted the early exchange of camera cues, keyframes and type parameters.
