"""Where in the six axes to look. Fixed lists; nothing random, so two runs agree."""
import itertools

from fontTools.varLib.models import VariationModel, normalizeLocation

from .fonts import DEFAULT
from .source import MASTERS

AXES = dict(wght=(100, 400, 1000), wdth=(80, 100, 125), RNDS=(0, 50, 60), HAND=(0, 0, 100), XBAR=(-100, 0, 100), slnt=(-6, 0, 6))
DESIGN = ('wght', 'wdth', 'RNDS', 'XBAR')


def loc(**kw):
    return {**DEFAULT, **kw}


def key(l):
    return tuple(l[a] for a in AXES)


def label(l):
    return ' '.join(f'{a} {l[a]:g}' for a in AXES if a in ('wght', 'wdth') or l[a] != DEFAULT[a])


MASTER_LOCS = [loc(**m) for m in MASTERS]


def _halton(i, base):
    f, r = 1.0, 0.0
    while i:
        f /= base
        r += f * (i % base)
        i //= base
    return r


def _unique(locs, seen):
    out = []
    for l in locs:
        if key(l) not in seen:
            seen.add(key(l))
            out.append(l)
    return out


def candidate_peaks(tt):
    """Positions where the candidate's own variation data peaks. A bump hidden between
    the masters has to peak somewhere, so it is looked at there."""
    found = set()
    for tuples in tt['gvar'].variations.values():
        for t in tuples:
            found.add(tuple(sorted((a, v[1]) for a, v in t.axes.items())))
    for tag in ('HVAR', 'GDEF'):
        if tag in tt:
            store = tt[tag].table.VarStore
            if store is not None:
                for region in store.VarRegionList.Region:
                    found.add(tuple(sorted((tt['fvar'].axes[i].axisTag, r.PeakCoord) for i, r in enumerate(region.VarRegionAxis) if r.PeakCoord)))
    # Hand setting and slant at their ends are checked anyway; a peak there adds nothing new
    # beyond its design position. Only a peak partway along them is its own position.
    found = {tuple(kv for kv in peak if kv[0] not in ('HAND', 'slnt') or abs(kv[1]) not in (0, 1)) for peak in found}
    out = []
    for peak in sorted(found):
        l = dict(DEFAULT)
        for axis, v in peak:
            lo, mid, hi = AXES[axis]
            l[axis] = round(mid + v * ((hi - mid) if v > 0 else (mid - lo)), 1)
        out.append(l)
    return out


WEIGHT_STEPS = [100, 200, 400, 600, 800, 900, 950, 1000]
WIDTH_STEPS = [80, 100, 125]
ROUND_STEPS = [0, 50, 60]


def _mids(steps):
    return [(a + b) / 2 for a, b in zip(steps, steps[1:])]


def midpoints():
    """Halfway between every pair of masters that are neighbours along one axis.
    A font can be right at all 96 masters and wrong at these."""
    out = []
    for r in ROUND_STEPS:
        out += [loc(wght=w, wdth=d, RNDS=r) for w in _mids(WEIGHT_STEPS) for d in WIDTH_STEPS]
        out += [loc(wght=w, wdth=d, RNDS=r) for w in WEIGHT_STEPS for d in _mids(WIDTH_STEPS)]
    out += [loc(wght=w, wdth=d, RNDS=r) for w in WEIGHT_STEPS for d in WIDTH_STEPS for r in _mids(ROUND_STEPS)]
    out += [loc(wght=w, wdth=d, XBAR=100) for w in _mids(WEIGHT_STEPS) for d in WIDTH_STEPS]
    out += [loc(wght=w, wdth=d, XBAR=100) for w in WEIGHT_STEPS for d in _mids(WIDTH_STEPS)]
    out += [loc(wght=w, wdth=d, XBAR=50) for w in WEIGHT_STEPS for d in WIDTH_STEPS]
    return out


# Positions already known to matter: 8's miss on the round side, the width floor, the Ķ collision.
TROUBLE = [loc(wght=600, wdth=125, RNDS=25), loc(wght=1000, wdth=111.39, RNDS=39), loc(wght=950, wdth=80), loc(wght=600, wdth=125, RNDS=0.25),
           loc(wght=600, wdth=125, RNDS=0.26)]


