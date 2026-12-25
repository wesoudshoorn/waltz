"""harness/inspect CANDIDATE.ttf — look at every glyph that changed, old beside new, worst first.

Not a pass or fail. It measures every glyph at every position, renders the ones that changed,
and proposes one of four readings for each. A person's note (--looked file.json) outranks
the proposal and is shown as such.
"""
import argparse, json, multiprocessing, os, sys, time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import env, geometry as G, pinpoint, reference, shapes
from .fonts import Font, pixel_difference
from .locations import MASTER_LOCS, Masters, all_locations, candidate_peaks, label

CAP = 1000
SHOW_OVER = 2.0  # glyphs that never move further than this are listed, not pictured
W = None


def init(ref_data, cand_data, cfg):
    global W
    W = shapes.Worker(ref_data, cand_data, cfg)


def measure(job):
    """One position: every glyph whose outline is not byte for byte the same."""
    loc, names = job
    W.ref.at(loc)
    W.cand.at(loc)
    rows, moved = [], []
    for name in names:
        a, b = W.ref.at(loc).outline(name), W.cand.at(loc).outline(name)
        adv = W.ref.advance(name), W.cand.advance(name)
        if len(a) == len(b) and all(np.array_equal(x, y) for x, y in zip(a, b)) and adv[0] == adv[1]:
            continue
        ref, cand = [G.flatten(c) for c in a], [G.flatten(c) for c in b]
        d, at = shapes.close(ref, cand, SHOW_OVER)
        row = dict(name=name, d=round(float(d), 2), at=at, adv=adv, issues=[], rd=None, cd=None)
        row['issues'] = shapes.integrity(ref, cand, W.cfg, d)
        rows.append(row)
        if d > SHOW_OVER and not loc['HAND'] and not loc['slnt'] and W.src.covers(name):
            moved.append((row, ref, cand))
    if moved:
        W.src.want([row['name'] for row, _, _ in moved], loc)
        for row, ref, cand in moved:
            drawn = G.aligned(ref, cand, W.direct(row['name'], loc)[0])[0]
            row['rd'] = round(float(shapes.close(ref, drawn, SHOW_OVER)[0]), 2)
            row['cd'] = round(float(shapes.close(cand, drawn, SHOW_OVER)[0]), 2)
    return rows


# ------------------------------------------------------------------ per glyph

def summarise(locations, results):
    masters = Masters()
    glyphs = {}
    for li, rows in enumerate(results):
        loc = locations[li]
        on_master = masters.at(loc) is not None and not loc['HAND'] and not loc['slnt']
        for row in rows:
            g = glyphs.setdefault(row['name'], dict(master=(0.0, 0), between=(0.0, 0), harm=(0.0, 0), gain=(0.0, 0), adv=0, issues={}, over=0, cells=0))
            g['cells'] += 1
            g['over'] += row['d'] > SHOW_OVER
            g['adv'] = max(g['adv'], abs(row['adv'][1] - row['adv'][0]))
            key = 'master' if on_master else 'between'
            if row['d'] > g[key][0]:
                g[key] = (row['d'], li)
            if row['rd'] is not None:
                if row['cd'] - row['rd'] > g['harm'][0]:
                    g['harm'] = (round(row['cd'] - row['rd'], 2), li)
                if row['rd'] - row['cd'] > g['gain'][0]:
                    g['gain'] = (round(row['rd'] - row['cd'], 2), li)
            for kind, text, at in row['issues']:
                i = g['issues'].setdefault(kind, dict(cells=0, d=-1.0, li=li, text=text, at=at or row['at']))
                i['cells'] += 1
                if row['d'] > i['d']:
                    i.update(d=row['d'], li=li, text=text, at=at or row['at'])
    return glyphs


VISIBLE = ('kink', 'topology', 'collapsed counter', 'direction')
HIDDEN = ('self-crossing', 'retrace')
BUCKETS = (('ours', 'Our bug: the curve build is wrong', 'You can see these.'),
           ('look', 'Your call', 'Neither font is simply right.'),
           ('small', 'Our bug, too small to see in use', 'Real construction faults. None shows at reading size.'),
           ('theirs', "0.88 is the one that is wrong: do not copy it", "The new font follows the direct drawing and 0.88 does not; each card gives both numbers. Counted as regression until you accept that as proof."),
           ('approved', 'Changes you already approved', 'Shown so you can check they are invisible.'),
           ('fine', 'Acceptable', 'A different way of storing the same shape.'))
ORDER = {key: i for i, (key, _, _) in enumerate(BUCKETS)}


def propose(g):
    """(bucket, headline position)."""
    d = max(g['master'][0], g['between'][0])
    worst = g['master'] if g['master'][0] >= g['between'][0] else g['between']
    seen = [i for k, i in g['issues'].items() if k in VISIBLE]
    if g['harm'][0] > 3:
        return 'ours', g['harm'][1]
    if seen:
        return 'ours', max(seen, key=lambda i: i['d'])['li']
    hidden = [i for k, i in g['issues'].items() if k in HIDDEN]
    if hidden:
        return 'small', max(hidden, key=lambda i: i['cells'])['li']
    if g['gain'][0] > 3 and g['harm'][0] <= 2:
        return 'theirs', g['gain'][1]
    if d <= 5:
        return 'fine', worst[1]
    return 'look', worst[1]


