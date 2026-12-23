"""Build Huta Król: UFO masters -> designspace -> variable TTF + statics.

    .venv/bin/python tools/build.py

Three passes, because interpolation compatibility has to be checked across the
whole master set before any UFO is written:

  1. draw every master's outlines into memory
  2. harmonise the handful of glyphs whose union topology shifts (compat.py)
  3. write the UFOs, composites, features and kerning, then call fontmake
"""
import copy
import glob
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ufoLib2
from fontTools.designspaceLib import (AxisDescriptor, DesignSpaceDocument,
                                      InstanceDescriptor, SourceDescriptor)

import charset as CS
import compat
import glyphs as G
import pen
from dataclasses import replace

from params import (ASC, CAP, DESC, UPM, XH, Params, W, params_for,
                    sidebearing, wander)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources")
OUT = os.path.join(ROOT, "fonts")

FAMILY = "Huta Krol"
# OFL 1.1. No reserved font name here: "Waltz Work" is the reserved name of the
# shipped family, and this is a different face.
LICENSE = ("This Font Software is licensed under the SIL Open Font License, "
           "Version 1.1. This license is available with a FAQ at: "
           "https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"
VF_NAME = "HutaKrol[CAST,wdth,wght].ttf"

MASTER_WGHT = [300, 400, 900]
MASTER_CAST = [0, 55, 100]
MASTER_WDTH = [85, 100, 115]
DEFAULT_LOC = (400, 55, 100)

STYLE_MAP = [
    ("Light", 300, 55, 100), ("Regular", 400, 55, 100),
    # "Bold" has to sit at wght 700 — apps bold a font by jumping to 700, and
    # a Bold named anywhere else is simply not reachable by Cmd-B.
    ("Bold", 700, 55, 100), ("Black", 900, 55, 100),
    ("Crisp", 400, 0, 100), ("Worn", 400, 100, 100),
    ("Condensed", 400, 55, 85), ("Expanded", 400, 55, 115),
    ("Black Worn", 900, 100, 100), ("Light Crisp", 300, 0, 100),
]

SMALL = XH / CAP


# --------------------------------------------------------------------------
def sc_params(p: Params) -> Params:
    """Small caps are a redraw at XH, not a scaled capital: the stroke is
    compensated and the sidebearings open up, as a punchcutter would."""
    q = copy.copy(p)
    q.cap = XH
    # same relative weight as the capitals, plus the usual small optical boost
    q.stroke = p.stroke * SMALL * 1.07
    q.sb_flat = p.sb_flat * 1.06
    q.sb_round = p.sb_round * 1.06
    q.sb_diag = p.sb_diag * 1.06
    return q


def stroke_for(name, p: Params):
    return p.sd if name in G.DIAGONALS else p.s


def draw_master(wght, cast, wdth):
    """-> {glyph name: (contours, advance width)} for one master."""
    p = params_for(wght, cast, wdth)
    q = sc_params(p)
    out = {}

    def wobble(name, cs, pp):
        """The per-letter hand wander, applied to the finished outline.

        After the fillet pass and identical at every master, so it is invisible
        to interpolation: it shifts, tilts and stretches an outline that is
        already topologically fixed. See params.wander for why it is per letter
        rather than per occurrence.
        """
        dy, deg, sy = wander(name)
        if not (dy or deg or sy):
            return cs
        cy = pp.cap * 0.5
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)

        def t(x, y):
            y = cy + (y - cy) * (1.0 + sy) + dy * pp.cap
            return (x * ca - (y - cy) * sa, cy + x * sa + (y - cy) * ca)

        return [[(s[0],) + tuple(t(x, y) for x, y in s[1:]) for s in c]
                for c in cs]

    def put(name, paths, extra, black_w, pp, sb_name=None):
        base = sb_name or name.split(".")[0]
        # The clip keys on the glyph's OWN name, upper-cased for the small-cap
        # slots (a.sc -> A), and NOT on sb_name. sb_name would be wrong twice
        # over: it would miss the ✕, which borrows the H's sidebearings, and it
        # would drag every accent in on the A's ticket. The clip is not free
        # even where it changes nothing -- it re-runs simplify, which at
        # wght 900 / CAST 0 closed the ring accent's counter and cost the
        # build its interpolation compatibility.
        own = name.split(".")[0]
        ck = own.upper() if len(own) == 1 else own
        # The STROKE keys on `ck` too, not on sb_name. Diagonals are cut ~3%
        # heavier (measured), and routing the lookup through sb_name quietly
        # denied that to every glyph that borrows another's sidebearings --
        # the ✕, the %, the 4 and the 7 were all coming out at the plain
        # stroke and reading visibly lighter than the letters beside them.
        cs = pen.cut(paths, stroke_for(ck, pp), pp, extra=extra,
                     clip=G.clip_for(ck, pp.cap))
        cs = wobble(name, cs, pp)
        sb = sidebearing(sb_name or name, pp)
        cs = [[(s[0],) + tuple((x + sb, y) for x, y in s[1:]) for s in c]
              for c in cs]
        out[name] = (cs, round(black_w + 2 * sb))

    for ch in CS.UPPER:
        put(ch, *G.build(ch, p), p)
        put(ch.lower() + ".sc", *G.build(ch, q), q, sb_name=ch)
    for dn in CS.DIGITS:
        put(dn, *G.build(dn, p), p, sb_name="H")
        put(dn + ".sc", *G.build(dn, q), q, sb_name="H")
    for name, _uni in CS.MARKS:
        if name == "space":
            out["space"] = ([], round(p.cap * 0.44))
            out["nbspace"] = ([], round(p.cap * 0.44))
            continue
        sbn = "O" if name in ("parenleft", "parenright", "question",
                              "percent", "degree") else "H"
        put(name, *G.build_mark(name, p), p, sb_name=sbn)
    for a in CS.ACCENTS:
        put(a, *G.build_accent(a, p), p, sb_name="A")
        put(a + ".sc", *G.build_accent(a, q), q, sb_name="A")

    # Ł / ł: the bar cuts THROUGH the stem, so it is drawn, not composed
    for nm, pp in (("Lslash", p), ("lslash.sc", q)):
        paths, extra, w = G.build("L", pp)
        bar = [(-pp.cap * 0.03, pp.cap * 0.30),
               (W["L"] * pp.cap * pp.width_scale * 0.66, pp.cap * 0.54)]
        put(nm, list(paths) + [bar], extra, w, pp, sb_name="L")

    # the beam's own worn T, kept as an ss01 alternate rather than the default
    cap, s, h = p.cap, p.s, p.s / 2
    tw = W["T"] * cap * p.width_scale
    put("T.worn",
        [[(0, cap - h), (tw, cap - h)], [(tw / 2, cap - h), (tw / 2, 0)],
         [(tw - h * 0.45, cap - h), (tw - h * 0.45, cap - h - cap * 0.12)]],
        [], tw, p, sb_name="T")

    # ---- the works number, both documented surrounds ---------------------
    # Huta Królewska's works number from the Polish Ministry of Railways is
    # 20. It appears in two different surrounds and the DATE decides which,
    # so neither is a stylistic variant of the other.
    #
    # The frame is the LIGHTEST element in the whole mark apart from the
    # arrow shaft -- 0.6-0.8 of the digit stroke -- which is why it is the
    # first thing to vanish as the roll wears.
    fr_w = s * 0.70

    # Digits inside either surround are SMALLER than the main line, 0.75-0.85
    # of cap height, and sit on the surround's own centre.
    # The digits inside a surround are the SECONDARY weight tier: the mill
    # name was cut heaviest and deepest, the codes and works-number digits at
    # 0.6-0.8 of it, the frame lighter still. Scaling the cap without scaling
    # the stroke is also what closed the counters of 8 and 1 at the black
    # masters -- a 0.82 cap carrying a 1.00 stroke is 22% heavier in effect.
    inner = replace(p, cap=cap * 0.82, stroke=p.stroke * 0.78)
    # Clearance between a digit and the surround. The framed digits bypass
    # `put()`, so they carry this themselves -- the first version forgot it
    # and the frame cut straight through the 2. Rendered at text size, 0.6 of
    # the digit stroke still read as a collision; plate 05 has visible air on
    # every side of the number inside its cell.
    clear = inner.s * 1.00

    # The band is DERIVED from the digits' real ink, not set to a fraction of
    # cap and hoped for. Set by hand it came out negative: the rules were
    # centred where the digit outlines already were, so the 2 and the 0 were
    # welded to the top and bottom of their own frame at every weight.
    #   ink  = digit cap + half a stroke each side (the cutter's own width)
    #   band = ink + clearance + half the frame stroke (its centreline)
    d_hi = cap * 0.82 + inner.s / 2
    d_lo = -inner.s / 2
    y0 = d_lo - clear * 0.85 - fr_w / 2
    y1 = d_hi + clear * 0.85 + fr_w / 2

    # Form 2 (ss02), 1937-39: the elongated TWO-CELL frame. Zoomed on plates
    # 05 (1937) and 07 (1939): a rounded-cornered rectangle with a generous
    # radius, the digits in the LEFT cell, a vertical DIVIDER stroke, and an
    # empty cell to the right of about the same width as the digit cell.
    #
    # Wes's plate catalogue describes this as "a stadium shape with the
    # numeral pushed into the left-hand half, right-hand half empty", with no
    # mention of the divider. The divider is plainly visible on both plates,
    # and otherwise the two descriptions are the same object -- left-pushed
    # numeral, generous radius, void to the right. So nothing here changes
    # shape; the empty cell gets sized from the digits instead of guessed.
    fh = y1 - y0
    r = fh * 0.30                      # corner radius, measured ~0.28 on 05
    # The end cap must be at least as wide as its own corner radius. At
    # cap*0.15 it was NARROWER than r, so the two corner arcs overlapped and
    # the cap bulged sideways straight over the first digit.
    fw = r * 1.08

    for dn in CS.DIGITS:
        paths, extra, _bw = G.build(dn, inner, cap=cap * 0.82)
        # MEASURE the ink, do not trust the builder's black width. That width
        # is the centreline span; the cutter adds half a stroke on each side,
        # and for some digits the drawn extent runs well past it. Taking it on
        # trust made the digits overflow their own advance and sit on top of
        # the frame.
        xs = [x for pth in paths for x, _y in pth] + [x for e in extra for x, _y in e]
        x_lo, x_hi = min(xs) - inner.s / 2, max(xs) + inner.s / 2
        shift = [[(x - x_lo + clear, y) for x, y in pth] for pth in paths]
        shext = [[(x - x_lo + clear, y) for x, y in e] for e in extra]
        adv = (x_hi - x_lo) + 2 * clear
        # ss02: the straight top and bottom rules span the whole advance, so
        # a run of any length gets one unbroken frame. They are cut at the
        # FRAME weight, not the digit weight -- visibly different on the rails.
        # The rules span the FULL advance: the cutter leaves butt ends, so
        # the ink stops exactly on the advance and consecutive framed digits
        # join into one unbroken rule however many of them are set.
        cs = pen.cut(shift
                     + [([(0, y0), (adv, y0)], fr_w), ([(0, y1), (adv, y1)], fr_w)],
                     inner.s, p, extra=shext)
        out[dn + ".frame"] = (cs, round(adv))
        # ss03: the same digit with no rules -- the ellipse carries the top
        out[dn + ".oval"] = (pen.cut(shift, inner.s, p, extra=shext), round(adv))

    # Mean framed-digit advance. Both surrounds size themselves off this, so
    # they hug the real digits rather than a guess at how big they are.
    dadv = (out["two.oval"][1] + out["zero.oval"][1]) * 0.5

    # The Form 2 end caps, now that the digit width is known. On plate 05 the
    # empty right cell measures 39px against a 38px digit cell -- so the void
    # is about as wide as the whole number, not a fixed slab. Sized on the
    # two-digit case, which is the documented one: the works number is 20 and
    # both plates carry exactly that.
    empty = fw + 2 * dadv
    for nm, side in (("framestart", -1), ("frameend", 1)):
        if side < 0:
            path = [(fw, y1), (r * 0.2, y1), (0, y1 - r * 0.2),
                    (0, y0 + r * 0.2), (r * 0.2, y0), (fw, y0)]
            path = G.smooth(path, [0, r, 0, r, 0, 0], 7)
            # advance carries the half-stroke so the cap does not bleed
            out[nm] = (pen.cut([path], fr_w, p), round(fw + fr_w / 2))
        else:
            # right end cap, then the divider, then the empty cell
            tot = fw + empty
            path = [(0, y1), (tot - r * 0.2, y1), (tot, y1 - r * 0.2),
                    (tot, y0 + r * 0.2), (tot - r * 0.2, y0), (0, y0)]
            path = G.smooth(path, [0, r, 0, r, 0, 0], 7)
            divider = [(fw * 0.72, y0), (fw * 0.72, y1)]
            out[nm] = (pen.cut([path, divider], fr_w, p), round(tot + fr_w / 2))

    # Form 1 (ss03), 1934-35 and again post-war: a true oval RING, slightly
    # wider than tall, hugging the digits. Drawn as two half-ellipses that
    # meet over the middle of a two-digit number -- the documented case --
    # so the top and bottom are genuinely CURVED, not a stadium's straight
    # rules. That is why the oval needs its own digits above: a straight rule
    # across the top would turn the ring straight back into a stadium.
    # The half-width comes from the actual framed-digit advance, so the ring
    # really does hug `20` rather than a guess at its size.
    # Two half-ellipses cannot simply butt onto the digits and still be one
    # ring: each half would only be as wide as its own advance, and you get
    # two parentheses with a gap between them, which is what the first
    # version drew. So each half is cut at the FULL ring radius and given a
    # small advance, letting it OVERHANG the digits. The overhang is where
    # the ring passes above and below them -- which is exactly what the ring
    # does on the casting.
    #
    # Evidence for keeping this form, against the catalogue's claim that the
    # surround is always the stadium: plates 06 (1934 and 1935) and 08 (1950)
    # carry a ROUND ⑳, not the boxed one, and plate 12's Ⓚ -- a different
    # mill, borrowed for its symbol only -- is a clean circle drawn tight
    # around a single glyph. Two surrounds, and the date picks which.
    #
    # The ring is sized for TWO digits and left there. Plate 12 shows it
    # tightening onto a single glyph, but 12 is another mill and the authority
    # order says borrow its symbol, never its proportions. The documented Huta
    # Królewska round form is ⑳ and nothing else, so a one-digit ring would be
    # machinery built for a case no plate in this pack actually shows.
    # The ring is an ELLIPSE, so it closes in above and below as it nears
    # each end. The bulge has to be generous enough that the digits sit
    # inside the part of the curve that is still tall enough for them.
    bulge = dadv * 0.95                # how far the ring stands proud of 20
    rx = bulge + dadv                  # half the whole ring, for two digits
    cy = (y0 + y1) / 2
    # ry is DERIVED, not chosen. An ellipse closes in as it runs out to its
    # end, so a ring only as tall as the stadium is already too low by the
    # time it passes the outer edge of the 2 and the 0 -- which is exactly
    # what it did: both digits stuck out through the curve. Solve for the ry
    # that still clears the digits at x = ±dadv, then keep it.
    #   half-height at x  =  ry * sqrt(1 - (x/rx)^2)
    need = (d_hi - d_lo) / 2 + clear * 0.85
    ry = max(fh / 2, need / math.sqrt(max(1e-6, 1 - (dadv / rx) ** 2)))
    for nm, side in (("ovalstart", -1), ("ovalend", 1)):
        a0, a1 = (G.TAU / 4, G.TAU * 3 / 4) if side < 0 else (-G.TAU / 4, G.TAU / 4)
        cx = rx if side < 0 else -dadv
        path = [(cx + rx * math.cos(a0 + (a1 - a0) * i / 28),
                 cy + ry * math.sin(a0 + (a1 - a0) * i / 28)) for i in range(29)]
        out[nm] = (pen.cut([path], fr_w, p), round(bulge))

    return out, p


