#!/bin/bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [[ "${1:-}" != "edit" ]];then
 bash "$D/prepare-beam.sh"
 mkdir -p audio
 python "$D/audio/mill.py" audio/score.wav
fi
py="${PYTHON_CAIRO:-/usr/bin/python3}"
"$py" "$D/shoot.py" 0 16 & first=$!
"$py" "$D/shoot.py" 16 32 & second=$!
"$py" "$D/shoot.py" 32 48 & third=$!
wait "$first"
wait "$second"
wait "$third"
printf "file 'sc%02d.mp4'\n" 0 16 32 > segments.txt
bash "$D/web.sh"
