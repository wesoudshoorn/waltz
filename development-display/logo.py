#!/usr/bin/env python3
"""Draw the site mark: WALTZ, a block, WORKS.

    python development-display/logo.py           writes dist/logo.svg, dist/icon.svg and the icons below
    python development-display/logo.py --check   fails if a file is not what this script draws,
                                                 or if the site header no longer sets the same mark

The mark grew from the second round of logo ideas, "Square in the wordmark": the two words in
capitals, in the font's own letters at weight 820 with the font's own kerning, and between them
a block as tall as the capitals and half as wide again. Nothing is traced or drawn by hand.

The site header sets the same mark in live type, so it takes the colour of the page it is on:
shell.py writes the link and dist/system.css sizes the block. logo.svg is one drawing of it as
curves, for use anywhere the web font is not. icon.svg is a square of the same orange, for the browser tab.
--check ties the three together, so a changed number here is a failed check there.

The same square is written in the formats other places ask for: favicon.ico for anything
that fetches /favicon.ico without reading the page, apple-touch-icon.png for a phone's home
screen, and icon-192.png and icon-512.png for site.webmanifest, which names the site.

The earlier mark, the W on a roll, is in record/design/logo-round-5.html and in this file's history.

Needs fontTools (development-display/requirements.txt).
"""
import json
import struct
import sys
import zlib
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
font = dist / 'WaltzWorks-Display.ttf'
hot = '#ff602a'
ink = '#141513'
# The square icon in pixels: the home screen of a phone, then the two sizes a manifest asks for.
SQUARES = {'apple-touch-icon.png': 180, 'icon-192.png': 192, 'icon-512.png': 512}
# The sizes inside favicon.ico.
ICO = (16, 32, 48)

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


def square(size):
    """A square of the orange as a PNG."""
    def chunk(tag, data): return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    row = b'\0' + bytes.fromhex(hot[1:]) * size
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(row * size, 9)) + chunk(b'IEND', b''))


def pixels(png):
    """The size and the pixels of a PNG written by square(). Two machines can pack the same pixels differently."""
    try:
        return png[16:24], zlib.decompress(png[41:41 + struct.unpack('>I', png[33:37])[0]])
    except (struct.error, zlib.error):
        return None


def favicon():
    """The same square as an ICO file, in plain bitmaps so that every reader opens it."""
    red, green, blue = bytes.fromhex(hot[1:]); entries = b''; images = b''
    for size in ICO:
        mask = bytes((size + 31) // 32 * 4) * size
        image = struct.pack('<IiiHHIIiiII', 40, size, 2 * size, 1, 32, 0, 4 * size * size + len(mask), 0, 0, 0, 0) + bytes((blue, green, red, 255)) * size * size + mask
        entries += struct.pack('<BBBBHHII', size, size, 0, 0, 1, 32, len(image), 6 + 16 * len(ICO) + len(images)); images += image
    return struct.pack('<HHH', 0, 1, len(ICO)) + entries + images


def manifest():
    icons = [{'src': '/icon.svg', 'type': 'image/svg+xml', 'sizes': 'any'}]
    icons += [{'src': '/' + name, 'type': 'image/png', 'sizes': f'{size}x{size}', 'purpose': 'any maskable'} for name, size in SQUARES.items() if name.startswith('icon-')]
    return json.dumps({'name': 'Waltz Works', 'short_name': 'Waltz Works', 'description': 'A variable display typeface drawn from the marks of a steel mill.',
                       'start_url': '/', 'display': 'browser', 'background_color': ink, 'theme_color': ink, 'icons': icons}, indent=1) + '\n'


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
    files = {'logo.svg': logo, 'icon.svg': icon, 'site.webmanifest': manifest(), 'favicon.ico': favicon()}
    files.update((name, square(size)) for name, size in SQUARES.items())
    return files, header


def main():
    files, header = draw(); check = '--check' in sys.argv; wrong = []
    for name, made in files.items():
        target = dist / name; data = made.encode() if isinstance(made, str) else made
        if check:
            have = target.read_bytes() if target.exists() else b''
            same = pixels(have) == pixels(data) if name.endswith('.png') else have == data
            if not same: wrong.append(f'dist/{name} is not what logo.py draws. Run python development-display/logo.py.')
        else:
            target.write_bytes(data)
    for name, lines in header.items():
        source = (root / name).read_text()
        wrong += [f'{name} no longer has: {line}' for line in lines if line not in source]
    if wrong: sys.exit('\n'.join(wrong))
    print(('Checked ' if check else 'Wrote ') + ', '.join(files) + ' and the header that sets the same mark.')


if __name__ == '__main__':
    main()
