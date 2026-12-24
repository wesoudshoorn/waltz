"""Regenerate the section and side inscription from the actual film sources.
Run in the same working directory and environment as beam-headline.py.
"""
import json
from pathlib import Path
from section import section as film

def side_text(run):
    contours, width, left, _, _ = run
    return ''.join('MLCZ'[op] + ' '.join(
        format(round((n - (500 if j%2 else left+width/2))*.1,2),'g')
        for j,n in enumerate(pts)) for op,pts in contours)

def points(rows):
    return [[round(float(x),8) for x in p] for p in rows]

label = film.L("A TYPEFACE FOUND ON A BEAM",776,80,tr=-12)
data = dict(stock=points(film.source),glyph=points(film.dest),
            mark=side_text(label),markWidth=label[1]/10)
target = Path(__file__).resolve().parents[1]/"dist/beam/profile.js"
lines = target.read_text().splitlines(keepends=True)
for key, value in data.items():
    prefix = '  const '+key+' = '
    i, = [i for i,line in enumerate(lines) if line.startswith(prefix)]
    lines[i] = prefix+json.dumps(value,separators=(',',':'))+';\n'
target.write_text(''.join(lines))
import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'development-display'))
import release;release.pinned();release.record(target)
