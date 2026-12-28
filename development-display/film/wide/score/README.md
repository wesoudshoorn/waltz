# Current mix

The film uses orchestral.wav at 48 kHz. The string part starts at beat 32. The brass accents arrive at beat 80. The previous mix and the new orchestral part are stored in remix. Run python mix.py inside remix to recreate the master as final.wav.

# Earlier music studies

# The long way round

Original electronic score for Waltz Work Display, 16:9 edit. F major, 125 BPM, 28 bars. Each quarter spans 23,040 sample frames at 48 kHz. Start the first sample on picture frame zero, preserve unity gain, and let the last high chord ring to the end at 53.76 s.

To rebuild, run `OPENBLAS_NUM_THREADS=1 python cue.py` with NumPy, SciPy and Pillow with RAQM. The scripts look up the folder tree for `dist/WaltzWorks-Display.ttf` or a sibling font. Set `WALTZ_TTF` to select an explicit path. Output is stereo, 48 kHz, 16-bit PCM in `master.wav`. Audio consists of synthesis and a short, procedurally generated stereo room. No samples or external tracks are required.

`cue.py` contains the composition and timed picture accents. `band.py` contains the instruments, letter-derived spectral envelopes, room, delay and mix automation. The glass mallet’s harmonics come from three projections of the actual glyph ink in the variable font at the selected weight, width and feature state.

| Beats, starting at zero | Sync |
|---|---|
| 0–15 | The four-note question, oversized numerals, photo shutter and four printed marks |
| 16–31 | Roller running on sixteenth notes, steel section, single I |
| 32–39 | Two rising stairs. The stereo field opens with the letters |
| 40–47 | The pitches climb while the mallet takes on the weight of the type |
| 48–63 | A to Z played in order and the alternate W, A, L and T outlines |
| 64–79 | Six fox swaps and an eight-note OVERTIME phrase with a reduced backing |
| 80–103 | The tune opens out into brass. Page, clock, record, perforations and stamp |
| 104–111 | The four-note question returns, resolving up to F at beat 108 |
