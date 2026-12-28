#!/bin/bash
set -euo pipefail
target="${1:-film}"
dist="${2:-../../../dist}"
for file in WaltzWorks-Display.ttf heat/scale.webp heat/bed.webp; do
  test -r "$dist/$file" || { echo "Usage: bash render.sh {film|plates|macro|all} PATH_TO_SITE_DIST" >&2; exit 1; }
done
convert "$dist/heat/scale.webp" -colorspace gray -depth 8 gray:fire
convert "$dist/heat/bed.webp" -colorspace gray -depth 8 gray:bed
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
"${PYTHON:-python3}" masks.py "$dist/WaltzWorks-Display.ttf"
g++ -std=c++20 -fopenmp -march=native -O3 -ffast-math -Wno-narrowing foundry.cpp -o foundry
if [[ "$target" == film || "$target" == all ]]; then
  ./foundry 1920 1080 0 120 1 |ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -r 30 -i - -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -preset fast -threads 2 -crf 13 -pix_fmt yuv420p -movflags +faststart metal.mp4
fi
if [[ "$target" == plates || "$target" == all ]]; then
  ./foundry 4608 1792 -2 0 1 |ffmpeg -loglevel error -y -threads 1 -f rawvideo -pixel_format rgb24 -video_size 4608x1792 -i - -threads 2 -compression_level 4 plate-%d.png
  mv plate-1.png hot2.png
  mv plate-2.png cold2.png
fi
if [[ "$target" == macro || "$target" == all ]]; then
  PAIRED=1 ./foundry 3200 1800 0 4 1 |ffmpeg -loglevel error -y -threads 1 -f rawvideo -pixel_format rgb24 -video_size 3200x1800 -i - -threads 2 -compression_level 3 macro-%d.png
fi
