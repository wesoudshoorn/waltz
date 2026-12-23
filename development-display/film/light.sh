#!/bin/bash
# Render the opening in the build directory after prepare-beam.sh.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="${FILM_DIR:-$D}${PYTHONPATH:+:$PYTHONPATH}"
"${PYTHON_CAIRO:-/usr/bin/python3}" -c "import reel; reel.pic('np28').write_to_png('plate.png')"
python "$D/light.py"
g++ -fopenmp -O3 -ffast-math -std=c++17 "$D/light.cpp" -o light
OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}" ./light 1920 0 75 1 4 | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s:v 1920x1080 -r 30 -i - -an -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 3 -pix_fmt yuv420p -crf 12 -preset veryfast -g 60 -movflags +faststart macro.mp4
