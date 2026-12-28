#!/usr/bin/env bash
# Render into .build only. The earlier storyboard shares its Fox and Fold.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
film="$(cd "$D/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$film:$film/press${PYTHONPATH:+:$PYTHONPATH}"
export WALTZ_FONT="$film/../../dist/WaltzWorks-Display.ttf" PRESS_SCORE="$film/press/score"
py="${PYTHON_CAIRO:-/usr/bin/python3}"
mkdir -p "$D/.build"/{source,frames,prior/{score,art,fold,frames}}
cd "$D/.build"
cp -r "$D"/{score,magazine,alphabet,axes,choose,night,split} .
cp -r "$film"/storyboard/{score,fold,art} prior/
export BOARD_ONE="$PWD/prior"
(cd source && bash "$film/prepare-beam.sh")
for name in alphabet axes choose magazine night split prior/art prior/fold; do
 ln -sfn "$PWD/source/history" "$name/history"
 ln -sfn "$PWD/source/raw.so" "$name/raw.so"
done
(cd prior/art && "$py" fox.py render)
(cd prior/fold && "$py" fold.py)
(cd prior/score && python retime.py && python fox.py)
(cd alphabet && "$py" alphabet.py)
(cd axes && "$py" axes.py stills && "$py" axes.py)
(cd choose && "$py" choose.py proof && "$py" choose.py)
(cd magazine && "$py" magazine.py)
(cd night && "$py" night.py)
(cd split && "$py" split.py)
(cd score && python demo.py && python audit.py "$BOARD_ONE/score")
python "$D/cut.py"
