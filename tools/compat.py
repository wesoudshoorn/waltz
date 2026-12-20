"""Force interpolation compatibility where the boolean union will not give it.

Most glyphs come out identical in structure at every master, because the
stroking is a deterministic polyline offset (see pen.offset_polyline). A
handful do not: where two strokes cross, the union's intersection count can
shift by a point or two between weights.

For those, every master's contour is flattened and resampled at the same
normalised arc-length positions, so the masters correspond point for point.
The outline becomes a dense polygon rather than a filleted curve, which costs
a little file size on those glyphs only, and is visually indistinguishable —
the fillets are still there, just described by more, shorter segments.
"""
import math


def flatten(segs, n=8):
    pts = []
    for s in segs:
        if s[0] == "pt":
            pts.append(s[1])
        else:
            a, c1, c2, b = s[1], s[2], s[3], s[4]
            pts.append(a)
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u**3 * a[0] + 3 * u * u * t * c1[0]
                            + 3 * u * t * t * c2[0] + t**3 * b[0],
                            u**3 * a[1] + 3 * u * u * t * c1[1]
                            + 3 * u * t * t * c2[1] + t**3 * b[1]))
    out = [pts[0]]
    for q in pts[1:]:
        if math.dist(q, out[-1]) > 1e-7:
            out.append(q)
    if len(out) > 1 and math.dist(out[0], out[-1]) < 1e-7:
        out.pop()
    return out


def perimeter(pts):
    return sum(math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))


def resample(segs, n):
    """-> segs made only of 'pt' entries, exactly n of them."""
    pts = flatten(segs)
    m = len(pts)
    cum = [0.0]
    for i in range(m):
        cum.append(cum[-1] + math.dist(pts[i], pts[(i + 1) % m]))
    total = cum[-1]
    if total < 1e-9:
        return [("pt", pts[0])] * n
    out = []
    j = 0
    for k in range(n):
        target = total * k / n
        while j < m and cum[j + 1] < target:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = 0.0 if seg < 1e-12 else (target - cum[j]) / seg
        a, b = pts[j], pts[(j + 1) % m]
        out.append(("pt", (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)))
    return out


def signature(contours):
    return tuple(len(c) for c in contours)


def harmonise(per_master, step=13.0, lo=28, hi=240):
    """per_master: {location: contours}. Returns the same dict, with every
    glyph that differs in structure resampled to a common point count."""
    sigs = {loc: signature(cs) for loc, cs in per_master.items()}
    if len(set(sigs.values())) == 1:
        return per_master, False
    counts = {loc: len(cs) for loc, cs in per_master.items()}
    if len(set(counts.values())) != 1:
        return per_master, None            # contour count differs: unfixable here
    ncontours = next(iter(counts.values()))
    ns = []
    for i in range(ncontours):
        peri = max(perimeter(flatten(cs[i])) for cs in per_master.values())
        ns.append(max(lo, min(hi, int(round(peri / step)))))
    out = {}
    for loc, cs in per_master.items():
        out[loc] = [resample(cs[i], ns[i]) for i in range(ncontours)]
    return out, True
