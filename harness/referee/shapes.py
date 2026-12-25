"""Measure three outlines against each other, glyph by glyph and position by position.

  0.88       the shipped font
  candidate  the build being judged
  direct     WWDisplay.glyph evaluated at that very position: the drawing, with neither
             font's interpolation in it. A diagnostic; only 0.88 is a gate.

A worker handles one position at a time and only measures. referee/judge.py decides.
"""
import collections

import numpy as np

from . import geometry as G
from .fonts import Font, DEFAULT, pixel_difference
from .locations import MASTER_LOCS, Masters
from .source import Source

W = None  # per-process state
from .register import CORRESPONDENCE, SUBSTITUTED, in_region


class Worker:
    def __init__(self, ref_data, cand_data, cfg):
        self.ref = Font(ref_data)
        self.cand = Font(cand_data)
        self.cfg = cfg
        self.src = Source(self.ref.tt.getBestCmap())
        self.masters = Masters()
        self._points = collections.OrderedDict()
        self.by_design = {}
        self.extents = {}

    def points(self, loc, name):
        """The candidate's segment points at a position, cached: between-master checks reuse masters."""
        k = (tuple(loc.values()), name)
        if k not in self._points:
            c = self.cand.at(loc).outline(name)
            self._points[k] = np.concatenate(c) if c else np.zeros((0, 8))
            if len(self._points) > 6000:
                self._points.popitem(last=False)
        return self._points[k]

    def direct(self, name, loc):
        return self.src.glyph(name, loc)



def init(ref_data, cand_data, cfg):
    global W
    W = Worker(ref_data, cand_data, cfg)


def visible_distance(a, b):
    return G.distance(G.visible(a)[0], G.visible(b)[0])


def close(a, b, limit):
    """Distance between two shapes. Overlapping strokes are judged on what is visible, not on hidden edges."""
    d, at, _ = G.distance(a, b)
    if d > limit:
        d, at, _ = visible_distance(a, b)
    return d, at


def facts(rings):
    """What must survive a redraw: parts, counters, direction, crossings."""
    _, outer, holes = G.visible(rings)
    areas = [G.area(r) for r in rings if len(r) > 2]
    crossings, where = 0, (0.0, 0.0)
    for r in rings:
        n, at = G.self_crossings(r)
        if n:
            crossings, where = crossings + n, at
    return dict(outer=len(outer), holes=holes, cw=sum(a < -G.SLIVER for a in areas), ccw=sum(a > G.SLIVER for a in areas),
                contours=len(areas), crossings=crossings, at=where)


def integrity(base, cand, cfg, moved):
    """Defects the candidate has and the baseline does not."""
    a, b = facts(base), facts(cand)
    out = []
    if (a['outer'], len(a['holes'])) != (b['outer'], len(b['holes'])):
        out.append(('topology', f"{a['outer']} parts and {len(a['holes'])} counters became {b['outer']} and {len(b['holes'])}", None))
    else:
        for x, y in zip(a['holes'], b['holes']):
            if x > 100 and y < x * 0.5:
                out.append(('collapsed counter', f'a counter lost {100 - 100 * y / x:.0f}% of its area', None))
                break
    if a['contours'] == b['contours'] and (a['cw'], a['ccw']) != (b['cw'], b['ccw']):
        out.append(('direction', f"contour directions {a['cw']} clockwise / {a['ccw']} counter became {b['cw']} / {b['ccw']}", None))
    if b['crossings'] > a['crossings']:
        out.append(('self-crossing', f"a contour crosses itself ({b['crossings']} places, was {a['crossings']})", b['at']))
    # By place, not by count: 0.88 has a few of its own, and a new one must not hide behind them.
    had = G.retraces(base)
    spurs = [s for s in G.retraces(cand) if all((s[0] - h[0]) ** 2 + (s[1] - h[1]) ** 2 > 36 for h in had)]
    if spurs:
        out.append(('retrace', f'an outline doubles back on itself in {len(spurs)} place{"s" if len(spurs) > 1 else ""} where 0.88 does not', spurs[0]))
    if moved > 0.5:
        ta, tb = G.turning(base), G.turning(cand)
        corner, at = G.new_corner(base, cand, cfg['max_kink'])
        if corner > cfg['max_kink']:
            out.append(('kink', f'a {corner:.0f}° turn that is not in the original', at))
        if tb[0] - ta[0] > cfg['max_wiggle']:
            out.append(('wiggle', f'{tb[0] - ta[0]:.0f}° more total turning than the original', None))
    return out


