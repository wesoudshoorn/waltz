# Waltz Work motion studies

Twelve independent looping sketches, each with its own score. The masters use the original font files, source photographs and HarfBuzz helpers from this checkout. No footage from the previous film is required.

Run `bash build.sh` here in a full Git checkout of the 0.88 release on Linux. Use the film dependencies listed in [the parent README](../README.md), plus Pillow with RAQM, C++17 with OpenMP and FFmpeg with libx264 and WebP. The Python interpreter on PATH needs NumPy, SciPy, Pillow and fontTools. Set `PYTHON_CAIRO` to the Python executable with Pycairo, NumPy, SciPy and Pillow if it differs from `/usr/bin/python3`.

The script builds the paired studies in six directories under `.build`, synthesizes 48 kHz stereo masters, then checks and mixes their sound. The review MP4s and cover frames go to `.build/web`. Each film is 1080 × 1080 at 30 fps. To re-encode just one, run `cd .build && python ../finish.py pleat` after a complete build. These steps leave the published site unchanged.

| Source | Studies |
| --- | --- |
| [Archaeology](archaeology/ARCHIVE.md) | Palimpsest and Register Lock |
| [Depth](depth/README.md) | OPÓR and Pleat |
| [Director](director/) | Arc and Gauge |
| [Foundry](foundry/README.md) | Relief and Detent |
| [Rhythm](rhythm/) | Turbine and Ricochet |
| [Staccato](staccato/README.md) | Pull Your Weight and Temper |

[Sound and cue sheet](foley/SOUND.md)
