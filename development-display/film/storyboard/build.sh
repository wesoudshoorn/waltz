#!/usr/bin/env bash
# All intermediates are kept out of the static site.
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
film="$(cd "$root/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$film:$film/press${PYTHONPATH:+:$PYTHONPATH}"
export WALTZ_FONT="$film/../../dist/WaltzWorks-Display.ttf"
export PRESS_ROOT="$film/press" PRESS_SCORE="$film/press/score"
py="${PYTHON_CAIRO:-/usr/bin/python3}"
mkdir -p "$root/.build"/{src,frames}
cd "$root/.build"
cp -R "$root"/{art,score,roll,scale,section,fold} .
(cd src && bash "$film/prepare-beam.sh")
for name in art fold scale section roll; do
  ln -sfn ../src/history "$name/history"
  ln -sfn ../src/raw.so "$name/raw.so"
done
(cd art && "$py" frames.py && "$py" fox.py render)
(cd score && python retime.py && python section.py && python fox.py)
(cd fold && "$py" fold.py stills && "$py" fold.py)
(cd roll && "$py" keyframes.py && "$py" roll.py)
(cd scale && "$py" scale.py)
(cd section && "$py" section.py)
bash "$root/mux.sh" section roll scale fox fold
