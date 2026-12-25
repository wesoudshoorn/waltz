"""Outlines as polylines, and the measurements made on them.

A shape is a list of closed contours; each contour is an (n,2) float array.
Curves are flattened to within FLAT units, so two outlines with completely
different point structures can be compared.
"""
import ctypes, hashlib, os, subprocess, tempfile
from pathlib import Path

import numpy as np
import pathops

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / '.cache'
FLAT = 0.05      # curve flattening error, font units
STEP = 2.0       # spacing of the sample points distances are measured from
SLIVER = 20.0    # square units; smaller contours of a union are rounding noise


def _build_kernel():
    src = (HERE / 'kernel.c').read_bytes()
    out = CACHE / f'kernel-{hashlib.sha256(src).hexdigest()[:12]}.so'
    if not out.exists():
        CACHE.mkdir(exist_ok=True)
        fd, tmp = tempfile.mkstemp(suffix='.so', dir=CACHE)
        os.close(fd)
        subprocess.run(['cc', '-O2', '-ffp-contract=off', '-fPIC', '-shared', str(HERE / 'kernel.c'), '-o', tmp, '-lm'], check=True)
        os.replace(tmp, out)
    k = ctypes.CDLL(str(out))
    D = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
    B = np.ctypeslib.ndpointer(np.uint8, flags='C_CONTIGUOUS')
    I = ctypes.POINTER(ctypes.c_int)
    k.directed.argtypes = [D, ctypes.c_int, D, ctypes.c_int, I]
    k.directed.restype = ctypes.c_double
    k.crossings.argtypes = [D, ctypes.c_int, ctypes.c_double, D]
    k.crossings.restype = ctypes.c_int
    k.nearest.argtypes = [D, ctypes.c_int, D, ctypes.c_int, D]
    k.nearest.restype = None
    k.between.argtypes = [D, ctypes.c_int, D, ctypes.c_int]
    k.between.restype = ctypes.c_int
    k.simplify.argtypes = [D, ctypes.c_int, ctypes.c_int, ctypes.c_double, B]
    k.simplify.restype = None
    return k


kernel = _build_kernel()


class Pen:
    """Collects an outline as segments. Every segment is a cubic (8 numbers)."""

    def __init__(self):
        self.contours = []
        self.cur = []

    def moveTo(self, p):
        self.cur = []
        self.start = self.last = p

    def lineTo(self, p):
        # Zero-length lines are kept: the segment list must have the same shape at
        # every position of one font, so positions can be compared point by point.
        (a, b), (c, d) = self.last, p
        self.cur.append((a, b, a + (c - a) / 3, b + (d - b) / 3, a + (c - a) * 2 / 3, b + (d - b) * 2 / 3, c, d))
        self.last = p

    def _quad(self, c, p):
        (ax, ay), (cx, cy), (px, py) = self.last, c, p
        self.cur.append((ax, ay, ax + (cx - ax) * 2 / 3, ay + (cy - ay) * 2 / 3, px + (cx - px) * 2 / 3, py + (cy - py) * 2 / 3, px, py))
        self.last = p

    def qCurveTo(self, *pts):
        for i in range(len(pts) - 1):
            end = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
            self._quad(pts[i], end)

    def curveTo(self, b, c, d):
        self.cur.append((*self.last, *b, *c, *d))
        self.last = d

    def closePath(self):
        self.lineTo(self.start)
        if self.cur:
            self.contours.append(np.array(self.cur, dtype=np.float64))
        self.cur = []

    endPath = closePath