# --------------------------------------------------------------------------
def make_ufo(loc, geo, p: Params):
    wght, cast, wdth = loc
    f = ufoLib2.Font()
    f.info.unitsPerEm = UPM
    f.info.ascender = ASC
    f.info.descender = DESC
    f.info.capHeight = CAP
    f.info.xHeight = XH
    f.info.italicAngle = 0
    f.info.familyName = FAMILY
    f.info.styleName = f"w{wght} c{cast} d{wdth}"
    f.info.versionMajor, f.info.versionMinor = 1, 0
    f.info.copyright = ("Copyright (c) 2026 Wes Oudshoorn "
                        "(https://github.com/wesoudshoorn). "
                        "Huta Krol. Drawn from a rolling mark on a steel beam "
                        "from Huta Krolewska (Koenigshuette), Chorzow, c.1935.")
    # OFL 1.1, but with NO reserved font name: "Waltz Work" is the reserved
    # name of the shipped family, and this is a different face.
    f.info.openTypeNameLicense = LICENSE
    f.info.openTypeNameLicenseURL = LICENSE_URL
    f.info.openTypeOS2Type = []  # fsType 0: installable embedding, as the OFL expects.
    f.info.openTypeNameDesigner = "extrapolated from the artefact"
    # family 2 latin text / 11 normal sans / weight any / 3 modern proportion.
    # NOT 9 in the proportion slot: 9 means monospaced, and this is not.
    f.info.openTypeOS2Panose = [2, 11, 5, 3, 2, 2, 2, 2, 2, 4]
    # one set of vertical metrics, used by every table, so hhea and OS/2 agree
    f.info.openTypeHheaAscender = ASC
    f.info.openTypeHheaDescender = DESC
    f.info.openTypeHheaLineGap = 0
    f.info.openTypeOS2TypoAscender = ASC
    f.info.openTypeOS2TypoDescender = DESC
    f.info.openTypeOS2TypoLineGap = 0
    f.info.openTypeOS2WinAscent = ASC
    f.info.openTypeOS2WinDescent = -DESC
    f.info.openTypeOS2Selection = [7]            # USE_TYPO_METRICS

    uni = {}
    for ch in CS.UPPER:
        uni[ch] = [ord(ch)]
        uni[ch.lower() + ".sc"] = [ord(ch.lower())]
    for i, dn in enumerate(CS.DIGITS):
        uni[dn] = [0x30 + i]
    for name, u in CS.MARKS:
        uni[name] = [u]
    uni["Lslash"] = [0x0141]
    uni["lslash.sc"] = [0x0142]
    uni["nbspace"] = [0x00A0]

    for name, (contours, adv) in geo.items():
        g = f.newGlyph(name)
        g.width = adv
        gp = g.getPen()
        for segs in contours:
            pen.draw(segs, gp)
        if name in uni:
            g.unicodes = uni[name]

    # NOTE: `.frame` and `.oval` digits draw their OWN digit, at 0.82 cap and
    # the secondary weight. They used to be rules only, with the full-size
    # digit added here as a component -- which, once they started drawing the
    # digit themselves, stamped a second full-size one straight on top. That
    # component is gone on purpose; do not put it back.

    # --- composites --------------------------------------------------------
    def compose(name, base, acc, u, where, small):
        if base not in f or acc not in f or name in f:
            return
        g = f.newGlyph(name)
        b, a = f[base], f[acc]
        bb, ab = b.getBounds(f), a.getBounds(f)
        if bb is None or ab is None:
            return
        g.width = b.width
        hgt = XH if small else CAP
        if where == "bottom" and acc.startswith("ogonek"):
            dx = bb.xMax - ab.xMax - hgt * 0.05
        else:
            dx = (bb.xMin + bb.xMax) / 2 - (ab.xMin + ab.xMax) / 2
        gp = g.getPen()
        gp.addComponent(base, (1, 0, 0, 1, 0, 0))
        gp.addComponent(acc, (1, 0, 0, 1, round(dx), 0))
        g.unicodes = [u]

    for base, acc, up, lo, where in CS.COMPOSITES:
        compose(f"{base}{acc}", base, acc, up, where, False)
        compose(f"{base.lower()}{acc}.sc", base.lower() + ".sc",
                acc + ".sc", lo, where, True)

    # --- ligatures ---------------------------------------------------------
    for name, comps, _feat, _why in CS.LIGATURES:
        if any(c not in f for c in comps) or name in f:
            continue
        g = f.newGlyph(name)
        gp = g.getPen()
        x = 0.0
        tight = p.cap * 0.115
        for i, c in enumerate(comps):
            dx = x - (tight if i else 0)
            gp.addComponent(c, (1, 0, 0, 1, round(dx), 0))
            x = dx + f[c].width
        g.width = round(x)

    f.features.text = feature_text()
    f.kerning.update(kerning(f, p))
    f.lib["public.glyphOrder"] = (
        ["space"] + list(CS.UPPER) + [c.lower() + ".sc" for c in CS.UPPER]
        + CS.DIGITS + [d + ".sc" for d in CS.DIGITS]
        + sorted(n for n in f.keys() if n not in
                 set(["space"]) | set(CS.UPPER)
                 | {c.lower() + ".sc" for c in CS.UPPER}
                 | set(CS.DIGITS) | {d + ".sc" for d in CS.DIGITS}))
    return f


