#!/bin/sh
# grid.sh DIRECT "2 @": draw these glyphs directly at every 25 weights, 2.5 widths and 4 roundnesses.
mkdir -p "$1"; here=$(dirname "$0"); export GLYPHS="$2"
for w in $(seq 100 25 1000); do for d in $(seq 80 2.5 125); do for r in 0 25 50 60; do printf '%.4f %.4f %.4f\n' $w $d $r; done; done; done |
xargs -P 8 -L 1 sh -c 'f="$1/at-$2-$3-$4.json"; [ -s "$f" ] || node "$0/curves.cjs" $2 $3 $4 0 1 > "$f"' "$here" "$1"
