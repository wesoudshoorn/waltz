"""The alphabet, written as cutter paths.

Each builder returns `(paths, extra, width)`:
    paths  centrelines the cutter follows
    extra  solid polygons that are not strokes (the square dot)
    width  black width in units

Every "curve" here is a straight run plus a corner radius, because that is all a
milling cutter in a hardened roll can make. `smooth()` is the whole vocabulary:
give it a polyline and a radius per corner and it hands back the cutter path.

Direct evidence, checked letter by letter against the twelve plates and their
index (lab/research/REFERENCE-PACK-BRIEF.md), covers A B C D E G H I J K L N O P R S T U Z,
Ś Ł Ó Ö Ü, ALL TEN DIGITS, `.` `%` `✕` `→` and both framed works numbers.

No evidence at all for F M Q V W X Y. Those seven are extrapolated by the
index's own inheritance rules, and named in README.md so nobody mistakes them
for findings.

Two entries on those lists moved this pass, both on evidence:

  6  came OFF the invented list. Plate 03 reads 1936 and the 6 is legible.
     Every digit 0-9 now has a casting behind it.

  X  went ON it. The ✕ MARK is evidenced — it is a Roman-numeral month,
     October, on the 1934 and 1936 castings — but no word on any plate
     contains a letter X. So the mark is measured (95 x 81 px on plate 03:
     cap height, 1.17x as wide) and the letter is the index's extrapolation
     from it, "the same crossing brought down to cap height and slightly
     narrowed". Measured skeleton, invented letter. Both are true at once.

C and Z are a third case worth naming: they appear only on plate 08, the same
works fifteen years later under its postwar name. Their SHAPES are evidence;
their proportions come from the 1930s stock, per the plate authority order.
"""
import math

from params import Params, W

TAU = math.pi * 2

# The crossing of X and × sits ABOVE optical centre, measured at 52-55% of
# height off the 1936 casting. Type convention is to drop it slightly BELOW
# centre; this mark does the opposite, and that is a signature worth keeping.
X_CROSS = 0.535

# The ✕ mark, measured off plate 03 (the index's authority for this mark).
# Segmented bbox: 95 x 81 px, against letter and digit caps of 81-89 px in the
# same line. So it is NOT taller than the capitals -- it is the same height and
# about 1.17x as WIDE, which is twice the width of an ordinary capital here.
# That corrects both of the written sources: the research document called it
# square (0.95-1.05) and the plate index called it "taller than the cap
# height". The photograph says same height, wider than square.
X_MARK_W = 1.17

# Glyphs whose diagonals run past the line they end on and are then cut square
# to it, as (lo, hi) in cap fractions -- None where that end needs no clip.
# "The feet are cut square to the baseline, not square to the diagonal."
SQUARE_ENDS = {
    "A": (0.0, None),
    "K": (0.0, 1.0),
    "R": (0.0, None),
    "V": (None, 1.0),
    "W": (None, 1.0),
    "X": (0.0, 1.0),
    "Y": (None, 1.0),
    "multiply": (0.0, 1.0),
}


