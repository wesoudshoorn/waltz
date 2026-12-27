#!/usr/bin/env python3
"""Draw the site mark: the Waltz W rolled onto a cylinder.

    python development-display/logo.py           writes dist/logo.svg and dist/icon.svg
    python development-display/logo.py --check   fails if either file is not what this script draws

The letter is the font's own W (weight and width below), read from dist/WaltzWork-Display.ttf.
It is laid on a roll seen from slightly above and written out as cubic curves. Nothing is
traced or drawn by hand, so a changed W or a changed view is a changed number here.

The model is the one from record/design/logo-round-5.html, number 7, "Band":
a flat point (u along the roll, v up) goes to  x = R sin(u/R),  y = -v + e R cos(u/R).
R is the roll's radius and e is how far above the roll the eye sits (the sine of that angle).
The band is the roll's side from one silhouette to the other. The W is a hole in it.

Needs fontTools (development-display/requirements.txt).
"""
import math, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen

dist = Path(__file__).resolve().parents[1] / 'dist'
font = dist / 'WaltzWork-Display.ttf'
hot = '#ff602a'

# The W is 1000 units tall and 1160 wide at width 125, centred on x = 638.
CAP, HALF, CENTRE = 1000, 580, 638

# half:   how far round the roll the W reaches to each side, in degrees. Round five used 38.7.
# view:   e above. Round five used 0.23.
# margin: band above and below the W.
# joint:  the height at which the two inner counters stop. See blunt().
# rim:    the far edge of the opening: thickness at the back, how far round it runs in degrees,
#         and how far it stands above the corners. None leaves it out.
marks = {
    # The header mark: a wide, short roll, 1.22 times as wide as it is tall. The W keeps round
    # five's reach, so the sides stay broad and solid. The far rim says the roll is hollow, and it
    # is the only thing added. At 26 pixels wide the rim is 1.6 pixels and the ground under it 2.2.
    'logo.svg': dict(wght=1000, half=38.7, view=.175, margin=80, joint=545, rim=(105, 64, 95)),
    # The small cut, for 16 and 32 pixels. No rim: at 16 pixels it is one grey row. The roll is
    # turned tighter so the W fills a square box. With half at 48.6 the W's stems fall on the pixel
    # grid: band edge at 0, stem from 2 to 4 of 16, so the same drawing is sharp at 16 and at 32.
    'icon.svg': dict(wght=980, half=48.6, view=.25, margin=98.5, joint=580, rim=None),
}


def letter(wght):
    """The W as lines and quadratic curves in font units."""
    one = instancer.instantiateVariableFont(TTFont(font), dict(wght=wght, wdth=125, RNDS=50, HAND=0, XBAR=0, slnt=0))
    glyphs = one.getGlyphSet(); pen = DecomposingRecordingPen(glyphs); glyphs['W'].draw(pen)
    contours = []
    for op, points in pen.value:
        if op == 'moveTo': here = start = points[0]; segments = []; contours.append(segments)
        elif op == 'lineTo': segments.append(('L', here, points[0])); here = points[0]
        elif op == 'qCurveTo':
            off, end, begin = points[:-1], points[-1], here
            for i, control in enumerate(off):
                to = end if i == len(off) - 1 else ((control[0] + off[i + 1][0]) / 2, (control[1] + off[i + 1][1]) / 2)
                segments.append(('Q', begin, control, to)); begin = to
            here = end
        elif op == 'closePath' and here != start: segments.append(('L', here, start))
    return contours


def blunt(contours, height):
    """End the two inner counters at `height` with a short flat.

    Where a diagonal meets a stem the font hooks the counter down into an ink trap.
    That is right in text. In a mark 26 pixels tall it is a hairline, so it goes."""
    def cross(a, b): return (a[0] + (b[0] - a[0]) * (height - a[1]) / (b[1] - a[1]), height)
    out = []
    for segments in contours:
        segments = list(segments); n = len(segments)
        for i, s in enumerate(segments):
            if s[0] == 'Q' and s[2][1] < min(s[1][1], s[3][1]) and s[1][1] > 300:
                before, after = segments[i - 1], segments[(i + 1) % n]
                a, b = cross(before[1], before[2]), cross(after[1], after[2])
                segments[i - 1] = ('L', before[1], a); segments[i] = ('L', a, b); segments[(i + 1) % n] = ('L', b, after[2])
        out.append(segments)
    return out


