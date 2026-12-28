"""Re-export the headline from the font with the film's HarfBuzz shaping.
Run in the prepared film/wide/.build directory with the wide build PYTHONPATH.
"""
from pathlib import Path
import json
from screen import L, centers

def number(n):
    return round(float(n), 2)

def row(word, weight, width):
    settings = dict(w=weight, d=width, tr=-16, f='cv09=1')
    width = L(word, **settings)[1]
    shapes = []
    for char, ((outline, ink, x0, _, _), cx) in zip(word, centers(word, **settings)):
        if char == ' ':
            continue
        path = ''
        for op,points in outline:
            path += 'MLCZ'[op]+' '.join(str(number(v - (500 if i%2 else x0+ink/2))) for i,v in enumerate(points))
        shapes.append([char, number(cx*1000), number(ink), path if char!='I' else ''])
    return dict(width=number(width),glyphs=shapes)

headline = [row('BUILT',820,100),row('TO LAST',920,85)]
print([(x['width'],[(a,b,c) for a,b,c,_ in x['glyphs']]) for x in headline])
out = Path(__file__).resolve().parents[1]/'dist/beam/headline.js'
import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'development-display'))
import release;release.pinned()
out.write_text('// Generated from Waltz Works '+release.version()+' by scripts/beam-headline.py.\nglobalThis.beamHeadline = '+json.dumps(headline,separators=(',',':'))+';\n')
release.record(out)
