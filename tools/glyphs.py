"""The alphabet, written as cutter paths.

Each builder returns `(paths, extra, width)`:
    paths  centrelines the cutter follows
    extra  solid polygons that are not strokes (the square dot)
    width  black width in units

Every "curve" here is a straight run plus a corner radius, because that is all a
milling cutter in a hardened roll can make. `smooth()` is the whole vocabulary:
give it a polyline and a radius per corner and it hands back the cutter path.

Direct evidence covers A B C D E G H I J K L N O P R S T U Z Ł Ó Ö Ü,
0 1 2 3 4 5 7 8 9, `.` `%` `×` and the framed works number — from the beam plus
the twelve reference castings, 1900 to 1958.

No evidence for F M Q V W X Y and 6. Those are extrapolated by the rules in
README.md, and listed there by name so nobody mistakes them for findings.
"""
import math

from params import Params, W

TAU = math.pi * 2


# --------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------
def arc(cx, cy, r, a0, a1, n=12):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n),
             cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def circle(cx, cy, r, n=44):
    return [(cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n))
            for i in range(n)] + [(cx + r, cy)]


def sq(cx, cy, s):
    h = s / 2
    return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]


def smooth(pts, radii, n=11):
    """Replace each interior corner with a tangent circular arc.

    pts    polyline vertices
    radii  one radius per vertex; ends are ignored, 0 leaves the corner alone
           (the global fillet pass will still soften it)
    """
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        r = radii[i] if i < len(radii) else 0.0
        v0 = (p0[0] - p1[0], p0[1] - p1[1])
        v1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0, l1 = math.hypot(*v0), math.hypot(*v1)
        if r <= 0 or l0 < 1e-6 or l1 < 1e-6:
            out.append(p1)
            continue
        d0 = (v0[0] / l0, v0[1] / l0)
        d1 = (v1[0] / l1, v1[1] / l1)
        cosang = max(-0.999999, min(0.999999, d0[0] * d1[0] + d0[1] * d1[1]))
        ang = math.acos(cosang)                 # interior angle at the corner
        if ang < 1e-3 or abs(ang - math.pi) < 1e-3:
            out.append(p1)
            continue
        t = r / math.tan(ang / 2)
        t = min(t, l0 * 0.5, l1 * 0.5)
        r_eff = t * math.tan(ang / 2)
        a = (p1[0] + d0[0] * t, p1[1] + d0[1] * t)
        b = (p1[0] + d1[0] * t, p1[1] + d1[1] * t)
        bis = (d0[0] + d1[0], d0[1] + d1[1])
        bl = math.hypot(*bis)
        if bl < 1e-9:
            out.append(p1)
            continue
        bis = (bis[0] / bl, bis[1] / bl)
        dist = r_eff / math.sin(ang / 2)
        c = (p1[0] + bis[0] * dist, p1[1] + bis[1] * dist)
        a0 = math.atan2(a[1] - c[1], a[0] - c[0])
        a1 = math.atan2(b[1] - c[1], b[0] - c[0])
        d = a1 - a0
        while d > math.pi:
            d -= TAU
        while d < -math.pi:
            d += TAU
        out += [(c[0] + r_eff * math.cos(a0 + d * k / n),
                 c[1] + r_eff * math.sin(a0 + d * k / n)) for k in range(n + 1)]
    out.append(pts[-1])
    return out


