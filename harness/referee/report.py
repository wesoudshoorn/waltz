"""Turn the findings into one verdict, a text report, report.json and report.html."""
import html, json, shutil

import numpy as np

from . import geometry as G
from .judge import CORRECTION, KEPT, REGRESSION
from .locations import label
from .register import COLLIDING
from .pictures import panels

CAP = 1000   # cap height in font units
EM = 1400


def px(units, size):
    return units / EM * size


def plural(n, word):
    return f'{n} {word}{"" if n == 1 else "s"}'


def hint(ref, cand, point):
    """What kind of difference is this, to help a person decide. A hint, never the verdict."""
    out = []
    if ref:
        p = np.array(point)
        ring = min(ref, key=lambda r: float(((r - p) ** 2).sum(axis=1).min()))
        near = ring[((ring - p) ** 2).sum(axis=1) <= 60 ** 2]
        fit = G.arc_fit(ring, p)
        _, tp, tt = G.turning([ring])
        bend = float(np.abs(tt[((tp - p) ** 2).sum(axis=1) <= 30 ** 2]).sum()) if len(tt) else 0.0
        if bend < 5:
            out.append('a straight edge of 0.88 has moved')
        elif fit and fit[3] < 0.7 and 10 < fit[2] < 2000 and len(near) >= 5:
            def error(rings):
                pts = G.samples(G.segments(rings)) if rings else np.zeros((0, 2))
                pts = pts[((pts - p) ** 2).sum(axis=1) <= 30 ** 2]
                return np.abs(np.hypot(pts[:, 0] - fit[0], pts[:, 1] - fit[1]) - fit[2]) if len(pts) else None
            a, b = error(ref), error(cand)
            if a is not None and b is not None and np.sqrt((b ** 2).mean()) < 0.7 * np.sqrt((a ** 2).mean()) and b.max() <= a.max() + 1:
                out.append('0.88 is faceted here and the candidate is closer to the true arc: may be a correction')
            else:
                out.append('a curve of 0.88 has moved')
        else:
            out.append('a corner or joint has changed')
    return '; '.join(out)


class Pictures:
    def __init__(self, worker, locations, out):
        self.w, self.locations, self.dir = worker, locations, out / 'pictures'
        shutil.rmtree(self.dir, ignore_errors=True)
        self.dir.mkdir(parents=True)

    def draw(self, tag, name, e, title, extra=''):
        loc = self.locations[e['li']]
        w = self.w
        ref = [G.flatten(c) for c in w.ref.at(loc).outline(name)]
        cand = [G.flatten(c) for c in w.cand.at(loc).outline(name)]
        src = adv_src = None
        if w.src.covers(name) and not loc['HAND'] and not loc['slnt']:
            src, adv_src = w.direct(name, loc)
        point = e.get('at') or (0, 0)
        d = G.distance(G.visible(ref)[0], G.visible(cand)[0])
        if d[0] > 0 and tag not in ('integrity', 'collision'):
            point = d[1]
        d_rs = d_cs = None
        if src is not None:
            d_rs = G.distance(G.visible(ref)[0], G.visible(src)[0])[0]
            d_cs = G.distance(G.visible(cand)[0], G.visible(src)[0])[0]
        if e.get('consequence'):
            extra = f"{e['consequence']} · {extra}"
        note = extra if d_rs is None else f'0.88↔drawing {d_rs:.1f} · candidate↔drawing {d_cs:.1f} · candidate↔0.88 {d[0]:.1f} · {extra}'
        if tag in ('regression', 'rendering', 'integrity', 'drawing'):
            e['hint'] = hint(ref, cand, point)
            note += ' · ' + e['hint']
        file = f'{tag}-{name.replace(".", "_")}-{abs(hash_(label(loc)))}.png'
        panels(self.dir / file, title, f'{label(loc)} · {note}', ref, cand, src, (w.ref.advance(name), w.cand.advance(name), adv_src),
               point, min(150.0, e.get('dist', 0) or 0))
        e['picture'] = 'pictures/' + file


