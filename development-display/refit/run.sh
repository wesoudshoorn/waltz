#!/bin/sh
# run.sh PYTHON WORK SCRATCH [quads]: export, assemble, share, posture, sizes. SKIP=1 reuses the exports.
set -e; cd "$(dirname "$0")"; PY=$1; W=$2; T=$3; Q=${4:-3}
[ -n "$SKIP" ] || sh export_all.sh $T/cur $Q
$PY assemble.py $W $T/cur $T/curve$Q.ttf $Q
$PY ../share-contours.py $T/curve$Q.ttf $T/shared$Q.ttf | tail -1
$PY ../posture.py $T/shared$Q.ttf $T/final$Q.ttf
$PY - $T/final$Q.ttf <<'P'
from fontTools.ttLib import TTFont
import os,sys,io
for p in sys.argv[1:]:
 f=TTFont(p,recalcTimestamp=False);g=f['glyf'];pts=sum(len(g[x].coordinates) for x in g.keys() if g[x].numberOfContours>0)
 f.flavor='woff2';b=io.BytesIO();f.save(b);print(p.split('/')[-1],'points',pts,'ttf',os.path.getsize(p),'woff2',len(b.getvalue()))
P
