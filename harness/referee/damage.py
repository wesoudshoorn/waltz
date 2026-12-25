"""Plant defects in copies of 0.88 and check the referee says the right thing about each.

harness/selftest runs every case through the real command (quick mode unless the case says
otherwise), so what is proven here is what you get when you run harness/check.
"""
import argparse, io, json, subprocess, sys, time
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.hvar import add_HVAR
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.models import supportScalar

from . import geometry, jags, pinpoint, reference
from .locations import MASTER_LOCS, Masters
from .source import Source

HARNESS = Path(__file__).resolve().parent.parent
MASTERS = Masters()
NORMAL = [Masters._norm(l) for l in MASTER_LOCS]
# Position in MASTER_LOCS by (weight, width, roundness, crossbar).
AT = {(l['wght'], l['wdth'], l['RNDS'], l['XBAR']): i for i, l in enumerate(MASTER_LOCS)}


def open_font():
    return TTFont(io.BytesIO(reference.load()), recalcTimestamp=False)


def size_of(font, glyph):
    """Number of variation coordinates a glyph has, phantom points included."""
    g = font['glyf'][glyph]
    return (len(g.components) if g.isComposite() else len(g.getCoordinates(font['glyf'])[0])) + 4


def pairs(array):
    return [(int(round(x)), int(round(y))) for x, y in array]


def add_field(font, glyph, field):
    """Move `glyph` by field[master] (an (n,2) array) at exactly those masters and no others."""
    zero = np.zeros((size_of(font, glyph), 2))
    values = [np.array(field.get(i, zero), dtype=float) for i in range(len(MASTER_LOCS))]  # copies: the model works in place
    model = MASTERS.model
    deltas, supp = model.getDeltas(values), model.supports
    tuples = font['gvar'].variations.setdefault(glyph, [])
    for delta, support in zip(deltas, supp):
        delta = delta if isinstance(delta, np.ndarray) else zero
        if not np.abs(delta).max() >= 0.5:
            continue
        if not support:
            raise ValueError('a field at the default master moves the glyph itself; use move()')
        tuples.append(TupleVariation(support, pairs(delta)))
        if 'XBAR' in support:  # build.py mirrors crossbar travel below zero
            tuples.append(TupleVariation({**support, 'XBAR': (-1, -1, 0)}, pairs(-delta)))


def add_region(font, glyph, axes, delta):
    """A bump of `delta` over the region {axis: (start, peak, end)} in normalised coordinates."""
    font['gvar'].variations.setdefault(glyph, []).append(TupleVariation(axes, pairs(delta)))


def one_point(font, glyph, index, dx, dy):
    d = np.zeros((size_of(font, glyph), 2))
    d[index] = dx, dy
    return d


def move(font, glyph, index, dx, dy):
    coords = font['glyf'][glyph].coordinates
    coords[index] = (coords[index][0] + dx, coords[index][1] + dy)


def extreme(font, glyph, axis=0, high=True, contour=None):
    """Index of the outermost on-curve point, so a nudge lands on the visible edge."""
    g = font['glyf'][glyph]
    start, end = (0, len(g.coordinates) - 1) if contour is None else (g.endPtsOfContours[contour - 1] + 1 if contour else 0, g.endPtsOfContours[contour])
    on = [i for i in range(start, end + 1) if g.flags[i] & 1] or list(range(start, end + 1))
    return (max if high else min)(on, key=lambda i: (g.coordinates[i][axis], -i))


def contour_range(font, glyph, contour):
    g = font['glyf'][glyph]
    return (g.endPtsOfContours[contour - 1] + 1 if contour else 0), g.endPtsOfContours[contour] + 1


def counters(font, glyph):
    """Contour numbers of the counters: those wound against the largest contour."""
    g = font['glyf'][glyph]
    areas = []
    for c in range(g.numberOfContours):
        a, b = contour_range(font, glyph, c)
        p = np.array(g.coordinates[a:b], dtype=float)
        areas.append(float(p[:-1, 0] @ p[1:, 1] - p[1:, 0] @ p[:-1, 1] + p[-1, 0] * p[0, 1] - p[0, 0] * p[-1, 1]) / 2)
    outer = max(range(len(areas)), key=lambda c: abs(areas[c]))
    return [c for c in range(len(areas)) if areas[c] * areas[outer] < 0]