def hash_(text):
    """A stable number for file names; Python's own hash() changes every run."""
    import zlib
    return zlib.crc32(text.encode())


def ranked(table):
    return sorted(table.items(), key=lambda kv: (-kv[1]['d'], kv[0]))


def verdict(r, cfg):
    """[(section, passed, one line)]"""
    t = r['shapes']['tables']
    out = []

    def add(section, ok, text):
        out.append((section, bool(ok), text))

    add('published releases', not r['published'], 'unchanged' if not r['published'] else '; '.join(r['published'][:3]))
    add('glyph set', not r['missing'], f"all {r['glyph_count']} glyphs present" if not r['missing'] else f"{len(r['missing'])} missing: {', '.join(r['missing'][:8])}")
    bad = t[REGRESSION]
    if bad:
        name, e = ranked(bad)[0]
        only = sum(1 for x in bad.values() if not x['masters'])
        add('outlines vs 0.88', False, f"{plural(len(bad), 'glyph')} regressed ({only} only between masters). Worst: {name}, {describe(e)} at {r['positions'][e['li']]}: {e['why']}"
            + (f". {e['consequence']}" if e.get('consequence') else ''))
    else:
        fixes = len(t[CORRECTION])
        unproven = sorted(n for n, e in t[CORRECTION].items() if e['why'].startswith(('UNVERIFIED', 'APPROVED', 'DECLARED')))
        add('outlines vs 0.88', True, f"no regression beyond {cfg['max_dev']:g} units / {cfg['max_advance']:g} advance" + (f"; {plural(fixes, 'glyph')} corrected, look at them" if fixes else '')
            + (f". NOT VERIFIED, judge by eye: {', '.join(unproven)}" if unproven else ''))
    for n in r['named']:
        ok_ = n['status'] == 'fixed' or (n['status'] in ('still there', 'improved') and cfg['accept_known_defects'])
        add(f"known slip: {n['glyph']}", ok_, f"{n['status']}: {n['candidate']} units from the drawing (0.88: {n['shipped']}) at {n['at']}")
    d = r['shapes']['defects']
    if t[KEPT]:
        name, e = ranked(t[KEPT])[0]
        accepted = cfg['accept_known_defects']
        add('known 0.88 defect', accepted, f"{'accepted by flag: ' if accepted else ''}{d['kept']} of {d['master_drawings']} broken master drawings reproduced ({plural(len(t[KEPT]), 'glyph')}, e.g. {name} at {r['positions'][e['li']]}: " + (f"advance {e['adv'][1]}, the drawing says {e['adv'][2]})" if e['adv'][1] != e['adv'][2] else f"the shape is {e['three'][1]} units from its own drawing)"))
    else:
        add('known 0.88 defect', True, f"{d['fixed']} of {d['master_drawings']} broken master drawings corrected" + (f", {d['neither']} neither" if d['neither'] else ''))
    integ = t['integrity']
    if integ:
        name, e = ranked(integ)[0]
        add('interpolation and topology', False, f"{plural(len(integ), 'finding')}, e.g. {name} at {r['positions'][e['li']]}: {e['why']}")
    else:
        add('interpolation and topology', True, 'no new crossings, direction changes, lost or collapsed counters, kinks')
    col = t['collision']
    if col:
        name, e = ranked(col)[0]
        add('contour collisions', False, f"{plural(len(col), 'glyph')} with a new collision, e.g. {name} at {r['positions'][e['li']]}: {e['why']}")
    else:
        had = sorted(n for n, e in t['collision in 0.88'].items() if e.get('kept'))
        known = [n for n in had if n in COLLIDING]
        add('contour collisions', not known or cfg['accept_known_defects'], 'none new' + (f"; carries over 0.88's own in {', '.join(had[:4])}" if had else '')
            + (' (accepted by flag)' if known and cfg['accept_known_defects'] else ''))
    ren = t['rendering']
    if ren:
        name, e = ranked(ren)[0]
        add('rendering', False, f"{plural(len(ren), 'glyph')} render differently, worst {name} at {r['positions'][e['li']]}: {e['why']}")
    else:
        add('rendering', True, f"within limits at {', '.join(f'{s:g}' for s in cfg['sizes'])}px")
    kern_bad = r['kerning']['differences']
    if kern_bad:
        a, b, x, y, where = r['kerning']['examples'][0]
        add('kerning', False, f"{kern_bad} pair settings differ, e.g. {a} + {b} at {where}: {x} became {y}")
    else:
        add('kerning', True, f"{r['kerning']['checked']:,} pair settings identical within {cfg['max_kern']:g}")
    f = r['features']['problems']
    if f:
        setting, n, text, was, now, where = f[0]
        add('features and layout', False, f"{plural(len(f), 'setting')} behave differently, e.g. {setting} on {text!r}: {was} became {now}")
    else:
        add('features and layout', True, f"{r['features']['checked']:,} shaped strings identical")
    add('names, licence, metrics, axes', not r['meta'], ('identical; licence records present, fsType 0' + (f"; shipped 0.88 itself lacks {len(r['meta_inherited'])} records in a sibling file" if r['meta_inherited'] else '')) if not r['meta'] else f"{plural(len(r['meta']), 'problem')}: {r['meta'][0]}")
    saving = next(row[3] for row in r['size']['rows'] if row[0] == 'WOFF2 bytes')
    total = next(row for row in r['size']['rows'] if row[0] == 'WOFF2 bytes')
    ok = cfg['min_saving'] is None or saving >= cfg['min_saving']
    add('size', ok, f"WOFF2 {total[2] / 1000:,.0f} KB against {total[1] / 1000:,.0f} KB ({saving:+.1f}% saved)" + ('' if ok else f", below --min-saving {cfg['min_saving']}"))
    return out


