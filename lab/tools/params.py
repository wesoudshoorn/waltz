"""Design parameters for Huta Król.

Every number traces back to research/MEASUREMENTS.md, which in turn comes off
the perspective-corrected photograph, cross-checked against the twelve
reference castings in source/refs/.

The two axes are mechanical, not typographic habit:

  wght  how deep the letters are cut and how much hot scale and paint have
        filled them in.  Drives stroke width only.

  CAST  the cutter and the roll.  0 = a small, sharp cutter on a fresh roll.
        100 = a worn roll with a large radius: joins fillet out, terminals
        round over, the whole stroke swells.  This is the axis that carries
        the artefact's identity, so it is the one the specimen leads with.

  wdth  the mill cut marks at several sizes; the beam's own rhythm is held
        (the narrow K, the wide T and A keep their *ratios* at every width).
"""
from dataclasses import dataclass, field, replace

UPM = 1000
CAP = 700
ASC = 1120         # The accents are DETACHED from the letter by half a stroke
                   # (two grooves that approach each other leave a thin land
                   # of roll surface, which spalls). That gap scales with the
                   # stroke, so the heavier the master the higher the accent
                   # sits: measured yMax is 1097 at Black Worn. The ascender
                   # has to cover the HEAVIEST master, not the default one,
                   # plus the per-letter wander below, which can lift a glyph
                   # another 1% of cap. 1100 was not enough once WANDER went in.
DESC = -280     # The deepest thing in the font is not a descender at all: it
                # is the bottom of the ss03 works-number RING, which has to
                # stand clear of digits set at 0.82 cap. Measured yMin is -269
                # at Black Worn. Like ASC, this covers the heaviest master.
XH = 500           # small-cap height, used for the lowercase slots
OVERSHOOT = 10

# --- axis extremes ---------------------------------------------------------
WGHT = (300, 400, 900)        # min, default, max
CAST = (0, 55, 100)           # min, default (the beam's own state), max
WDTH = (85, 100, 115)


def lerp(a, b, t):
    return a + (b - a) * t


@dataclass
class Params:
    # weight
    stroke: float = 88.0           # measured 0.125 * cap
    diag_boost: float = 1.03       # measured: diagonals run ~3% heavier

    # the cast / cutter axis
    join_radius: float = 32.0      # minimum INTERNAL radius. The roll-cracking
                                   # constraint. Never zero.
    term_radius: float = 15.0      # outer corner softening at terminals
    swell: float = 1.0             # stroke multiplier from roll wear
    wear: float = 0.55             # CAST as 0..1, for glyph-level staging
    wear_late: float = 0.31        # the late stage only: 0 until the roll is a
                                   # third gone, then rises to 1

    # proportion
    cap: float = CAP
    xh: float = XH
    overshoot: float = OVERSHOOT
    width_scale: float = 1.0       # the wdth axis

    # vertical landmarks, as fractions of cap
    h_bar: float = 0.52            # H, E, F crossbar centre
    # A's bar sits LOW, 28-33% of cap. Not a style choice: a mid-height bar
    # under a wide apex leaves a thin land of roll surface between bar and
    # apex, grooved on both sides, and that is the first thing to break.
    a_bar: float = 0.305
    # K's arm and leg meet the stem at ONE node at 55-60% of cap, measured
    # across the castings. The node is a rounded blob because a cutter cannot
    # cut a clean three-way junction -- same phenomenon as the X's centre.
    k_joint: float = 0.57
    r_bowl: float = 0.53           # R bowl bottom, above baseline
    p_bowl: float = 0.50
    b_waist: float = 0.50
    g_bar: float = 0.42            # G's bar, above baseline

    # spacing, in units (see MEASUREMENTS.md: cuts too close weaken the roll)
    sb_flat: float = 66.0
    sb_round: float = 56.0
    sb_diag: float = 42.0

    def at_cap(self, f):
        return f * self.cap

    @property
    def s(self):
        return self.stroke * self.swell

    @property
    def sd(self):
        """Diagonal stroke."""
        return self.s * self.diag_boost