def ring(x0, y0, x1, y1, r, n=13):
    """Closed rounded-rectangle centreline."""
    r = max(1.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = (arc(x1 - r, y0 + r, r, -TAU / 4, 0, n)
           + arc(x1 - r, y1 - r, r, 0, TAU / 4, n)
           + arc(x0 + r, y1 - r, r, TAU / 4, TAU / 2, n)
           + arc(x0 + r, y0 + r, r, TAU / 2, TAU * 3 / 4, n))
    return pts + [pts[0]]


def dloop(x0, y0, x1, y1, r, n=13):
    """Closed centreline with a flat left side and a rounded right side — the
    shape of every bowl in this alphabet (B, D, P, R)."""
    r = max(1.0, min(r, (x1 - x0), (y1 - y0) / 2))
    return ([(x0, y0)] + arc(x1 - r, y0 + r, r, -TAU / 4, 0, n)
            + arc(x1 - r, y1 - r, r, 0, TAU / 4, n) + [(x0, y1), (x0, y0)])


def arc3(p0, p1, p2, n=14):
    """Circular arc through three points."""
    ax, ay = p0; bx, by = p1; cx, cy = p2
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9:
        return [p0, p1, p2]
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay)
          + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx)
          + (cx**2 + cy**2) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0 = math.atan2(ay - uy, ax - ux)
    a1 = math.atan2(by - uy, bx - ux)
    a2 = math.atan2(cy - uy, cx - ux)

    def norm(t):
        while t - a0 > math.pi:
            t -= TAU
        while t - a0 < -math.pi:
            t += TAU
        return t
    a1n, a2n = norm(a1), norm(a2)
    if (a1n - a0) * (a2n - a0) < 0 or abs(a2n - a0) < abs(a1n - a0):
        a2n = a2n + TAU if a2n < a0 else a2n - TAU
    return [(ux + r * math.cos(a0 + (a2n - a0) * i / n),
             uy + r * math.sin(a0 + (a2n - a0) * i / n)) for i in range(n + 1)]


def xat(p0, p1, y):
    if abs(p1[1] - p0[1]) < 1e-9:
        return p0[0]
    return p0[0] + (p1[0] - p0[0]) * (y - p0[1]) / (p1[1] - p0[1])


DIAGONALS = set("AKMNVWXYZ") | {"four", "seven", "percent", "multiply", "slash",
                                "backslash", "two", "one"}