def rebuild_hvar(font):
    del font['HVAR']
    add_HVAR(font)


def licence(font, name_id, platform):
    font['name'].names = [r for r in font['name'].names if not (r.nameID == name_id and r.platformID == platform)]


def feature_lookups(font, tag):
    table = font['GSUB'].table
    return [table.LookupList.Lookup[i] for r in table.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex]


# ------------------------------------------------------------------ plain damage

def nudge(font, glyph='H', units=8):
    move(font, glyph, extreme(font, glyph), units, 0)


def one_master(font):
    i = extreme(font, 'R')
    add_field(font, 'R', {AT[1000, 125, 0, 0]: one_point(font, 'R', i, 14, 0)})


def between_masters(font):
    # Roundness 25, halfway between the square (0) and round (50) masters; zero at both.
    add_region(font, 'R', {'RNDS': (-1, -0.5, 0)}, one_point(font, 'R', extreme(font, 'R'), 14, 0))


def spike(font):
    # Peaks at roundness 33, which is on none of the referee's own sample positions.
    add_region(font, 'R', {'RNDS': (-0.36, -0.34, -0.32)}, one_point(font, 'R', extreme(font, 'R'), 30, 0))


def reversed_counter(font):
    glyph = 'B'
    g = font['glyf'][glyph]
    a, b = contour_range(font, glyph, counters(font, glyph)[0])
    order = list(range(len(g.coordinates)))
    order[a:b] = [a] + list(range(b - 1, a, -1))
    g.coordinates = GlyphCoordinates([g.coordinates[i] for i in order])
    g.flags = bytearray(g.flags[i] for i in order)
    for t in font['gvar'].variations[glyph]:
        t.calcInferredDeltas = None
        coords = t.coordinates
        if any(c is None for c in coords):
            raise ValueError('sparse deltas')
        t.coordinates = [coords[i] for i in order] + coords[len(order):]


def collapsed_counter(font):
    glyph = 'B'
    g = font['glyf'][glyph]
    a, b = contour_range(font, glyph, counters(font, glyph)[0])
    d = np.zeros((size_of(font, glyph), 2))
    p = np.array(g.coordinates[a:b], dtype=float)
    d[a:b] = (p.mean(axis=0) - p) * 0.85
    add_field(font, glyph, {i: d for i, l in enumerate(MASTER_LOCS) if l['wght'] == 1000 and l['wdth'] == 80})