# --------------------------------------------------------------------------
def add_prep(font):
    """Smart dropout control. Without this prep program thin stems vanish at
    small ppem on greyscale rasterisers — which matters here, because the Light
    master's stroke is 52 units on a 1000 upm.

    PUSHW 511 / SCANCTRL / PUSHB 4 / SCANTYPE
    """
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import ttProgram
    prog = ttProgram.Program()
    prog.fromBytecode([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D])
    t = newTable("prep")
    t.program = prog
    font["prep"] = t


# --------------------------------------------------------------------------
def feature_text():
    lig_rules = "\n".join(
        f"    sub {' '.join(c)} by {n};" for n, c, _f, _w in CS.LIGATURES)
    sc_up = " ".join(CS.UPPER)
    sc_lo = " ".join(c.lower() + ".sc" for c in CS.UPPER)
    dig = " ".join(CS.DIGITS)
    digf = " ".join(d + ".frame" for d in CS.DIGITS)
    digsc = " ".join(d + ".sc" for d in CS.DIGITS)
    digo = " ".join(d + ".oval" for d in CS.DIGITS)
    to_frame = "\n".join(f"    sub {d} by {d}.frame;" for d in CS.DIGITS)
    to_oval = "\n".join(f"    sub {d} by {d}.oval;" for d in CS.DIGITS)
    open_rule = "\n".join(
        f"    sub {d}.frame' by framestart {d}.frame;" for d in CS.DIGITS)
    close_rule = "\n".join(
        f"    sub {d}.frame' by {d}.frame frameend;" for d in CS.DIGITS)
    open_oval = "\n".join(
        f"    sub {d}.oval' by ovalstart {d}.oval;" for d in CS.DIGITS)
    close_oval = "\n".join(
        f"    sub {d}.oval' by {d}.oval ovalend;" for d in CS.DIGITS)
    return f"""
languagesystem DFLT dflt;
languagesystem latn dflt;
languagesystem latn PLK;
languagesystem latn NLD;
languagesystem latn DEU;

@digit = [{dig}];
@digitframe = [{digf}];
@digitoval = [{digo}];
@uc = [{sc_up}];
@sc = [{sc_lo}];
@digitsc = [{digsc}];

# Small caps sit in the lowercase slots, so typing lowercase already gives
# them. c2sc turns capitals into them; smcp is there so the pair behaves.
feature c2sc {{
    sub @uc by @sc;
    sub @digit by @digitsc;
}} c2sc;

feature smcp {{
    sub @uc by @sc;
    sub @digit by @digitsc;
}} smcp;

# Discretionary only. A caps face must never auto-ligate common pairs.
feature dlig {{
{lig_rules}
}} dlig;

feature ss01 {{
    featureNames {{ name "Worn T, down-turned arm"; }};
    sub T by T.worn;
}} ss01;

# The mill stamped its works number inside a surround — ⑳ on the 1934,
# 1935, 1937 and 1939 rails. A run of digits gets one frame, however many
# digits.
#
# Two things about the shape of this code are load-bearing:
#
# 1. The open and close rules are in SEPARATE lookups. In one lookup the
#    opening guard ("skip a digit that follows a digit") also suppressed the
#    closing rule everywhere but the first position, so the frame opened on
#    the left and never closed on the right.
# 2. Every lookup is named and defined in the order it has to run. OpenType
#    applies lookups in the order they are DEFINED, not the order a feature
#    lists them, so an inline rule would have run after these and the frame
#    pieces would have had nothing to match.
lookup toFrame {{
{to_frame}
}} toFrame;

lookup rectOpen {{
    ignore sub @digitframe @digitframe';
{open_rule}
}} rectOpen;

lookup rectClose {{
    ignore sub @digitframe' @digitframe;
{close_rule}
}} rectClose;

lookup toOval {{
{to_oval}
}} toOval;

lookup ovalOpen {{
    ignore sub @digitoval @digitoval';
{open_oval}
}} ovalOpen;

lookup ovalClose {{
    ignore sub @digitoval' @digitoval;
{close_oval}
}} ovalClose;

feature ss02 {{
    featureNames {{ name "Works-number frame"; }};
    lookup toFrame;
    lookup rectOpen;
    lookup rectClose;
}} ss02;

# The same number in the round surround — the other form on the castings.
# Two features, because the mill used both and neither is a variant of the
# other: the P.K.P. rails carry the round one, the beams the rectangle.
feature ss03 {{
    featureNames {{ name "Works-number, round surround"; }};
    lookup toOval;
    lookup ovalOpen;
    lookup ovalClose;
}} ss03;
"""


