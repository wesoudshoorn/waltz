"""The jag sweep as a report: what people see first, then nicks and steps before sharper joins.
Distance is printed and never ranks."""
import base64, csv, html, io, json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import geometry as G, jags
from .fonts import Font

CAVEAT = ('Every hit needs an eye. This check also flags deliberate cleanups: where a ledge was removed '
          'or a corner moved, the clean new corner is listed as "new". It only sees joins that got sharper, '
          'not softer. It ignores anything within 1 unit of the release outline or under 14 degrees sharper, '
          'and it says nothing about a letter that did not change. A flaw the release has too, but '
          'more than 22 units away (a bump that slides with weight), is listed as "new". '
          'Each place is listed once, at its worst sampled setting (the true peak may lie between samples), and faults within '
          'about 40 units of each other count as one.')
BASIC = set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.,:;!?\'"‘’“”-–—()[]{}/\\&@#%$€£+=*_…·•|<>~^`§©®™№°')
TIERS = ('Letters, digits and punctuation, at the settings people start on',
         'Letters, digits and punctuation, at other settings',
         'Other characters, at the settings people start on',
         'Everything else: other settings, alternates, mono and boxed forms')
START = [dict(wght=w, wdth=100, RNDS=50, XBAR=0, HAND=0, slnt=0) for w in (750, 400)]
SIDE = 220
EMBED = 600


def crop(font, name, loc, at, half):
    font.at(loc)
    big = SIDE * 3
    acc, s = np.zeros((big, big), int), big / (2 * half)
    for c in font.outline(name):
        r = G.flatten(c)
        m = Image.new('L', (big, big), 0)
        ImageDraw.Draw(m).polygon([((x - at[0] + half) * s, (at[1] + half - y) * s) for x, y in r], fill=1)
        acc += np.array(m, int) * (1 if G.area(r) > 0 else -1)
    return Image.fromarray(np.where(acc != 0, 25, 255).astype(np.uint8)).resize((SIDE, SIDE), Image.LANCZOS)


def at_start(old, new, p):
    """The same place at the first starting setting where it is jagged: (setting, hit), or None."""
    for loc in START:
        old.at(loc), new.at(loc)
        a, b = old.outline(p['glyph']), new.outline(p['glyph'])
        if not b:
            continue
        x = np.concatenate([c[:, 0::2].ravel() for c in b])
        for h in jags.find([G.flatten(c) for c in a], [G.flatten(c) for c in b]):
            if abs((h[3] - x.min()) / max(1.0, np.ptp(x)) - p['u']) < 0.07 and abs(h[4] / 1400 - p['v']) < 0.05:
                return loc, h
    return None


def setting(loc):
    s = f"wght {loc['wght']:g} · wdth {loc['wdth']:g} · RNDS {loc['RNDS']:g} · XBAR {loc['XBAR']:g}"
    return s + ''.join(f" · {a} {loc[a]:g}" for a in ('HAND', 'slnt') if loc[a])