def params_for(wght=400, cast=55, wdth=100) -> Params:
    """Build the parameter set for a point in the design space."""
    # weight: 300 -> 900 maps to stroke 0.075 .. 0.205 of cap
    if wght <= 400:
        t = (wght - 300) / 100.0
        stroke = lerp(0.075, 0.125, t) * CAP
    else:
        t = (wght - 400) / 500.0
        stroke = lerp(0.125, 0.178, t) * CAP

    # --- the wear physics, staged -----------------------------------------
    # A roll does not wear evenly in effect. What goes, goes in this order:
    #   1. outer corners round over      (term_radius, from the very first pass)
    #   2. inner angles fill with scale  (join_radius, from the very first pass)
    #   3. fine detail dies              (wear_late: nothing until the roll is a
    #                                     third gone, then the arrow's head
    #                                     blunts, G's bar pulls in, the acute
    #                                     shortens and flattens)
    #   4. the whole stroke swells       (swell, the last and coarsest effect)
    c = cast / 100.0
    late = max(0.0, (c - 0.35) / 0.65)
    swell = lerp(1.0, 1.13, c)
    p = Params(
        stroke=stroke,
        # a fresh, small cutter leaves a tight fillet; a worn roll a fat one
        join_radius=lerp(0.016, 0.085, c) * CAP,
        term_radius=lerp(0.004, 0.072, c) * CAP,
        swell=swell,
        wear=c,
        wear_late=late,
        width_scale=wdth / 100.0,
    )
    # Note what this does NOT do. The cutter positions on the roll do not move
    # as it wears, so the black width of a letter is set by the width table and
    # is independent of stroke: a letter gets fatter inwards, eating its own
    # counter, and its outer box does not move. Advance widths are therefore
    # constant along wght and CAST — text does not reflow when you pull either
    # slider, only when you pull wdth. That is the artefact's behaviour, not a
    # convenience.
    return p


# --- width table -----------------------------------------------------------
# Black width of the glyph as a fraction of cap height. The narrow/wide split
# is the artefact's own rhythm, not a normalised grid: straight-sided letters
# cluster at 0.58-0.64, T and A jump to ~0.80. See MEASUREMENTS.md.
W = {
    "A": 0.80, "B": 0.62, "C": 0.62, "D": 0.64, "E": 0.55, "F": 0.53,
    "G": 0.64, "H": 0.63, "I": 0.00, "J": 0.50, "K": 0.575, "L": 0.55,
    "M": 0.80, "N": 0.63, "O": 0.64, "P": 0.60, "Q": 0.64, "R": 0.62,
    # X: the ✕ mark measures 1.17 of its height on plate 03. The LETTER is the
    # index's extrapolation from it -- "the same crossing, brought down to
    # normal cap height and slightly narrowed" -- so it is narrowed, to 0.72,
    # and not one step further to sit level with H. It stays the widest letter
    # in the alphabet after W, T, A and M, which is the point.
    "S": 0.56, "T": 0.80, "U": 0.58, "V": 0.74, "W": 1.02, "X": 0.72,
    "Y": 0.70, "Z": 0.58,
    "zero": 0.62, "one": 0.30, "two": 0.60, "three": 0.60, "four": 0.64,
    "five": 0.60, "six": 0.62, "seven": 0.58, "eight": 0.60, "nine": 0.62,
}

# sidebearing class per glyph
SB = {
    "flat": "BDEFHIKLMNPRU",
    "round": "CGJOQS",
    "diag": "AVWXYZT",
}


def sidebearing(name, p: Params):
    ch = name if len(name) == 1 else ""
    if ch and ch in SB["diag"]:
        return p.sb_diag
    if ch and ch in SB["round"]:
        return p.sb_round
    return p.sb_flat


# --------------------------------------------------------------------------
# a millimetre of hand wander
# --------------------------------------------------------------------------
# The castings wander by about 4.5% of cap height: baselines not level, letter
# heights varying, the odd letter a degree or two off vertical. Reproducing all
# of it gives an unusable typeface; reproducing none of it gives a dead one.
# So keep roughly a millimetre of it at cap-height scale -- but keep it PER
# LETTER, not per occurrence.
#
# That is not a compromise, it is how the medium behaves. The toolmaker cut
# each letter into the face of the roll exactly once. Every beam that roll ever
# stamped carried that same letter with that same wobble. A random jitter would
# be the lie here; a fixed one per letter is the truth, and it is the only
# version a font can express anyway.
#
# The wobble is IDENTICAL at all 27 masters -- it is applied to the finished
# outline, after the fillet pass -- so it cannot touch interpolation.
WANDER_DY = 0.010          # vertical placement, +/- fraction of cap
WANDER_ROT = 0.40          # rotation, +/- degrees
WANDER_SY = 0.006          # letter height, +/- fraction

# Frames, rules and the works-number digits are excluded: a frame that wobbled
# would not join up with the next one, and the rules would step at every digit.
NO_WANDER = ("framestart", "frameend", "ovalstart", "ovalend", "space")


def wander(name):
    """(dy_fraction, degrees, sy_fraction) for a glyph. Deterministic.

    Keyed on the base glyph name with crc32 -- Python's own hash() is salted
    per process, so it would give a different font on every build.
    """
    import zlib
    base = name.split(".")[0]
    if base in NO_WANDER or name.endswith((".frame", ".oval")):
        return (0.0, 0.0, 0.0)
    v = zlib.crc32(base.encode())

    def pick(shift, amp):
        return (((v >> shift) & 0x3FF) / 1023.0 * 2.0 - 1.0) * amp

    return (pick(0, WANDER_DY), pick(10, WANDER_ROT), pick(20, WANDER_SY))
