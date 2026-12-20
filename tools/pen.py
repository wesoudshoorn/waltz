"""Cutter paths -> outlines.

Every glyph in this font is defined as a set of **centrelines** — the path a
milling cutter would take across the face of a rolling-mill roll. That is not a
metaphor for the drawing method, it is literally how the artefact was made, and
it is why the whole alphabet comes out consistent.

Pipeline, per glyph, per master:

    centrelines
      -> one rectangle per segment, one disc per interior joint   (polygons)
      -> boolean union                                            (one polygon)
      -> canonicalise contour order and start point
      -> simplify collinear runs
      -> fillet every corner

The fillet pass is the identity. Corner radius is chosen by **convexity**:

    concave corner  (an internal angle)  -> join_radius
    convex corner   (an outer angle)     -> term_radius

A sharp internal corner in a hardened roll is a stress riser: it cracks the
roll and traps scale. So the toolmaker could not cut one, and neither do we.
`join_radius` is never zero at any point on the CAST axis.

Interpolation compatibility is by construction: every corner emits exactly four
points (two on-curve, two off-curve) whatever its radius, including radius zero.
Point counts therefore depend only on topology, never on axis position, so the
masters interpolate without a remove-overlap step to break them.
"""
import math

from pathops import Path, OpBuilder, PathOp

