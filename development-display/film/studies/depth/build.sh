#!/usr/bin/env bash
# Run out of tree, e.g. mkdir -p .build; cd .build; bash ../build.sh render
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
D="$(cd "$(dirname "$0")" && pwd)"
compiler="${CXX:-g++}"
py="${PYTHON_CAIRO:-/usr/bin/python3}"
"$compiler" -Ofast -march=native -fPIC -shared "$D/optics.cpp" -o optics.so
"$compiler" -O3 -ffast-math -march=native -fPIC -shared "$D/pleat.cpp" -o ribbon.so
if [[ "${1:-}" == render ]]; then
 "$py" "$D/opor.py" render
 "$py" "$D/pleat.py" render
else
 "$py" "$D/opor.py"
 "$py" "$D/pleat.py"
fi