def flatten(seg):
    """Cubic segments (n,8) to the closed polyline through them, (m,2), without repeating the first point."""
    p = seg.reshape(-1, 4, 2)
    bend = np.maximum(np.hypot(*(p[:, 0] - 2 * p[:, 1] + p[:, 2]).T), np.hypot(*(p[:, 1] - 2 * p[:, 2] + p[:, 3]).T))
    n = np.maximum(1, np.ceil(np.sqrt(0.75 * bend / FLAT))).astype(np.int64)
    idx = np.repeat(np.arange(len(n)), n)
    t = ((np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / n[idx])[:, None]
    u = 1 - t
    q = p[idx]
    return u * u * u * q[:, 0] + 3 * u * u * t * q[:, 1] + 3 * u * t * t * q[:, 2] + t * t * t * q[:, 3]


def segments(rings):
    if not rings:
        return np.zeros((0, 4))
    return np.ascontiguousarray(np.concatenate([np.hstack((r, np.roll(r, -1, axis=0))) for r in rings]))


def samples(segs):
    """Every vertex, plus enough points along each segment that none is further than STEP apart."""
    d = segs[:, 2:] - segs[:, :2]
    n = np.maximum(1, np.ceil(np.hypot(d[:, 0], d[:, 1]) / STEP)).astype(np.int64)
    idx = np.repeat(np.arange(len(n)), n)
    t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / n[idx]
    return np.ascontiguousarray(segs[idx, :2] + t[:, None] * d[idx])


def area(ring):
    x, y = ring[:, 0], ring[:, 1]
    return float(x[:-1] @ y[1:] - x[1:] @ y[:-1] + x[-1] * y[0] - x[0] * y[-1]) / 2


def distance(a, b):
    """Symmetric Hausdorff distance between two sets of rings.
    Returns (units, worst point, 'a' or 'b' = which shape that point lies on)."""
    if not a and not b:
        return 0.0, (0.0, 0.0), 'a'
    if not a or not b:
        r = (a or b)[0]
        lo, hi = r.min(axis=0), r.max(axis=0)
        return float(max(hi - lo)), (float(r[0, 0]), float(r[0, 1])), 'a' if a else 'b'
    out = []
    for side, x, y in (('a', a, b), ('b', b, a)):
        pts = samples(segments(x))
        sy = segments(y)
        worst = ctypes.c_int()
        d = kernel.directed(pts, len(pts), sy, len(sy), ctypes.byref(worst))
        out.append((d, (float(pts[worst.value, 0]), float(pts[worst.value, 1])), side))
    return max(out, key=lambda z: z[0])


def inside(pt, ring):
    x, y = pt
    ax, ay = ring[:, 0], ring[:, 1]
    bx, by = np.roll(ax, -1), np.roll(ay, -1)
    cross = (ay > y) != (by > y)
    with np.errstate(divide='ignore', invalid='ignore'):
        at = ax + (y - ay) * (bx - ax) / (by - ay)
    return bool(np.count_nonzero(cross & (at > x)) % 2)


def _nested(rings):
    """The visible boundary when no contour crosses itself or another: keep each contour
    where the nonzero winding number changes between filled and empty across it."""
    areas = [area(r) for r in rings]
    boxes = [(r.min(axis=0), r.max(axis=0)) for r in rings]
    out, outer, holes = [], [], []
    for i, r in enumerate(rings):
        if abs(areas[i]) <= SLIVER:
            continue
        around = 0
        for j, q in enumerate(rings):
            if j != i and abs(areas[j]) > abs(areas[i]) and (boxes[j][0] <= boxes[i][0]).all() and (boxes[j][1] >= boxes[i][1]).all() and inside(r[0].tolist(), q):
                around += 1 if areas[j] > 0 else -1
        here = around + (1 if areas[i] > 0 else -1)
        if (around == 0) != (here == 0):
            out.append(r)
            (outer if here else holes).append(abs(areas[i]))
    return out, sorted(outer, reverse=True), sorted(holes, reverse=True)


def _crosses(rings):
    cont = [np.ascontiguousarray(r) for r in rings]
    boxes = [(r.min(axis=0), r.max(axis=0)) for r in cont]
    where = np.zeros(2)
    for i, a in enumerate(cont):
        if kernel.crossings(a, len(a), 0.0, where):
            return True
        for j in range(i + 1, len(cont)):
            if (boxes[i][0] <= boxes[j][1]).all() and (boxes[j][0] <= boxes[i][1]).all() and kernel.between(a, len(a), cont[j], len(cont[j])):
                return True
    return False


_seen = {}


def _note(grid):
    CACHE.mkdir(exist_ok=True)
    with open(CACHE / 'union-retries.log', 'a') as f:
        f.write(f'{grid}\n')


def visible(rings):
    """What a reader sees: the nonzero-winding union, as (rings, outer areas, hole areas)."""
    if not rings:
        return [], [], []
    known = _seen.get(id(rings))
    if known is not None and known[0] is rings:
        return known[1]
    out = _union(rings) if _crosses(rings) else _nested(rings)
    if len(_seen) > 8:
        _seen.clear()
    _seen[id(rings)] = rings, out
    return out


def _merge(rings):
    """One attempt at the union. None when the library gives up."""
    path = pathops.Path()
    path.fillType = pathops.FillType.WINDING
    for r in rings:
        path.moveTo(float(r[0, 0]), float(r[0, 1]))
        for x, y in r[1:].tolist():
            path.lineTo(x, y)
        path.close()
    try:
        path.simplify(fix_winding=True)
    except pathops.PathOpsError:
        return None
    out = []
    for contour in path.contours:
        pts = [p for _, points in contour.segments for p in points]
        if len(pts) > 2:
            out.append(np.array(pts, dtype=np.float64))
    return out


def filled_lengths(rings, ys):
    """Inked length along each horizontal line in ys, nonzero winding."""
    if not rings:
        return np.zeros(len(ys))
    s = segments(rings)
    ax, ay, bx, by = s.T
    li, si = np.nonzero((ay[None, :] <= ys[:, None]) != (by[None, :] <= ys[:, None]))
    x = ax[si] + (ys[li] - ay[si]) * (bx[si] - ax[si]) / (by[si] - ay[si])
    order = np.lexsort((x, li))
    li, si, x = li[order], si[order], x[order]
    # Closed contours cross every line a net zero times, so one running sum serves all lines.
    wind = np.cumsum(np.where(by[si] > ay[si], 1, -1))
    return np.bincount(li[:-1], weights=np.where(wind[:-1] != 0, np.diff(x), 0.0), minlength=len(ys))


def same_ink(a, b, lines=211, units=2.0):
    """Do two sets of rings ink the same places? Checked along horizontal lines."""
    pts = np.concatenate(a)
    lo, hi = float(pts[:, 1].min()), float(pts[:, 1].max())
    ys = lo + (hi - lo) * (np.arange(lines) + 0.4871) / lines
    return int(np.count_nonzero(np.abs(filled_lengths(a, ys) - filled_lengths(b, ys)) > units)) < 2


def _union(rings):
    # The library can silently drop large parts of a shape with a tiny self-crossing,
    # so every result is checked against the input and retried on a coarser grid.
    for grid in (0, 16, 64, 4, 1):
        out = _merge([np.round(r * grid) / grid for r in rings] if grid else rings)
        if out is not None and same_ink(rings, out):
            break
    else:
        grid, out = None, list(rings)
    if grid != 0:
        _note(grid)
    out = [r for r in out if abs(area(r)) > SLIVER]
    outer, holes = [], []
    for i, r in enumerate(out):
        probe = ((r[0] + r[1]) / 2).tolist()
        d = r[1] - r[0]
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1) * 0.01
        probe = probe + n if inside(probe + n, r) else probe - n
        depth = sum(1 for j, q in enumerate(out) if j != i and abs(area(q)) > abs(area(r)) and inside(probe, q))
        (holes if depth % 2 else outer).append(abs(area(r)))
    return out, sorted(outer, reverse=True), sorted(holes, reverse=True)