def along(segment, t):
    if segment[0] == 'L':
        (x0, y0), (x1, y1) = segment[1:]; return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    (x0, y0), (x1, y1), (x2, y2) = segment[1:]; m = 1 - t
    return (m * m * x0 + 2 * m * t * x1 + t * t * x2, m * m * y0 + 2 * m * t * y1 + t * t * y2)


def cubics(f, t0, t1, pieces):
    """Cubic curves through f from t0 to t1. Each takes its two tangents from f itself."""
    step = (t1 - t0) / pieces; d = step * 1e-4; out = []
    def slope(t):
        a, b = f(t - d), f(t + d); return ((b[0] - a[0]) / (2 * d), (b[1] - a[1]) / (2 * d))
    for i in range(pieces):
        a = t0 + i * step; b = a + step; p0, p3, s0, s3 = f(a), f(b), slope(a), slope(b)
        out.append(((p0[0] + s0[0] * step / 3, p0[1] + s0[1] * step / 3), (p3[0] - s3[0] * step / 3, p3[1] - s3[1] * step / 3), p3))
    return out


def line(a, b):
    return ((a[0] + (b[0] - a[0]) / 3, a[1] + (b[1] - a[1]) / 3), (a[0] + 2 * (b[0] - a[0]) / 3, a[1] + 2 * (b[1] - a[1]) / 3), b)


def number(x):
    text = ('%.1f' % x).rstrip('0').rstrip('.')
    return '0' if text in ('-0', '') else text


def path(start, curves):
    return 'M' + number(start[0]) + ' ' + number(start[1]) + ''.join('C' + ' '.join(number(v) for point in curve for v in point) for curve in curves) + 'Z'


def draw(wght, half, view, margin, joint, rim):
    R = HALF / math.radians(half); top, bottom = CAP + margin, -margin
    def roll(u, v): return (R * math.sin(u / R), -v + view * R * math.cos(u / R))
    edge = R * math.pi / 2
    band = path(roll(-edge, top),
                cubics(lambda u: roll(u, top), -edge, edge, 8) + cubics(lambda v: roll(edge, v), top, bottom, 1) +
                cubics(lambda u: roll(-u, bottom), -edge, edge, 8) + cubics(lambda v: roll(-edge, v), bottom, top, 1))
    shapes = [band]
    for segments in blunt(letter(wght), joint):
        curves = []
        for s in segments:
            def on(t, s=s): x, y = along(s, t); return roll(x - CENTRE, y)
            a, b = along(s, 0), along(s, 1)
            curves += cubics(on, 0, 1, max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 260)))
        x, y = along(segments[0], 0); shapes.append(path(roll(x - CENTRE, y), curves))
    high = -top
    if rim:
        # The far half of the roll's top edge, as a crescent: thickest at the back, thinning with the
        # turn, and cut off square before it becomes a point. The ground between it and the band
        # thins at the same rate, so the two never touch. `rise` is how far the far edge stands above
        # the corners. It is less than the near edge dips: the far side of a ring looks flatter.
        thick, reach, rise = rim; A = math.radians(reach); high -= rise
        def far(a): return (R * math.sin(a), -top - rise * math.cos(a))
        def near(a): return (R * math.sin(-a), -top - (rise - thick) * math.cos(a))
        shapes.append(path(far(-A), cubics(far, -A, A, 6) + [line(far(A), near(-A))] + cubics(near, -A, A, 6) + [line(near(A), far(-A))]))
    box = (-R, high, 2 * R, margin + view * R - high)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + ' '.join(number(v) for v in box) +
            '"><path fill="' + hot + '" fill-rule="evenodd" d="' + ''.join(shapes) + '"/></svg>\n')


if __name__ == '__main__':
    wrong = []
    for name, settings in marks.items():
        svg = draw(**settings); file = dist / name
        if '--check' in sys.argv:
            if not file.exists() or file.read_text() != svg: wrong.append(name)
        else: file.write_text(svg)
    if wrong: sys.exit('Not what logo.py draws: ' + ', '.join(wrong) + '. Run it without --check.')
    print(('Checked' if '--check' in sys.argv else 'Wrote'), ', '.join(marks) + '.')
