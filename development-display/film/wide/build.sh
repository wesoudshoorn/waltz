#!/usr/bin/env bash
set -euo pipefail
wide="$(cd "$(dirname "$0")" && pwd)"
export FILM="$(cd "$wide/.." && pwd)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$wide:$FILM:$FILM/press:$FILM/storyboard:$FILM/demo"
mkdir -p "$wide/.build"; cd "$wide/.build"
# The film is set in Display 0.88, the release its fold was modelled on. prepare-beam.sh unpacks it.
export WALTZ_TTF="$PWD/history/WaltzWork-Display-0.88.ttf"
bash "$FILM/prepare-beam.sh"
cp -r "$wide"/{plate,score} .
/usr/bin/python3 plate/print.py
/usr/bin/python3 plate/loop.py
# The posters of the site, printed at twice the size they have in the film, and two of them once more
# without their lettering.
mkdir -p posters
/usr/bin/python3 "$wide/plates.py" "$FILM/../../dist/specimen/posters" posters
for k in waltz balls temper weld room metal mark shift; do
 inkscape "$FILM/../../dist/specimen/posters/$k.svg" --export-width=1440 --export-filename="$PWD/posters/$k.png"
done
for k in room-plate mark-plate; do
 inkscape "$PWD/posters/$k.svg" --export-width=1440 --export-filename="$PWD/posters/$k.png"
done
/usr/bin/python3 "$wide/shoot_wide.py" 0 112
# The soundtrack: the picture sounds over the generated music.
(cd score && /usr/bin/python3 effects.py && /usr/bin/python3 breaks.py)
SCORE=score/breaks.wav bash "$wide/package.sh"
cp plate/Waltz-Work-NP28.* release/
ffmpeg -v error -y -i release/Waltz-Work-NP28.jpg -frames:v 1 -vf scale=1680:-2 -quality 94 release/plate.webp