def all_locations(mode, peaks=()):
    """(locations, how many peaks the candidate added, how many were left out)."""
    seen = set()
    out = _unique(MASTER_LOCS, seen)
    quick = mode == 'quick'
    out += _unique(midpoints(), seen)
    out += _unique(TROUBLE, seen)
    # Roundness is where the outline changes character, so it gets a denser sweep.
    weights = [100, 400, 800, 1000] if quick else sorted(WEIGHT_STEPS + _mids(WEIGHT_STEPS))
    out += _unique([loc(wght=w, wdth=d, RNDS=r) for r in (10, 20, 30, 40, 45, 55) for w in weights for d in WIDTH_STEPS], seen)
    lift = [loc(wght=w, wdth=d, XBAR=x) for w, d in ((400, 100), (1000, 80), (100, 125)) for x in (-100, -50)]
    if not quick:
        lift += [loc(wght=w, wdth=d, XBAR=-100) for w in WEIGHT_STEPS for d in WIDTH_STEPS]
    posture = [loc(wght=w, wdth=d, HAND=h, slnt=s) for w, d in (((400, 100), (1000, 80)) if quick else ((400, 100), (1000, 80), (100, 125), (900, 80), (700, 112), (300, 90)))
               for h, s in ((100, 0), (0, -6), (0, 6), (100, -6), (50, 3))]
    out += _unique(lift + posture, seen)
    if not quick:
        # Cell centres: halfway on weight, width and roundness at once.
        out += _unique([loc(wght=w, wdth=d, RNDS=r) for w in _mids(WEIGHT_STEPS) for d in _mids(WIDTH_STEPS) for r in _mids(ROUND_STEPS)], seen)
        corners = [loc(wght=a, wdth=b, RNDS=c, HAND=d, XBAR=e, slnt=f) for a, b, c, d, e, f in
                   itertools.product((100, 1000), (80, 125), (0, 60), (0, 100), (-100, 100), (-6, 6))]
        scattered = [loc(wght=round(100 + 900 * _halton(i, 2)), wdth=round(80 + 45 * _halton(i, 3)), RNDS=round(60 * _halton(i, 5)),
                         XBAR=round(-100 + 200 * _halton(i, 7)), HAND=round(100 * _halton(i, 11)), slnt=round(-6 + 12 * _halton(i, 13), 1)) for i in range(1, 41)]
        out += _unique(corners + scattered, seen)
    extra = _unique(peaks, seen)
    # Posture peaks are combinations of the above; design-space ones are the interesting part.
    extra.sort(key=lambda l: (l['HAND'] != 0 or l['slnt'] != 0, key(l)))
    cap = 24 if quick else 96
    return out + extra[:cap], min(len(extra), cap), max(0, len(extra) - cap)


class Masters:
    """How the variable font blends its 96 masters at a position: build.py's own model."""

    def __init__(self):
        self.model = VariationModel([self._norm(l) for l in MASTER_LOCS], axisOrder=list(DESIGN))
        self.index = {tuple(l[a] for a in DESIGN): i for i, l in enumerate(MASTER_LOCS)}

    @staticmethod
    def _norm(l):
        return {a: v for a, v in normalizeLocation({a: l[a] for a in DESIGN}, {a: AXES[a] for a in DESIGN}).items() if v}

    def at(self, l):
        """The master this position sits on (ignoring hand setting and slant), or None."""
        return self.index.get(tuple(l[a] for a in DESIGN))

    def weights(self, l):
        """{master: weight}. build.py mirrors the crossbar travel below zero."""
        if l['XBAR'] < 0:
            flat = self.weights({**l, 'XBAR': 0})
            up = self.weights({**l, 'XBAR': -l['XBAR']})
            w = {i: 2 * flat.get(i, 0) - up.get(i, 0) for i in set(flat) | set(up)}
        else:
            w = dict(enumerate(self.model.getMasterScalars(self._norm(l))))
        return {i: v for i, v in sorted(w.items()) if abs(v) > 1e-9}
