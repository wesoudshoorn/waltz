"""Where 0.88 is *specifically established* to be wrong. Only here can a difference from
0.88 be a correction. Being closer to the drawing anywhere else is not enough: the shipped
font misses the drawing by more than 2 units across most of its design space.

Add to this list only with proof, and say what the proof is.
"""

# 1. Ten symbols where build.py silently borrows a neighbouring master's drawing because the
#    contour directions differ. 116 of 960 master drawings; the referee re-derives which.
SUBSTITUTED = ['percent', 'uni2473', 'uni22EE', 'dollar', 'twothirds', 'uni246B', 'uni246D', 'uni246E', 'uni2470', 'OSFraction']
SUBSTITUTED += [n + '.mono' for n in SUBSTITUTED]


def _round_side(loc):
    """Strictly between the square (0) and round (50) masters, where the points are paired."""
    return 0 < loc['RNDS'] < 50


# 2. Points paired wrongly between the square and round masters. Proven against the drawing:
#    8 at 600/125: point 287 joins 288 by a 267 unit wall on the square side, a 21 unit chord on
#    the round side. Beam 8: points 426-427 jump from the roof of the hole to its upper left arc.
CORRESPONDENCE = {
    'eight': dict(title='8, lower counter, right side (0.88 points 287→288)', between=_round_side, half=lambda y: y < 520),
    'eight.beam': dict(title='Beam 8, upper hole (0.88 points 426→427)', between=_round_side, half=lambda y: y > 480),
}
for _n in list(CORRESPONDENCE):
    CORRESPONDENCE[_n + '.mono'] = CORRESPONDENCE[_n]

# 3. The Ķ mark runs into the lower arm of the flat K at 950/80, 1000/80 and 1000/100.
#    A candidate may move these to stop the collision.
COLLIDING = ['uni0136.flat', 'uni0136.flat.mono']


def in_region(loc, region):
    """Is this setting inside a declared change? {} means everywhere. With several limits,
    any one is enough, unless "all" is set: then every limit has to hold."""
    if not region:
        return True
    hits = [test for key, test in (('wdth_below', loc['wdth'] < region.get('wdth_below', 0)),
                                   ('wght_above', loc['wght'] > region.get('wght_above', 0))) if key in region]
    return all(hits) if region.get('all') else any(hits)
