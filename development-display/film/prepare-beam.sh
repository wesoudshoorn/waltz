#!/bin/bash
set -eu
D="$(cd "$(dirname "$0")" && pwd)"
mkdir -p history prints
(cd history && python "$D/prepare.py")
python - "$D/../../dist" <<'PY'
import sys,json,zipfile
from pathlib import Path
dist=Path(sys.argv[1]).resolve()
path=Path('history/manifest.json')
entries=json.loads(path.read_text())
name="WaltzWork-Display-0.88"
src=Path('history')/(name+'.ttf')
src.write_bytes(zipfile.ZipFile(dist/(name+'.zip')).read(name+'.ttf'))
entries.append(dict(id='WW 0.88',path=str(src.resolve()),version='0.880'))
path.write_text(json.dumps(entries,ensure_ascii=False))
PY
g++ -std=c++17 -O3 -fPIC -shared "$D/raw.cpp" -l:libharfbuzz.so.0 -o raw.so
for k in weld shift balls temper; do
 inkscape "$D/../../dist/specimen/posters/$k.svg" --export-width=1768 --export-filename="$PWD/prints/$k.png"
done
