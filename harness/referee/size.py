"""How much smaller is it? Both fonts are packed by the same pinned compressors."""
import gzip, io, json, statistics

import brotli
from fontTools.ttLib import TTFont

from . import geometry as G
from .reference import sha

SHIPPED_WOFF2 = 984_820  # the file on the site today, packed by the release machine


def measure(data):
    path = G.CACHE / f'size-{sha(data)[:16]}.json'
    if path.exists():
        return json.loads(path.read_text())
    tt = TTFont(io.BytesIO(data), recalcTimestamp=False)
    glyf = tt['glyf']
    points = {n: len(glyf[n].coordinates) for n in tt.getGlyphOrder() if glyf[n].numberOfContours > 0}
    drawn = {n: len(glyf[n].getCoordinates(glyf)[0]) for n in tt.getGlyphOrder() if glyf[n].numberOfContours}
    gvar = tt.reader['gvar']
    tt.flavor = 'woff2'
    packed = io.BytesIO()
    tt.save(packed)
    woff2 = packed.getvalue()
    z = lambda b: len(gzip.compress(b, 9, mtime=0))
    br = lambda b: len(brotli.compress(b, quality=11))
    out = dict(
        totals={
            'outline points stored': sum(points.values()),
            'points per glyph as drawn, median': statistics.median(drawn.values()),
            'points per glyph as drawn, max': max(drawn.values()),
            'drawn glyphs': len(points),
            'gvar bytes': len(gvar), 'gvar gzip': z(gvar), 'gvar brotli': br(gvar),
            'TTF bytes': len(data), 'TTF gzip': z(data), 'TTF brotli': br(data),
            'WOFF2 bytes': len(woff2), 'WOFF2 gzip': z(woff2),
        },
        points=drawn)
    G.CACHE.mkdir(exist_ok=True)
    path.write_text(json.dumps(out))
    return out


def compare(ref_data, cand_data):
    a, b = measure(ref_data), measure(cand_data)
    rows = [(k, v, b['totals'][k], 100 * (1 - b['totals'][k] / v) if v else 0) for k, v in a['totals'].items()]
    names = sorted(a['points'], key=lambda n: (-a['points'][n], n))[:15]
    letters = ['O', 'S', 'B', 'eight', 'Q', 'A', 'uni2473', 'OSFraction', 'dollar']
    glyphs = [(n, a['points'].get(n), b['points'].get(n)) for n in dict.fromkeys(letters + names)]
    return dict(rows=rows, glyphs=glyphs)
