#!/usr/bin/env bash
# Rebuild only the review studies. Never publish, replace the feature or write to dist.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
FILM="$(cd "$D/.." && pwd)"
ROOT="$(cd "$FILM/../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$FILM${PYTHONPATH:+:$PYTHONPATH}"
export WALTZ_FONT="$ROOT/dist/WaltzWorks-Display.ttf"
export WALTZ_SCORES="$D/.build/foley"
export WALTZ_080="$D/.build/archaeology/history/WaltzWork-Display-0.80.ttf"
py="${PYTHON_CAIRO:-/usr/bin/python3}"
mkdir -p "$D"/.build/{archaeology,director,depth,rhythm,foundry,staccato,foley}
cd "$D/.build"
# These share the same 13 builds and registration files.
(
 cd archaeology
 bash "$FILM/prepare-beam.sh"
 "$py" "$D/archaeology/palimpsest.py" render
 "$py" "$D/archaeology/register_lock.py" render
)
(
 cd director
 ln -sfn ../archaeology/history history
 ln -sfn ../archaeology/raw.so raw.so
 "$py" "$D/director/arc.py"
 "$py" "$D/director/gauge.py"
)
(
 cd rhythm
 "$py" "$D/rhythm/ricochet.py" mp4
 "$py" "$D/rhythm/turbine.py" mp4
)
(
 cd staccato
 "$py" "$D/staccato/render.py" pull
 "$py" "$D/staccato/render.py" temper
)
(cd depth && bash "$D/depth/build.sh" render)
(cd foundry && PROOF=0 bash "$D/foundry/render.sh" "$WALTZ_FONT" both)
python "$D/foley/score.py"
python "$D/foley/check.py"
python "$D/finish.py"
python "$D/foley/check.py" web