def self_crossings(ring, minloop=1.5):
    where = np.zeros(2)
    ring = np.ascontiguousarray(ring)
    n = kernel.crossings(ring, len(ring), minloop, where)
    return n, (float(where[0]), float(where[1]))


def simplified(ring, eps=1.0):
    if len(ring) < 4:
        return ring
    closed = np.ascontiguousarray(np.vstack((ring, ring[:1])))
    far = int(np.argmax(np.sum((ring - ring[0]) ** 2, axis=1)))
    keep = np.zeros(len(closed), dtype=np.uint8)
    keep[[0, far, len(closed) - 1]] = 1
    kernel.simplify(closed, 0, far, eps, keep)
    kernel.simplify(closed, far, len(closed) - 1, eps, keep)
    return closed[:-1][keep[:-1].astype(bool)]


def turning(rings):
    """(total absolute turn in degrees, vertices, signed turn at each vertex)."""
    pts, turns = [], []
    for r in rings:
        s = simplified(r)
        if len(s) < 3:
            continue
        a = s - np.roll(s, 1, axis=0)
        b = np.roll(s, -1, axis=0) - s
        t = np.degrees(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(axis=1)))
        pts.append(s)
        turns.append(t)
    if not pts:
        return 0.0, np.zeros((0, 2)), np.zeros(0)
    pts, turns = np.vstack(pts), np.concatenate(turns)
    return float(np.abs(turns).sum()), pts, turns


