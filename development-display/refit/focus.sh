#!/bin/sh
# focus.sh PYTHON WORK SCRATCH "characters" "glyph names": rebuild, measure and draw only these glyphs.
set -e; cd "$(dirname "$0")"; mkdir -p $3/focus; rm -f $3/focus/3-*.json; GLYPHS="$4" sh export_all.sh $3/focus 3
n=$(echo $5 | tr ' ' ','); ONLY=$n $1 assemble.py $2 $3/focus $3/focus.ttf 3 | grep -E "cannot|points in ref"
$1 measure.py $2/Unshared.ttf $3/focus.ttf 60 --raw --top 30 --json $3/focus.json | cut -c1-100
DIRECT=1 WORST=$3/focus.json $1 sheet.py $2/Unshared.ttf $3/focus.ttf $3/focus.png $5
DIRECT=1 ZOOM=45 WORST=$3/focus.json $1 sheet.py $2/Unshared.ttf $3/focus.ttf $3/zoom.png $5