def describe(e):
    d, da = e.get('dist', 0), abs(e['adv'][1] - e['adv'][0])
    bits = []
    if d > 0.05:
        bits.append(f'{d:.1f} units ({100 * d / CAP:.2f}% of cap height; {px(d, 17):.2f}px at 17px, {px(d, 200):.1f}px at 200px)')
    if da:
        bits.append(f'advance {e["adv"][0]} → {e["adv"][1]}')
    return ', '.join(bits) or 'no outline movement'


ONE_PER_GLYPH = 'One row per glyph per check: its largest difference. Smaller faults in the same glyph are not listed and are unknown.'


def text(r, cfg, lines):
    ok = all(p for _, p, _ in lines)
    out = [f"{'PASS' if ok else 'FAIL'}  {r['candidate']} against release 0.88  ({r['mode']} mode, {r['glyphs_checked']} glyphs × {len(r['positions'])} positions)", '']
    out += [f"  {'ok  ' if p else 'FAIL'}  {section:30} {line}" for section, p, line in lines]
    t = r['shapes']['tables']
    c = r['shapes']['counts']
    out += ['', 'CATEGORIES (glyph × position)', '  ' + '   '.join(f'{k}: {v:,}' for k, v in c.items())]
    for title, key in (('REGRESSIONS (differs from 0.88)', REGRESSION), ('CORRECTIONS (differs from 0.88 where 0.88 is proven wrong) — look at them', CORRECTION),
                       ('KNOWN DEFECT KEPT', KEPT)):
        if not t[key]:
            continue
        out += ['', title]
        for name, e in ranked(t[key])[:15]:
            line = f"  {name:22} {describe(e)} · worst at {r['positions'][e['li']]} · {e['masters']} master + {e['between']} between"
            cr, rd, cd = e['three']
            if rd is not None:
                line += f"\n  {'':22} candidate vs 0.88 {cr:.1f} · 0.88 vs drawing {rd:.1f} · candidate vs drawing {cd:.1f}"
            if key != KEPT:
                line += f"\n  {'':22} {e['why']}"
                if e.get('consequence'):
                    line += f"\n  {'':22} what it does: {e['consequence']}"
                if e.get('cause'):
                    line += f"\n  {'':22} likely cause: {e['cause']}" + (f". {e['hint']}" if e.get('hint') else '')
            if key == CORRECTION:
                if e['px16']:
                    line += f"\n  {'':22} {e['px16']:.0f} pixels of coverage change at 16px cap"
                if e.get('source_collides'):
                    line += f"\n  {'':22} WARNING: the drawing itself merges parts at {', '.join(e['source_collides'][:3])}. Following it is not the same as looking right."
                elif e.get('collides'):
                    line += f"\n  {'':22} WARNING: contours collide here ({e['collides']:.0f} square units)"
            out.append(line)
        if len(t[key]) > 15:
            out.append(f'  … and {len(t[key]) - 15} more in report.json')
    if t['integrity']:
        out += ['', 'INTERPOLATION AND TOPOLOGY']
        out += [f"  {name:34} {e['cells']} positions, e.g. {r['positions'][e['li']]}: {e['why']}" for name, e in ranked(t['integrity'])[:12]]
    if t['collision in 0.88']:
        out += ['', "COLLISIONS ALREADY IN 0.88 (contours that run into each other at some settings)"]
        out += [f"  {name:22} up to {e['d']:.0f} square units at {', '.join(sorted(e['positions'])[:2])}{' …' if len(e['positions']) > 2 else ''}; candidate {'keeps it' if e['kept'] else 'does not have it'}"
                for name, e in ranked(t['collision in 0.88'])[:8]]
    out += ['', 'AGAINST THE DIRECT DRAWING — diagnostic only, never pass or fail',
            '  The shipped font itself misses the drawing by more than the limit across much of its design space.',
            '  A large figure does not reliably mean a visible problem: the site film crosses the W width floor at',
            '  820/83.7, 35 units off the drawing (15.5px at 449px cap), with no visible pop or bad cut.']
    for key, title in (('hard', 'B · 8 · Beam 8 at adjacent-axis midpoints'), ('midpoints', 'all adjacent-axis midpoints'), ('design', 'every unslanted position')):
        table = r['shapes']['triples'][key]
        if table:
            out += ['', f"  {title} ({table['cells']:,} cells)", '                          median   over limit    worst']
            out += [f'    {name:20} {median:8.2f} {over:12,} {worst:8.2f}   {where}' for name, median, over, worst, where in table['rows']]
            out.append(f"    miss the drawing in both fonts: {table['both_miss']:,} · only the candidate: {table['candidate_only']:,} · only 0.88: {table['shipped_only']:,}")
    out += ['', '  Known limits of the design space (no font can match these; context, not a failure):']
    out += ['    ' + s for s in r['structural']]
    for key, title in (('drawing: candidate only', 'Only the candidate misses (worth a look)'), ('drawing: 0.88', '0.88 misses (context, not the candidate\'s fault)')):
        if t[key]:
            out += ['', f'  {title}: {plural(len(t[key]), "glyph")}']
            out += [f"    {name:20} {e['d']:6.1f} units at {r['positions'][e['li']]}. {e.get('cause', '')}" for name, e in ranked(t[key])[:6]]
    if r['meta']:
        out += ['', 'NAMES, LICENCE, METRICS, AXES'] + ['  ' + m for m in r['meta'][:20]]
    if r['meta_inherited']:
        out += ['', 'ALREADY SO IN THE SHIPPED 0.88 (not held against the candidate, but worth fixing)'] + ['  ' + m for m in r['meta_inherited']]
    if r['features']['problems']:
        out += ['', 'FEATURES'] + [f"  {s} on {x!r}: {a} became {b}  ({n} strings, at {where})" for s, n, x, a, b, where in r['features']['problems'][:12]]
    if r['kerning']['examples']:
        out += ['', 'KERNING'] + [f'  {a} + {b}: {x} became {y} at {where}' for a, b, x, y, where in r['kerning']['examples'][:12]]
    out += ['', 'SIZE                                    0.88        candidate    saved']
    out += [f'  {k:32} {a:>12,.0f} {b:>14,.0f} {s:>7.1f}%' for k, a, b, s in r['size']['rows']]
    out += ['  points in: ' + ', '.join(f'{n} {a}→{b}' for n, a, b in r['size']['glyphs'][:9]),
            '', f"Limits: max-dev {cfg['max_dev']:g}, source-tolerance {cfg['source_tol']:g}, defect-over {cfg['defect_over']:g}, max-advance {cfg['max_advance']:g}, "
            f"max-kern {cfg['max_kern']:g}. Candidate added {r['peaks'][0]} positions of its own variation peaks ({r['peaks'][1]} over the cap, not checked)."]
    if r['unchecked']:
        out += ['Not checked: ' + '; '.join(r['unchecked'])]
    out += ['', ONE_PER_GLYPH]
    return ok, '\n'.join(out) + '\n'