def bends(rings, step=1.0, window=5):
    """(points, signed turn): how far each outline turns within a few units of each point.
    A corner turns a lot over that short stretch; a curve, however it is stored, does not."""
    pts, turns = [], []
    for r in rings:
        if len(r) < 3:
            continue
        loop = np.vstack([r, r[:1]])
        length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(loop, axis=0).T))])
        if length[-1] < 4 * window * step:
            continue
        at = np.arange(0, length[-1], step)
        p = np.column_stack([np.interp(at, length, loop[:, 0]), np.interp(at, length, loop[:, 1])])
        a = p - np.roll(p, window, axis=0)
        b = np.roll(p, -window, axis=0) - p
        pts.append(p)
        turns.append(np.degrees(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(axis=1))))
    if not pts:
        return np.zeros((0, 2)), np.zeros(0)
    return np.vstack(pts), np.concatenate(turns)


def new_corner(ref, cand, limit, near=12.0):
    """The sharpest corner the candidate has and the reference has nothing like nearby: (degrees, where)."""
    rp, rt = bends(ref)
    cp, ct = bends(cand)
    worst, at = 0.0, (0.0, 0.0)
    for i in np.nonzero(np.abs(ct) >= limit)[0]:
        close = ((rp - cp[i]) ** 2).sum(axis=1) <= near * near
        had = max(0.0, float((rt[close] * np.sign(ct[i])).max())) if close.any() else 0.0
        extra = abs(float(ct[i])) - had
        if extra > worst:
            worst, at = extra, (float(cp[i, 0]), float(cp[i, 1]))
    return worst, at


def retraces(rings, leg=0.15):
    """Places where an outline runs forward and straight back over itself: zero-area spurs
    that no area, distance or crossing test sees."""
    out = []
    for r in rings:
        e = np.roll(r, -1, axis=0) - r
        keep = np.hypot(e[:, 0], e[:, 1]) > 0.02
        p = r[keep]
        if len(p) < 3:
            continue
        e = np.roll(p, -1, axis=0) - p
        n = np.hypot(e[:, 0], e[:, 1])
        u = e / n[:, None]
        back = ((u * np.roll(u, -1, axis=0)).sum(axis=1) < -0.94) & (np.minimum(n, np.roll(n, -1)) >= leg)
        out += [(float(x), float(y)) for x, y in p[(np.nonzero(back)[0] + 1) % len(p)]]
    return out


def arc_fit(ring_pts, centre, span=60.0):
    """Is the outline around `centre` a faceted arc? Fits a circle to the vertices of one ring
    within `span` units. Returns (cx, cy, radius, rms) or None."""
    near = ring_pts[((ring_pts - centre) ** 2).sum(axis=1) <= span * span]
    if len(near) < 4:
        return None
    x, y = near[:, 0] - centre[0], near[:, 1] - centre[1]
    a = np.column_stack((2 * x, 2 * y, np.ones(len(x))))
    sol, _, rank, _ = np.linalg.lstsq(a, x * x + y * y, rcond=None)
    if rank < 3:
        return None
    cx, cy, k = sol
    radius = float(np.sqrt(max(0.0, k + cx * cx + cy * cy)))
    rms = float(np.sqrt(np.mean((np.hypot(x - cx, y - cy) - radius) ** 2)))
    return float(cx + centre[0]), float(cy + centre[1]), radius, rms


def _path(ring):
    path = pathops.Path()
    path.fillType = pathops.FillType.WINDING
    path.moveTo(float(ring[0, 0]), float(ring[0, 1]))
    for x, y in ring[1:].tolist():
        path.lineTo(x, y)
    path.close()
    return path


def overlaps(rings):
    """{(i, j): area} for pairs of contours that partly cover each other. A counter
    wholly inside its bowl is not one: their edges never cross."""
    out = {}
    boxes = [(r.min(axis=0), r.max(axis=0)) if len(r) > 2 else None for r in rings]
    for i in range(len(rings)):
        for j in range(i + 1, len(rings)):
            a, b = boxes[i], boxes[j]
            if a is None or b is None or (a[0] >= b[1]).any() or (b[0] >= a[1]).any():
                continue
            x, y = np.ascontiguousarray(rings[i]), np.ascontiguousarray(rings[j])
            if not kernel.between(x, len(x), y, len(y)):
                continue
            try:
                both = pathops.op(_path(x), _path(y), pathops.PathOp.INTERSECTION)
                area_ = sum(abs(area(np.array([p for _, pts in c.segments for p in pts], dtype=np.float64))) for c in both.contours if len(list(c.segments)) > 2)
            except pathops.PathOpsError:
                continue
            if area_ > 8:
                out[i, j] = area_
    return out


