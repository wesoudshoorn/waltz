"""Why does a shape miss the drawing? Three causes need three different fixes, so they are
kept apart. A hint for a person, never part of the verdict.

  width floor    the drawing stops narrowing (heavy W, M and others), and a straight blend
                 between width masters overshoots it. Detected reliably.
  radius clamp   the drawing itself bends or steps between masters as corner radii hit limits
  point pairing  the drawing moves smoothly enough, but the font pairs the wrong points

The last two cannot be told apart from outlines alone (a morph test was tried and called
8's proven pairing defect a clamp), so pairing is named only where it is established.
"""
import numpy as np

from .locations import MASTER_LOCS, Masters
from .register import CORRESPONDENCE

FLOOR = dict(W=0.93, M=0.89)  # the floor sits at wdth = 4.9t / this, at any roundness


def diagnose(src, name, loc, masters=None, limit=2.0):
    masters = masters or Masters()
    loc = {**loc, 'HAND': 0, 'slnt': 0}
    weights = masters.weights(loc)
    if len(weights) < 2:
        return 'at a master: the master drawing itself differs'
    x = lambda rings, a: np.array([min(r[:, 0].min() for r in rings), max(r[:, 0].max() for r in rings), a], dtype=float)
    bend = float(np.abs(x(*src.glyph(name, loc)) - sum(k * x(*src.glyph(name, MASTER_LOCS[i])) for i, k in weights.items())).max())
    family = name.split('.')[0]
    note = ''
    if family in FLOOR:
        note = f' ({family} floor at this weight: wdth {4.9 * src.stroke(loc["wght"]) / FLOOR[family]:.1f})'
    if bend > limit:
        return f'width floor or other width clamp: the drawing\'s width bends {bend:.0f} units between masters{note}'
    if name in CORRESPONDENCE and CORRESPONDENCE[name]['between'](loc):
        return 'point pairing (established defect); width is not the cause'
    return f'not width: point pairing or a radius clamp, the referee cannot tell which{note}'
