#!/bin/sh
# check.sh PYTHON WORK SCRATCH [quads]: fast loop. Curves against the drawing at each master, and
# against 0.88 before slant and hand setting (both are computed from the points later).
cd "$(dirname "$0")"; PY=$1; W=$2; T=$3; Q=${4:-3}
sh export_all.sh $T/cur $Q
$PY check_master.py $T/cur $Q 2 | cut -c1-130 | head -${LINES_MAX:-45}
$PY assemble.py $W $T/cur $T/curve$Q.ttf $Q
