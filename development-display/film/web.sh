#!/bin/bash
set -eu
base=(-nostdin -hide_banner -loglevel error -y -f concat -safe 0 -i segments.txt -i audio/score.wav -t 48 -c:v libx264 -vf "scale=1536:864:flags=lanczos" -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -profile:v high -g 60 -keyint_min 12 -threads 6 -b:v 3650k -maxrate 15500k -bufsize 18M -preset fast -passlogfile 2p)
ffmpeg "${base[@]}" -pass 1 -an -f null -
ffmpeg "${base[@]}" -pass 2 -c:a aac -ar 48000 -b:a 160k -metadata title='Waltz Work — From Steel to Type' -metadata artist='Wes Oudshoorn' -movflags +faststart from-steel-to-type.mp4
ls -lh from-steel-to-type.mp4
