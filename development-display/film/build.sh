#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
src="$PWD"
export PYTHON="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p .build/{audio,metal,history}
cd .build
mode="${1:-all}"
case "$mode" in
 check|all|edit)
    (cd history && "$PYTHON" "$src/prepare.py")
    g++ -std=c++17 -O3 -fPIC -shared "$src/raw.cpp" -l:libharfbuzz.so.0 -o raw.so
    "$PYTHON" "$src/history_paths.py"
    if [[ "$mode" == check ]]; then
      PYTHONPATH="$src" "$PYTHON" - <<'PY'
from reel import frame
for t in [4.25,6,8,10,14,16,20,23,25,29,34,38,41,43,46]:
    assert len(frame(t,448))==448*252*4
print("Rendered 15 sample frames.")
PY
      exit 0
    fi
    ;;
 *) echo 'Usage: bash build.sh [check|all|edit]' >&2; exit 1;;
esac
if [[ "$mode" == all ]]; then
  cp "$src"/metal/{masks.py,foundry.cpp,render.sh} metal/
  (cd metal && bash render.sh film "$src/../../dist")
  "${AUDIO_PYTHON:-$PYTHON}" "$src/audio/mill.py" audio/score.wav
fi
test -r metal/metal.mp4 && test -r audio/score.wav || { echo 'Run all before edit.' >&2; exit 1; }
for segment in "0 16" "16 28" "28 40" "40 48"; do
  read -r begin end <<< "$segment"
  "$PYTHON" "$src/render.py" "$begin" "$end"
done
bash "$src/encode.sh"
bash "$src/web.sh"