# --------------------------------------------------------------------------
def build(name, p: Params, cap=None, wkey=None):
    cap = cap if cap is not None else p.cap
    s = p.s
    h = s / 2
    w = W[wkey or name] * cap * p.width_scale
    if name == "I":
        w = s
    xl, xr = h, w - h
    o = p.overshoot
    dg = p.sd * 0.62
    X, E = [], []

    def P(*pts):
        X.append(list(pts))

    # round-letter corner radius: big, but the sides stay straight in the middle
    def safe_r(base, *limits):
        """A corner radius that is honest about the cutter.

        Too large and the letter stops being the rounded RECTANGLE the
        castings show and turns into a lozenge. Too small — below half the
        stroke — and the INNER offset of the corner folds back on itself,
        which puts a tiny loop in the counter at every corner. Those loops are
        invisible until a heavy narrow master suddenly has six contours
        instead of two and the variable build refuses to interpolate.
        """
        return min(max(base, s * 0.62), *limits)

    def rr():
        return safe_r((w - s) * 0.5 * 0.56, (w - s) * 0.5 * 0.98,
                      (cap - s) * 0.46)

    if name == "A":
        apex = (w * 0.43, cap)
        fl, fr = (dg * 0.52, 0.0), (w - dg * 0.52, 0.0)
        P(fl, apex); P(apex, fr)
        yb = p.a_bar * cap
        P((xat(fl, apex, yb), yb), (xat(apex, fr, yb), yb))

    elif name == "B":
        yw = p.b_waist * cap - cap * 0.015
        P((xl, 0), (xl, cap))
        X.append(dloop(xl, yw, xr, cap - h, safe_r((xr - xl) * 0.72, (xr - xl) * 0.99, (cap - h - yw) * 0.49)))
        X.append(dloop(xl, h, xr, yw, safe_r((xr - xl) * 0.72, (xr - xl) * 0.99, (yw - h) * 0.49)))

    elif name == "C":
        r = safe_r((w - s) * 0.5 * 0.70, (w - s) * 0.5 * 0.99, (cap - s) * 0.47)
        y0, y1 = h - o, cap - h + o
        P(*smooth([(xr, y1), (xl + r * 0.02, y1), (xl, y0 + r * 0.02), (xr, y0)],
                  [0, r, r, 0], 12))

    elif name == "D":
        X.append(dloop(xl, h, xr, cap - h, safe_r((xr - xl) * 0.58, (xr - xl) * 0.99, (cap - s) * 0.46)))

    elif name == "E":
        P((xl, 0), (xl, cap)); P((xl, cap - h), (w, cap - h))
        P((xl, h), (w, h)); P((xl, p.h_bar * cap), (w * 0.90, p.h_bar * cap))

    elif name == "F":
        P((xl, 0), (xl, cap)); P((xl, cap - h), (w, cap - h))
        P((xl, p.h_bar * cap), (w * 0.92, p.h_bar * cap))

    elif name == "G":
        r = safe_r((w - s) * 0.5 * 0.70, (w - s) * 0.5 * 0.99, (cap - s) * 0.47)
        y0, y1 = h - o, cap - h + o
        P(*smooth([(xr, y1), (xl + r * 0.02, y1), (xl, y0 + r * 0.02), (xr, y0),
                   (xr, p.g_bar * cap),
                   # feature death, stage 3: the bar pulls back into the bowl
                   (w * (0.52 + 0.07 * p.wear_late), p.g_bar * cap)],
                  [0, r, r, r * 0.85, s * 0.35, 0], 12))

    elif name == "H":
        P((xl, 0), (xl, cap)); P((xr, 0), (xr, cap))
        P((xl, p.h_bar * cap), (xr, p.h_bar * cap))

    elif name == "I":
        P((xl, 0), (xl, cap))

    elif name == "J":
        r = min((w - s) * 0.5, cap * 0.28)
        P(*smooth([(xr, cap), (xr, h), (xl, h)], [0, r, 0], 10))

    elif name == "K":
        j = p.k_joint * cap
        P((xl, 0), (xl, cap))
        P((xl + s * 0.30, j), (w - dg * 0.5, cap))
        P((xl + s * 0.30, j), (w - dg * 0.5, 0))

    elif name == "L":
        P((xl, cap), (xl, 0), (w, 0))

    elif name == "M":
        P((xl, 0), (xl, cap)); P((xr, 0), (xr, cap))
        P((xl, cap - h * 0.15), (w / 2, cap * 0.08), (xr, cap - h * 0.15))

    elif name == "N":
        P((xl, 0), (xl, cap)); P((xr, 0), (xr, cap))
        P((xl, cap - h * 0.15), (xr, h * 0.15))

    elif name == "O":
        X.append(ring(xl, h - o, xr, cap - h + o, rr()))

    elif name == "P":
        yb = p.p_bowl * cap
        P((xl, 0), (xl, cap))
        X.append(dloop(xl, yb, xr, cap - h,
                       safe_r((xr - xl) * 0.70, (xr - xl) * 0.99,
                              (cap - h - yb) * 0.49)))

    elif name == "Q":
        X.append(ring(xl, h - o, xr, cap - h + o, rr()))
        # Start the tail BELOW the bottom run's centreline. On the centreline
        # the tail's upper edge is exactly coincident with the counter floor,
        # and pathops resolves coincident edges arbitrarily: most masters got a
        # sliver hole, one master lost the counter entirely. Clearance scales
        # with stroke, so it holds at every weight.
        P((w * 0.50, h - o - p.s * 0.28), (w * 0.99, -cap * 0.13))

    elif name == "R":
        bw = w * 0.88
        xrb = bw - h
        yb = p.r_bowl * cap
        P((xl, 0), (xl, cap))
        X.append(dloop(xl, yb, xrb, cap - h,
                       safe_r((xrb - xl) * 0.70, (xrb - xl) * 0.99,
                              (cap - h - yb) * 0.49)))
        # straight leg kicking out from the bowl's base — see IDENTIFICATION.md
        P((xl + s * 0.30, yb), (w - dg * 0.42, 0))

    elif name == "S":
        r = min((w - s) * 0.58, cap * 0.27)
        yw = cap * 0.50
        P(*smooth([(xr, cap - h - cap * 0.02), (xl, cap - h),
                   (xl, yw + cap * 0.085), (xr, yw - cap * 0.085),
                   (xr, h), (xl, h + cap * 0.02)],
                  [0, r, r * 0.92, r * 0.92, r, 0], 11))

    elif name == "T":
        P((0, cap - h), (w, cap - h)); P((w / 2, cap - h), (w / 2, 0))

    elif name == "U":
        r = min((w - s) * 0.46, cap * 0.30)
        P(*smooth([(xl, cap), (xl, h), (xr, h), (xr, cap)], [0, r, r, 0], 9))

    elif name == "V":
        P((dg * 0.52, cap), (w / 2, h * 0.55), (w - dg * 0.52, cap))

    elif name == "W":
        P((dg * 0.5, cap), (w * 0.27, h * 0.55), (w * 0.5, cap * 0.74),
          (w * 0.73, h * 0.55), (w - dg * 0.5, cap))

    elif name == "X":
        P((dg * 0.52, cap), (w - dg * 0.52, 0))
        P((dg * 0.52, 0), (w - dg * 0.52, cap))

    elif name == "Y":
        P((dg * 0.52, cap), (w / 2, cap * 0.46), (w - dg * 0.52, cap))
        P((w / 2, cap * 0.46), (w / 2, 0))

    elif name == "Z":
        P((0, cap - h), (w, cap - h))
        P((w - dg * 0.25, cap - h), (dg * 0.25, h))
        P((0, h), (w, h))

    # ---- digits ----------------------------------------------------------
    elif name == "zero":
        X.append(ring(xl, h - o, xr, cap - h + o, rr()))

    elif name == "one":
        xs = w - h
        P((xs, 0), (xs, cap), (h * 1.1, cap - cap * 0.20))

    elif name == "two":
        r = min((w - s) * 0.50, cap * 0.26)
        P(*smooth([(xl, cap * 0.68), (xl, cap - h), (xr, cap - h),
                   (xr, cap * 0.54), (0, h), (w, h)],
                  [0, r, r, r * 0.75, s * 0.6, 0], 9))

    elif name == "three":
        yw = cap * 0.50
        rt = min((w - s) * 0.50, (cap - h - yw) * 0.52)
        rb = min((w - s) * 0.50, (yw - h) * 0.52)
        P(*smooth([(xl * 0.6, cap - h), (xr, cap - h), (xr, yw), (w * 0.40, yw)],
                  [0, rt, rt, 0], 9))
        P(*smooth([(w * 0.40, yw), (xr, yw), (xr, h), (xl * 0.6, h)],
                  [0, rb, rb, 0], 9))

    elif name == "four":
        xs = w * 0.72
        P((xs, 0), (xs, cap))
        P((xs, cap), (h * 0.5, cap * 0.30), (w, cap * 0.30))

    elif name == "five":
        y5 = cap * 0.56
        r = min((w - s) * 0.50, (y5 - h) * 0.52)
        P(*smooth([(w, cap - h), (xl, cap - h), (xl, y5), (xr, y5), (xr, h),
                   (xl * 0.5, h)],
                  [0, s * 0.35, s * 0.9, r, r, 0], 9))

    elif name == "six":
        yb = cap * 0.46
        r = min((w - s) * 0.50, (yb - h) * 0.52)
        P(*smooth([(w * 0.86, cap - h), (xl, cap * 0.50), (xl, h), (xr, h),
                   (xr, yb), (xl, yb)],
                  [0, cap * 0.30, r, r, r, 0], 9))

    elif name == "seven":
        P((0, cap - h), (w, cap - h), (w * 0.24, 0))

    elif name == "eight":
        yw = cap * 0.52
        X.append(ring(xl + w * 0.045, yw + cap * 0.02, xr - w * 0.045, cap - h,
                      safe_r((w * 0.91 - s) * 0.42,
                             h + (w * 0.91 - 2 * s) * 0.46,
                             h + (cap - h - yw - s) * 0.46)))
        X.append(ring(xl, h, xr, yw - cap * 0.02,
                      safe_r((w - s) * 0.42,
                             h + (w - 2 * s) * 0.46,
                             h + (yw - h - s) * 0.46)))

    elif name == "nine":
        yt = cap * 0.46
        X.append(ring(xl, yt, xr, cap - h,
                      safe_r((w - s) * 0.44, h + (w - 2 * s) * 0.46,
                             h + (cap - h - yt - s) * 0.46)))
        P((xr, cap * 0.60), (xr, 0))          # straight tail (1900, 1936)

    else:
        raise KeyError(name)

    return X, E, w


