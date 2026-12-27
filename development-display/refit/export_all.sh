#!/bin/sh
# export_all.sh CURVES [quads]: the 96 tracked masters, eight at a time.
mkdir -p "$1"; Q=${2:-3}; here=$(dirname "$0")
{ for r in 50 0 60; do for w in 100 200 400 600 800 900 950 1000; do for d in 80 100 125; do echo $w $d $r 0; done; done; done
  for w in 100 200 400 600 800 900 950 1000; do for d in 80 100 125; do echo $w $d 50 100; done; done; } |
xargs -P 8 -L 1 sh -c 'node "$0/curves.cjs" $3 $4 $5 $6 $2 > "$1/$2-$3-$4-$5-$6.json"' "$here" "$1" "$Q"