def thickness(a, b):
    """Width in font units of the widest patch that is ink in one drawing and paper in the other."""
    (pa, la, ta), (pb, lb, tb) = a, b
    left, top = min(la, lb), max(ta, tb)
    w = max(la + pa.shape[1], lb + pb.shape[1]) - left
    h = top - min(ta - pa.shape[0], tb - pb.shape[0])
    m = np.zeros((2, h + 2, w + 2), dtype=bool)
    for k, (p, l, t) in enumerate((a, b)):
        m[k, top - t + 1:top - t + 1 + p.shape[0], l - left + 1:l - left + 1 + p.shape[1]] = p > 127
    x = m[0] ^ m[1]
    steps = 0
    while x.any():
        y = x.copy()
        y[1:] &= x[:-1]
        y[:-1] &= x[1:]
        y[:, 1:] &= y[:, :-1].copy()
        y[:, :-1] &= y[:, 1:].copy()
        x = y
        steps += 1
    return 2 * steps


# ------------------------------------------------------------------ pictures

INK, PAPER, RED, GREEN, GREY = (25, 25, 25), (255, 255, 255), (222, 40, 40), (0, 150, 80), (120, 120, 120)


def font(size):
    return ImageFont.load_default(size=size)


def on_canvas(bitmap, size, origin):
    p, left, top = bitmap
    out = np.zeros(size, dtype=np.float64)
    x, y = origin[0] + left, origin[1] - top
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(size[1], x + p.shape[1]), min(size[0], y + p.shape[0])
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = p[y0 - y:y1 - y, x0 - x:x1 - x] / 255
    return out


def ink(a):
    return Image.fromarray(np.uint8(255 - 230 * a)).convert('RGB')


def overlay(a, b):
    """Dark where both have ink, red where only 0.88 has, green where only the new font has."""
    out = np.full(a.shape + (3,), 255.0)
    both = np.minimum(a, b)
    for colour, amount in (((70, 70, 70), both), (RED, a - both), (GREEN, b - both)):
        out -= amount[..., None] * (255 - np.array(colour))
    return Image.fromarray(np.uint8(np.clip(out, 0, 255)))


class Shot:
    """One glyph at one position in both fonts."""

    def __init__(self, ref, cand, name, loc, cap):
        em = cap * 1.4
        self.a, self.b = ref.at(loc).bitmap(name, loc, em), cand.at(loc).bitmap(name, loc, em)
        adv = max(ref.advance(name), cand.advance(name)) * em / 1400
        left = min(0, self.a[1], self.b[1])
        right = max(adv, self.a[1] + self.a[0].shape[1], self.b[1] + self.b[0].shape[1])
        top = max(cap, self.a[2], self.b[2])
        bottom = min(0, self.a[2] - self.a[0].shape[0], self.b[2] - self.b[0].shape[0])
        pad = max(4, cap // 25)
        self.size = (int(top - bottom) + 2 * pad, int(right - left) + 2 * pad)
        origin = (pad - int(left), pad + int(top))
        self.old, self.new = on_canvas(self.a, self.size, origin), on_canvas(self.b, self.size, origin)


def zoomed(ref, cand, src, point, half, size=360):
    """Outlines only, close up: grey 0.88, red new, green the direct drawing."""
    img = Image.new('RGB', (size * 2, size * 2), (250, 250, 247))
    d = ImageDraw.Draw(img)
    scale = size / half  # pixels per unit at double size
    def pt(p):
        return tuple((np.array([p[0] - point[0], point[1] - p[1]]) * scale + size).tolist())
    for rings, colour, width, dot in ((ref, (150, 150, 150), 14, 0), (src or [], GREEN, 4, 0), (cand, RED, 4, 6)):
        for r in rings:
            pts = [pt(p) for p in r]
            d.line(pts + pts[:1], fill=colour, width=width, joint='curve')
            if dot:
                for x, y in pts:
                    d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=colour)
    return img.resize((size, size), Image.LANCZOS)


def strip(ref, cand, src, name, loc, point, d, title, line):
    """old · new · overlay · close-up · reading sizes, as one picture."""
    big = Shot(ref, cand, name, loc, 300)
    old_r = [G.flatten(c) for c in ref.at(loc).outline(name)]
    new_r = [G.flatten(c) for c in cand.at(loc).outline(name)]
    drawn = None
    if src is not None and src.covers(name) and not loc['HAND'] and not loc['slnt']:
        drawn = src.glyph(name, loc)[0]
    half = float(np.clip(d * 3, 30, 130))
    cells = [('0.88', ink(big.old)), ('new', ink(big.new)), ('red only 0.88 · green only new', overlay(big.old, big.new)),
             (f'close-up, {2 * half:.0f} units wide', zoomed(old_r, new_r, drawn, point, half))]
    small = []
    for px in (17, 32):
        s = Shot(ref, cand, name, loc, round(px / 1.4))
        pair = Image.new('RGB', (s.size[1] * 2 + 6, s.size[0]), PAPER)
        pair.paste(ink(s.old), (0, 0))
        pair.paste(ink(s.new), (s.size[1] + 6, 0))
        small.append((f'{px}px: 0.88 | new, then x5', pair, pair.resize((pair.width * 5, pair.height * 5), Image.NEAREST)))
    widths = [max(c.width, int(font(15).getlength(t))) for t, c in cells]
    sw = max(max(big_.width, int(font(15).getlength(t))) for t, _, big_ in small)
    height = max(max(c.height for _, c in cells), sum(a.height + b.height + 30 for _, a, b in small)) + 84
    out = Image.new('RGB', (sum(widths) + sw + 24 * 5, height), PAPER)
    d_ = ImageDraw.Draw(out)
    d_.text((12, 8), title, fill=INK, font=font(24))
    d_.text((12, 40), line, fill=GREY, font=font(16))
    x = 12
    for (t, c), w in zip(cells, widths):
        d_.text((x, 66), t, fill=GREY, font=font(15))
        out.paste(c, (x, 86))
        x += w + 24
    y = 66
    for t, actual, grown in small:
        d_.text((x, y), t, fill=GREY, font=font(15))
        out.paste(actual, (x, y + 20))
        out.paste(grown, (x, y + 24 + actual.height))
        y += actual.height + grown.height + 34
    return out


