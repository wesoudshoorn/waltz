"""Three narrow release checks, with no exemptions. Exit 0 pass, 1 fail.

1. The redrawn signs beside digits, capitals and brackets: they carry no kerning, so their spacing
   is all they have. Fails on any touch or overlap, or a gap under 40 units that the release did not have.
2. Circled 20: room between its digits and its ring, at every weight. Fails under 9.5 units.
3. The flat-cut switches: ss14 is K and Ķ, ss15 is X, ss13 is exactly both, all before mono (ss12).
"""
import argparse, itertools, sys
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont
from .fonts import Font
from . import geometry as G, pinpoint

SIGNS = 'comma semicolon asciitilde approxequal dollar uni20A9 uni20BA florin multiply uni2715'.split()
NEAR = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') + ('zero one two three four five six seven eight nine '
        'period parenleft parenright quotedbl').split()
WEIGHTS = (100, 200, 400, 600, 800, 900, 950, 1000)
LOCS = [dict(wght=w, wdth=d, RNDS=r, XBAR=0, HAND=0, slnt=0) for w in WEIGHTS for d in (80, 100, 125) for r in (0, 50, 60)]
LOW, ROWS = 500, 2200


def profiles(font, loc, names):
    """Per scanline, each glyph's distance in from its left and from its right edge."""
    font.at(loc)
    out = {}
    for name in names:
        left = np.full(ROWS, 5000.); right = left.copy()
        advance = font.advance(name)
        for ring in font.outline(name):
            p = np.asarray(ring, float)[:, :2]
            for (x, y), (a, b) in zip(p, np.roll(p, -1, 0)):
                if y == b:
                    continue
                h = np.arange(int(np.ceil(min(y, b))), int(np.ceil(max(y, b))))
                at = x + (h - y) * (a - x) / (b - y)
                np.minimum.at(left, h + LOW, at); np.minimum.at(right, h + LOW, advance - at)
        out[name] = (left, right)
    return out


def spacing(new, old):
    names = sorted(set(SIGNS + NEAR))
    pairs = sorted({p for s in SIGNS for n in NEAR + SIGNS for p in ((s, n), (n, s))})
    worst = {}
    for loc in LOCS:
        a, b = profiles(old, loc, names), profiles(new, loc, names)
        for left, right in pairs:
            before = (a[left][1] + a[right][0]).min(); after = (b[left][1] + b[right][0]).min()
            if after < 4000 and (after <= 0 or after < 40 <= before):
                if after < worst.get((left, right), (1e9,))[0]:
                    worst[left, right] = (after, before, loc)
    print(f'spacing: {len(pairs)} pairs at {len(LOCS)} settings, {len(worst)} fail')
    for (left, right), (after, before, loc) in sorted(worst.items(), key=lambda kv: kv[1][0])[:30]:
        print(f'  {left} {right}: {after:.0f} units (release {before:.0f}) at {loc["wght"]}/{loc["wdth"]}/{loc["RNDS"]}')
    return not worst


def segment_distance(points, ring):
    a = ring; ab = np.roll(ring, -1, 0) - a
    t = np.clip(((points[:, None] - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(points[:, None] - (a + t[..., None] * ab), axis=-1).min()


def circled_twenty(new):
    ok = True
    for name in ('uni2473', 'uni2473.mono'):
        low = (1e9, None)
        for w, d, r in itertools.product(range(100, 1001, 50), (80, 90, 100, 125), (0, 50, 60)):
            loc = dict(wght=w, wdth=d, RNDS=r, XBAR=0, HAND=0, slnt=0)
            rings = [np.asarray(x, float) for x in G.visible(pinpoint.rings(new, name, loc))[0]]
            rings.sort(key=lambda x: -np.ptp(x[:, 0]) * np.ptp(x[:, 1]))
            room = min(segment_distance(digit, rings[1]) for digit in rings[2:])
            if room < low[0]:
                low = (float(room), (w, d, r))
        print(f'circled 20: {name} smallest room {low[0]:.1f} units at {low[1]}')
        ok &= low[0] >= 9.5
    return ok


def flat_switches(path):
    gsub = TTFont(path)['GSUB'].table
    sets = {r.FeatureTag: list(r.Feature.LookupListIndex) for r in gsub.FeatureList.FeatureRecord}
    def swaps(tag):
        return {a: b for i in sets.get(tag, []) for s in gsub.LookupList.Lookup[i].SubTable
                for a, b in getattr(s, 'ExtSubTable', s).mapping.items()}
    k, x, both = swaps('ss14'), swaps('ss15'), swaps('ss13')
    ok = (set(k) == {'K', 'K.beam', 'uni0136', 'uni0136.beam'} and set(x) == {'X'} and both == {**k, **x}
          and max(i for t in ('ss13', 'ss14', 'ss15') for i in sets.get(t, [1e9])) < min(sets['ss12']))
    print(f'flat switches: ss14 {sorted(k)}, ss15 {sorted(x)}, ss13 is both: {both == {**k, **x}}')
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('new'); ap.add_argument('--against', required=True)
    args = ap.parse_args()
    new, old = Font(Path(args.new).read_bytes()), Font(Path(args.against).read_bytes())
    results = [spacing(new, old), circled_twenty(new), flat_switches(args.new)]
    print('PASS' if all(results) else 'FAIL')
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
