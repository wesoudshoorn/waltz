#!/usr/bin/env python3
"""Draw the site mark: WALTZ, a block, WORKS.

    python development-display/logo.py           writes dist/logo.svg and dist/icon.svg
    python development-display/logo.py --check   fails if either file is not what this script draws,
                                                 or if the site header no longer sets the same mark

The mark grew from the second round of logo ideas, "Square in the wordmark": the two words in
capitals, in the font's own letters at weight 820 with the font's own kerning, and between them
a block as tall as the capitals and half as wide again. Nothing is traced or drawn by hand.

The site header sets the same mark in live type, so it takes the colour of the page it is on:
shell.py writes the link and dist/system.css sizes the block. logo.svg is one drawing of it as
curves, for use anywhere the web font is not. icon.svg is a square of the same orange, for the browser tab.
--check ties the three together, so a changed number here is a failed check there.

The earlier mark, the W on a roll, is in record/design/logo-round-5.html and in this file's history.

Needs fontTools (development-display/requirements.txt).
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
font = dist / 'WaltzWork-Display.ttf'
hot = '#ff602a'

# The header's own weight. Width, roundness and the rest are the font's defaults.
WEIGHT = 820
WORDS = ('WALTZ', 'WORKS')
# The block is as tall as a capital and WIDE times as wide. GAP is the clear space on each side
# of it, measured from the letters' own side bearings, in font units of 1000.
WIDE = 1.5
GAP = 160


def number(x):
    text = ('%.1f' % x).rstrip('0').rstrip('.')
    return '0' if text in ('-0', '') else text


def em(units, upm):
    """A length in font units as the CSS writes it: four decimals, no leading zero."""
    return ('%.4f' % (units / upm)).lstrip('0') + 'em'


def kerning(one):
    """The kerning between two glyphs, read from the font's own pair table."""
    lookups = []
    table = one['GPOS'].table
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern':
            lookups += [i for i in record.Feature.LookupListIndex if i not in lookups]
    subtables = []
    for i in lookups:
        for sub in table.LookupList.Lookup[i].SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if sub.LookupType == 2: subtables.append(sub)

    def value(left, right):
        for sub in subtables:
            if left not in sub.Coverage.glyphs: continue
            if sub.Format == 1:
                for pair in sub.PairSet[sub.Coverage.glyphs.index(left)].PairValueRecord:
                    if pair.SecondGlyph == right: return (pair.Value1.XAdvance or 0) if pair.Value1 else 0
            else:
                first = sub.ClassDef1.classDefs.get(left, 0); second = sub.ClassDef2.classDefs.get(right, 0)
                record = sub.Class1Record[first].Class2Record[second]
                amount = (record.Value1.XAdvance or 0) if record.Value1 else 0
                if amount or second: return amount
        return 0
    return value


def word(one, text, at):
    """One word as SVG path data, its first letter's origin at x = `at`. Returns the data and the width."""
    cmap = one.getBestCmap(); glyphs = one.getGlyphSet(); kern = kerning(one); cap = one['OS/2'].sCapHeight
    names = [cmap[ord(c)] for c in text]; x = at; out = []
    for i, name in enumerate(names):
        pen = DecomposingRecordingPen(glyphs); glyphs[name].draw(pen)
        def point(p): return number(x + p[0]) + ' ' + number(cap - p[1])
        for op, points in pen.value:
            if op == 'moveTo': out.append('M' + point(points[0]))
            elif op == 'lineTo': out.append('L' + point(points[0]))
            elif op == 'qCurveTo':
                off, end = points[:-1], points[-1]
                for j, control in enumerate(off):
                    to = end if j == len(off) - 1 else ((control[0] + off[j + 1][0]) / 2, (control[1] + off[j + 1][1]) / 2)
                    out.append('Q' + point(control) + ' ' + point(to))
            elif op == 'closePath': out.append('Z')
        x += glyphs[name].width + (kern(name, names[i + 1]) if i + 1 < len(names) else 0)
    return ''.join(out), x - at


def draw():
    one = instancer.instantiateVariableFont(TTFont(font), dict(wght=WEIGHT, wdth=100, RNDS=50, HAND=0, XBAR=0, slnt=0))
    cap = one['OS/2'].sCapHeight; upm = one['head'].unitsPerEm
    first, a = word(one, WORDS[0], 0)
    block = a + GAP; across = cap * WIDE
    second, b = word(one, WORDS[1], block + across + GAP)
    width = block + across + GAP + b
    logo = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {number(width)} {cap}" role="img" aria-label="Waltz Works">'
            f'<path fill="currentColor" d="{first}{second}"/>'
            f'<rect x="{number(block)}" width="{number(across)}" height="{cap}" fill="{hot}"/></svg>\n')
    icon = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16" fill="{hot}"/></svg>\n'
    # What the header must say for the live mark to be this drawing.
    header = {
        'dist/system.css': [f'.site-head .brand i{{width:{em(across, upm)};height:{em(cap, upm)};margin-inline:{em(GAP, upm)};background:var(--hot)}}',
                            f'font-weight:{WEIGHT};letter-spacing:0;font-kerning:normal',
                            # The same height again, rounded to a whole screen pixel so the block is never a row short.
                            f'.site-head .brand i{{--dot:1px;height:round({em(cap, upm)},var(--dot))}}'],
        'development-display/shell.py': ['aria-label="Waltz Works home">Waltz <i aria-hidden="true"></i>Works</a>'],
    }
    return {'logo.svg': logo, 'icon.svg': icon}, header


def main():
    files, header = draw(); check = '--check' in sys.argv; wrong = []
    for name, text in files.items():
        target = dist / name
        if check:
            if not target.exists() or target.read_text() != text: wrong.append(f'dist/{name} is not what logo.py draws. Run python development-display/logo.py.')
        else:
            target.write_text(text)
    for name, lines in header.items():
        source = (root / name).read_text()
        wrong += [f'{name} no longer has: {line}' for line in lines if line not in source]
    if wrong: sys.exit('\n'.join(wrong))
    print(('Checked ' if check else 'Wrote ') + ', '.join(files) + ' and the header that sets the same mark.')


if __name__ == '__main__':
    main()
