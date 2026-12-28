#!/usr/bin/env bash
# Renders to .build only. Source clips, the site and previous cuts stay intact.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
FILM="$(cd "$D/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$D:$FILM${PYTHONPATH:+:$PYTHONPATH}"
export WALTZ_FONT="$FILM/../../dist/WaltzWorks-Display.ttf"
py="${PYTHON_CAIRO:-/usr/bin/python3}"
mkdir -p "$D/.build"/{source,score}
cd "$D/.build"
if ! test -e source/history/manifest.json || ! test -e source/raw.so; then
 (cd source && bash "$FILM/prepare-beam.sh")
fi
export WALTZ_HISTORY="$PWD/source/history"
cp "$D"/score/{mix.py,press.py,scan.json,check.py} score/
python score/press.py
for id in section timeline curve scale roll width joint stomp fold; do
  mkdir -p "$id"
  (cd "$id"
    ln -sfn ../source/history history
    ln -sfn ../source/raw.so raw.so
    "$py" "$D/$id/$id.py"
  )
done
python "$D"/finish.py
python score/check.py web
