"""Turn a sampled fault into something a person can fix: the exact setting where it is worst,
the range over which it shows, and whether 0.88 has the same problem there.

A fix tried at a setting where the fault does not show will seem to work."""
import itertools

import numpy as np

from . import geometry as G, shapes

LIMITS = dict(wght=(100, 1000), wdth=(80, 125), RNDS=(0, 60), XBAR=(-100, 100), HAND=(0, 100), slnt=(-6, 6))
STEPS = dict(wght=(100, 50, 20, 10, 5), wdth=(10, 5, 2.5, 1, .5), RNDS=(10, 5, 2.5, 1, 1),
             XBAR=(50, 25, 10, 5, 5), HAND=(50, 25, 10, 5, 5), slnt=(3, 2, 1, 1, .5))
WALK = dict(wght=10, wdth=2.5, RNDS=2.5, XBAR=10, HAND=10, slnt=1)
UNIT = dict(fault='units wrong', gain='units wrong in 0.88', shape='units from 0.88', retrace='units doubled back', kink='degree turn')
GRID = dict(wght=(100, 200, 300, 400, 500, 600, 700, 800, 850, 900, 950, 1000), wdth=(80, 90, 100, 112.5, 125), RNDS=(0, 15, 25, 40, 50, 60), XBAR=(-100, 0, 100))
ON_DRAWING = 2.5


def rings(font, name, loc):
    return [G.flatten(c) for c in font.at(loc).outline(name)]


def spur(ref, cand):
    """The longest doubled-back leg the candidate has where 0.88 has none."""
    had = G.retraces(ref)
    best, at = 0.0, (0.0, 0.0)
    for s in G.retraces(cand):
        if any((s[0] - h[0]) ** 2 + (s[1] - h[1]) ** 2 <= 36 for h in had):
            continue
        for r in cand:
            if np.hypot(*(r - s).T).min() > 1e-6:
                continue
            p = r[np.r_[True, np.hypot(*np.diff(r, axis=0).T) > 0.02]]
            i = int(np.hypot(*(p - s).T).argmin())
            leg = float(min(np.hypot(*(p[i - 1] - p[i])), np.hypot(*(p[(i + 1) % len(p)] - p[i]))))
            if leg > best:
                best, at = leg, s
    return best, at


def wrong(one, other, drawn):
    """The worst place where `one` is wrong and `other` is not: either a part of `one` that is far
    from both the drawing and `other`, or something `other` and the drawing agree on that `one`
    lost. Where both are off the drawing together, that is not `one`'s own fault."""
    a, b, d = G.visible(one)[0], G.visible(other)[0], G.visible(drawn)[0]
    worst, at = 0.0, (0.0, 0.0)
    pts = G.samples(G.segments(a))
    if len(pts):
        miss = np.minimum(G.nearest(pts, b), G.nearest(pts, d))
        i = int(miss.argmax())
        worst, at = float(miss[i]), (float(pts[i, 0]), float(pts[i, 1]))
    pts = G.samples(G.segments(d))
    pts = np.ascontiguousarray(pts[G.nearest(pts, b) <= ON_DRAWING])
    if len(pts):
        lost = G.nearest(pts, a)
        i = int(lost.argmax())
        if lost[i] > worst:
            worst, at = float(lost[i]), (float(pts[i, 0]), float(pts[i, 1]))
    return worst, at