def clip_for(name, cap):
    """Absolute clip levels for `name`, or None. Fed to pen.cut(clip=...)."""
    band = SQUARE_ENDS.get(name.split(".")[0])
    if band is None:
        return None
    lo, hi = band
    return (None if lo is None else lo * cap,
            None if hi is None else hi * cap)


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

    # How far a diagonal is run PAST the line it ends on, before pen.cut clips
    # the glyph back to that line. Enough that the slanted butt cap is entirely
    # outside the clip; scaled on the stroke so it holds at every weight.
    over = s * 1.10

    def ext(a, b):
        """`b`, pushed `over` further along a->b. See pen.half_plane."""
        (x0, y0), (x1, y1) = a, b
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        return (x1 + (x1 - x0) / L * over, y1 + (y1 - y0) / L * over)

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
        # FLAT apex, not a point. A rotating cutter stalls one radius short of
        # an acute vertex, so the toolmaker stopped pretending the point was
        # reachable: truncating it turns one impossible internal corner into
        # two obtuse ones with a short straight run between. The flat is sized
        # to the CUTTER, not chosen by eye -- 1.2-1.5 stroke widths.
        # This is also why the A is wide: spreading the feet opens the included
        # angle at the vertex so the tool gets closer to the point. The width
        # is a consequence of the apex problem, not a style choice.
        flat = s * 1.35
        apexl = (w * 0.46 - flat * 0.5, cap)
        apexr = (w * 0.46 + flat * 0.5, cap)
        fl, fr = (dg * 0.46, 0.0), (w - dg * 0.56, 0.0)
        # The feet run past the baseline and get cut square to it, because
        # that is what plate 03 shows: a horizontal foot, not a slanted one.
        # See SQUARE_ENDS and pen.half_plane.
        P(ext(apexl, fl), apexl); P(apexl, apexr); P(apexr, ext(apexr, fr))
        # The bar sits LOW (28-33% of cap). A mid-height bar under a wide apex
        # would leave a thin land of roll surface between bar and apex, grooved
        # both sides -- the weakest geometry there is, and the first to break.
        yb = p.a_bar * cap
        P((xat(fl, apexl, yb), yb), (xat(apexr, fr, yb), yb))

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
        # Arm and leg meet the stem at ONE node above centre, and both are cut
        # square to the line they end on -- flat at the cap, flat at the
        # baseline. Plate 03 is the clearest read of this letter in the pack.
        j = p.k_joint * cap
        nd = (xl + s * 0.30, j)
        P((xl, 0), (xl, cap))
        P(nd, ext(nd, (w - dg * 0.5, cap)))
        P(nd, ext(nd, (w - dg * 0.5, 0)))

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
        # Cut square to the baseline, like the A's feet and the K's leg.
        rn = (xl + s * 0.30, yb)
        P(rn, ext(rn, (w - dg * 0.42, 0)))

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
        # A TROUGH, not a bowl. Plate 03 shows a clear flat run along the
        # baseline between two large-radius turns -- the index calls it
        # "flatter than a half-circle". At 0.46 the two radii met in the
        # middle and ate the flat, leaving what was effectively a half-round.
        # 0.36 keeps about a third of the inner span straight.
        r = min((w - s) * 0.36, cap * 0.30)
        P(*smooth([(xl, cap), (xl, h), (xr, h), (xr, cap)], [0, r, r, 0], 9))

    elif name == "V":
        # The A inverted: the flat cut moves to the bottom, and the two arms
        # are cut square to the CAP line rather than square to the diagonal.
        a, b = (dg * 0.52, cap), (w - dg * 0.52, cap)
        v = (w / 2, h * 0.55)
        P(ext(v, a), v, ext(v, b))

    elif name == "W":
        # Two V's sharing a wide stance, not two narrow ones.
        a, b = (dg * 0.5, cap), (w - dg * 0.5, cap)
        P(ext((w * 0.27, h * 0.55), a), (w * 0.27, h * 0.55),
          (w * 0.5, cap * 0.74), (w * 0.73, h * 0.55),
          ext((w * 0.73, h * 0.55), b))

    elif name == "X":
        # The crossing sits ABOVE optical centre, at 53% of cap. That is the
        # reverse of the type-design convention of dropping it slightly below,
        # and it is the single most identifying thing about this mark's X.
        # Measured off the 1936 HUTA KROL casting. Four segments radiating from
        # a central node, no overshoot: the cutter cannot cut a clean four-way,
        # so the node is a rounded blob and the arms stop at it.
        # The letter X is extrapolated from the evidenced multiply mark; only
        # its WIDTH is fitted (to sit beside H and N), the skeleton is measured.
        c = (w * 0.5, cap * X_CROSS)
        for e in ((dg * 0.50, cap), (w - dg * 0.50, 0),
                  (dg * 0.50, 0), (w - dg * 0.50, cap)):
            P(c, ext(c, e))          # all four arms cut square to their line

    elif name == "Y":
        a, b = (dg * 0.52, cap), (w - dg * 0.52, cap)
        j = (w / 2, cap * 0.46)
        P(ext(j, a), j, ext(j, b))
        P(j, (w / 2, 0))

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

    def P(*pts, width=None):
        # `width` cuts this one path with a different cutter -- see pen.cut.
        X.append(list(pts) if width is None else (list(pts), width))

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
        # The rolling-direction arrow on the 1934, 1935, 1937 and 1939 P.K.P.
        # rails. It points at the head end of the ingot -- the metallurgically
        # inferior end -- so it is a quality-orientation marker, not decoration.
        #
        # It is a DRAWN ARCHERY ARROW, not an arrow symbol, and it is long:
        # 5-7x cap height, about as wide as HUTA KROL. A substantial object in
        # the line. An earlier version of this glyph was a short chevron with
        # no fletching, justified by a guess that barbs would crack the roll.
        # The photographs disprove the guess: the barbs are there, three above
        # and three below, and they are cut as separate strokes meeting the
        # shaft at an angle, which is not a sharp internal corner at all.
        w = cap * 5.60 * p.width_scale
        my = cap * 0.46                       # optical centreline, not baseline
        # Shaft is a HAIRLINE: 0.3-0.5 of the letter stroke. It is the lightest
        # element in the mark apart from the works-number frame, and under wear
        # it is the first thing to go.
        shaft = s * (0.40 - 0.10 * p.wear_late)
        P((h, my), (w - h, my), width=shaft)
        # Open head: two barbs, 20-25 degrees included, NOT a filled triangle.
        hd = cap * 1.25 * (1.0 - 0.10 * p.wear_late)
        spread = hd * math.tan(math.radians(11.5))
        P((w - h - hd, my + spread), (w - h, my), width=shaft)
        P((w - h - hd, my - spread), (w - h, my), width=shaft)
        # Fletching: three paired barbs swept back 40 degrees, each 0.65 cap
        # long, occupying the first ~20% of the length. These read as a triple
        # chevron at text sizes, which is how they get mistaken for one.
        # SWEPT BACK: each barb leaves the shaft and runs toward the nock, so
        # the pair reads as a chevron pointing the way the arrow points. The
        # first version ran them forward and the fletching pointed backwards.
        bl = cap * 0.65
        bx, by = bl * math.cos(math.radians(40)), bl * math.sin(math.radians(40))
        for k in range(3):
            x0 = h + bx + cap * 0.30 * k
            P((x0, my), (x0 - bx, my + by), width=shaft)
            P((x0, my), (x0 - bx, my - by), width=shaft)
        return X, E, w
    if name == "multiply":
        # NOT a maths sign. This is the Roman numeral X -- the production
        # MONTH, October -- set between the mill name and the year on the 1934
        # Sperenberg and 1936 castings.
        #
        # Measured off plate 03 rather than guessed: 95 x 81 px beside letters
        # of 81-89. Same height as the capitals, 1.17x as wide. That is "the
        # big X" -- big in WIDTH. It is twice the width of an ordinary capital
        # in this alphabet, which is why it reads as oversized without being
        # tall. Crossing above centre, rounded central node, as the letter X.
        w = cap * X_MARK_W * p.width_scale
        c = (w * 0.5, cap * X_CROSS)
        ov = s * 1.10

        def xt(a, b):
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            return (b[0] + (b[0] - a[0]) / L * ov, b[1] + (b[1] - a[1]) / L * ov)

        for e in ((h, cap), (w - h, 0), (h, 0), (w - h, cap)):
            P(c, xt(c, e))           # cut square top and bottom, as the letter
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

    def P(*pts, width=None):
        X.append(list(pts) if width is None else (list(pts), width))

    # The accent is ALWAYS DETACHED from the letter, by about half a stroke.
    # This is not an optical nicety, it is the cutter again: two grooves that
    # approach each other leave a thin land of roll surface between them, and
    # a thin land under cyclic load is what spalls first. So the toolmaker
    # left air. Measured gap on the castings: ~0.5 x stroke.
    #
    # The gap is therefore computed from the STROKE, not set as a fixed
    # height -- at the black masters a fixed height welded the acute onto
    # the O and made a blob of it.
    gap = s * 0.50
    acu_w = s * 0.90                   # the acute is cut lighter than the letter
    floor = cap + gap + acu_w / 2      # centreline height of the accent's low end
    # Feature death, stage 3: the acute is the smallest cut on the roll, so it
    # is the first real letterform to go. It shortens and lies down.
    acu_rise = cap * (0.17 - 0.05 * p.wear_late)
    top = floor + acu_rise
    # `base` is the lowest EDGE any accent may reach, so the whole accent set
    # clears the letter by the same gap.
    base = cap + gap
    # The feature-death shortening applies to the ACUTE only -- it is the
    # smallest cut on the roll. The circumflex and caron keep a fixed rise;
    # letting theirs vary with the axis swung their aspect ratio far enough
    # to move the contour start point a quarter of the way round, which
    # breaks interpolation.
    # A share of the stroke is folded in so the bar stays geometrically
    # similar across weights. With a purely fixed rise the heavy masters get
    # a short fat bar and the light ones a long thin one, and the outline's
    # start point migrates round the corner between them.
    elif_rise = cap * 0.17 + s * 0.30
    if name == "acute":
        # 40-50 degrees off horizontal, measured. Rise and run are matched to
        # keep it in that band at every weight.
        P((0, floor), (acu_rise * 1.06, top), width=acu_w)
        w = acu_rise * 1.06
    elif name == "grave":
        # fixed rise, for the same interpolation reason as the caron below
        P((0, base + h + elif_rise), (elif_rise * 1.06, base + h), width=acu_w)
        w = elif_rise * 1.06
    elif name == "dieresis":
        E.append(sq(h, base + h, s)); E.append(sq(cap * 0.28 + h, base + h, s))
        w = cap * 0.28 + s
    elif name == "dotaccent":
        E.append(sq(h, base + h, s)); w = s
    elif name == "circumflex":
        P((0, base + h), (cap * 0.15, base + h + elif_rise),
          (cap * 0.30, base + h))
        w = cap * 0.30
    elif name == "caron":
        P((0, base + h + elif_rise), (cap * 0.15, base + h),
          (cap * 0.30, base + h + elif_rise))
        w = cap * 0.30
    elif name == "tilde":
        P(*smooth([(0, base + h), (cap * 0.10, base + h + cap * 0.13),
                   (cap * 0.24, base + h), (cap * 0.34, base + h + cap * 0.13)],
                  [0, cap * 0.07, cap * 0.07, 0], 5))
        w = cap * 0.34
    elif name == "breve":
        P(*smooth([(0, base + h + cap * 0.15), (0, base + h),
                   (cap * 0.32, base + h), (cap * 0.32, base + h + cap * 0.15)],
                  [0, cap * 0.12, cap * 0.12, 0], 6))
        w = cap * 0.32
    elif name == "ring":
        r = cap * 0.095
        X.append(circle(r + h, base + h + r, r)); w = 2 * (r + h)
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
