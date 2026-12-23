#!/bin/bash
set -eu
printf "file 'sc%02d.mp4'\n" 0 16 28 40 > segments.txt
for f in sc*.mp4; do ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 "$f"; done
base=(-nostdin -hide_banner -loglevel error -y -f concat -safe 0 -i segments.txt -i audio/score.wav -t 48 -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -profile:v high -g 60 -keyint_min 12 -c:a aac -ar 48000 -metadata title='Waltz Work — From Steel to Type' -metadata artist='Wes Oudshoorn' -metadata comment='Original type and photographs in the Waltz Work project. Huta Królewska, Normalprofil 28 and rail studies. See Waltz Work / Origins for the photographic archive.' -movflags +faststart)
ffmpeg "${base[@]}" -threads 4 -b:a 256k -crf 17.5 -preset medium -maxrate 26M -bufsize 40M Waltz-Work-From-Steel-to-Type.mp4
