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


def union(polys):
    """Boolean union of polygons -> list of contours (lists of points)."""
    b = OpBuilder(fix_winding=True, keep_starting_points=False)
    for poly in polys:
        if poly:
            b.add(to_path([poly]), PathOp.UNION)
    res = b.resolve()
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
        i = min(range(len(c)), key=lambda j: (round(c[j][1], 3), round(c[j][0], 3)))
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
        # a shallow corner needs less tangent length than a right angle
        t = r * math.tan(min(abs(turn), math.pi * 0.98) / 2) / math.tan(math.pi / 4)
        t = max(0.0, min(t, l0 * max_frac, l1 * max_frac))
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
# the one entry point
# --------------------------------------------------------------------------
def cut(paths, w, p, discs=True, caps=(), extra=()):
    """Run a cutter of width `w` along each centreline in `paths`.

    paths  list of polylines [[(x,y), ...], ...]
    extra  extra solid polygons to union in (dots, bars already in outline form)
    caps   indices of paths whose ENDPOINTS also get a disc (fully round caps)
    """
    polys = list(extra)
    for pi, path in enumerate(paths):
        for i in range(len(path) - 1):
            r = seg_rect(path[i], path[i + 1], w)
            if r:
                polys.append(r)
        closed = len(path) > 2 and math.dist(path[0], path[-1]) < 1e-6
        joints = list(range(1, len(path) - 1)) + ([0] if closed else [])
        if discs:
            for j in joints:
                a = path[j - 1] if j > 0 else path[-2]
                b = path[j + 1] if j + 1 < len(path) else path[1]
                q = joint(a, path[j], b, w)
                if q:
                    polys.append(q)
        if pi in caps:
            polys.append(disc(path[0], w / 2.0, 16))
            polys.append(disc(path[-1], w / 2.0, 16))
    contours = union(polys)
    contours = [simplify(c) for c in contours]
    contours = [c for c in contours if len(c) >= 3]
    contours = canonicalise(contours)
    return [fillet(c, p.join_radius, p.term_radius) for c in contours]