def ink_rings(font, glyph):
    """The glyph's contours at the default setting, components resolved."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    pen = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[glyph].draw(pen)
    rings = []
    for op, points in pen.value:
        if op == 'moveTo':
            rings.append([])
        rings[-1].extend(points)
    return rings


def new_collision(font):
    # At weight 900 and above the colon's upper dot slides down into the lower one.
    # Both dots live in one shared helper, so it is that helper's upper contour that moves.
    g = font['glyf']['colon']
    assert g.isComposite() and len(g.components) == 1
    helper = g.components[0].glyphName
    dots = [(ys.min(), ys.max()) for ys in (np.array([p[1] for p in ring]) for ring in ink_rings(font, helper))]
    assert len(dots) == 2
    top = int(dots[1][0] > dots[0][0])
    start, end = contour_range(font, helper, top)
    d = np.zeros((size_of(font, helper), 2))
    d[start:end] = 0, -(dots[top][0] - dots[1 - top][1] + 60)
    add_region(font, helper, {'wght': ((900 - 400) / 600, (950 - 400) / 600, 1)}, d)


def drop_kern(font):
    cmap = font.getBestCmap()
    left, right = cmap[ord('A')], cmap[ord('V')]
    for lookup in font['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for sub in lookup.SubTable:
            if left not in sub.Coverage.glyphs:
                continue
            if sub.Format == 1:
                for record in sub.PairSet[sub.Coverage.glyphs.index(left)].PairValueRecord:
                    if record.SecondGlyph == right and record.Value1.XAdvance:
                        record.Value1.XAdvance = 0
                        record.Value1.XAdvDevice = None
                        return
            else:
                c1, c2 = sub.ClassDef1.classDefs.get(left, 0), sub.ClassDef2.classDefs.get(right, 0)
                value = sub.Class1Record[c1].Class2Record[c2].Value1
                if value.XAdvance:
                    value.XAdvance = 0
                    value.XAdvDevice = None
                    return
    raise ValueError('no A V kern pair found')


def empty_feature(font):
    # The feature stays listed, so a table comparison looks fine; it just does nothing.
    table = font['GSUB'].table
    for r in table.FeatureList.FeatureRecord:
        if r.FeatureTag == 'ss13':
            r.Feature.LookupListIndex = []
            r.Feature.LookupCount = 0


def lose_alternate(font):
    subtable = feature_lookups(font, 'cv01')[0].SubTable[0]
    alternates = getattr(subtable, 'ExtSubTable', subtable).alternates
    alternates[sorted(alternates)[0]].pop()  # the last form of one letter is no longer offered


def lose_frame_rule(font):
    # calt also builds the number frames; take away one of its contextual rules.
    table = font['GSUB'].table
    for r in table.FeatureList.FeatureRecord:
        if r.FeatureTag == 'calt':
            r.Feature.LookupListIndex = r.Feature.LookupListIndex[:-1]
            r.Feature.LookupCount = len(r.Feature.LookupListIndex)


def advance(font, glyph):
    width, lsb = font['hmtx'][glyph]
    font['hmtx'][glyph] = width + 4, lsb


def ascender(font):
    font['hhea'].ascent += 10


def fstype(font):
    font['OS/2'].fsType = 4


def lose_codepoint(font):
    for table in font['cmap'].tables:
        table.cmap.pop(0x2192, None)


def hand_seating(font):
    # The hand setting turns sawn letters a little; lose half of that turn on E.
    found = False
    for t in font['gvar'].variations['E']:
        if set(t.axes) == {'HAND'}:
            t.coordinates = [None if c is None else (round(c[0] / 2), round(c[1] / 2)) for c in t.coordinates]
            found = True
    if not found:
        raise ValueError('E has no hand-setting deltas')


# ------------------------------------------------------------------ things that look like corrections

class Fix:
    def __init__(self):
        font = open_font()
        self.src = Source(font.getBestCmap())
        self.src.scale('percent')
        self.masters = Masters()

    def advances(self, font, glyph):
        """{master: how far 0.88's advance is from the drawing's}."""
        import uharfbuzz as hb
        shipped = hb.Font(hb.Face(reference.load()))
        gid = font.getGlyphID(glyph)
        out = {}
        for i, l in enumerate(MASTER_LOCS):
            shipped.set_variations({k: float(v) for k, v in l.items()})
            delta = self.src.glyph(glyph, l)[1] - shipped.get_glyph_h_advance(gid)
            if delta:
                out[i] = delta
        return out

    def widths(self, font, glyph, squeeze):
        """Give the glyph the drawing's advances; with `squeeze`, stretch the borrowed shape to match."""
        import uharfbuzz as hb
        shipped = hb.Font(hb.Face(reference.load()))
        g = font['glyf'][glyph]
        n = size_of(font, glyph)
        field = {}
        for i, delta in self.advances(font, glyph).items():
            d = np.zeros((n, 2))
            d[n - 3, 0] = delta
            if squeeze:
                shipped.set_variations({k: float(v) for k, v in MASTER_LOCS[i].items()})
                was = shipped.get_glyph_h_advance(font.getGlyphID(glyph))
                x = np.array([p[0] for p in g.coordinates], dtype=float)
                d[:n - 4, 0] = x * (delta / was)
            field[i] = d
        add_field(font, glyph, field)


def half_fix(font):
    """Advances corrected to the drawing's numbers, shapes still the borrowed ones."""
    Fix().widths(font, 'uni2473', squeeze=False)
    rebuild_hvar(font)


def squeezed_fix(font):
    """Advances right, and the borrowed shape squeezed to sit properly in them."""
    Fix().widths(font, 'uni2473', squeeze=True)
    rebuild_hvar(font)


