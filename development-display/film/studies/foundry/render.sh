#!/bin/bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
: "${THREADS:=2}"
export OMP_NUM_THREADS="$THREADS" OPENBLAS_NUM_THREADS=1
font="$(realpath "${1:?pass the Waltz Work Display TTF path}")"
study="${2:-both}"
case "$study" in
  both) builds=(relief detent) ;;
  relief|detent) builds=("$study") ;;
  *) echo "Expected both, relief or detent" >&2; exit 2 ;;
esac
if ! echo "283d6cdb9c187ff0748100a8540724f36e11b3054d06fd1d4a93770609965338  $font" | sha256sum -c - ; then
  echo "Please use the original Waltz Work Display 0.88 TTF" >&2
  exit 1
fi
g++ -fopenmp -Ofast -march=native -fno-strict-aliasing -std=c++17 "$D/render.cpp" -o draw
for name in "${builds[@]}"; do
  if [[ "$name" == relief ]]; then
    N=144; AA=4; mode=--relief
  else
    N=120; AA=8; mode=--drums
  fi
  python "$D/masks.py" "$font" "$mode"
  W=1080
  if [[ "${PROOF:-0}" = 1 ]]; then W=432;AA=2;fi
  ./draw "$name" "$W" 0 "$N" 1 "$AA" | ffmpeg -loglevel error -threads 1 -filter_threads 1 -y -f rawvideo -pix_fmt rgb24 -r 30 -s ${W}x${W} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 -an -movflags faststart -g 30 "$name".mp4
done
