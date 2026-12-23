#!/bin/bash
# Run in an empty build directory, or use "edit" with existing inputs.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [[ "${1:-}" != "edit" && "${1:-}" != "encode" ]]; then
 bash "$D/prepare-beam.sh"
 mkdir -p audio
 python "$D/audio/forge.py" audio/score.wav
 bash "$D/light.sh"
fi
py="${PYTHON_CAIRO:-/usr/bin/python3}"
if [[ "${1:-}" != "encode" ]]; then
 "$py" "$D/strike_render.py" 0 12 & first=$!
 "$py" "$D/strike_render.py" 12 24 & second=$!
 "$py" "$D/strike_render.py" 24 36 & third=$!
 wait "$first"; wait "$second"; wait "$third"
fi
printf "file 'strike%02d.mp4'\n" 0 12 24 > strikes.txt
base=(-nostdin -hide_banner -loglevel error -y -f concat -safe 0 -i strikes.txt -i audio/score.wav -t 36 -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -profile:v high -g 60 -keyint_min 12 -threads 7 -b:v 4790k -maxrate 18500k -bufsize 22M -preset fast -passlogfile strike2p)
ffmpeg "${base[@]}" -pass 1 -an -f null -
ffmpeg "${base[@]}" -pass 2 -c:a aac -ar 48000 -b:a 192k -metadata title='Waltz Work — Strike' -metadata artist='Wes Oudshoorn' -movflags +faststart from-steel-to-type.mp4
ffmpeg -nostdin -loglevel error -ss 1.73 -i from-steel-to-type.mp4 -frames:v 1 -q:v 2 -vf scale=1280:720 -y share.jpg