class Probe:
    def __init__(self, worker, name, kind):
        self.worker, self.ref, self.cand, self.name, self.kind = worker, worker.ref, worker.cand, name, kind
        self.seen = {}
        # A drawing exists only without hand setting and slant.
        self.axes = [a for a in LIMITS if kind not in ('fault', 'gain') or a not in ('HAND', 'slnt')]

    def __call__(self, loc):
        key = tuple(loc[a] for a in LIMITS)
        if key not in self.seen:
            a, b = rings(self.ref, self.name, loc), rings(self.cand, self.name, loc)
            if self.kind in ('fault', 'gain'):
                drawn = G.aligned(a, b, self.worker.direct(self.name, loc)[0])[0]
                value, at = wrong(b, a, drawn) if self.kind == 'fault' else wrong(a, b, drawn)
            elif self.kind == 'retrace':
                value, at = spur(a, b)
            elif self.kind == 'kink':
                value, at = G.new_corner(a, b, 40.0)
            else:
                value, at = shapes.close(a, b, 2.0)
            self.seen[key] = float(value), (float(at[0]), float(at[1]))
        return self.seen[key]

    def climb(self, loc):
        """Coordinate ascent from a sampled position, staying on the same fault."""
        loc = dict(loc)
        value, at = self(loc)
        for level in range(5):
            moved = True
            while moved:
                moved = False
                for axis in self.axes:
                    lo, hi = LIMITS[axis]
                    for sign in (1, -1):
                        to = {**loc, axis: min(hi, max(lo, loc[axis] + sign * STEPS[axis][level]))}
                        if to[axis] == loc[axis]:
                            continue
                        v, p = self(to)
                        if v > value + 0.05 and (not value or (p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2 < 150 ** 2):
                            loc, value, at, moved = to, v, p, True
        # The simplest setting that still shows nearly all of it is the one to reproduce at.
        for axis in ('HAND', 'slnt', 'XBAR'):
            if loc[axis]:
                v, p = self({**loc, axis: 0})
                if v >= 0.9 * value:
                    loc, value, at = {**loc, axis: 0}, v, p
        return loc, value, at

    def span(self, loc, value):
        """For each axis, the unbroken stretch through `loc` where at least half of it shows."""
        out = {}
        for axis in self.axes:
            lo, hi = LIMITS[axis]
            if axis in ('HAND', 'slnt') and not loc[axis]:
                continue
            ends = []
            for sign in (-1, 1):
                x = loc[axis]
                while True:
                    y = min(hi, max(lo, x + sign * WALK[axis]))
                    if y == x or self({**loc, axis: y})[0] < 0.5 * value:
                        break
                    x = y
                ends.append(x)
            out[axis] = (ends[0], ends[1])
        return out


def near(rings_a, rings_b, point, radius=60.0):
    """How far apart two shapes are within `radius` of a point, both ways."""
    a, b = G.visible(rings_a)[0], G.visible(rings_b)[0]
    worst = 0.0
    for x, y in ((a, b), (b, a)):
        pts = G.samples(G.segments(x))
        pts = np.ascontiguousarray(pts[((pts - point) ** 2).sum(axis=1) <= radius * radius])
        if len(pts):
            worst = max(worst, float(G.nearest(pts, y).max()))
    return worst


def css(loc):
    return ', '.join(f"'{a}' {loc[a]:g}" for a in LIMITS)


def search(worker, name, kind, starts):
    """Sweep a grid, then climb from the best few places found and from the given ones."""
    probe = Probe(worker, name, kind)
    plain = dict(HAND=0, slnt=0)
    starts = [{**{a: s[a] for a in LIMITS}, **(plain if kind in ('fault', 'gain') else {})} for s in starts]
    grid = dict(GRID)
    if name.endswith('.mono'):
        grid = dict(wght=GRID['wght'][::2], wdth=(80, 100, 125), RNDS=(0, 25, 50), XBAR=(0,))
    if kind in ('fault', 'gain', 'shape'):
        points = [{**dict(zip(grid, values)), **plain} for values in itertools.product(*grid.values())]
        points.sort(key=lambda p: -probe(p)[0])
        starts += points[:3]
    loc, value, at = max((probe.climb(p) for p in starts), key=lambda r: r[1])
    return dict(loc=loc, value=round(value, 2), at=at, kind=kind, unit=UNIT[kind],
                spans=probe.span(loc, value) if value > 0.3 else {})


def pinpoint(worker, name, issues, starts, difference):
    """Where is the new font wrong, where is 0.88 wrong, and where does it double back or kink.
    `difference` is the largest distance from 0.88 the sampling saw."""
    out = dict(found={})
    if worker.src.covers(name):
        for kind in ('fault', 'gain'):
            out['found'][kind] = search(worker, name, kind, starts)
    for kind in ('retrace', 'kink'):
        if kind in issues:
            out['found'][kind] = search(worker, name, kind, starts)
    shape = [f['value'] for k, f in out['found'].items() if k in ('fault', 'gain')]
    # No drawing, or the difference lives under hand setting or slant where there is none.
    if not shape or (max(shape) < 4 and difference > 6):
        out['found']['shape'] = search(worker, name, 'shape', starts)
    for f in out['found'].values():
        loc = {**f['loc'], 'HAND': 0, 'slnt': 0}
        if worker.src.covers(name):
            old, new = rings(worker.ref, name, loc), rings(worker.cand, name, loc)
            drawn, shift = G.aligned(old, new, worker.direct(name, loc)[0])
            f['old_drawing'] = round(near(old, drawn, f['at']), 1)
            f['new_drawing'] = round(near(new, drawn, f['at']), 1)
            f['edge_shift'] = shift if any(shift) else None
            f['drawing_at'] = None if loc == f['loc'] else css(loc)
    return out


def job(task):
    name, issues, starts, difference = task
    return name, pinpoint(shapes.W, name, issues, starts, difference)