def collisions(font, name, loc, rings):
    """Area where contours run into each other here but not in the font's default drawing."""
    now = G.overlaps(rings)
    if not now:
        return 0.0
    k = (id(font), name)
    if k not in W.by_design:
        raw = font.at(DEFAULT).outline(name)
        W.by_design[k] = set(G.overlaps([G.flatten(c) for c in raw]))
        font.at(loc)
    return round(sum(a for pair, a in now.items() if pair not in W.by_design[k]), 1)


def pixels(name, loc):
    return {size: pixel_difference(W.ref.bitmap(name, loc, size), W.cand.bitmap(name, loc, size)) for size in W.cfg['sizes']}


def measure(job):
    """One position. job = (location, glyph names, master index or None, render?, {glyph: supports}, defective glyphs)."""
    loc, names, master, render, supports, defective = job
    cfg = W.cfg
    limit = cfg['max_dev']
    W.ref.at(loc)
    W.cand.at(loc)
    W.src.want([n for n in names if W.src.covers(n)], loc)
    rows = []
    for name in names:
        ref_raw, cand_raw = W.ref.at(loc).outline(name), W.cand.at(loc).outline(name)
        adv_ref, adv_cand = W.ref.advance(name), W.cand.advance(name)
        same = cfg['shortcut'] and len(ref_raw) == len(cand_raw) and all(np.array_equal(x, y) for x, y in zip(ref_raw, cand_raw))
        row = dict(name=name, d=0.0, at=(0.0, 0.0), adv_ref=adv_ref, adv_cand=adv_cand, issues=[], px=None)
        ref = [G.flatten(c) for c in ref_raw]
        cand = ref if same else [G.flatten(c) for c in cand_raw]
        if not same:
            row['d'], row['at'] = close(ref, cand, limit)
            row['issues'] = integrity(ref, cand, cfg, row['d'])
        if len(ref) > 1 or len(cand) > 1:
            row['hit_ref'] = collisions(W.ref, name, loc, ref)
            row['hit_cand'] = row['hit_ref'] if same else collisions(W.cand, name, loc, cand)
        if W.src.covers(name):
            against_drawing(row, name, loc, master, ref, cand, same, supports.get(name), name in defective)
        if name in cfg['redrawn'] and not same and in_region(loc, cfg['redrawn'][name]):
            redraw_facts(row, name, loc, ref, cand)
        if render and (not same or cfg['render_all']):
            row['px'] = pixels(name, loc)
        rows.append(row)
    return rows


