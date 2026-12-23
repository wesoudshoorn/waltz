# Waltz Work sound master

The 120 BPM score in F-sharp minor starts with a fingernail against painted steel. Two of its notes return as the rhythm section and melody build. All sound comes from oscillators, noise, filters and stereo room responses. No sample libraries are needed.

Run `OPENBLAS_NUM_THREADS=1 python mill.py score.wav` with NumPy and SciPy. The output is a dithered 48 kHz stereo, 16-bit PCM WAV of exactly 2,304,000 frames per channel. Align the first audio sample to frame zero. Use AAC at 160 kbps for the web and 256 kbps for the master, with unity gain.

| Time (s) | Cue |
|---|---|
| 0–6 | Quiet metal taps and muted textures from the room |
| 6–8 | Photo clicks on each half-second |
| 8–10 | Widening letter reveal and a four-note pickup |
| 10–16 | Repeating sketches that accelerate into the full theme |
| 16–20 | Alphabet, short syncopated keypresses |
| 20–24 | Two sweeps through the slider graduations |
| 24–28 | Alternate selections and hand setting |
| 28–32 | Roller and transmission slowing into a click at 31 |
| 32–36 | Return of the main melody |
| 36–40 | Poster impressions on every beat |
| 40–44 | Four accents at 40, 40.5, 42 and 42.5 |
| 44–48 | Last steel strike at 44, bell at 45.5, ring-out |

Brief musical breaks at 15.75, 27.75 and 39.75 seconds leave space before each new phrase.