def master_points(font, glyph):
    """The glyph's points at each of the 96 masters, from its own variation data."""
    g = font['glyf'][glyph]
    base = np.array(g.coordinates, dtype=float)
    deltas = []
    for t in font['gvar'].variations[glyph]:
        d = t.coordinates
        if any(c is None for c in d):
            _, control = font['glyf']._getCoordinatesAndControls(glyph, font['hmtx'].metrics)
            coords = font['glyf']._getCoordinatesAndControls(glyph, font['hmtx'].metrics)[0]
            d = iup_delta(d, coords, control.endPts)
        deltas.append((t.axes, np.array(d[:-4], dtype=float)))
    return [base + sum(supportScalar(MASTERS._norm(l), axes) * d for axes, d in deltas) for l in MASTER_LOCS]


def redraw_20(font, spoil=None):
    """A real redraw of circled 20, the kind its owner made: at the narrow masters 0.88 got wrong,
    a sound narrow drawing (the light weight's) set in the correct advance. It keeps every part
    and counter. There is no faithful drawing to copy: the source itself merges parts there."""
    glyph = 'uni2473'
    wrong = Fix().advances(font, glyph)
    points = master_points(font, glyph)
    import uharfbuzz as hb
    shipped = hb.Font(hb.Face(reference.load()))
    gid = font.getGlyphID(glyph)

    def advance_at(l):
        shipped.set_variations({k: float(v) for k, v in l.items()})
        return shipped.get_glyph_h_advance(gid)

    field = {}
    for i, delta in wrong.items():
        l = MASTER_LOCS[i]
        sound = AT[200, 80, l['RNDS'], l['XBAR']]
        d = np.zeros((size_of(font, glyph), 2))
        d[:-4] = points[sound] * [(advance_at(l) + delta) / advance_at(MASTER_LOCS[sound]), 1] - points[i]
        d[-3, 0] = delta
        field[i] = d
    add_field(font, glyph, field)
    if spoil:
        spoil(font, glyph)
    rebuild_hvar(font)


def _spoil_at_one_master(font, glyph, change):
    def size(c):
        return np.ptp(np.array(font['glyf'][glyph].coordinates[slice(*contour_range(font, glyph, c))]), axis=0).prod()
    a, b = contour_range(font, glyph, min(counters(font, glyph), key=size))  # the hole in the 0
    at = AT[1000, 80, 50, 0]
    p = master_points(font, glyph)[at][a:b]
    d = np.zeros((size_of(font, glyph), 2))
    d[a:b] = change(p)
    add_field(font, glyph, {at: d})


def redraw_and_collapse(font):
    """The same redraw, with one counter closed up at one master."""
    redraw_20(font, lambda f, g: _spoil_at_one_master(f, g, lambda p: (p.mean(axis=0) - p) * 0.97))


def redraw_and_slip(font):
    """The same redraw, with the hole in the 0 a fifth smaller at one master."""
    redraw_20(font, lambda f, g: _spoil_at_one_master(f, g, lambda p: (p.mean(axis=0) - p) * 0.11))


def inside_known_defect(font, dy=-10, axes=None):
    """A bump in 8's lower counter between the square and round masters, where 0.88 is known to be
    wrong: the one place a change is allowed, provided it lands on the drawing. This one does not."""
    glyph = 'eight'
    g = font['glyf'][glyph]
    low = min(counters(font, glyph), key=lambda c: np.mean([p[1] for p in g.coordinates[slice(*contour_range(font, glyph, c))]]))
    i = extreme(font, glyph, axis=1, high=False, contour=low)
    d = np.zeros((size_of(font, glyph), 2))
    for k in range(i - 3, i + 4):
        d[k] = 0, dy * (1 - abs(k - i) / 4)
    add_region(font, glyph, axes or {'RNDS': (-1, -0.5, 0)}, d)


def inside_width_floor(font):
    """The same, but only where the width floor stops any font matching the drawing (weight 1000,
    width 112), so the referee cannot check the moved points against it."""
    inside_known_defect(font, dy=8, axes={'wght': ((950 - 400) / 600, 1, 1), 'wdth': (0, 0.5, 1), 'RNDS': (-1, -0.5, 0)})


