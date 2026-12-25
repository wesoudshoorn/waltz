"""Check a --curves proof against the release and the direct drawing.

Run with the same Python as build.py, plus shapely >= 2.
"""
import itertools
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import shapely as sh
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.pens.roundingPen import RoundingPen

here = Path(__file__).resolve().parent
release = TTFont(here.parent / 'dist/WaltzWork-Display.ttf')
path = Path(sys.argv[1])
proof = TTFont(path)
web = TTFont(path.with_suffix('.woff2'))
names = ['B', 'eight', 'eight.beam']
twenty = release.getBestCmap()[ord('⑳')]
grid = [[100, 200, 400, 600, 800, 900, 950, 1000], [80, 100, 125], [0, 50, 60]]
masters = [(*p, 0) for p in itertools.product(*grid)]
masters += [(w, d, 50, 100) for w, d in itertools.product(*grid[:2])]
midpoints = []
for axis, values in enumerate(grid):
    axes = grid.copy()
    axes[axis] = [(a+b)/2 for a,b in zip(values, values[1:])]
    midpoints.extend((*p, 0) for p in itertools.product(*axes))
assert len(masters) == 96 and len(midpoints) == 159

# Sample the actual quadratics, never the control polygon. The closing edge
# can itself be a quadratic and contours may contain repeated line slots.
class Outline(BasePen):
    def __init__(self, gs, name, grid=False):
        super().__init__(gs)
        self.rings = []
        gs[name].draw(RoundingPen(self) if grid else self)

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _qCurveToOne(self, b, c):
        a = self.points[-1]
        for i in range(1, 17):
            t = i/16
            self.points.append(tuple((1-t)**2*x + 2*t*(1-t)*y + t*t*z
                                     for x,y,z in zip(a,b,c)))

    def _closePath(self):
        self.rings.append(sh.LinearRing(self.points))

    def boundary(self):
        return sh.MultiLineString(self.rings)

    def check_bowls(self):
        outer, top, bottom = self.rings
        assert [r.is_ccw for r in self.rings] == [False, True, True]
        assert top.bounds[1] > bottom.bounds[3]
        assert sh.Polygon(outer, [top, bottom]).is_valid

def distance(a, b):
    # Compare to segments, including the interiors of straight walls.
    # Index short runs of adjacent edges to avoid scanning every edge.
    def directed(src, dst):
        runs = []
        for ring in dst.geoms:
            xy = np.asarray(ring.coords)
            runs.extend(sh.LineString(xy[i:i+17]) for i in range(0, len(xy)-1, 16))
        tree = sh.STRtree(runs)
        points = sh.points(sh.get_coordinates(sh.segmentize(src, 6)))
        _, gaps = tree.query_nearest(points, return_distance=True, all_matches=False)
        return float(gaps.max())
    return max(directed(a,b), directed(b,a))

def summary(font):
    counts = {name:len(g.coordinates) for name in font.getGlyphOrder()
              if (g := font['glyf'][name]).numberOfContours > 0}
    print(len(counts), 'simple glyphs,', sum(counts.values()), 'points,',
          round(sum(counts.values())/len(counts), 2), 'average',
          {n:counts[n] for n in names})
    return counts

summary(release)
counts = summary(proof)
for name, count in zip(names, (75, 114, 114)):
    assert counts[name] == count
    glyph = proof['glyf'][name]
    assert sum(not f & 1 for f in glyph.flags) == (31 if name == 'B' else 50)
for f in (proof, web):
    assert f.getGlyphOrder() == release.getGlyphOrder()
    assert f.getBestCmap() == release.getBestCmap()
    for tag in ('GSUB', 'GPOS', 'GDEF', 'fvar'):
        assert f.getTableData(tag) == release.getTableData(tag), tag
    assert f['OS/2'].fsType == 0
    for record in release['name'].names:
        if record.nameID in (0, 13, 14):
            actual = f['name'].getName(record.nameID, record.platformID, record.platEncID, record.langID)
            assert actual is not None and actual.toUnicode() == record.toUnicode()
