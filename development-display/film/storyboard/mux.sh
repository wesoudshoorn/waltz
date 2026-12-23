set -e
mkdir -p frames
for film in "$@"; do
 dir="$film"
 if [[ $film = fox ]]; then dir=art;else cp "$dir"/$film-?.webp frames/;fi
 ffmpeg -nostdin -loglevel error -y -i "$dir/$film.mp4" -i "score/$film.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "frames/$film.mp4"
 ffprobe -v error -show_entries stream=codec_name,duration,nb_frames,width,height,pix_fmt,color_space,sample_rate -of csv "frames/$film.mp4"
done