# --------------------------------------------------------------------------
def kerning(f, p: Params):
    """Spacing comes from the sidebearing model; this is the exception list on
    top of it. Values are given at cap 700 and scale with the master."""
    k = p.cap / 700.0
    pairs = {
        ("A", "V"): -58, ("A", "W"): -52, ("A", "Y"): -58, ("A", "T"): -62,
        ("A", "C"): -18, ("A", "G"): -18, ("A", "O"): -18, ("A", "Q"): -18,
        ("A", "U"): -12, ("A", "J"): -14,
        ("V", "A"): -58, ("W", "A"): -52, ("Y", "A"): -58, ("T", "A"): -62,
        ("L", "T"): -74, ("L", "V"): -62, ("L", "Y"): -62, ("L", "W"): -58,
        ("L", "O"): -24, ("L", "C"): -24, ("L", "G"): -24, ("L", "U"): -14,
        ("P", "A"): -52, ("F", "A"): -52, ("T", "O"): -20, ("T", "C"): -20,
        ("T", "G"): -20, ("T", "S"): -14, ("T", "U"): -14, ("T", "Y"): -8,
        ("T", "W"): -8, ("T", "V"): -8, ("T", "Z"): -10, ("T", "J"): -24,
        ("O", "A"): -18, ("O", "V"): -18, ("O", "W"): -16, ("O", "Y"): -18,
        ("O", "T"): -20, ("O", "X"): -16, ("O", "Z"): -10,
        ("D", "A"): -18, ("D", "V"): -16, ("D", "W"): -14, ("D", "Y"): -16,
        ("D", "Z"): -10, ("D", "T"): -16,
        ("R", "V"): -22, ("R", "W"): -20, ("R", "Y"): -22, ("R", "T"): -18,
        ("R", "O"): -10, ("R", "C"): -10, ("R", "G"): -10,
        ("K", "O"): -24, ("K", "C"): -24, ("K", "G"): -24, ("K", "Q"): -24,
        ("K", "U"): -14, ("K", "A"): -14, ("K", "V"): -10, ("K", "Y"): -10,
        ("K", "S"): -10, ("K", "T"): -6, ("K", "W"): -8,
        ("V", "O"): -18, ("W", "O"): -16, ("Y", "O"): -18, ("Y", "U"): -12,
        ("X", "O"): -16, ("X", "C"): -16, ("X", "G"): -16, ("X", "Q"): -16,
        ("S", "T"): -10, ("Z", "O"): -12, ("Z", "C"): -12,
        ("B", "V"): -14, ("B", "W"): -12, ("B", "Y"): -14, ("B", "A"): -10,
        ("N", "A"): -8, ("H", "A"): -8, ("M", "A"): -8, ("E", "A"): -8,
        ("C", "A"): -8, ("G", "A"): -8, ("U", "A"): -10,
        ("P", "O"): -8, ("F", "O"): -8, ("F", "T"): 6,
        # against the period, comma and quotes
        ("A", "period"): -50, ("A", "comma"): -50,
        ("V", "period"): -74, ("V", "comma"): -74,
        ("W", "period"): -66, ("W", "comma"): -66,
        ("Y", "period"): -78, ("Y", "comma"): -78,
        ("T", "period"): -74, ("T", "comma"): -74,
        ("L", "period"): -10, ("L", "comma"): -10,
        ("F", "period"): -60, ("F", "comma"): -60,
        ("P", "period"): -60, ("P", "comma"): -60,
        ("K", "period"): -28, ("R", "period"): -14,
        ("O", "period"): -18, ("D", "period"): -18,
        ("quotesingle", "A"): -56, ("quotedbl", "A"): -56,
        ("A", "quotesingle"): -56, ("A", "quotedbl"): -56,
        ("T", "quotesingle"): 8, ("T", "quotedbl"): 8,
        ("period", "quotesingle"): -44, ("period", "quotedbl"): -44,
        ("hyphen", "A"): -22, ("A", "hyphen"): -22,
        ("hyphen", "T"): -30, ("T", "hyphen"): -30,
        ("hyphen", "V"): -24, ("V", "hyphen"): -24,
        ("one", "one"): -22, ("period", "period"): -20,
        ("seven", "four"): -16, ("one", "four"): -14,
    }
    out = {}
    for (a, b), v in pairs.items():
        if a in f and b in f:
            out[(a, b)] = round(v * k)
        al, bl = _sc(a), _sc(b)
        if al in f and bl in f:
            out[(al, bl)] = round(v * k * SMALL)
    return out