K = 0.5522847498307933          # circle-from-cubic constant


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def seg_rect(a, b, w):
    """The rectangle swept by a cutter of width w running from a to b."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-9:
        return None
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    return [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
            (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]


def disc(c, r, n=16):
    cx, cy = c
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def joint(a, v, b, w, limit=2.6):
    """Fill the wedge a cutter leaves on the outside of a change of direction.

    A disc here would bulge past the letter's silhouette — very visible at the
    apex of A and at K's junction. A mitre is what the two cuts actually leave,
    so that is what we fill, clamped to `limit` so acute joins do not spike.
    Beyond the limit we fall back to a bevel, and the fillet pass rounds it.
    """
    d0 = (v[0] - a[0], v[1] - a[1])
    d1 = (b[0] - v[0], b[1] - v[1])
    l0, l1 = math.hypot(*d0), math.hypot(*d1)
    if l0 < 1e-9 or l1 < 1e-9:
        return None
    d0 = (d0[0] / l0, d0[1] / l0)
    d1 = (d1[0] / l1, d1[1] / l1)
    cross = d0[0] * d1[1] - d0[1] * d1[0]
    if abs(cross) < 1e-6:
        return None
    sgn = -1.0 if cross > 0 else 1.0            # outer side of the turn
    n0 = (-d0[1] * sgn * w / 2, d0[0] * sgn * w / 2)
    n1 = (-d1[1] * sgn * w / 2, d1[0] * sgn * w / 2)
    p0 = (v[0] + n0[0], v[1] + n0[1])
    p1 = (v[0] + n1[0], v[1] + n1[1])
    bis = (n0[0] + n1[0], n0[1] + n1[1])
    bl = math.hypot(*bis)
    if bl < 1e-9:
        return [v, p0, p1]
    cosh_ = bl / w                               # = cos(half turn angle)
    ml = (w / 2) / max(cosh_, 1e-6)
    if ml > limit * (w / 2):
        return [v, p0, p1]                       # bevel
    m = (v[0] + bis[0] / bl * ml, v[1] + bis[1] / bl * ml)
    return [v, p0, m, p1]


def to_path(polys):
    p = Path()
    pen = p.getPen()
    for poly in polys:
        if not poly:
            continue
        pen.moveTo(poly[0])
        for pt in poly[1:]:
            pen.lineTo(pt)
        pen.closePath()
    return p


def union(shapes):
    """Boolean union of shapes -> list of contours (lists of points).

    A shape is a list of contours: a closed stroke contributes an outer ring
    AND an inner ring, and they have to go into the same Path or the union
    fills the counter.

    Every contour is wound so that solid is counter-clockwise and a counter is
    clockwise, then the whole lot goes into ONE path and is resolved by the
    non-zero fill rule. That is the union, and it is why we do not use
    skia-pathops' OpBuilder: with fix_winding it silently dropped the counter
    of a correctly wound donut at isolated axis locations (q.sc at
    wght 400 / CAST 100 / wdth 100 kept the outline and lost the hole), which
    broke interpolation compatibility for that one master. Path.simplify() on a
    single combined path is deterministic and gave the same answer everywhere.
    """
    allc = []
    for shape in shapes:
        cs = [c for c in shape if c and len(c) >= 3]
        if not cs:
            continue
        if len(cs) > 1:
            cs = sorted(cs, key=lambda c: -abs(area(c)))
            fixed = [cs[0] if area(cs[0]) > 0 else cs[0][::-1]]
            for c in cs[1:]:
                fixed.append(c if area(c) < 0 else c[::-1])
            cs = fixed
        else:
            cs = [cs[0] if area(cs[0]) > 0 else cs[0][::-1]]
        allc.extend(cs)
    if not allc:
        return []
    res = to_path(allc)
    res.simplify(fix_winding=True, keep_starting_points=False)
    out, cur = [], None
    for verb, pts in res.segments:
        if verb == "moveTo":
            cur = [pts[0]]
        elif verb == "lineTo":
            cur.append(pts[0])
        elif verb in ("curveTo", "qCurveTo"):
            cur.append(pts[-1])          # inputs were polygons; should not occur
        elif verb == "closePath":
            if cur and len(cur) >= 3:
                if _close(cur[0], cur[-1]):
                    cur = cur[:-1]
                out.append(cur)
            cur = None
    return out


def _close(a, b, eps=1e-6):
    return abs(a[0] - b[0]) < eps and abs(a[1] - b[1]) < eps


# --------------------------------------------------------------------------
# cleaning
# --------------------------------------------------------------------------
def area(c):
    a = 0.0
    for i in range(len(c)):
        x0, y0 = c[i]
        x1, y1 = c[(i + 1) % len(c)]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def contains(c, pt):
    x, y = pt
    inside = False
    n = len(c)
    for i in range(n):
        x0, y0 = c[i]
        x1, y1 = c[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xx = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if xx > x:
                inside = not inside
    return inside


def simplify(c, tol=0.08, minlen=0.35):
    """Drop points that sit on (or almost on) the line between their neighbours,
    and points that duplicate their neighbour."""
    out = list(c)
    changed = True
    while changed and len(out) > 3:
        changed = False
        res = []
        n = len(out)
        for i in range(n):
            p0, p1, p2 = out[i - 1], out[i], out[(i + 1) % n]
            if math.dist(p0, p1) < minlen:
                changed = True
                continue
            ax, ay = p1[0] - p0[0], p1[1] - p0[1]
            bx, by = p2[0] - p1[0], p2[1] - p1[1]
            la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            if la < 1e-9 or lb < 1e-9:
                changed = True
                continue
            cross = abs(ax * by - ay * bx) / max(la, lb)
            if cross < tol:
                changed = True
                continue
            res.append(p1)
        if changed:
            out = res
    return out


def canonicalise(contours):
    """Fix winding and give every contour a deterministic start point, so the
    masters correspond point-for-point."""
    out = []
    for c in contours:
        depth = sum(1 for o in contours if o is not c and contains(o, c[0]))
        want_ccw = depth % 2 == 0           # outer contours counter-clockwise
        if (area(c) > 0) != want_ccw:
            c = c[::-1]
        # Start at the point NEAREST the contour's own bottom-left bbox corner,
        # not at the lowest-then-leftmost point. "Lowest, then leftmost" has
        # exact ties along a flat bottom edge, and the tie broke differently at
        # different CAST values — bracketleft's start jumped from the left end
        # of its bottom edge to the right end at CAST 100, which scrambles the
        # point correspondence and makes the glyph interpolate through a
        # distorted intermediate. Distance to a corner has no such tie.
        x0 = min(p[0] for p in c)
        y0 = min(p[1] for p in c)
        d = [math.hypot(p[0] - x0, p[1] - y0) for p in c]
        per = sum(math.dist(c[k], c[k - 1]) for k in range(len(c)))
        # Candidates are everything within a hair of the closest. The plus sign
        # needs this: its bbox corner sits in empty space, and the two corners
        # competing to be "nearest" differ by only half a stroke, so the winner
        # flipped between masters. Inside the band, decide by position — that
        # is a tie-break, not a search, so it cannot flip.
        band = min(d) + 0.03 * per
        cand = [j for j in range(len(c)) if d[j] <= band]
        i = min(cand, key=lambda j: (round(c[j][1], 0), round(c[j][0], 0), j))
        c = c[i:] + c[:i]
        out.append(c)
    out.sort(key=lambda c: (round(min(p[1] for p in c), 2),
                            round(min(p[0] for p in c), 2),
                            -len(c)))
    return out


# --------------------------------------------------------------------------
# the fillet
# --------------------------------------------------------------------------
def fillet(c, r_concave, r_convex, max_frac=0.48):
    """Round every corner. Always emits 4 points per corner, so the point count
    depends on topology alone and the masters stay interpolation-compatible.

    The contour is assumed counter-clockwise for outer, clockwise for holes;
    `area` tells us which, and that sets the sign convention for convexity.
    """
    n = len(c)
    if n < 3:
        return []
    sign = 1.0 if area(c) > 0 else -1.0
    segs = []
    for i in range(n):
        p0, p1, p2 = c[i - 1], c[i], c[(i + 1) % n]
        v0 = (p1[0] - p0[0], p1[1] - p0[1])
        v1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0, l1 = math.hypot(*v0), math.hypot(*v1)
        if l0 < 1e-9 or l1 < 1e-9:
            continue
        d0 = (v0[0] / l0, v0[1] / l0)
        d1 = (v1[0] / l1, v1[1] / l1)
        cross = (d0[0] * d1[1] - d0[1] * d1[0]) * sign
        dot = d0[0] * d1[0] + d0[1] * d1[1]
        turn = math.atan2(cross, dot)
        if abs(turn) < 1e-4:
            segs.append(("pt", p1))
            continue
        # cross > 0 means turning left on a CCW outer contour = a convex corner
        r = r_convex if cross > 0 else r_concave
        # Only round what is actually a corner. A curve in this alphabet is a
        # polyline approximating an arc, so most vertices turn by a few degrees
        # — rounding those as if they were corners scallops every curve and
        # gives the 8 a cloud-like silhouette. Fade the radius in between 12°
        # and 52°, so arc vertices get nothing and a real corner gets all of it.
        sharp = (abs(turn) - 0.21) / (0.91 - 0.21)
        r *= max(0.0, min(1.0, sharp))
        # a shallow corner needs less tangent length than a right angle
        t = r * math.tan(min(abs(turn), math.pi * 0.98) / 2) / math.tan(math.pi / 4)
        t = max(0.25, min(t, l0 * max_frac, l1 * max_frac))
        a = (p1[0] - d0[0] * t, p1[1] - d0[1] * t)
        b = (p1[0] + d1[0] * t, p1[1] + d1[1] * t)
        k = K * t
        c1 = (a[0] + d0[0] * k, a[1] + d0[1] * k)
        c2 = (b[0] - d1[0] * k, b[1] - d1[1] * k)
        segs.append(("fillet", a, c1, c2, b))
    return segs


def draw(segs, pen):
    """Emit a filleted contour into a segment pen (cubic)."""
    if not segs:
        return
    first = segs[0]
    pen.moveTo(first[1])
    prev_end = first[1] if first[0] == "pt" else first[4]
    if first[0] == "fillet":
        pen.curveTo(first[2], first[3], first[4])
    for s in segs[1:]:
        if s[0] == "pt":
            pen.lineTo(s[1])
            prev_end = s[1]
        else:
            pen.lineTo(s[1])
            pen.curveTo(s[2], s[3], s[4])
            prev_end = s[4]
    pen.closePath()


# --------------------------------------------------------------------------
# deterministic stroking
# --------------------------------------------------------------------------
def offset_polyline(path, w, closed=False, mitre_limit=2.4):
    """Offset a centreline to a closed polygon with a FIXED vertex count.

    Per-segment rectangles unioned together give pathops a different number of
    intersections at different weights, which breaks interpolation. Offsetting
    the whole polyline at once gives exactly one vertex per side per input
    vertex, every time, so the masters correspond.

    Mitres are clamped in LENGTH rather than switched to a bevel, because a
    bevel would change the vertex count. A clamped mitre also happens to be
    what a cutter leaves at an acute join.
    """
    n = len(path)
    if closed and math.dist(path[0], path[-1]) < 1e-9:
        pts = path[:-1]
    else:
        pts = list(path)
    m = len(pts)
    if m < 2:
        return None
    h = w / 2.0

    def seg_dir(i, j):
        dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        L = math.hypot(dx, dy)
        return (dx / L, dy / L) if L > 1e-12 else (1.0, 0.0)

    def side(sgn):
        out = []
        for i in range(m):
            has_prev = closed or i > 0
            has_next = closed or i < m - 1
            d_in = seg_dir((i - 1) % m, i) if has_prev else None
            d_out = seg_dir(i, (i + 1) % m) if has_next else None
            if d_in is None:
                d = d_out
                out.append((pts[i][0] - d[1] * h * sgn, pts[i][1] + d[0] * h * sgn))
                continue
            if d_out is None:
                d = d_in
                out.append((pts[i][0] - d[1] * h * sgn, pts[i][1] + d[0] * h * sgn))
                continue
            n_in = (-d_in[1] * sgn, d_in[0] * sgn)
            n_out = (-d_out[1] * sgn, d_out[0] * sgn)
            bis = (n_in[0] + n_out[0], n_in[1] + n_out[1])
            bl = math.hypot(*bis)
            if bl < 1e-9:                      # 180 degree reversal
                out.append((pts[i][0] + n_in[0] * h, pts[i][1] + n_in[1] * h))
                continue
            bis = (bis[0] / bl, bis[1] / bl)
            cos_half = bl / 2.0
            L = h / max(cos_half, 1e-6)
            # Clamp the mitre by the mitre limit ONLY. Clamping it by the
            # adjacent segment lengths as well looks prudent and is actually
            # catastrophic: a curve here is a polyline of short chords, so the
            # clamp pulled every arc vertex in to a fraction of half the
            # stroke while the long straight runs kept their full offset. The
            # ring came out thin along its curves with a tab sticking out at
            # the middle of each straight side. Raising the arc resolution
            # made it worse, because the chords got shorter.
            L = min(L, mitre_limit * h)
            out.append((pts[i][0] + bis[0] * L, pts[i][1] + bis[1] * L))
        return out

    left = side(+1)
    right = side(-1)
    if closed:
        return [left, right[::-1]]             # outer ring + inner ring
    return [left + right[::-1]]


# --------------------------------------------------------------------------
# cutting a diagonal off square
# --------------------------------------------------------------------------
def half_plane(c, y, keep_above):
    """Sutherland-Hodgman: the part of polygon `c` on one side of a level.

    Why this exists. A cutter leaves a BUTT cap, square to the stroke, so a
    diagonal drawn down to the baseline ends on a slant. The castings do not:
    "the feet are cut square to the baseline, not square to the diagonal."
    Plate 03 shows it on the A and the K. So each such diagonal is drawn PAST
    the line it ends on and the whole glyph is then clipped back to the line,
    which squares the foot off horizontally.

    Done on the polygon rather than with a boolean op on purpose. The clip is
    exact for straight edges, deterministic, and adds the same two points per
    crossing at every master, so it cannot move a glyph's contour or point
    count off the other 26 masters' and break interpolation.

    Each foot crosses the level twice and those two crossings are adjacent in
    contour order, so the segment the clip inserts between them runs across
    that one foot -- not between two feet, which is the usual way this
    algorithm goes wrong on a concave shape.
    """
    def inside(pt):
        return pt[1] >= y if keep_above else pt[1] <= y

    out = []
    for i in range(len(c)):
        a, b = c[i - 1], c[i]
        ia, ib = inside(a), inside(b)
        if ia != ib and abs(b[1] - a[1]) > 1e-12:
            t = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * t, y))
        if ib:
            out.append(b)
    return out


# --------------------------------------------------------------------------
# the one entry point
# --------------------------------------------------------------------------
def cut(paths, w, p, discs=True, caps=(), extra=(), clip=None):
    """Run a cutter of width `w` along each centreline in `paths`.

    paths  list of polylines [[(x,y), ...], ...]. An entry may instead be a
           `(polyline, width)` pair, for the marks that genuinely carry more
           than one cutter in a single glyph. That is not a style flourish:
           the castings show three distinct weights cut in separate passes --
           the mill name heaviest, codes and digits at 0.6-0.8, and the
           works-number frame, month dots and arrow shaft at 0.3-0.5.
    extra  extra solid polygons to union in (dots, bars already in outline form)
    caps   indices of paths whose ENDPOINTS also get a disc (fully round caps)
    clip   (lo, hi) levels to cut the glyph square against; either may be None.
           See half_plane -- this is what gives the A and the K flat feet.
    """
    shapes = [[e] for e in extra]
    for path in paths:
        if path and isinstance(path[-1], (int, float)):
            path, pw = path[0], path[1]
        else:
            pw = w
        closed = len(path) > 2 and math.dist(path[0], path[-1]) < 1e-6
        rings = offset_polyline(path, pw, closed=closed)
        if rings:
            shapes.append(rings)
    if len(shapes) == 1:
        # a single stroke needs no union at all: fully deterministic
        contours = list(shapes[0])
    else:
        contours = union(shapes)
        contours = [simplify(c) for c in contours]
    if clip:
        lo, hi = clip
        if lo is not None:
            contours = [half_plane(c, lo, True) for c in contours]
        if hi is not None:
            contours = [half_plane(c, hi, False) for c in contours]
        # The clip leaves collinear runs along the level it cut; simplify
        # folds them away so the fillet pass sees one corner, not three.
        contours = [simplify(c) for c in contours if len(c) >= 3]
    contours = [c for c in contours if len(c) >= 3]
    contours = canonicalise(contours)
    return [fillet(c, p.join_radius, p.term_radius) for c in contours]