# --------------------------------------------------------------------------
def build_mark(name, p: Params, cap=None):
    cap = cap if cap is not None else p.cap
    s = p.s
    h = s / 2
    X, E = [], []

    def P(*pts):
        X.append(list(pts))

    if name == "space":
        return [], [], cap * 0.44
    if name == "period":
        E.append(sq(h, h, s)); return X, E, s
    if name == "comma":
        P((h, h + s * 0.1), (h * 0.55, -cap * 0.17)); return X, E, s
    if name == "colon":
        E.append(sq(h, h, s)); E.append(sq(h, p.h_bar * cap, s)); return X, E, s
    if name == "semicolon":
        E.append(sq(h, p.h_bar * cap, s))
        P((h, h + s * 0.1), (h * 0.55, -cap * 0.17)); return X, E, s
    if name == "exclam":
        P((h, cap * 0.30), (h, cap)); E.append(sq(h, h, s)); return X, E, s
    if name == "quotesingle":
        P((h, cap * 0.66), (h, cap)); return X, E, s
    if name == "quotedbl":
        w = s * 2.3
        P((h, cap * 0.66), (h, cap)); P((w - h, cap * 0.66), (w - h, cap))
        return X, E, w
    if name in ("hyphen", "endash", "emdash"):
        w = {"hyphen": 0.40, "endash": 0.58, "emdash": 0.92}[name] * cap
        P((0, p.h_bar * cap), (w, p.h_bar * cap)); return X, E, w
    if name == "underscore":
        w = cap * 0.62
        P((0, -cap * 0.16), (w, -cap * 0.16)); return X, E, w
    if name == "slash":
        w = cap * 0.46
        P((h * 0.7, -cap * 0.06), (w - h * 0.7, cap + cap * 0.02)); return X, E, w
    if name == "backslash":
        w = cap * 0.46
        P((h * 0.7, cap + cap * 0.02), (w - h * 0.7, -cap * 0.06)); return X, E, w
    if name in ("parenleft", "parenright"):
        w = cap * 0.36
        if name == "parenleft":
            pts = arc3((w - h * 0.5, cap * 1.03), (h, cap * 0.5), (w - h * 0.5, -cap * 0.03))
        else:
            pts = arc3((h * 0.5, cap * 1.03), (w - h, cap * 0.5), (h * 0.5, -cap * 0.03))
        P(*pts); return X, E, w
    if name in ("bracketleft", "bracketright"):
        w = cap * 0.36
        if name == "bracketleft":
            P((w, -cap * 0.04), (h, -cap * 0.04), (h, cap * 1.04), (w, cap * 1.04))
        else:
            P((0, -cap * 0.04), (w - h, -cap * 0.04), (w - h, cap * 1.04), (0, cap * 1.04))
        return X, E, w
    if name == "question":
        w = cap * 0.54
        r = (w - s) * 0.5
        P(*smooth([(h, cap - h - r * 1.1), (h, cap - h), (w - h, cap - h),
                   (w - h, cap * 0.60), (w / 2, cap * 0.46), (w / 2, cap * 0.32)],
                  [0, r, r, r * 0.8, s * 0.5, 0], 8))
        E.append(sq(w / 2, h, s)); return X, E, w
    if name == "asterisk":
        w = cap * 0.46
        c = (w / 2, cap * 0.74)
        for k in range(3):
            a = math.pi / 2 + k * math.pi / 3
            d = cap * 0.18
            P((c[0] - d * math.cos(a), c[1] - d * math.sin(a)),
              (c[0] + d * math.cos(a), c[1] + d * math.sin(a)))
        return X, E, w
    if name == "plus":
        w = cap * 0.58
        P((0, cap * 0.46), (w, cap * 0.46)); P((w / 2, cap * 0.17), (w / 2, cap * 0.75))
        return X, E, w
    if name == "minus":
        w = cap * 0.58
        P((0, cap * 0.46), (w, cap * 0.46)); return X, E, w
    if name == "equal":
        w = cap * 0.58
        P((0, cap * 0.32), (w, cap * 0.32)); P((0, cap * 0.60), (w, cap * 0.60))
        return X, E, w
    if name == "arrowright":
        # The rolling-direction arrow that closes every P.K.P. mark
        # (1934, 1935, 1937, 1939 rails). Open chevron head, no barbs: a barb
        # is a sharp internal corner, and that cracks the roll.
        w = cap * 1.08 * p.width_scale
        my = cap * 0.46
        hd = cap * 0.30 * (1.0 - 0.12 * p.wear_late)  # the head blunts as it wears
        P((h, my), (w - h, my))
        P((w - h - hd, my + hd * 0.80), (w - h, my), (w - h - hd, my - hd * 0.80))
        return X, E, w
    if name == "multiply":
        # the mark the mill set between the name and the year.
        # Same width as plus/minus/equal: mixed math widths look broken.
        w = cap * 0.58
        P((h, cap * 0.19), (w - h, cap * 0.73)); P((h, cap * 0.73), (w - h, cap * 0.19))
        return X, E, w
    if name == "percent":
        # The rings TOUCH the bar, deliberately, at every master. Keeping them
        # clear of it is impossible across the whole space — at the black
        # narrow end there is not enough room for two open counters and two
        # gaps — and a percent whose rings merge at some masters and not at
        # others has a different contour count at each, which no amount of
        # resampling can reconcile. Each ring centre sits exactly one radius
        # off the bar's own line, so the stroke always crosses it.
        w = cap * 1.12 * p.width_scale
        r = max(cap * 0.165, s * 0.95)
        a, b = (w * 0.88, cap), (w * 0.12, 0)
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln          # unit normal to the bar
        for t, sgn in ((0.78, 1.0), (0.22, -1.0)):
            cx = a[0] + dx * t + nx * r * sgn
            cy = a[1] + dy * t + ny * r * sgn
            X.append(circle(cx, cy, r))
        P(a, b); return X, E, w
    if name == "degree":
        w = cap * 0.42
        r = (w - s) * 0.5
        X.append(circle(w / 2, cap - h - r, r)); return X, E, w
    if name == "numero":
        # N + raised o + the rule under it, drawn, not a scaled composite.
        # The N is the REAL N, reused: a narrower one left tiny sliver holes
        # where the diagonal met the stems at the heavy masters, which changed
        # the contour count and broke interpolation.
        npaths, _ne, nw = build("N", p, cap=cap)
        X.extend(npaths)
        # The raised o has to stay open at the black narrow master too, so its
        # box is sized from the stroke, not only from the cap height.
        ow = max(cap * 0.40 * p.width_scale, s * 3.3)
        oh = max(cap * 0.46, s * 3.3)
        ox0 = nw + cap * 0.10 * p.width_scale
        ox1 = ox0 + ow
        oy1 = cap - h
        oy0 = oy1 - oh
        # the radius has to clear half the stroke on BOTH axes, or the inner
        # offset of the corner folds and eats the counter
        rad = min(max((ox1 - ox0) * 0.30, s * 0.62),
                  h + (ox1 - ox0 - 2 * h) * 0.46,
                  h + (oy1 - oy0 - 2 * h) * 0.46)
        X.append(ring(ox0 + h, oy0 + h, ox1 - h, oy1 - h, rad))
        # the rule sits clear of the o, measured from the o, not from the cap:
        # at the black masters a fixed height put it straight through the bowl
        ry = max(h * 1.05, oy0 - s * 1.15)
        P((ox0 - h * 0.3, ry), (ox1 + h * 0.3, ry))
        w = ox1 + h * 0.6
        return X, E, w
    if name in ("guillemotleft", "guillemotright"):
        w = cap * 0.56
        gap = max(cap * 0.24, s * 1.45)
        for k in (0, 1):
            x0 = h + k * gap
            if name == "guillemotleft":
                P((x0 + cap * 0.13, cap * 0.66), (x0, cap * 0.42),
                  (x0 + cap * 0.13, cap * 0.18))
            else:
                P((x0, cap * 0.66), (x0 + cap * 0.13, cap * 0.42),
                  (x0, cap * 0.18))
        return X, E, max(w, h + gap + cap * 0.13 + h)
    raise KeyError(name)