def _sc(n):
    return n.lower() + ".sc" if len(n) == 1 and n.isalpha() else n


# --------------------------------------------------------------------------
def main():
    shutil.rmtree(SRC, ignore_errors=True)
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)

    print("pass 1: drawing masters")
    raw, params = {}, {}
    for wg in MASTER_WGHT:
        for ca in MASTER_CAST:
            for wd in MASTER_WDTH:
                geo, p = draw_master(wg, ca, wd)
                raw[(wg, ca, wd)] = geo
                params[(wg, ca, wd)] = p
    print(f"  {len(raw)} masters, {len(raw[DEFAULT_LOC])} drawn glyphs each")

    print("pass 2: harmonising")
    names = list(raw[DEFAULT_LOC].keys())
    fixed, broken, rotated = [], [], []
    for name in names:
        per = {loc: raw[loc][name][0] for loc in raw}
        new, changed = compat.harmonise(per)
        if changed is None:
            broken.append(name)
            continue
        if changed:
            fixed.append(name)
            per = new
        # index-align every glyph, not just the resampled ones: equal point
        # counts are necessary but not sufficient, the points also have to
        # pair up with the right partners
        per, moved = compat.align_starts(per, DEFAULT_LOC)
        if moved:
            rotated.append(name)
        for loc in raw:
            raw[loc][name] = (per[loc], raw[loc][name][1])
    print(f"  resampled for compatibility: {len(fixed)} -> {sorted(fixed)}")
    print(f"  start points re-indexed: {len(rotated)} glyphs")
    if broken:
        print(f"  !! contour count differs, cannot harmonise: {sorted(broken)}")

    print("pass 3: writing UFOs")
    doc = DesignSpaceDocument()
    for tag, name, mn, df, mx in (("wght", "Weight", 300, 400, 900),
                                  ("CAST", "Cast", 0, 55, 100),
                                  ("wdth", "Width", 85, 100, 115)):
        a = AxisDescriptor()
        a.tag, a.name = tag, name
        a.minimum, a.default, a.maximum = mn, df, mx
        a.labelNames = {"en": name}
        doc.addAxis(a)

    for loc in raw:
        wg, ca, wd = loc
        f = make_ufo(loc, raw[loc], params[loc])
        path = os.path.join(SRC, f"HutaKrol-w{wg}c{ca}d{wd}.ufo")
        f.save(path, overwrite=True)
        s = SourceDescriptor()
        s.path = path
        s.familyName = FAMILY
        s.styleName = f"w{wg} c{ca} d{wd}"
        s.location = {"Weight": wg, "Cast": ca, "Width": wd}
        if loc == DEFAULT_LOC:
            s.copyInfo = True
        doc.addSource(s)

    for style, wg, ca, wd in STYLE_MAP:
        i = InstanceDescriptor()
        i.familyName = FAMILY
        i.styleName = style
        i.name = f"{FAMILY} {style}"
        i.filename = f"instance_ufo/HutaKrol-{style.replace(' ', '')}.ufo"
        i.location = {"Weight": wg, "Cast": ca, "Width": wd}
        doc.addInstance(i)

    dsp = os.path.join(SRC, "HutaKrol.designspace")
    doc.write(dsp)
    print(f"  wrote {dsp}")
    return dsp