# ------------------------------------------------------------------ the cases

def table(report, name):
    return report['shapes']['tables'][name]


def failing(report):
    return sorted(s['section'] for s in report['sections'] if not s['passed'])


def jag_case():
    """A smooth edge. A 2 unit nick and a small step must be found; a smooth drift of 6 units and
    a ledge the new font cleaned away must not."""
    def letter(edge):
        return [np.array([(0, 0), (0, 400)] + edge + [(600, 0), (0, 0)], dtype=float)]

    x = np.linspace(0, 600, 121)
    arc = lambda lift=0.0: [(float(v), float(400 + 60 * np.sin(v / 600 * np.pi) + lift * np.sin(v / 600 * np.pi))) for v in x]
    plain = arc()
    nick = plain[:60] + [(plain[59][0] + 1, plain[59][1] - 2.5), (plain[60][0] - 1, plain[60][1] - 2.5)] + plain[60:]
    step = [(px, py + (4 if px > 300 else 0)) for px, py in plain]
    ledged = [(px, py + (12 if 200 < px < 260 else 0)) for px, py in plain]
    got = dict(nick=jags.find(letter(plain), letter(nick)), step=jags.find(letter(plain), letter(step)),
               drift=jags.find(letter(plain), letter(arc(6))), cleaned=jags.find(letter(ledged), letter(plain)))
    ok = bool(got['nick'] and got['step']) and not got['drift'] and not got['cleaned']
    return ok, 'found: ' + ', '.join(f'{k} {len(v)}' for k, v in got.items())


def offset_case():
    """Both fonts set the right half 24 units beside the drawing. The old one leaves a dent where
    the drawing has it in absolute terms, so it has slid along the letter; the new one carries it."""
    def box(x0, y0, x1, y1):
        return np.array([(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)], dtype=float)

    def letter(right, dent):
        outline = np.array([(0, 0), (0, 700), (1000 + right, 700), (1000 + right, 0), (dent + 60, 0), (dent + 60, 80),
                            (dent, 80), (dent, 0), (0, 0)], dtype=float)
        return [outline, box(100, 200, 250, 500)[::-1], box(700 + right, 200, 850 + right, 500)[::-1]]

    drawn, old, new = letter(0, 450), letter(24, 450), letter(24, 474)
    trap = pinpoint.wrong(new, old, drawn)[0]
    read, shift = geometry.aligned(old, new, drawn)
    mine, theirs = pinpoint.wrong(new, old, read)[0], pinpoint.wrong(old, new, read)[0]
    ok = trap > 10 and shift == (0.0, 24.0) and mine <= 2 and theirs > 10
    return ok, (f'in absolute position the new dent reads {trap:.0f} units wrong; from the edge '
                f'new {mine:.0f}, old {theirs:.0f}')


def merge_case():
    """OE from refit 536477e at weight 850, width 125: a hair of a self-crossing that makes
    the merge library drop more than half the letter."""
    with np.load(HARNESS / 'fixtures' / 'merge-oe.npz') as data:
        rings = [data[k] for k in data.files]
    bare = geometry._merge(rings)
    if bare is None or geometry.same_ink(rings, bare):
        return False, 'the plant no longer trips the library, so this proves nothing'
    ok = geometry.same_ink(rings, geometry.visible(rings)[0])
    return ok, 'the unguarded merge drops ink; the guarded one ' + ('keeps all of it' if ok else 'drops it too')


class Case:
    def __init__(self, key, what, plant, sections=(), glyph=None, full=False, flag=True, want='fail', check=None, extra=(), direct=None):
        self.extra = list(extra)
        self.direct = direct
        self.key, self.what, self.plant, self.sections, self.glyph = key, what, plant, set(sections), glyph
        self.full, self.flag, self.want, self.check = full, flag, want, check

    def judge(self, report, code):
        """(behaved as intended?, what the referee said)"""
        bad = failing(report)
        said = 'PASS' if code == 0 else 'FAIL: ' + ', '.join(bad)
        if self.check:
            return self.check(report, code)
        if self.want == 'pass':
            return code == 0, said
        ok = code == 1 and self.sections <= set(bad)
        if ok and self.glyph:
            found = {k.split(' · ')[0] for t in report['shapes']['tables'].values() for k in t if t is not table(report, 'collision in 0.88')}
            ok = self.glyph in found
            said += '' if ok else f' (but never named {self.glyph})'
        return ok, said


