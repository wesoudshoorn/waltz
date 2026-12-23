#!/usr/bin/env bash
set -euo pipefail
mkdir -p release
for b in $(seq 0 4 108);do printf "file 'picture/%03d.mp4'\n" "$b"; done > cuts.txt
cat > chapters.meta <<'TXT'
;FFMETADATA1
title=Waltz Work — Old steel new type
artist=Wes Oudshoorn
TXT
python - <<'PY'
k=[(0,"Can a new typeface be 90 years old?"),(8,"In my living room"),(16,"The rolling mill"),(24,"From beam to I"),(32,"Width"),(40,"Weight"),(48,"A through Z"),(56,"Alternates"),(64,"Same sentence"),(72,"Playground"),(80,"Overtime"),(88,"Night Shift"),(96,"Admit one"),(104,"Waltz Work"),(112,"")]
with open('chapters.meta','a') as f:
 for (a,title),(b,_) in zip(k,k[1:]):
  f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%s\nEND=%s\ntitle=%s\n'%(a*480,b*480,title))
PY
ffmpeg -loglevel error -nostdin -y -f concat -safe 0 -i cuts.txt -i "${SCORE:-../score/orchestral.wav}" -f ffmetadata -i chapters.meta -map 0:v -map 1:a -map_metadata 2 -map_chapters 2 -c:v libx264 -preset medium -threads 7 -tune animation -g 96 -pix_fmt yuv420p -color_primaries bt709 -colorspace bt709 -color_trc bt709 -profile:v high -level:v 4.2 -crf "${CRF:-18}" -maxrate 8100k -bufsize 9350k -c:a aac -b:a 212k -ar 48000 -movflags +faststart -video_track_timescale 48000 release/Waltz-Work-16x9.mp4
# Separate 5.76 s review clip, starting with the impression on the ticket.
tail -3 cuts.txt > last.txt
enc=(-c:v libx264 -preset medium -threads 5 -tune animation -g 96 -pix_fmt yuv420p -color_primaries bt709 -colorspace bt709 -color_trc bt709 -profile:v high -level:v 4.2 -crf 16 -maxrate 8100k -bufsize 9350k -movflags +faststart -video_track_timescale 48000)
ffmpeg -loglevel error -y -f concat -safe 0 -i last.txt -ss 48 -i "${SCORE:-../score/orchestral.wav}" -map 0:v:0 -map 1:a:0 "${enc[@]}" -metadata title='Waltz Work — The fold' -c:a aac -b:a 212k -ar 48000 release/Waltz-Work-Fold.mp4
du -h release/*