if __name__ == "__main__":
    dsp = main()
    print("\nbuilding variable font ...")
    r = subprocess.run([sys.executable, "-m", "fontmake", "-m", dsp,
                        "-o", "variable", "--output-path",
                        os.path.join(OUT, VF_NAME),
                        "--verbose", "WARNING"],
                       capture_output=True, text=True)
    print(r.stdout[-2500:])
    if r.returncode:
        print(r.stderr[-7000:])
        sys.exit(1)
    print("variable font ok ->", os.path.join(OUT, VF_NAME))

    # fontmake leaves STAT with an empty AxisValueArray, so apps show the axes
    # but cannot name a position on them. Fill it in, and name CAST in the
    # mill's own terms rather than "low/high".
    from fontTools.otlLib.builder import buildStatTable
    from fontTools.ttLib import TTFont
    path = os.path.join(OUT, VF_NAME)
    font = TTFont(path)
    buildStatTable(font, [
        {"tag": "wght", "name": "Weight", "values": [
            {"value": 300, "name": "Light"},
            {"value": 400, "name": "Regular", "flags": 0x2,
             "linkedValue": 700},
            {"value": 700, "name": "Bold"},
            {"value": 900, "name": "Black"},
        ]},
        {"tag": "CAST", "name": "Cast", "values": [
            {"value": 0, "name": "Crisp"},
            {"value": 55, "name": "Cast", "flags": 0x2},
            {"value": 100, "name": "Worn"},
        ]},
        {"tag": "wdth", "name": "Width", "values": [
            {"value": 85, "name": "Condensed"},
            {"value": 100, "name": "Normal", "flags": 0x2},
            {"value": 115, "name": "Expanded"},
        ]},
    ], elidedFallbackName="Regular")

    # fontmake names the default instance after its master ("w400 c55 d100").
    # The spec wants the default instance's subfamily to be name ID 2 or 17.
    nt = font["name"]
    nt.setName("Huta Krol", 1, 3, 1, 0x409)
    nt.setName("Regular", 2, 3, 1, 0x409)
    nt.setName("Huta Krol Regular", 4, 3, 1, 0x409)
    nt.setName("HutaKrol-Regular", 6, 3, 1, 0x409)
    nt.setName("Huta Krol", 16, 3, 1, 0x409)
    nt.setName("Regular", 17, 3, 1, 0x409)
    # Macintosh-platform name records are dead weight and fontbakery fails
    # them; the Windows records are what every modern app reads.
    nt.names = [r for r in nt.names if r.platformID != 1]
    # The licence has to survive into the binary, so write it after the strip.
    nt.setName(LICENSE, 13, 3, 1, 0x409)
    nt.setName(LICENSE_URL, 14, 3, 1, 0x409)
    font["OS/2"].fsType = 0

    add_prep(font)
    font.save(path)
    font.flavor = "woff2"
    font.save(path.replace(".ttf", ".woff2"))
    print("STAT filled in; woff2 written")

    print("\nbuilding static instances ...")
    static = os.path.join(OUT, "static")
    for f in glob.glob(os.path.join(static, "*.ttf")):
        os.remove(f)
    r = subprocess.run([sys.executable, "-m", "fontmake", "-m", dsp, "-i",
                        "-o", "ttf", "--output-dir", static,
                        "--verbose", "WARNING"],
                       capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-4000:])
        sys.exit(1)
    for f in sorted(glob.glob(os.path.join(static, "*.ttf"))):
        sf = TTFont(f)
        sf["name"].names = [n for n in sf["name"].names if n.platformID != 1]
        add_prep(sf)
        sf.save(f)
    print(f"  {len(glob.glob(os.path.join(static, '*.ttf')))} static instances")