def check_fix(report, code):
    """The redraw must be accepted everywhere, and the run must pass."""
    bad = table(report, 'regression')
    fixed = table(report, 'correction')
    mine = fixed.get('uni2473', {})
    ok = code == 0 and mine.get('masters', 0) > 0 and 'uni2473' not in bad
    said = f"{mine.get('masters', 0)} master + {mine.get('between', 0)} between cells accepted as correction; "
    said += f"verdict {'PASS' if code == 0 else 'FAIL: ' + ', '.join(failing(report))}"
    return ok, said


OUTLINES = 'outlines vs 0.88'
NAMES = 'names, licence, metrics, axes'
FEATURES = 'features and layout'

DECLARE = ('--redrawn', 'uni2473')

CASES = [
    Case('self', '0.88 against itself, known defects accepted', None, want='pass'),
    Case('self-strict', '0.88 against itself, no flag: its own defects must fail', None, ['known 0.88 defect', 'contour collisions', 'known slip: eight', 'known slip: eight.beam'], flag=False),
    Case('nudge', 'one point of H moved 8 units', nudge, [OUTLINES], 'H'),
    Case('small-nudge', 'control: one point of H moved 1 unit (under the 2 unit limit)', lambda f: nudge(f, units=1), want='pass'),
    Case('one-master', 'R moved 14 units at one master only (1000/125/square)', one_master, [OUTLINES], 'R'),
    Case('between', 'R right at every master, 14 units out halfway between square and round', between_masters, [OUTLINES], 'R'),
    Case('spike', 'R: a 30 unit bump two roundness units wide, off every sample position', spike, [OUTLINES], 'R'),
    Case('outside-quick', 'one point of Agrave moved (a glyph quick mode skips), quick run', lambda f: nudge_composite(f), want='pass'),
    Case('outside-quick-full', 'the same damage, full run', lambda f: nudge_composite(f), [OUTLINES], 'Agrave', full=True),
    Case('reversed', "B's counter drawn the wrong way round", reversed_counter, ['interpolation and topology', 'rendering'], 'B'),
    Case('collapsed', "B's counter collapsed at weight 1000, width 80", collapsed_counter, [OUTLINES, 'interpolation and topology'], 'B'),
    Case('collision', "colon's dots run into each other only at weight 900 and above", new_collision, [OUTLINES, 'contour collisions'], 'colon'),
    Case('kern', 'the A V kern pair zeroed', drop_kern, ['kerning']),
    Case('licence-windows', 'licence record (name 13, Windows) removed', lambda f: licence(f, 13, 3), [NAMES]),
    Case('licence-mac', 'licence record (name 13, Mac only) removed', lambda f: licence(f, 13, 1), [NAMES]),
    Case('fstype', 'fsType 4 (restricted embedding)', fstype, [NAMES]),
    Case('feature', 'ss13 still listed but does nothing', empty_feature, [FEATURES]),
    Case('alternate', 'one cv01 alternate lost', lose_alternate, [FEATURES]),
    Case('frames', 'one contextual (number frame) rule lost', lose_frame_rule, [FEATURES]),
    Case('advance', 'E advance +4', lambda f: advance(f, 'E'), [OUTLINES], 'E'),
    Case('mono-advance', 'A.mono advance +4', lambda f: advance(f, 'A.mono'), [OUTLINES], 'A.mono'),
    Case('ascender', 'hhea ascender +10', ascender, [NAMES]),
    Case('cmap', 'the right arrow removed from the character map', lose_codepoint, [NAMES]),
    Case('hand', "half of E's hand-setting turn lost", hand_seating, [OUTLINES], 'E'),
    Case('looks-half-fix', 'LOOKS LIKE A FIX: circled 20 gets the right advance, keeps the borrowed shape', half_fix, [OUTLINES], 'uni2473'),
    Case('looks-squeezed', 'LOOKS LIKE A FIX: right advance, borrowed shape squeezed into it', squeezed_fix, [OUTLINES], 'uni2473'),
    Case('real-fix', 'a REAL redraw of circled 20, declared as one: must be accepted', redraw_20, check=check_fix, extra=DECLARE),
    Case('looks-fix-undeclared', 'LOOKS LIKE A FIX: the same redraw, but nobody declared it', redraw_20, [OUTLINES], 'uni2473'),
    Case('looks-fix-broken', 'LOOKS LIKE A FIX: a declared redraw with a counter closed at one master', redraw_and_collapse,
         ['interpolation and topology'], 'uni2473', extra=DECLARE),
    Case('redraw-slip', 'LIMIT: a declared redraw with the hole in the 0 a fifth smaller; shape is left to a person', redraw_and_slip,
         want='pass', extra=DECLARE),
    Case('looks-in-defect', "a change inside 8's known-defective counter that does not land on the drawing", inside_known_defect, [OUTLINES], 'eight'),
    Case('looks-in-floor', 'the same, hidden where the width floor makes it unverifiable', inside_width_floor, [OUTLINES], 'eight'),
    Case('jag', 'the edge check: nicks and steps found, smooth drift and cleaned ledges left alone', None, direct=jag_case),
    Case('offset', "the referee's own trap: both fonts sit beside the drawing, and the one that slid looks right", None, direct=offset_case),
    Case('merge', "the referee's own trap: a shape the merge library silently half-empties", None, direct=merge_case),
]