def against_drawing(row, name, loc, master, ref, cand, same, support, defective):
    cfg = W.cfg
    limit = cfg['max_dev']
    direct, adv = W.direct(name, loc)
    row['adv_dir'] = adv
    row['d_rd'] = close(ref, direct, limit)[0]
    row['d_cd'] = row['d_rd'] if same else close(cand, direct, limit)[0]
    changed = row['d'] > limit or abs(row['adv_cand'] - row['adv_ref']) > cfg['max_advance']
    if master is not None:
        f = facts(direct)
        row['src_topology'] = (f['outer'], len(f['holes']))
    known = name in CORRESPONDENCE and CORRESPONDENCE[name]['between'](loc)
    if changed and not same and (support or known or (master is not None and name in SUBSTITUTED)):
        row['src_issues'] = rescaled(name, ref, cand, integrity(direct, cand, cfg, row['d_cd']))
    if changed and not same and known:
        row['unexplained'], row['unexplained_at'], moved = G.unexplained(cand, ref, direct, limit, cfg['source_tol'])
        # Does the change stay in the half of the letter where the defect is?
        row['outside'] = int((~CORRESPONDENCE[name]['half'](moved[:, 1])).sum()) if len(moved) else 0
        # Where the drawing's width does not move in a straight line, no font can land on it.
        weights = W.masters.weights(loc)
        blend = sum(w * np.array(extent_x(name, MASTER_LOCS[i])) for i, w in weights.items())
        row['floor'] = float(np.abs(np.array(extent_x(name, loc)) - blend).max())
    if support and master is None:
        # How far the drawing itself is from a straight blend of its masters here: no font can do better.
        blend = sum(w * np.array(extent_x(name, MASTER_LOCS[i])) for i, w in support.items())
        row['floor'] = float(np.abs(np.array(extent_x(name, loc)) - blend).max())
        # Is the candidate exactly the blend of its own masters here? Those are judged on their own.
        row['bend'] = bend(name, loc, cand, support)
    elif changed and not same and known and master is None:
        row['bend'] = bend(name, loc, cand, W.masters.weights(loc))


def bend(name, loc, cand, weights):
    """How far the candidate here is from a straight blend of its own masters."""
    here = np.concatenate(W.cand.at(loc).outline(name)) if cand else np.zeros((0, 8))
    blend = np.zeros_like(here)
    ok = True
    for i, weight in weights.items():
        m = W.points({**MASTER_LOCS[i], 'HAND': loc['HAND'], 'slnt': loc['slnt']}, name)
        if m.shape != here.shape:
            ok = False
            break
        blend = blend + weight * m
    W.cand.at(loc)
    return float(np.abs(here - blend).max()) if ok and here.size else 0.0


def rescaled(name, ref, cand, issues):
    """A mono form at a corrected scale moves every doubled-back edge 0.88 already had,
    so for those only having more of them is new."""
    if name.endswith('.mono') and len(G.retraces(cand)) <= len(G.retraces(ref)):
        return [i for i in issues if i[0] != 'retrace']
    return issues


def redraw_facts(row, name, loc, ref, cand):
    """An approved redraw has no drawing to be compared with. What can still be held to: it has
    the parts and counters the same glyph has at normal width, and no outline runs into itself."""
    f = facts(cand)
    healthy = facts([G.flatten(c) for c in W.ref.at({**loc, 'wdth': 100}).outline(name)])
    W.ref.at(loc)
    row['structure'] = (f['outer'], len(f['holes'])), (healthy['outer'], len(healthy['holes']))
    found = [i for i in integrity(ref, cand, W.cfg, row['d']) if i[0] in ('self-crossing', 'retrace')]
    # A counter can be all but closed and still be counted. A narrow letter's counters are smaller
    # than the normal width's, but not a fifth of them, unless 0.88 already had one that small.
    now, normal, was = sorted(f['holes']), sorted(healthy['holes']), sorted(facts(ref)['holes'])
    if now and len(now) == len(normal) and normal[0] > 100 and now[0] < 0.2 * normal[0]:
        if not (len(was) == len(now) and now[0] >= 0.5 * was[0]):
            found.append(('collapsed counter', f'a counter is {100 * now[0] / normal[0]:.0f}% of its size at normal width', (0.0, 0.0)))
    row['redraw_issues'] = rescaled(name, ref, cand, found)


def extent_x(name, loc):
    """Left edge, right edge and advance of the drawing: what a width floor bends."""
    key = name, loc['wght'], loc['wdth'], loc['RNDS'], loc['XBAR']
    if key not in W.extents:
        rings, adv = W.direct(name, loc)
        x = np.concatenate([r[:, 0] for r in rings])
        W.extents[key] = float(x.min()), float(x.max()), float(adv)
    return W.extents[key]
