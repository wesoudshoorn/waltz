"""Shape and measure the shipped RY, VY, YV and I pairs.

Run after building the variable TTF. The bar changes the space around an I,
so both cv09 values are checked. No changes to the font or site are made.
"""
from functools import lru_cache
from itertools import product

from film.faces import Font
from spacing import TTFont, dist, np, profile

path = dist / 'WaltzWorks-Display.ttf'
font = Font(path)
tt = TTFont(path)
letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZĄĆĘŁŃÓŚŹŻ'
pairs = ['RY', 'VY', 'YV'] + [a + 'I' for a in letters] + ['I' + b for b in letters if b != 'I']
line = ' '.join(pairs)


def adjustments(axes, features):
    run = font.shape(line, axes, features)
    reference = font.shape(line, axes, {**features, 'kern': 0})
    assert len(run) == len(reference) == 3 * len(pairs) - 1
    return {p: a.adv - b.adv for p, a, b in zip(pairs, run[::3], reference[::3])}


def check():
    count = 0
    minimum = float('inf')
    location = None
    for w, d in product([100, 400, 750, 900, 1000], [80, 100, 125]):
        base = dict(wght=w, wdth=d)
        for beam, barred in product((0, 1), repeat=2):
            options = dict(ss11=beam, cv09=barred)
            delta = adjustments(base, options)
            assert delta['RY'] < delta['VY'] < 0 and delta['YV'] < 0, (base, options, delta)
            for p in ('TI', 'IT', 'IY', 'YI', 'IV', 'VI'):
                assert -30 <= delta[p] < 0, (p, base, options)
            for p in ('HI', 'IH', 'IN', 'NI', 'IO', 'OI'):
                assert delta[p] < 0 if barred else delta[p] == 0, (p, base, options)
            assert not any(adjustments(base, {**options, 'ss12': 1}).values())
        for r, (slant, hand) in product([0, 50, 60], [(0, 0), (-6, 100), (6, 100)]):
            loc = dict(**base, RNDS=r, slnt=slant, HAND=hand)
            glyphs = tt.getGlyphSet(location=loc)

            @lru_cache(None)
            def edge(name):
                return profile(glyphs, name)

            for beam, barred, alt in product([0, 1], [0, 1], [0, 1, 2]):
                opts = dict(ss11=beam, cv09=barred, cv01=alt, cv02=alt, cv05=alt, cv11=alt % 2, HSET=1)
                shaped = font.shape(line, loc, opts)
                for pair, a, b in zip(pairs, shaped[::3], shaped[1::3]):
                    left, right = map(tt.getGlyphName, (a.name, b.name))
                    kern = a.adv - glyphs[left].width
                    # Compare the actual ink profiles at each scanline,
                    # including contextual baseline shifts and left offsets.
                    gap = edge(left)[1] + np.roll(edge(right)[0], b.dy - a.dy) + kern + b.dx - a.dx
                    nearest = float(gap.min())
                    if nearest < minimum:
                        minimum = nearest
                        location = (pair, loc, opts)
                    count += 1
    assert minimum > 0, (minimum, location)
    print(f'{count:,} shaped pairs. Smallest clearance {minimum:.1f} units at {location}.')


if __name__ == '__main__':
    check()