def nudge_composite(font):
    g = font['glyf']['Agrave']
    accent = len(g.components) - 1
    g.components[accent].y += 12


def run_case(case, out):
    if case.direct:
        started = time.time()
        ok, said = case.direct()
        return ok, said, time.time() - started
    folder = out / case.key
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'WaltzWork-Display.ttf'
    if case.plant:
        font = open_font()
        case.plant(font)
        font.save(path)
    else:
        path.write_bytes(reference.load())
    args = [sys.executable, '-m', 'referee', str(path), '--out', str(folder / 'report')]
    args += ['--full'] if case.full else []
    args += ['--accept-known-defects'] if case.flag else []
    args += case.extra
    (folder / 'report' / 'report.json').unlink(missing_ok=True)
    started = time.time()
    done = subprocess.run(args, cwd=HARNESS, capture_output=True, text=True)
    (folder / 'log.txt').write_text(done.stdout + done.stderr)
    seconds = time.time() - started
    if done.returncode not in (0, 1):
        return False, f'the referee could not judge it (exit {done.returncode}), see {folder}/log.txt', seconds
    ok, said = case.judge(json.loads((folder / 'report' / 'report.json').read_text()), done.returncode)
    return ok, said, seconds


def main(argv):
    p = argparse.ArgumentParser(prog='harness/selftest', description='Plant defects and check the referee catches each.')
    p.add_argument('cases', nargs='*', help='only these (default all)')
    p.add_argument('--list', action='store_true')
    a = p.parse_args(argv)
    if a.list:
        print('\n'.join(f'{c.key:22} {c.what}' for c in CASES))
        return 0
    unknown = set(a.cases) - {c.key for c in CASES}
    if unknown:
        raise SystemExit(f'selftest: no case called {", ".join(sorted(unknown))}')
    out = HARNESS / 'out' / 'selftest'
    results = []
    for case in CASES:
        if a.cases and case.key not in a.cases:
            continue
        try:
            ok, said, seconds = run_case(case, out)
        except Exception as error:  # a case that cannot be built is a failed proof, never a skipped one
            ok, said, seconds = False, f'could not plant it: {type(error).__name__}: {error}', 0
        results.append(dict(case=case.key, what=case.what, ok=ok, said=said, seconds=round(seconds)))
        print(f"{'ok  ' if ok else 'MISS'}  {case.key:22} {case.what}\n      → {said}  ({seconds:.0f}s)", flush=True)
    (out / 'results.json').write_text(json.dumps(results, indent=1) + '\n')
    missed = [r['case'] for r in results if not r['ok']]
    print(f"\n{len(results) - len(missed)} of {len(results)} behaved as intended" + (f"; NOT: {', '.join(missed)}" if missed else ''))
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