def nearest(points, rings):
    out = np.zeros(len(points))
    segs = segments(rings)
    if len(points) and len(segs):
        kernel.nearest(points, len(points), segs, len(segs), out)
    else:
        out[:] = np.inf
    return out


def unexplained(cand, ref, drawing, limit, allowed):
    """What a claimed correction must answer for. Every part of the candidate that moved away
    from 0.88 has to land on the drawing, and nothing 0.88 had right may be lost.
    Returns (worst distance beyond what is explained, the point, points that moved)."""
    a, b, d = visible(cand)[0], visible(ref)[0], visible(drawing)[0]
    pc = samples(segments(a))
    moved = pc[nearest(pc, b) > limit]
    worst, at = 0.0, (0.0, 0.0)
    if len(moved):
        miss = nearest(moved, d)
        i = int(np.argmax(miss))
        if miss[i] > allowed:
            worst, at = float(miss[i]), (float(moved[i, 0]), float(moved[i, 1]))
    pr = samples(segments(b))
    gone = pr[nearest(pr, a) > limit]
    if len(gone):
        right = gone[nearest(gone, d) <= limit]
        if len(right):
            lost = nearest(right, a)
            i = int(np.argmax(lost))
            if lost[i] > worst:
                worst, at = float(lost[i]), (float(right[i, 0]), float(right[i, 1]))
    changed = np.vstack((moved, gone)) if len(moved) or len(gone) else np.zeros((0, 2))
    return worst, at, changed



def aligned(old, new, drawn, off=4.0, on=2.5):
    """The drawing, read from the letter's own edges.

    Both fonts sometimes put an outer edge somewhere else than the drawing does, and agree with each
    other about it. Absolute distances then blame whichever font moved its features with the edge and
    clear the one that left them behind. Where that happens, the drawing beyond a split is moved to
    the fonts' edge. The split is where the geometry the two fonts share fits best; among equal fits,
    as much as possible travels with the edge. Returns (drawing, (left shift, right shift))."""
    if not (old and new and drawn):
        return drawn, (0.0, 0.0)
    ends = [np.concatenate(r)[:, 0] for r in (old, new, drawn)]
    shifts = []
    for pick in (np.min, np.max):
        a, b = (float(pick(e) - pick(ends[2])) for e in ends[:2])
        shifts.append((a + b) / 2 if min(abs(a), abs(b)) > off and abs(a - b) <= off else 0.0)
    if not any(shifts):
        return drawn, (0.0, 0.0)
    pts = samples(segments(visible(new)[0]))
    pts = np.ascontiguousarray(pts[nearest(pts, visible(old)[0]) <= on])
    applied = [0.0, 0.0]
    for side, shift in enumerate(shifts):
        if not shift or not len(pts):
            continue

        def moved(cut):
            out = []
            for r in drawn:
                r = r.copy()
                r[(r[:, 0] > cut) if side else (r[:, 0] < cut), 0] += shift
                out.append(r)
            return out

        # Each shared point fits the drawing where it was, or where it was moved to. A cut scores the
        # points on its far side by the first and on its near side by the second.
        every = np.inf if side == 0 else -np.inf
        plain, carried = nearest(pts, drawn) <= on, nearest(pts, moved(every)) <= on
        x = np.concatenate(drawn)[:, 0]
        cuts = np.linspace(x.min() - 1, x.max() + 1, 65)
        order = np.argsort(pts[:, 0])
        below = np.searchsorted(pts[order, 0], cuts)
        first, second = (plain, carried) if side else (carried, plain)
        a = np.r_[0, np.cumsum(first[order])]
        b = np.r_[0, np.cumsum(second[order])]
        score = a[below] + b[-1] - b[below]
        # Ties go to the cut that moves the most with this edge.
        best = int(score.argmax()) if side else len(cuts) - 1 - int(score[::-1].argmax())
        if score[best] > plain.sum():
            drawn, applied[side] = moved(cuts[best]), shift
    return drawn, (round(applied[0], 1), round(applied[1], 1))