def specimen(ref_data, cand_data, lines, sizes, locs):
    """Running text, 0.88 above the new font, at real pixel sizes."""
    import uharfbuzz as hb
    fonts = [Font(ref_data), Font(cand_data)]
    blocks = []
    for loc in locs:
        rows = []
        for px in sizes:
            for text in lines:
                for k, f in enumerate(fonts):
                    f.at(loc)
                    buf = hb.Buffer()
                    buf.add_str(text)
                    buf.guess_segment_properties()
                    hb.shape(f.hb, buf)
                    scale = px / 1400
                    width = int(sum(p.x_advance for p in buf.glyph_positions) * scale) + 40
                    canvas = np.zeros((int(px * 1.25), width))
                    x = 10.0
                    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
                        bm = f.bitmap(f.order[info.codepoint], loc, px)
                        canvas = np.maximum(canvas, on_canvas(bm, canvas.shape, (int(round(x + pos.x_offset * scale)), int(px * .95))))
                        x += pos.x_advance * scale
                    rows.append((f'{px}px {"0.88" if k == 0 else "new "}', canvas))
        width = max(c.shape[1] for _, c in rows) + 110
        img = Image.new('RGB', (width, sum(c.shape[0] for _, c in rows) + 40), PAPER)
        d = ImageDraw.Draw(img)
        d.text((10, 8), label(loc), fill=INK, font=font(18))
        y = 36
        for t, c in rows:
            d.text((10, y + c.shape[0] // 2 - 8), t, fill=GREY, font=font(13))
            img.paste(ink(c), (100, y))
            y += c.shape[0]
        blocks.append((label(loc), img))
    return blocks


CATEGORY = dict(ours=('regression', 'you can see it'), look=('regression', 'your call'), small=('regression', 'too small to see'),
                theirs=('regression', "0.88 is the wrong one (measured against the drawing); not yet accepted"), fine=('regression', 'not visible: same shape, stored differently'),
                approved=('correction', 'a change you approved'))
SEVERITY = ['you can see it', 'your call', "0.88 is the wrong one (measured against the drawing); not yet accepted", 'too small to see', 'not visible: same shape, stored differently',
            'a mark piece: see the letters that use it', 'a change you approved', '']


def sort_curved(curved, entries, glyphs, pieces):
    """Every curved glyph in one of the three categories: match, regression, correction."""
    card = {m: i for i, e in enumerate(entries, 1) for m in e['members']}
    rows = []
    for name, (theirs, *_) in curved.items():
        g = glyphs.get(name)
        master, between = (g['master'][0], g['between'][0]) if g else (0.0, 0.0)
        if name in pieces:
            master, between = pieces[name]['master'], pieces[name]['between']
            category, severity = ('regression', PIECE) if max(master, between) > SHOW_OVER else ('match', '')
        elif name in card:
            category, severity = CATEGORY[entries[card[name] - 1]['bucket']]
        elif g and (max(master, between) > SHOW_OVER or g['issues']):
            category, severity = 'regression', ''
        else:
            category, severity = 'match', ''
        rows.append(dict(name=name, category=category, severity=severity, card=card.get(name), master=master, between=between, builder=round(theirs, 1)))
    rows.sort(key=lambda r: (['regression', 'correction', 'match'].index(r['category']), SEVERITY.index(r['severity']), -max(r['master'], r['between']), r['name']))
    return rows


PIECE = 'a mark piece: see the letters that use it'


def measure_pieces(ref, cand, names, locations):
    """Shared mark pieces are not in the character set, so they are measured on their own."""
    out = {n: dict(master=0.0, between=0.0) for n in names}
    masters = Masters()
    for loc in locations:
        key = 'master' if masters.at(loc) is not None and not loc['HAND'] and not loc['slnt'] else 'between'
        for n in names:
            a, b = ref.at(loc).outline(n), cand.at(loc).outline(n)
            if len(a) != len(b) or not all(np.array_equal(x, y) for x, y in zip(a, b)):
                d = float(shapes.close([G.flatten(c) for c in a], [G.flatten(c) for c in b], SHOW_OVER)[0])
                out[n][key] = max(out[n][key], round(d, 2))
    return out


def curved_letters(data):
    """Every letter whose outline in this font has a curve in it, mono forms and helpers aside."""
    import io
    from fontTools.ttLib import TTFont
    from .fonts import HELPER
    glyf = TTFont(io.BytesIO(data))['glyf']
    memo = {}

    def curved(n):
        if n not in memo:
            g = glyf[n]
            memo[n] = any(curved(c.glyphName) for c in g.components) if g.isComposite() else (
                g.numberOfContours > 0 and any(not f & 1 for f in g.flags))
        return memo[n]

    return {n: [0.0] for n in glyf.keys() if not n.endswith('.mono') and not HELPER.match(n) and curved(n)}


def curved_section(rows):
    import html
    out = "<section id=curved><h2>The curved glyphs, sorted</h2><p><b>match</b>: never more than 2 units from 0.88. <b>correction</b>: differs where 0.88 is established as wrong, or by a change you approved. <b>regression</b>: any other difference; the second column says whether it matters. Click a name for its picture.</p>"
    for category in ('regression', 'correction', 'match'):
        for severity in SEVERITY:
            some = [r for r in rows if r['category'] == category and r['severity'] == severity]
            if some:
                out += f"<h3>{category}{': ' + html.escape(severity) if severity else ''} ({len(some)})</h3><p class=list>" + ' '.join(
                    (f"<a href='#g{r['card']}'>" if r['card'] else '<span>') + f"{html.escape(r['name'])} <small>{max(r['master'], r['between']):.0f}</small>" + ('</a>' if r['card'] else '</span>') for r in some) + '</p>'
    return out + '</section>'


AXES = ('wght', 'wdth', 'RNDS', 'XBAR', 'HAND', 'slnt')


WHAT = dict(fault='new also wrong:', gain='0.88 wrong elsewhere:', shape='also differs from 0.88:', retrace='doubled-back edge:', kink='sharp turn:')
WORTH = dict(fault=4, gain=4, shape=6, retrace=0.2, kink=40)


def old_verdict(pin):
    if pin['kind'] in ('retrace', 'kink'):
        return 'No. 0.88 has nothing like it at this spot.'
    if 'old_drawing' not in pin:
        return 'Unknown: this glyph has no direct drawing.'
    old, new = pin['old_drawing'], pin['new_drawing']
    said = f'From the direct drawing near this spot: 0.88 {old:.1f} units, new {new:.1f}.'
    if pin['drawing_at']:
        said += ' (Measured with hand and slant at 0, where a drawing exists.)'
    if max(old, new) <= 4:
        return 'Neither strays far from the drawing. ' + said
    if old <= 0.5 * new:
        return 'No. ' + said
    if new <= 0.5 * old:
        return '0.88 is worse here. ' + said
    if old >= 0.8 * new:
        return 'Yes, 0.88 is about as far off. ' + said
    return 'Partly. ' + said


def spans_text(spans):
    return ', '.join(f"{a} {lo:g}" if lo == hi else f"{a} {lo:g}–{hi:g}" for a, (lo, hi) in spans.items()) or 'this position only'


def write_faults(out, entries, cmap):
    import csv
    chars = {}
    for code, name in cmap.items():
        chars.setdefault(name, chr(code))
    rows = []
    for i, e in enumerate(entries, 1):
        if e['bucket'] == 'fine':
            continue
        rows.append(dict(number=i, group=e['bucket'], glyph=e['name'], character=chars.get(e['name'], ''), same_fault_in=' '.join(e['members'][1:]),
                         **{a: e['pin']['loc'][a] for a in AXES}, x=round(e['at'][0]), y=round(e['at'][1]),
                         size=e['pin']['value'], size_is=e['pin']['unit'], units_from_088=round(e['d'], 1),
                         shows_over=e['range'], new_from_drawing=e['pin'].get('new_drawing'), old_from_drawing=e['pin'].get('old_drawing'),
                         does_088_have_it=e['old'], also=e['also'], what=e['note'], picture=str(out / e['picture'])))
    (out / 'faults.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n')
    with open(out / 'faults.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ['number'])
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def focus_section(out, ref, cand, names, locs):
    """Shape changes for a person to decide, old beside new at 16, 24 and 120px (retina: shown at half size)."""
    import html
    body = "<section id=decide><h2>For Wes: J and the three forms of Ņ</h2><p>0.88 on the left, new on the right, at 16, 24 and 120px.</p>"
    for title, loc in locs:
        body += f"<h3>{html.escape(title)} <code>{html.escape(pinpoint.css(loc))}</code></h3>"
        rows = []
        for px in (16, 24, 120):
            shots = [Shot(ref, cand, n, loc, round(px * 2 / 1.4)) for n in names]
            h = max(s.size[0] for s in shots)
            row = Image.new('RGB', (sum(s.size[1] * 2 + max(12, px // 3) * 3 for s in shots), h), PAPER)
            x = 0
            for s in shots:
                gap = max(12, px // 3)
                row.paste(ink(s.old), (x, 0))
                row.paste(ink(s.new), (x + s.size[1] + gap, 0))
                x += s.size[1] * 2 + gap * 3
            rows.append(row)
        sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 16 for r in rows)), PAPER)
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height + 16
        file = f"glyphs/decide-{len(body)}.png"
        sheet.save(out / file)
        body += f"<p class=n>{' · '.join(names)}</p><img src='{file}' width={sheet.width // 2} alt='0.88 and new, {html.escape(' '.join(names))}'>"
    return body + '</section>'


def since_section(previous, glyphs, entries):
    """What became of each fault reported last time."""
    import html
    old = json.loads(previous.read_text())
    card = {m: i for i, e in enumerate(entries, 1) for m in e['members']}
    body = ("<section id=since><h2>What became of last time's faults</h2><table><tr><td><b>Glyph</b></td><td><b>Was, units</b></td><td><b>Now, units</b></td>"
            "<td><b>Now in group</b></td></tr>")
    group = {k: t for k, t, _ in BUCKETS}
    for e in old['entries']:
        if e['bucket'] not in ('ours', 'look'):
            continue
        name = e['name']
        g = glyphs.get(name)
        now = max(g['master'][0], g['between'][0]) if g else 0.0
        at = card.get(name)
        where = group[entries[at - 1]['bucket']] if at else 'Gone: within 2 units of 0.88'
        link = f"<a href='#g{at}'>{html.escape(where)}</a>" if at else html.escape(where)
        body += f"<tr><td>{html.escape(name)}</td><td>{max(e['master'], e['between']):.1f}</td><td>{now:.1f}</td><td>{link}</td></tr>"
    return body + '</table></section>'


ONE_PER_GLYPH = ('This report shows one fault per glyph for each kind of check: the largest. Anything smaller in the same glyph is not '
                 'listed and is unknown. A glyph listed once is not a glyph with one fault, and a fault that appears after a fix may have been '
                 'there all along. A note from a person covers only the picture they saw. For every nick, run harness/jags.')


def write_html(out, entries, extra, spec, n, curved=(), focus='', since=''):
    import html
    e_ = html.escape
    def card(i, e):
        more = f" <small>and {len(e['members']) - 1} more: {e_(', '.join(e['members'][1:9]))}{' …' if len(e['members']) > 9 else ''}</small>" if len(e['members']) > 1 else ''
        drawing = '' if e['rd'] is None else f" · from the drawing: 0.88 {e['rd']:.1f}, new {e['cd']:.1f}"
        note = e['note'] or "Not looked at by a person: the group is the tool's guess."
        drawing = ''
        pin = (f"<p class=pin><b>Worst at</b> <code>{e_(e['setting'])}</code> ({e['pin']['value']:g} {e_(e['pin']['unit'])}, at x {e['at'][0]:.0f} y {e['at'][1]:.0f})<br>"
               f"<b>Shows over</b> {e_(e['range'])}<br><b>0.88 has it too?</b> {e_(e['old'])}"
               + (f"<br><b>Also</b> {e_(e['also'])}" if e['also'] else '') + '</p>')
        return (f"<article id=g{i}><h3>{i}. {e_(e['name'])}{more}</h3><p>{e_(note)}</p>{pin}"
                f"<p class=n>{e['d']:.1f} units from 0.88 here ({e['d'] / 1400 * 17:.2f}px at 17px, {e['d'] / 1400 * 120:.1f}px at 120px){drawing}</p>"
                f"<a href='{e['picture']}'><img src='{e['picture']}' loading=lazy alt='{e_(e['name'])}: 0.88 and new'></a></article>")
    index = {e['name']: i for i, e in enumerate(entries, 1)}
    head = ''.join(f"<tr><td><a href='#{k}'>{e_(t)}</a></td><td>{sum(e['bucket'] == k for e in entries)}</td><td>"
                   + ' '.join(f"<a href='#g{index[e['name']]}'>{e_(e['name'])}</a>" for e in entries if e['bucket'] == k) + '</td></tr>' for k, t, _ in BUCKETS)
    worst = [e for e in entries if e['bucket'] == 'ours' and not e['name'].endswith('.mono')][:4]
    counts = {k: sum(e['bucket'] == k for e in entries) for k, _, _ in BUCKETS}
    banner = (f"<header><b>{counts['ours']}</b> visible faults in the curve build<span>{counts['small']} too small to see · {counts['look']} your call · "
              f"{counts['theirs']} where 0.88 is the wrong one · {counts['approved']} approved changes · {counts['fine']} fine</span></header><nav>"
              + ''.join(f"<a href='#g{index[e['name']]}'><img src='{e['thumb']}' alt='{e_(e['name'])}'>{e_(e['name'])}</a>" for e in worst) + '</nav>')
    body = focus + since + (curved_section(curved) if curved else '')
    if curved:
        tally = {c: sum(r['category'] == c for r in curved) for c in ('match', 'regression', 'correction')}
        seen = sum(r['severity'] == 'you can see it' for r in curved)
        banner = banner.replace('<header>', f"<header><small>{len(curved)} curved glyphs: {tally['match']} match · {tally['correction']} correction · {tally['regression']} regression, {seen} of them visible</small>", 1)
    for key, title, sub_ in BUCKETS:
        body += f"<section id={key}><h2>{e_(title)}</h2><p>{e_(sub_)}</p>"
        if key == 'approved':
            body += ''.join(f"<article><h3>{e_(x['name'])}: {e_(x['text'])}</h3><p class=n>from the drawing: 0.88 {x['shipped']} units, new {x['new']}</p>"
                            f"<a href='{x['picture']}'><img src='{x['picture']}' loading=lazy alt=''></a></article>" for x in extra)
        cards = ''.join(card(index[e['name']], e) for e in entries if e['bucket'] == key)
        body += (f'<details><summary>Show all</summary>{cards}</details>' if key == 'fine' else cards) + '</section>'
    text = ''.join(f"<h3>{e_(w)}</h3><div class=scroll><img src='{f}' width={wd} alt='running text, 0.88 above new'></div>" for w, f, wd in spec)
    style = ("body{font:15px/1.5 system-ui,sans-serif;margin:32px auto;max-width:1400px;padding:0 20px;color:#191919;background:#fff}"
             "table{border-collapse:collapse;width:100%}td{border-top:1px solid #ddd;padding:6px 10px;vertical-align:top}td a{margin-right:6px}"
             "article{margin:0 0 28px;border-top:1px solid #ddd}img{max-width:100%}h3 small{color:#666;font-weight:400}.n{color:#666;font-size:13px}"
             "  .scroll{overflow:auto}.scroll img{max-width:none}h2{margin-top:48px}summary{cursor:pointer;margin-bottom:16px}"
             "header{font-size:44px;font-weight:700;line-height:1.15}header b{color:#d62828;font-size:64px;margin-right:12px}header small{display:block;font-size:26px}.pin{font-size:14px;background:#f5f5f2;padding:8px 12px}code{font-size:13px}.list a,.list span{display:inline-block;margin:0 14px 4px 0;color:#191919}.list small{color:#888}header span{display:block;font-size:24px;font-weight:400;color:#555}"
             "nav{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:12px 0 32px}nav a{text-align:center;color:#191919;font-size:18px}nav img{width:100%;height:240px;object-fit:contain;display:block}")
    (out / 'index.html').write_text(
        f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Curves against 0.88</title><style>{style}</style>"
        f"{banner}<h1>Curve build against 0.88, glyph by glyph</h1>"
        f"<p style='border-left:6px solid #c22;padding:4px 14px;font-size:17px'><b>{html.escape(ONE_PER_GLYPH)}</b></p>"
        f"<p>{n['glyphs']} glyphs at {n['positions']} positions. {n['changed']} are stored differently; {n['over']} move more than 2 units or gain a fault. "
        f"Those are {len(entries)} distinct changes. Worst at a master {n['master'][0]:.1f} units ({e_(n['master'][1])}), between masters {n['between'][0]:.1f} ({e_(n['between'][1])}). "
        "Ranked worst first inside each group. Each picture: 0.88, new, overlay (red only 0.88, green only new), close-up (grey 0.88, red new, green direct drawing), real pixels at 17 and 32px.</p>"
        f"<p>{html.escape(n.get('caveat', ''))}</p>"
        "<p><b>To reproduce a fault</b>, use its \"Worst at\" setting exactly. Each card gives that setting, the stretch of each axis where at least half of it shows, and whether 0.88 has it too. "
        "The same table is in <code>faults.csv</code>.</p>"
        f"<p><a href='#text'>Running text, old above new</a></p><table><tr><td><b>Group</b></td><td><b>Changes</b></td><td><b>Glyphs, worst first</b></td></tr>{head}</table>{body}"
        f"<h2 id=text>Running text, 0.88 above new</h2>{text}")


def embed(out, target):
    import base64, io, re
    def data(m):
        image = Image.open(out / m.group(1))
        buf = io.BytesIO()
        image.convert('RGB').save(buf, 'WEBP', quality=82, method=6)
        return "'data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode() + "'"
    page = (out / 'index.html').read_text()
    page = re.sub(r"<a href='(glyphs/[^']+)'>(<img [^>]*>)</a>", r'\2', page)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(re.sub(r"'(glyphs/[^']+\.png)'", data, page))


def main(argv):
    p = argparse.ArgumentParser(prog='harness/inspect', description='Old and new, glyph by glyph, worst first.')
    p.add_argument('candidate', type=Path)
    p.add_argument('--out', type=Path)
    p.add_argument('--looked', type=Path, help='{glyph: {"bucket": ours|theirs|fine|look, "note": "..."}} from a person')
    p.add_argument('--curved', help="sort these into match, regression, correction: 'auto' for every curved letter, or a builder measure.py --json")
    p.add_argument('--focus', default='', help='comma separated glyphs a person must decide on: shown first, at reading sizes')
    p.add_argument('--previous', type=Path, help="an earlier run's inspection.json: say what became of its faults")
    p.add_argument('--caveat', default='', help='one line saying what this run does not cover')
    p.add_argument('--embed', type=Path, help='also write the whole report as one self-contained file')
    p.add_argument('--jobs', type=int, default=os.cpu_count())
    a = p.parse_args(argv)
    env.check()
    started = time.time()
    say = lambda s: print(f'[{time.time() - started:5.1f}s] {s}', file=sys.stderr, flush=True)
    ref_data, cand_data = reference.load(), a.candidate.read_bytes()
    out = (a.out or Path(__file__).resolve().parent.parent / 'out' / f'{a.candidate.stem}-inspect').resolve()
    (out / 'glyphs').mkdir(parents=True, exist_ok=True)
    cfg = dict(max_dev=SHOW_OVER, max_kink=40.0, max_wiggle=90.0, sizes=[])
    worker = shapes.Worker(ref_data, cand_data, cfg)
    names = [n for n in worker.ref.names() if n in worker.cand.gid]
    locations = all_locations('quick', candidate_peaks(worker.cand.tt))[0]
    cache = out / f'measured-{reference.sha(cand_data)[:12]}.json'
    if cache.exists():
        results = json.loads(cache.read_text())
    else:
        say('source drawings')
        worker.src.prepare(MASTER_LOCS, a.jobs)
        worker.src.scale('percent')
        worker.src.prepare_mono([l for l in locations if not worker.src.is_master(l)], [n for n in names if worker.src.covers(n)], a.jobs)
        say(f'{len(names)} glyphs × {len(locations)} positions')
        ctx = multiprocessing.get_context('spawn')
        with ctx.Pool(a.jobs, initializer=init, initargs=(ref_data, cand_data, cfg)) as pool:
            results = pool.map(measure, [(l, names) for l in locations], chunksize=1)
        cache.write_text(json.dumps(results))
    glyphs = summarise(locations, results)

    say('grouping and ranking')
    looked = json.loads(a.looked.read_text()) if a.looked else {}
    groups = {}
    for name, g in glyphs.items():
        worst = max(g['master'][0], g['between'][0])
        if worst <= SHOW_OVER and not g['issues']:
            continue
        key = (round(g['master'][0]), round(g['between'][0]), g['master'][1], g['between'][1], tuple(sorted(g['issues'])))
        groups.setdefault(key, []).append(name)
    entries = []
    ref, cand = Font(ref_data), Font(cand_data)
    for members in groups.values():
        members.sort(key=lambda n: (n.endswith('.mono'), len(n), n))
        name = members[0]
        g = glyphs[name]
        bucket, li = propose(g)
        loc = locations[li]
        row = next(r for r in results[li] if r['name'] == name)
        point = row['at']
        at_li = [i for i in g['issues'].values() if i['li'] == li]
        if at_li and g['harm'][0] <= 3:
            point = at_li[0]['at']
        thick = thickness(ref.at(loc).bitmap(name, loc, 1400), cand.at(loc).bitmap(name, loc, 1400))
        note = next((looked[m] for m in members if m in looked), None)
        entries.append(dict(name=name, members=members, bucket=note['bucket'] if note else bucket, proposed=bucket, li=li, at=point,
                            note=note['note'] if note else '', seen=bool(note), thick=thick, d=row['d'], rd=row['rd'], cd=row['cd'],
                            master=g['master'][0], between=g['between'][0], harm=g['harm'][0], gain=g['gain'][0], position=label(loc),
                            issues={k: dict(text=v['text'], cells=v['cells'], position=label(locations[v['li']])) for k, v in g['issues'].items()}))
    entries.sort(key=lambda e: (ORDER[e['bucket']], -e['thick'], -max(e['harm'], 0), -max(e['master'], e['between']), e['name']))

    say(f'exact settings for {len(entries)} changes')
    tasks = []
    for e in entries:
        g = glyphs[e['name']]
        lis = {li for d, li in (g['master'], g['between']) if d} | {i['li'] for i in g['issues'].values()}
        tasks.append((e['name'], sorted(g['issues']), [locations[i] for i in sorted(lis)], max(g['master'][0], g['between'][0])))
    pinned = out / f'pinned-{reference.sha(cand_data)[:12]}.json'
    if pinned.exists():
        pins = json.loads(pinned.read_text())
    else:
        with multiprocessing.get_context('spawn').Pool(a.jobs, initializer=shapes.init, initargs=(ref_data, cand_data, cfg)) as pool:
            pins = dict(pool.map(pinpoint.job, tasks, chunksize=1))
        pinned.write_text(json.dumps(pins))
    for e in entries:
        found = pins[e['name']]['found']
        note = next((looked[m] for m in e['members'] if m in looked), {})
        size = lambda k: found.get(k, {}).get('value', 0)
        if not note:
            e['bucket'] = ('ours' if size('fault') >= 4 or size('shape') >= 6 else 'theirs' if size('gain') >= 4 else
                           'small' if size('retrace') or size('kink') > 40 else 'fine')
        # The headline setting is the one that shows what the verdict is about.
        order = dict(ours=('fault', 'shape', 'retrace', 'kink'), theirs=('gain', 'shape'), small=('retrace', 'kink', 'fault'),
                     look=('fault', 'shape', 'gain'), approved=('gain', 'fault', 'shape'), fine=('fault', 'gain', 'shape'))[e['bucket']]
        kind = note.get('at') or next((k for k in order if size(k)), None) or next(iter(found))
        pin = found[kind]
        loc = pin['loc']
        here = shapes.close(pinpoint.rings(ref, e['name'], loc), pinpoint.rings(cand, e['name'], loc), SHOW_OVER)
        others = ' · '.join(f"{WHAT[k]} {f['value']:g} at {pinpoint.css(f['loc'])}" for k, f in found.items() if k != kind and f['value'] >= WORTH[k])
        e.update(pin=pin, found=found, kind=kind, at=pin['at'], d=round(float(here[0]), 2), setting=pinpoint.css(loc), position=label(loc),
                 range=spans_text(pin['spans']), old=note.get('old') or old_verdict(pin), also=others,
                 rd=pin.get('old_drawing'), cd=pin.get('new_drawing'),
                 thick=thickness(ref.at(loc).bitmap(e['name'], loc, 1400), cand.at(loc).bitmap(e['name'], loc, 1400)))
        e['between'] = max(e['between'], e['d'])
    entries.sort(key=lambda e: (ORDER[e['bucket']], -e['pin']['value'] if e['kind'] != 'kink' else 0, -e['d'], e['name']))

    say(f'pictures of {len(entries)} changed shapes')
    for i, e in enumerate(entries):
        loc = e['pin']['loc']
        worst = f"{e['d']:.1f} units here ({e['d'] / 1400 * 17:.2f}px at 17px, {e['d'] / 1400 * 420:.1f}px in these large views)"
        line = f"{e['setting']} · {worst}"
        title = f"{i + 1}. {e['name']}" + (f"  (+{len(e['members']) - 1} more with the same change)" if len(e['members']) > 1 else '')
        e['picture'] = f"glyphs/{i + 1:03d}-{e['name'].replace('.', '_')}.png"
        strip(ref, cand, worker.src, e['name'], loc, e['at'], max(e['d'], e['pin']['value'] if e['kind'] != 'kink' else 10, 8), title, line).save(out / e['picture'])
        big = Shot(ref, cand, e['name'], loc, 300)
        e['thumb'] = e['picture'].replace('glyphs/', 'glyphs/thumb-')
        overlay(big.old, big.new).save(out / e['thumb'])

    extra = []
    for name, text in (('eight', 'The 8 counter, where 0.88 leans inward between square and round corners.'), ('eight.beam', 'The same kind of fault in the beam 8.')):
        l = {**locations[0], **dict(wght=600, wdth=125, RNDS=25)}
        drawn = worker.direct(name, l)[0]
        rings = [[G.flatten(c) for c in x.at(l).outline(name)] for x in (ref, cand)]
        f = [shapes.visible_distance(r, drawn) for r in rings]
        file = f'glyphs/fix-{name.replace(".", "_")}.png'
        d = shapes.visible_distance(*rings)[0]
        strip(ref, cand, worker.src, name, l, f[0][1], d, f'{name}: {text}',
              f'{label(l)} · from the direct drawing: 0.88 {f[0][0]:.1f} units, new {f[1][0]:.1f}').save(out / file)
        extra.append(dict(picture=file, name=name, text=text, shipped=round(f[0][0], 1), new=round(f[1][0], 1)))
    say('running text')
    lines = ['Hamburgefonstiv ẞ Œ ? £ &', 'QUICK BROWN FOXES, JUMPED; 0123456789', 'ÇĢŅÕĄĘ @ ₿ № ® 8B69']
    spec = []
    for i, (where, image) in enumerate(specimen(ref_data, cand_data, lines, (17, 32), [{**locations[0], **w} for w in (
            dict(), dict(wght=850, wdth=80, RNDS=0), dict(wght=800, wdth=100, RNDS=45), dict(wght=200, wdth=112.5, RNDS=60))])):
        image.save(out / f'glyphs/text-{i}.png')
        spec.append((where, f'glyphs/text-{i}.png', image.width))
    small = sorted(n for n, g in glyphs.items() if max(g['master'][0], g['between'][0]) <= SHOW_OVER and not g['issues'])
    (out / 'inspection.json').write_text(json.dumps(dict(candidate=str(a.candidate), sha256=reference.sha(cand_data), glyphs=len(names),
                                                        changed=len(glyphs), under_limit=small, positions=len(locations), entries=entries,
                                                        all={n: dict(master=g['master'][0], between=g['between'][0], harm=g['harm'][0], gain=g['gain'][0]) for n, g in sorted(glyphs.items())}), indent=1) + '\n')
    curved = []
    if a.curved:
        listed = curved_letters(cand_data) if a.curved == 'auto' else json.loads(Path(a.curved).read_text())
        pieces = measure_pieces(ref, cand, [n for n in listed if n not in names and n in ref.gid and n in cand.gid], locations)
        curved = sort_curved(listed, entries, glyphs, pieces)
    if curved:
        (out / 'curved.json').write_text(json.dumps(curved, indent=1) + '\n')
    focus = ''
    wanted = [n for n in a.focus.split(',') if n]
    if wanted:
        by = {m: e for e in entries for m in e['members']}

        def furthest(name):
            """Of the searched settings, the one where the two fonts are furthest apart."""
            spots = [f['loc'] for f in by[name]['found'].values()]
            return max(spots, key=lambda l: shapes.close(pinpoint.rings(ref, name, l), pinpoint.rings(cand, name, l), SHOW_OVER)[0])

        spots = [(f'Where {n} differs most', furthest(n)) for n in wanted if n in by and n != 'N' and not n.startswith('uni0145.')]
        focus = focus_section(out, ref, cand, wanted, [('Regular', {**locations[0], 'wght': 400, 'wdth': 100, 'RNDS': 50, 'XBAR': 0, 'HAND': 0, 'slnt': 0})]
                              + [(t.replace('uni0145', 'Ņ'), l) for t, l in spots])
    since = since_section(a.previous, glyphs, entries) if a.previous else ''
    faults = write_faults(out, entries, cand.tt.getBestCmap())
    say(f'{faults} faults in faults.csv')
    write_html(out, entries, extra, spec, curved=curved, focus=focus, since=since, n=dict(caveat=a.caveat, glyphs=len(names), changed=len(glyphs), over=len(glyphs) - len(small), positions=len(locations),
                                             master=max((g['master'][0], n) for n, g in glyphs.items() if not n.startswith('shared')),
                                             between=max((g['between'][0], n) for n, g in glyphs.items() if not n.startswith('shared'))))
    if a.embed:
        embed(out, a.embed)
    say('done')
    counts = {b: sum(e['bucket'] == b for e in entries) for b in ORDER}
    print(f'{len(names)} glyphs, {len(glyphs)} not byte-identical, {len(glyphs) - len(small)} over {SHOW_OVER:g} units or with a new defect, {len(entries)} distinct changes: {counts}')
    print(ONE_PER_GLYPH)
    print(f'file://{out}/index.html')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
