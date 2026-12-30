# Current mix

The film uses breaks.wav at 48 kHz. Run `python effects.py`, then `python breaks.py`, with NumPy, SciPy, Pillow with RAQM and FFmpeg; build.sh does both.

The music is breaks/take.flac: rough early 1990s hip hop on a fast breakbeat, with bass, scratches and noise and no tune, in F minor at 125 BPM, with a section for every cut of the picture. It is one take from Google's Lyria 4 music model, written to the brief in breaks/brief.txt, so it is AI-generated and carries Google's SynthID watermark. Its beats run 127 ms behind the picture, and breaks.py drops that much from its start. The take ends with two hits in bar 27, a silence, and four hits a dotted eighth apart; breaks.py cuts 1.08 s out of the silence, so the four run up to beat 108 and the last one lands on it.

effects.py renders the picture sounds on their own: the timed accents of cue.py (shutters, slider clicks, the mill, page, clock, record, tickets, stamp, fold) and a landing for each poster and each of its lines, played by the instruments of band.py, without the music of cue.py. breaks.py puts them 6.5 dB under the music, lets the last hit ring in a short room and limits the sum to -1 dBFS.

# Previous mix

dance.py makes dance.wav, the same picture sounds over dance/take.flac: late 1980s industrial dance in F major at 125 BPM, 28 bars, one take from Lyria 4 written to dance/brief.txt. Its beats run 12 ms ahead of the picture, and dance.py starts it that much late. build.sh no longer uses it.

# Published mix of Display 0.90

orchestral.wav was the master of the film as first published. The string part starts at beat 32. The brass accents arrive at beat 80. The previous mix and the orchestral part were stored in remix as base.wav and orchestra.wav, which are not in the repository. With them, python mix.py inside remix recreates that master as final.wav. mix.py moves the last orchestral accents onto the picture cuts by resampling, which also moves their pitch: up to a semitone from 42 seconds on. To use those recordings again, stretch them without changing the pitch.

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