# --------------------------------------------------------------------------
# accents — components, so the Polish set costs nine glyphs not nine redraws
# --------------------------------------------------------------------------
def build_accent(name, p: Params, cap=None):
    cap = cap if cap is not None else p.cap
    s = p.s
    h = s / 2
    X, E = [], []

    def P(*pts):
        X.append(list(pts))

    top = cap * 1.17        # tight, as on the castings; also keeps the
                           # accents inside a sane ascender
    # Feature death, stage 3: the acute is the smallest cut on the roll, so it
    # is the first real letterform to go. It shortens and lies down.
    acu_rise = cap * (0.17 - 0.05 * p.wear_late)
    if name == "acute":
        P((0, top - acu_rise), (cap * 0.18, top)); w = cap * 0.18
    elif name == "grave":
        P((0, top), (cap * 0.18, top - cap * 0.17)); w = cap * 0.18
    elif name == "dieresis":
        E.append(sq(h, top - h, s)); E.append(sq(cap * 0.28 + h, top - h, s))
        w = cap * 0.28 + s
    elif name == "dotaccent":
        E.append(sq(h, top - h, s)); w = s
    elif name == "circumflex":
        P((0, top - cap * 0.17), (cap * 0.15, top), (cap * 0.30, top - cap * 0.17))
        w = cap * 0.30
    elif name == "caron":
        P((0, top), (cap * 0.15, top - cap * 0.17), (cap * 0.30, top))
        w = cap * 0.30
    elif name == "tilde":
        P(*smooth([(0, top - cap * 0.13), (cap * 0.10, top),
                   (cap * 0.24, top - cap * 0.13), (cap * 0.34, top)],
                  [0, cap * 0.07, cap * 0.07, 0], 5))
        w = cap * 0.34
    elif name == "breve":
        P(*smooth([(0, top), (0, top - cap * 0.15), (cap * 0.32, top - cap * 0.15),
                   (cap * 0.32, top)], [0, cap * 0.12, cap * 0.12, 0], 6))
        w = cap * 0.32
    elif name == "ring":
        r = cap * 0.095
        X.append(circle(r + h, top - r - h, r)); w = 2 * (r + h)
    elif name == "ogonek":
        P(*smooth([(cap * 0.14, 0), (cap * 0.14, -cap * 0.13), (0, -cap * 0.15)],
                  [0, cap * 0.07, 0], 5))
        w = cap * 0.18
    elif name == "cedilla":
        P(*smooth([(cap * 0.12, 0), (cap * 0.12, -cap * 0.10), (0, -cap * 0.18)],
                  [0, cap * 0.06, 0], 5))
        w = cap * 0.18
    else:
        raise KeyError(name)
    return X, E, w
