"""harness/jags CANDIDATE.ttf --against RELEASE.ttf — where the new build is jagged and the release is not.

Distance ranks a fault by size. The eye picks out a break in a smooth edge: a nick, a step, a
new point, a bend that goes one way and straight back. A 2 unit nick beats a 20 unit drift. So
this measures the edge itself, in both fonts, and reports only what the release does not have
at that spot. A release ledge that the new build cleaned away is not reported.
"""
import argparse, json, multiprocessing, os, sys, time
from pathlib import Path

import numpy as np

from . import env, geometry as G, pinpoint
from .fonts import Font
from .locations import all_locations, candidate_peaks

STEP = 1.5     # units between samples along an edge
CHORD = 2      # samples each side that give the direction: evens out integer rounding
NEAR = 8       # samples each side searched for a bend and its opposite (12 units)
TURN = 3       # samples each side over which a corner turns
SPOT = 22.0    # units: what the release does this close by counts as "the same spot"
SEEN = 1.0     # units: closer than this to the release outline is the same outline
SHARP = 14.0   # degrees more than the release before it counts


def measure(ring):
    """Evenly spaced points round a ring, and at each: how sharply the edge turns there, and how
    much it bends both ways within a short stretch."""
    p = ring[np.r_[True, np.hypot(*np.diff(ring, axis=0).T) > 0.05]]
    q = np.concatenate([p, p[:1]])
    d = np.r_[0.0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = int(d[-1] / STEP)
    if n < 2 * NEAR + 2:
        return None
    at = np.arange(n) * (d[-1] / n)
    s = np.stack([np.interp(at, d, q[:, 0]), np.interp(at, d, q[:, 1])], axis=1)
    chord = np.roll(s, -CHORD, axis=0) - np.roll(s, CHORD, axis=0)
    heading = np.arctan2(chord[:, 1], chord[:, 0])
    turn = np.degrees((np.roll(heading, -1) - heading + np.pi) % (2 * np.pi) - np.pi)

    def window(v, k):
        c = np.cumsum(np.r_[v[-k:], v, v[:k]])
        c = np.r_[0.0, c]
        return c[2 * k + 1:] - c[:-(2 * k + 1)]

    left, right = window(np.clip(turn, 0, None), NEAR), window(np.clip(-turn, 0, None), NEAR)
    return s, np.abs(window(turn, TURN)), np.minimum(left, right)


def read(rings):
    out = [m for m in (measure(r) for r in G.visible(rings)[0]) if m is not None]
    if not out:
        return np.zeros((0, 2)), np.zeros(0), np.zeros(0)
    return tuple(np.concatenate([m[i] for m in out]) for i in range(3))


def find(old, new):
    """Jags the new outline has and the old one does not, as (score, degrees, units, x, y, kind),
    one per place, worst first."""
    s, corner, both = read(new)
    o, ocorner, oboth = read(old)
    if not len(s) or not len(o):
        return []
    hits = np.flatnonzero((corner > SHARP) | (both > SHARP))
    if not len(hits):
        return []
    # How far each new point is from the release outline.
    away = G.nearest(np.ascontiguousarray(s), G.visible(old)[0])
    if away.max() <= SEEN:
        return []
    out = []
    for i in hits:
        around = np.hypot(*(s - s[i]).T) <= 12
        depth = float(away[around].max())
        if depth <= SEEN:
            continue
        there = np.hypot(*(o - s[i]).T) <= SPOT
        excess = [float(corner[i] - (ocorner[there].max() if there.any() else 0)),
                  float(both[i] - (oboth[there].max() if there.any() else 0))]
        angle = max(excess)
        if angle <= SHARP:
            continue
        kind = 'new point' if excess[0] >= excess[1] else 'step or nick'
        out.append((min(angle, 180.0) * min(depth, 25.0) ** 0.5, angle, depth, float(s[i, 0]), float(s[i, 1]), kind))
    out.sort(reverse=True)
    kept = []
    for h in out:
        if all((h[3] - k[3]) ** 2 + (h[4] - k[4]) ** 2 > 40 ** 2 for k in kept):
            kept.append(h)
    return kept


W = None


def init(old, new):
    global W
    W = Font(old), Font(new)


def job(task):
    name, locations = task
    old, new = W
    found = []
    for li, loc in enumerate(locations):
        a, b = old.at(loc).outline(name), new.at(loc).outline(name)
        if len(a) == len(b) and all(np.array_equal(x, y) for x, y in zip(a, b)):
            continue
        hits = find([G.flatten(c) for c in a], [G.flatten(c) for c in b])
        if not hits:
            continue
        x = np.concatenate([c[:, 0::2].ravel() for c in b])
        lo, wide = float(x.min()), max(1.0, float(x.max() - x.min()))
        found += [(h, li, ((h[3] - lo) / wide, h[4] / 1400)) for h in hits]
    # One entry per place on the letter, whatever the setting moved it to.
    found.sort(key=lambda f: -f[0][0])
    places = []
    for h, li, (u, v) in found:
        p = next((p for p in places if abs(p['u'] - u) < 0.07 and abs(p['v'] - v) < 0.05), None)
        if p is None:
            places.append(dict(glyph=name, u=u, v=v, score=round(h[0], 1), degrees=round(h[1]), units=round(h[2], 1),
                               x=round(h[3]), y=round(h[4]), kind=h[5], loc=locations[li], settings={li}))
        else:
            p['settings'].add(li)
    for p in places:
        axes = {a: [locations[i][a] for i in p['settings']] for a in p['loc']}
        p['range'] = {a: [min(v), max(v)] for a, v in axes.items()}
        p['settings'] = len(p['settings'])
    return places


def main(argv):
    p = argparse.ArgumentParser(prog='harness/jags')
    p.add_argument('candidate', type=Path)
    p.add_argument('--against', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--glyphs', help='comma separated, default all')
    p.add_argument('--jobs', type=int, default=os.cpu_count())
    a = p.parse_args(argv)
    env.check()
    started = time.time()
    old, new = a.against.read_bytes(), a.candidate.read_bytes()
    one, two = Font(old), Font(new)
    names = [n for n in one.names() if n in two.gid and not n.startswith('shared')]
    missing = sorted(n for n in one.names() if n not in two.gid and not n.startswith('shared'))
    if a.glyphs:
        names = a.glyphs.split(',')
    locations = all_locations('quick', candidate_peaks(two.tt))[0]
    seen = {tuple(l.values()) for l in locations}
    for values in [(w, d, r, x) for w in pinpoint.GRID['wght'] for d in pinpoint.GRID['wdth']
                   for r in pinpoint.GRID['RNDS'] for x in pinpoint.GRID['XBAR']]:
        loc = {**locations[0], **dict(zip(('wght', 'wdth', 'RNDS', 'XBAR'), values)), 'HAND': 0, 'slnt': 0}
        if tuple(loc.values()) not in seen:
            locations.append(loc)
    print(f'{len(names)} glyphs × {len(locations)} positions; in the release only: {missing}', flush=True)
    with multiprocessing.get_context('spawn').Pool(a.jobs, initializer=init, initargs=(old, new)) as pool:
        places = [x for r in pool.imap_unordered(job, [(n, locations) for n in names], chunksize=1) for x in r]
    places.sort(key=lambda x: (-x['score'], x['glyph']))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    from . import jagsreport
    a.out.write_text(json.dumps(dict(caveat=jagsreport.CAVEAT, candidate=str(a.candidate), against=str(a.against), glyphs=len(names),
                                     positions=len(locations), places=places), indent=1) + '\n')
    print(f'[{time.time() - started:.0f}s] {len(places)} places in {len({x["glyph"] for x in places})} glyphs → {a.out}')
    jagsreport.write(a.out, a.out.with_suffix(''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
