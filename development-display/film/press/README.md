# Vectors in motion

Nine standalone Waltz Work studies, numbered 13–21 in the review player. Each has 144 frames at 30 fps. Each soundtrack has 12 beats at 150 BPM, with individual phrases, space and syncopation. The published clips are square 1080p H.264 with 48 kHz stereo AAC.

From this folder, run `bash build.sh` in a full Git checkout. Use the same setup as the [original studies](../studies/README.md). The build uses Python with Pycairo for the vector scenes, the project's HarfBuzz helpers and a C++ rasterizer for the fold. Set PYTHON_CAIRO to the path of the interpreter with Pycairo, NumPy and Pillow if needed. The score uses Python with NumPy and SciPy. The checked-in scans capture the letter profiles used in the synthesizer. Run `python score/press.py --scan` with the prepared font files to rebuild these scans. The web versions are in `.build/web` after a build. No command publishes them automatically.

| Number | Source | Visual cue |
| --- | --- | --- |
| 13 | section | INP 280 diagram into the real cv09 barred I |
| 14 | timeline | Three years of rail marks, then the NP 28 beam and the digital Beam A |
| 15 | curve | A set of O contours, then the RNDS swing from 0 to 60 |
| 16 | scale | Weight 100 to 1000, with a camera move through the last zero |
| 17 | roll | Recesses sampled across WALTZ at one slice through the cap height |
| 18 | width | One ten-stop slider driving wdth 80–125 on three lines |
| 19 | joint | 0.88 K, three early outlines, an enlarged cubic segment and its handles, KRÓL. |
| 20 | stomp | A question about lifting steel resolves on a keyboard |
| 21 | fold | An orange underline folds edge-on into a W |

The beam section uses nominal [IPN dimensions](https://www.heuvelman.com/ipn/). The taper and radii are simplified. The rolling diagram exaggerates compression to let a small screen show how the impression forms. Photographs come from the existing project registrations. The low-resolution rail crops are original evidence. The O uses two on-curve points with tangent guides. The K uses the on-curve points and two controls of the cubic reported by the outline renderer.

Rhythm references include [Eli Mavros](https://www.elimavros.com/apple-dont-blink) and [Justin Cone's breakdown](https://motionographer.com/2016/09/14/4-ways-dont-blink-is-a-masterclass-of-type-and-rhythm/). No outside video or sound samples are used.