for tag in ('gvar', 'hmtx', 'HVAR'):
    assert proof.getTableData(tag) == web.getTableData(tag)
for name in proof.getGlyphOrder():
    assert proof['glyf'][name].getCoordinates(proof['glyf']) == web['glyf'][name].getCoordinates(web['glyf']), name

# Direct construction at interpolated axes is a third reference. It includes
# width clamps between masters and cannot be treated as the shipped font.
direct = json.loads(subprocess.check_output(['node', '-e', """
const {display,geometry}=require('./export.cjs');
const points=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(points.map(([w,d,r])=>
 [['B','poster'],['8','poster'],['8','beam']].map(([c,cut])=>{
  const g=display.glyph(c,w,d,cut,0,{bowlBlend:(r-50)/50,barLift:0});
  return geometry.samplePathContours(g.path,16);
 }))));
"""], cwd=here, input=json.dumps(midpoints).encode()))

def instance(f, p):
    return f.getGlyphSet(location=dict(zip(('wght','wdth','RNDS','XBAR'), p)))

def signed_area(ring):
    # Repeated vertices at the top of the zero can confuse is_ccw.
    xy = np.asarray(ring.coords)
    return -np.sum(np.diff(xy[:,0]) * (xy[1:,1]+xy[:-1,1])) / 2

def compare(p):
    before, after = instance(release, p), instance(proof, p)
    assert abs(after[twenty].width - (10.5*p[1]+114)) < 1
    assert abs(after[twenty+'.mono'].width - before[twenty+'.mono'].width) < 1
    symbol = Outline(after, twenty)
    assert all(r.is_simple for r in Outline(after, twenty, grid=True).rings), p
    assert len(symbol.rings) == 5 and [np.sign(signed_area(r)) for r in symbol.rings] == [-1,1,-1,-1,1]
    assert all(not a.intersects(b) for a,b in itertools.combinations(symbol.rings, 2)), p
    assert min(symbol.rings[1].distance(r) for r in symbol.rings[2:]) >= 5, p
    for name in names:
        assert abs(after[name].width - before[name].width) < .01
        new = Outline(after, name)
        # Test contour validity on the TrueType grid. Keep unrounded
        # interpolated coordinates for all distance comparisons.
        Outline(after, name, grid=True).check_bowls()
        yield name, new.boundary(), Outline(before, name).boundary()

errors = [(distance(a,b), n, p) for p in masters for n,a,b in compare(p)]
print('Master comparisons:', len(errors), 'worst', max(errors), flush=True)
mid = []
for p, drawings in zip(midpoints, direct):
    for (name,a,b), rings in zip(compare(p), drawings):
        source = sh.MultiLineString([sh.LinearRing(np.asarray(r)*[10,-10]+[57,1000]) for r in rings])
        mid.append((distance(a,b), name, p, distance(a,source), distance(b,source)))
        if name == 'eight' and p == (600,125,25,0):
            # The misaligned right wall is in the lower counter. An independent
            # exterior radius clamp makes the whole-glyph distance larger.
            lower = min(source.geoms, key=lambda r: r.bounds[3])
            hole = sh.MultiLineString([lower])
            candidate = distance(sh.MultiLineString([a.geoms[2]]), hole)
            shipped = distance(sh.MultiLineString([min(b.geoms, key=lambda r:r.bounds[3])]), hole)
            print('Lower 8 counter at', p, 'vs drawing, proof and release', candidate, shipped)
            assert candidate < 3 and shipped > 10
print('Midpoints: candidate vs release, glyph, axes, candidate vs direct, release vs direct')
print(len(mid), 'over 2 FU vs release', sum(m[0]>2 for m in mid), 'worst', max(mid))
for m in mid:
    if m[2] == (600,125,25,0):
        print(m)
print('Largest midpoint distance to drawing:', max(mid, key=lambda m:m[3]))
assert max(errors)[0] <= 2