def write(out, r, cfg):
    lines = verdict(r, cfg)
    ok, body = text(r, cfg, lines)
    (out / 'report.txt').write_text(body)
    data = dict(verdict='pass' if ok else 'fail', sections=[dict(section=s, passed=p, detail=d) for s, p, d in lines],
                config={k: v for k, v in sorted(cfg.items()) if k not in ('jobs', 'defective')}, **r)
    (out / 'report.json').write_text(json.dumps(data, indent=1, sort_keys=True, default=sorted) + '\n')
    rows = ''.join(f"<tr class={'ok' if p else 'bad'}><td>{'ok' if p else 'FAIL'}</td><td>{html.escape(s)}</td><td>{html.escape(d)}</td></tr>" for s, p, d in lines)
    figures = ''
    t = r['shapes']['tables']
    for title, key, cls in (('Regressions', REGRESSION, 'bad'), ('Corrections', CORRECTION, 'fix'), ('Known defect kept', KEPT, 'kept'),
                            ('Interpolation and topology', 'integrity', 'bad'), ('Collisions', 'collision', 'bad'), ('Rendering', 'rendering', 'bad'),
                            ('Diagnostic only: against the direct drawing', 'drawing: candidate only', 'kept')):
        shown = [(n, e) for n, e in ranked(t[key]) if 'picture' in e]
        if shown:
            figures += f'<h2 class={cls}>{title}</h2>' + ''.join(
                f'<figure><img src="{e["picture"]}" alt="{html.escape(n)}" loading=lazy><figcaption><b>{html.escape(n)}</b> · {html.escape(e["why"])} · {plural(e["cells"], "position")}</figcaption></figure>'
                for n, e in shown)
    (out / 'report.html').write_text(f'''<!doctype html><meta charset=utf-8><title>Referee: {'pass' if ok else 'fail'}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:1200px;margin:32px auto;padding:0 20px;color:#191919}}
h1 span{{padding:2px 14px;border-radius:6px;color:#fff;background:{'#148c50' if ok else '#d62828'}}}
table{{border-collapse:collapse;width:100%}}td{{border-top:1px solid #ddd;padding:6px 10px;vertical-align:top}}tr.bad td:first-child{{color:#d62828;font-weight:700}}
figure{{margin:24px 0;border:1px solid #ddd;border-radius:8px;overflow:hidden}}img{{width:100%;display:block}}figcaption{{padding:8px 12px;background:#f6f6f3}}
h2.bad{{color:#d62828}}h2.fix{{color:#148c50}}h2.kept{{color:#b06a00}}pre{{background:#f6f6f3;padding:14px;overflow:auto;font-size:12.5px}}</style>
<h1><span>{'PASS' if ok else 'FAIL'}</span> {html.escape(r['candidate'])} against 0.88</h1>
<p><b>{ONE_PER_GLYPH}</b></p><table>{rows}</table>{figures}<h2>Full text report</h2><pre>{html.escape(body)}</pre>''')
    return ok, body, lines
