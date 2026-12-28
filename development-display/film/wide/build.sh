#!/usr/bin/env bash
set -euo pipefail
wide="$(cd "$(dirname "$0")" && pwd)"
export FILM="$(cd "$wide/.." && pwd)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$wide:$FILM:$FILM/press:$FILM/storyboard:$FILM/demo"
export WALTZ_TTF="$FILM/../../dist/WaltzWorks-Display.ttf"
mkdir -p "$wide/.build"; cd "$wide/.build"
bash "$FILM/prepare-beam.sh"
cp -r "$wide"/{plate,score} .
/usr/bin/python3 plate/print.py
/usr/bin/python3 plate/loop.py
/usr/bin/python3 "$wide/shoot_wide.py" 0 112
SCORE=score/orchestral.wav bash "$wide/package.sh"
cp plate/Waltz-Work-NP28.* release/
ffmpeg -v error -y -i release/Waltz-Work-NP28.jpg -frames:v 1 -vf scale=1680:-2 -quality 94 release/plate.webp