def write(found, out):
    data = json.loads(Path(found).read_text())
    old, new = (Font(Path(data[k]).read_bytes()) for k in ('against', 'candidate'))
    chars = {}
    for code, name in new.tt.getBestCmap().items():
        chars.setdefault(name, chr(code))
    for p in data['places']:
        p['start'] = at_start(old, new, p)
        if p['start']:
            # Show it where people will meet it; keep the worst setting beside it.
            loc, h = p['start']
            p.update(worst=setting(p['loc']), loc=loc, degrees=round(h[1]), units=round(h[2], 1),
                     x=round(h[3]), y=round(h[4]), kind=h[5])
        basic = chars.get(p['glyph'], '') in BASIC and p['glyph'] in chars
        p['tier'] = (0 if p['start'] else 1) if basic else (2 if p['start'] and p['glyph'] in chars else 3)
    order = lambda p: (p['tier'], p['kind'] != 'step or nick', -p['degrees'], p['glyph'])
    # One entry for one fault: composed letters and mono forms repeat their base letter's nick.
    entries = []
    for p in sorted(data['places'], key=order):
        first = next((e for e in entries if e['kind'] == p['kind'] and abs(e['degrees'] - p['degrees']) <= 1
                      and abs(e['units'] - p['units']) <= 0.2 and e['loc'] == p['loc'] and abs(e['y'] - p['y']) <= 3), None)
        if first:
            if p['glyph'] != first['glyph'] and p['glyph'] not in first['also']:
                first['also'].append(p['glyph'])
        else:
            entries.append({**p, 'also': []})
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'jags.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['number', 'section', 'glyph', 'character', 'kind', 'degrees', 'units', 'x', 'y', 'wght', 'wdth', 'RNDS', 'XBAR', 'HAND', 'slnt', 'also_in'])
        for i, e in enumerate(entries, 1):
            w.writerow([i, TIERS[e['tier']], e['glyph'], chars.get(e['glyph'], ''), e['kind'], e['degrees'], e['units'], e['x'], e['y']]
                       + [e['loc'][a] for a in ('wght', 'wdth', 'RNDS', 'XBAR', 'HAND', 'slnt')] + [' '.join(e['also'])])
    counts = [sum(e['tier'] == t for e in entries) for t in range(len(TIERS))]
    body, tier = [], None
    for i, e in enumerate(entries, 1):
        if e['tier'] != tier:
            tier = e['tier']
            body.append(f'<h2>{html.escape(TIERS[tier])} <span>{counts[tier]}</span></h2>')
        picture = ''
        if i <= EMBED:
            pair = Image.new('L', (SIDE * 2 + 8, SIDE), 180)
            half = max(45, min(110, e['units'] * 5))
            for j, font in enumerate((old, new)):
                pair.paste(crop(font, e['glyph'], e['loc'], (e['x'], e['y']), half), (j * (SIDE + 8), 0))
            b = io.BytesIO()
            pair.save(b, 'PNG', optimize=True)
            picture = f'<img alt="release left, new right" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}">'
        also = f" · also in {html.escape(', '.join(e['also'][:6]))}{' …' if len(e['also']) > 6 else ''}" if e['also'] else ''
        body.append(f'<figure>{picture}<figcaption><b>{i}. {html.escape(chars.get(e["glyph"], ""))} {html.escape(e["glyph"])}</b> '
                    f'{e["kind"]}, {e["degrees"]}°, {e["units"]} u<br>{setting(e["loc"])}{"<br>worst at " + e["worst"] if e.get("worst") else ""}{also}</figcaption></figure>')
    title = f'{counts[0]} places to check on letters people see first'
    (out / 'index.html').write_text(f'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{title}</title>
<style>body{{font:14px/1.4 system-ui,sans-serif;margin:24px;background:#fff;color:#161616}}h1{{font-size:44px;line-height:1.1;margin:0 0 12px}}
.caveat{{font-size:18px;border-left:6px solid #c22;padding:4px 14px;max-width:70em}}h2{{font-size:22px;margin:32px 0 12px;clear:both}}h2 span{{color:#888}}
main{{display:flex;flex-wrap:wrap;gap:16px}}main h2{{flex:0 0 100%}}figure{{margin:0;width:448px}}img{{display:block;width:448px;border:1px solid #ddd}}
figcaption{{font-size:12px;margin-top:4px}}@media(max-width:520px){{figure,img{{width:100%}}}}</style>
<h1>{title}</h1><p class="caveat">{html.escape(CAVEAT)}</p>
<p>In each pair the release is left, the new build right. {len(entries)} faults in {len({p["glyph"] for p in data["places"]})} glyphs.
Ranked by what people see first, then nicks and steps before sharper points, then how sharp. Size in units is shown and does not rank.{f" Pictures for the first {EMBED}; all are in jags.csv." if len(entries) > EMBED else ""}</p>
<main>{"".join(body)}</main>''')
    print(CAVEAT)
    for t, n in zip(TIERS, counts):
        print(f'{n:5}  {t}')
    print(f'file://{out.resolve()}/index.html')
    return entries


if __name__ == '__main__':
    write(sys.argv[1], sys.argv[2])
