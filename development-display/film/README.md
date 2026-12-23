# Waltz Work — From Steel to Type

## Current edit · Strike

The third cut runs for 36 seconds at 30 fps and 120 BPM. Start from this directory with the same dependencies as the second cut, plus SciPy and a C++ compiler with OpenMP.

```bash
mkdir -p .build/strike
(cd .build/strike && bash ../../strike.sh)
```

The opening uses the NP 28 photo. The estimated relief, lighting and grain in `light.cpp` and `light.py` are artistic interpretations. The moves land on the registered photograph at 2.5 seconds. The rest of the choreography is in `strike.py`, using the actual font history, the roller geometry and layers from the four poster designs. The new score lives in `audio/forge.py`. Render the sequence again with `strike.sh edit` or repeat the two-pass encode with `strike.sh encode`. The web output is a 1080p MP4 with stereo AAC. Copy it and the matching `share.jpg` to `dist/film/` after reviewing the captions.

## Earlier edit · The A on the beam

From this directory, in a full Git checkout, run the following commands.

```bash
mkdir -p .build/cut2
(cd .build/cut2 && bash ../../cut2.sh)
```

Use Python 3 with fontTools, NumPy and SciPy. The frame renderer uses Pycairo, NumPy and Pillow with WebP in `PYTHON_CAIRO` (default `/usr/bin/python3`). Native dependencies include Inkscape, g++, HarfBuzz and FFmpeg with libx264. Two historical fonts are read from Git as described below.

`prepare-beam.sh` extracts the earlier builds and Display 0.88, builds the shaping helper and renders the four SVG posters. The score in `audio/mill.py` follows the new cut. To reuse the prepared inputs and score, run `bash ../../cut2.sh edit` from the build directory.

The timecoded edit lives in `beam.py`. It starts with the original NP 28 photograph and uses the same roll projection as the homepage via `rollerfilm.py`. The three 16-second reels render in parallel. `shoot.py` samples fast movement, varies focus and adds grain. `web.sh` encodes the 48-second, 30 fps file in two passes. Review `.build/cut2/from-steel-to-type.mp4` before copying it to `dist/film` with the matching captions and poster.

## Earlier edit · Steel intro

Editable 48-second film at 30 fps. Run from this directory on Linux with a full Git checkout. The scripts write to the ignored `.build/` directory and leave the website untouched.

```bash
bash build.sh check   # Reconstruct twelve builds, draw the web outlines and sample 15 frames
bash build.sh all     # Render metal, synthesize audio, render all four reels, encode both editions
bash build.sh edit    # Repeat the edit using the existing metal clip and WAV
```

Use Python 3 with Pycairo, Pillow with RAQM and WebP, fontTools, NumPy and SciPy. The native stages use g++ with C++20 and OpenMP, HarfBuzz with hb_font_draw_glyph, ImageMagick convert and FFmpeg with libx264. Set `PYTHON` and `AUDIO_PYTHON` if the video and sound packages are installed separately. Allow around 4 GB of RAM and 2 GB of free disk space.

## Inputs

The source tree at `a8fb7072` holds the original v0.86 materials. The preparation script reads the Huta 5.1 and Waltz Work 0.60, 0.70 and 0.71 fonts from `dist`, plus six ZIP releases from 0.81 through 0.86. It extracts two intermediate TTFs from earlier commits. For a shallow checkout, supply those files inside `.build/history/` before running the build.

| Filename | Git source |
|---|---|
| WaltzWork-Display-0.80.ttf | `c9c4dfd:dist/WaltzWork-Display.ttf` |
| WaltzWork-Display-0.81a.ttf | `08919b3:dist/WaltzWork-Display.ttf` |

The film uses `dist/mill.svg`, the steel textures in `dist/heat`, the original beam and rail photographs, and the registration coordinates and outline layers in `dist/specimen`. Some releases retain identical contours for individual letters.

## Edit

- `reel.py` contains the cut list in `compose(t)`. All timings use seconds. The stage measures 1920 × 1080. HarfBuzz supplies the shaped contours through `faces.py` and `raw.cpp`.
- `metal/` contains the relief renderer for the opening four seconds and the paired homepage plates. Its README describes the standalone targets.
- `audio/mill.py` synthesizes the score. Its cue sheet is in `audio/README.md`.
- `render.py` adds shutter samples and grain. The intermediate reels start at 0, 16, 28 and 40 seconds.
- `encode.sh` produces `Waltz-Work-From-Steel-to-Type.mp4` at 1080p. `web.sh` produces `from-steel-to-type.mp4` at 1536 × 864 in two passes.
- `history_paths.py` exports `cuts.js` for the interactive comparison. Check this file against `dist/film/cuts.js` and review caption timing in `dist/film/en.vtt` before replacing the web edition.
