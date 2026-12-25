"""One gate: the candidate against shipped 0.88. Four categories:

  match        within tolerance of 0.88
  correction   differs from 0.88 where 0.88 is proven wrong (referee/register.py), and
               the change is verified against the drawing
  defect kept  reproduces one of 0.88's borrowed master drawings
  regression   any other difference

The distance to the direct drawing is measured and reported beside every finding. It is
a diagnostic. It never passes or fails anything by itself.
"""
import collections

import numpy as np

from .locations import MASTER_LOCS, label
from .register import COLLIDING, CORRESPONDENCE, SUBSTITUTED

MATCH, CORRECTION, KEPT, REGRESSION = 'match', 'correction', 'defect kept', 'regression'
CATEGORIES = [MATCH, CORRECTION, KEPT, REGRESSION]


class Status:
    """What the 96 masters say about the ten substituted symbols."""

    def __init__(self, master_rows, cfg):
        self.cfg = cfg
        self.fixed, self.kept, self.defect = set(), set(), set()
        self.adv_dir, self.topology = {}, {}
        for i, rows in enumerate(master_rows):
            for row in rows:
                if 'd_rd' not in row or row['name'] not in SUBSTITUTED and row['name'] not in cfg['redrawn']:
                    continue
                k = row['name'], i
                self.adv_dir[k] = row['adv_dir']
                if row['name'] not in SUBSTITUTED:
                    continue
                self.topology[k] = row['src_topology']
                if not (row['d_rd'] > cfg['defect_over'] or abs(row['adv_ref'] - row['adv_dir']) > cfg['max_advance']):
                    continue
                self.defect.add(k)
                if follows(row, cfg) or ('structure' in row and not redraw_problem(row, row['adv_dir'], cfg)):
                    self.fixed.add(k)
                elif not changed(row, cfg):
                    self.kept.add(k)

    def defective_glyphs(self):
        return sorted({n for n, _ in self.defect})

    def supports(self, names, weights):
        """{glyph: master weights} for glyphs where one of the blended masters is a broken one."""
        hit = {n for n, i in self.defect if i in weights}
        return {n: weights for n in names if n in hit}


def changed(row, cfg):
    return row['d'] > cfg['max_dev'] or abs(row['adv_cand'] - row['adv_ref']) > cfg['max_advance']


def redraw_problem(row, advance, cfg):
    """Why an approved redraw cannot be accepted here, or ''."""
    if abs(row['adv_cand'] - advance) > cfg['max_advance'] + 1:
        return f"redrawn, but the advance is {row['adv_cand']} and the drawing's is {advance:.0f}"
    have, want = row['structure']
    if have != want:
        return f'redrawn, but it has {have[0]} parts and {have[1]} counters; at normal width it has {want[0]} and {want[1]}'
    if row.get('hit_cand', 0) > row.get('hit_ref', 0) + 8:
        return f"redrawn, but contours run into each other ({row['hit_cand']:.0f} square units)"
    return ''


def follows(row, cfg):
    """Does the candidate land on the drawing well enough to explain leaving 0.88?"""
    if abs(row['adv_cand'] - row['adv_dir']) > cfg['max_advance']:
        return False
    d, was = row['d_cd'], row['d_rd']
    return d <= cfg['max_dev'] or (d <= cfg['source_tol'] and d <= was / 2)


def category(row, master, weights, status, between_tol, loc):
    """(category, why) for one glyph at one position. `master` is its index or None."""
    cfg, name = status.cfg, row['name']
    moved = changed(row, cfg)
    bad = [i for i in weights if (name, i) in status.defect]
    if moved and 'structure' in row:
        if 'adv_dir' not in row:
            advance = row['adv_cand']
        else:
            advance = row['adv_dir'] if master is not None else sum(w * status.adv_dir[name, i] for i, w in weights.items())
        why = redraw_problem(row, advance, cfg)
        kind = 'DECLARED CHANGE' if name in cfg['declared'] else 'APPROVED REDRAW'
        return (REGRESSION, why) if why else (CORRECTION, f'{kind}: advance, parts and counters verified; the new shape is for a person to judge')
    if bad:
        if any((name, i) in status.kept for i in bad):
            return KEPT, "reproduces 0.88's borrowed master drawing"
        if not moved:
            return MATCH, ''
        if not all((name, i) in status.fixed for i in bad):
            return REGRESSION, 'changed a broken master drawing into something that is neither 0.88 nor the drawing'
        if master is not None:
            if follows(row, cfg):
                return CORRECTION, 'substituted symbol: now its own drawing, not a borrowed one'
            return REGRESSION, 'masters around it are right, but this setting is neither 0.88 nor the drawing'
        if row.get('bend', 0) > cfg['source_tol']:
            return REGRESSION, f"is not the blend of its own masters here ({row['bend']:.0f} units off)"
        blend = sum(w * status.adv_dir[name, i] for i, w in weights.items())
        if abs(row['adv_cand'] - blend) > cfg['max_advance'] + 1:
            return REGRESSION, f"advance {row['adv_cand']} is not the drawing's {blend:.0f} carried between masters"
        allowed = between_tol.get(name, cfg['source_tol'])
        allowed = max(allowed, row.get('floor', 0) + cfg['source_tol'])
        if row['d_cd'] <= allowed:
            return CORRECTION, 'substituted symbol, between corrected masters'
        return REGRESSION, f"between corrected masters it sits {row['d_cd']:.0f} units from the drawing (allowed {allowed:.0f})"
    if not moved:
        return MATCH, ''
    if name in CORRESPONDENCE and CORRESPONDENCE[name]['between'](loc) and 'unexplained' in row:
        if abs(row['adv_cand'] - row['adv_ref']) > cfg['max_advance']:
            return REGRESSION, 'advance changed; the known defect is in the counter only'
        if row['unexplained'] == 0:
            return CORRECTION, 'known point-pairing defect: every moved point lands on the drawing'
        if row['floor'] > cfg['max_dev'] and row.get('bend', 0) > cfg['max_dev']:
            return REGRESSION, (f"in a known-defective counter where the drawing cannot be checked, the candidate adds its own "
                                f"in-between shape ({row['bend']:.0f} units off the blend of its masters)")
        if row['floor'] > cfg['max_dev'] and not row['outside'] and row['d_cd'] <= row['d_rd'] + cfg['max_dev']:
            return CORRECTION, (f"UNVERIFIED known defect: the width floor here keeps every font {row['floor']:.0f} units off; "
                                'change stays in the defective half and is no farther from the drawing than 0.88')
        return REGRESSION, f"in a known-defective counter, but a moved part sits {row['unexplained']:.1f} units from the drawing"
    return REGRESSION, 'differs from 0.88'


def between_tolerances(locations, phase2, status, masters, cfg):
    """How far shipped 0.88 sits from the drawing between healthy masters, per substituted glyph.
    A corrected glyph may sit that far between its corrected masters, and no farther."""
    out = {n: cfg['source_tol'] for n in status.defective_glyphs()}
    for li, rows in phase2:
        if locations[li]['HAND'] or locations[li]['slnt']:
            continue
        weights = masters.weights(locations[li])
        for row in rows:
            n = row['name']
            if n in out and 'd_rd' in row and not any((n, i) in status.defect for i in weights):
                out[n] = max(out[n], row['d_rd'])
    for n in out:  # a mono form is the same drawing rescaled: it may miss as far as the letter does
        if n.endswith('.mono'):
            out[n] = max(out[n], out.get(n[:-5], cfg['source_tol']))
    if cfg['between_tol'] is not None:
        out = {n: cfg['between_tol'] for n in out}
    return out


class Triple:
    """The three distances side by side over a set of cells."""

    def __init__(self):
        self.values = ([], [], [])
        self.worst = [(-1.0, '')] * 3

    def add(self, row, where):
        for i, key in enumerate(('d', 'd_rd', 'd_cd')):
            self.values[i].append(row[key])
            if row[key] > self.worst[i][0]:
                self.worst[i] = (row[key], where)

    def table(self, limit):
        cr, rd, cd = (np.array(v) for v in self.values)
        if not len(cr):
            return None
        rows = [[name, round(float(np.median(v)), 2), int((v > limit).sum()), round(self.worst[i][0], 2), self.worst[i][1]]
                for i, (name, v) in enumerate((('candidate vs 0.88', cr), ('0.88 vs drawing', rd), ('candidate vs drawing', cd)))]
        return dict(cells=len(cr), rows=rows, both_miss=int(((rd > limit) & (cd > limit)).sum()),
                    candidate_only=int(((rd <= limit) & (cd > limit)).sum()), shipped_only=int(((rd > limit) & (cd <= limit)).sum()))


def aggregate(locations, results, status, masters, between_tol, limits, midpoint_keys, cfg):
    """Fold all cells into per-glyph findings."""
    limit = cfg['max_dev']
    counts = collections.Counter()
    worst_ordinary = 0.0
    triples = dict(design=Triple(), midpoints=Triple(), hard=Triple())

    def entry(table, name):
        return table.setdefault(name, dict(cells=0, masters=0, between=0, d=-1.0, li=0, adv=(0, 0, None), why='', at=(0.0, 0.0), px16=0.0, three=None))

    def note(table, name, li, master, row, why, score):
        e = entry(table, name)
        e['cells'] += 1
        e['masters' if master is not None else 'between'] += 1
        if score > e['d']:
            three = tuple(None if k not in row else round(row[k], 2) for k in ('d', 'd_rd', 'd_cd'))
            e.update(d=score, li=li, adv=(row['adv_ref'], row['adv_cand'], row.get('adv_dir')), why=why, at=row['at'], dist=row['d'], three=three)
        return e

    names = (CORRECTION, KEPT, REGRESSION, 'integrity', 'rendering', 'collision', 'collision in 0.88', 'drawing: candidate only', 'drawing: 0.88')
    tables = {k: {} for k in names}
    for li, rows in results:
        loc = locations[li]
        where = label(loc)
        master = masters.at(loc)
        weights = masters.weights(loc)
        designed = not loc['HAND'] and not loc['slnt']
        middle = tuple(loc.values()) in midpoint_keys
        for row in rows:
            name = row['name']
            cat, why = category(row, master, weights, status, between_tol, loc)
            hr, hc = row.get('hit_ref', 0), row.get('hit_cand', 0)
            if name in COLLIDING and cat == REGRESSION and hr > 8 and hc < hr / 2:
                cat, why = CORRECTION, f'stops the known collision ({hr:.0f} → {hc:.0f} square units)'
            counts[cat] += 1
            moved = changed(row, cfg)
            if cat != MATCH:
                note(tables[cat], name, li, master, row, why, max(row['d'], float(abs(row['adv_cand'] - row['adv_ref']))))
            if cat == REGRESSION and abs(row['adv_cand'] - row['adv_ref']) <= cfg['max_advance']:
                worst_ordinary = max(worst_ordinary, row['d'])
            if 'd_cd' in row and designed:
                triples['design'].add(row, f'{name} at {where}')
                if middle:
                    triples['midpoints'].add(row, f'{name} at {where}')
                    if name in ('B', 'eight', 'eight.beam') and not loc['XBAR']:
                        triples['hard'].add(row, f'{name} at {where}')
                if row['d_rd'] > limit:
                    note(tables['drawing: 0.88'], name, li, master, dict(row, at=(0.0, 0.0)), 'the shipped font misses the drawing', row['d_rd'])
                elif row['d_cd'] > limit:
                    note(tables['drawing: candidate only'], name, li, master, row, 'the candidate misses the drawing where 0.88 meets it', row['d_cd'])
            px = row.get('px')
            if px and cat == CORRECTION:
                e = tables[CORRECTION][name]
                e['px16'] = max(e['px16'], px[cfg['cap16']][1])
            if px and cat == MATCH:
                over = [(size, px[size][0]) for size in px if px[size][0] > limits[size]]
                if over:
                    size, value = max(over, key=lambda z: z[1] - limits[z[0]])
                    note(tables['rendering'], name, li, master, row, f'pixel coverage differs by {value}/255 at {size:g}px (limit {limits[size]})', value)

            issues = row['issues']
            if 'redraw_issues' in row:
                issues = row['redraw_issues']
            elif cat == CORRECTION and 'src_issues' in row:
                # Differs from 0.88 by design: hold the topology to the drawing instead.
                issues = row['src_issues']
                if master is None:
                    issues = [i for i in issues if i[0] in ('self-crossing', 'collapsed counter')]
            for kind, text, at in issues:
                e = note(tables['integrity'], f'{name} · {kind}', li, master, dict(row, at=at or row['at']), text, row['d'])
                e['glyph'] = name

            if hr > 8:
                e = entry(tables['collision in 0.88'], name)
                e['cells'] += 1
                e.setdefault('positions', set()).add(where)
                if hr > e['d']:
                    e.update(d=hr, li=li, kept=hc > 8, why=f'0.88 contours overlap by {hr:.0f} square units')
            if hc > hr + 8:
                if cat == CORRECTION:
                    tables[CORRECTION][name]['collides'] = max(tables[CORRECTION][name].get('collides', 0), hc)
                else:
                    note(tables['collision'], name, li, master, row, f'contours overlap by {hc:.0f} square units; 0.88 does not here', hc)

    for name, e in tables[CORRECTION].items():
        # Where the drawing itself changes its number of parts or counters as the width narrows, something collides in it.
        shapes = {tuple(MASTER_LOCS[i][a] for a in ('wght', 'wdth', 'RNDS', 'XBAR')): t for (n, i), t in status.topology.items() if n == name}
        e['source_collides'] = sorted({f'wght {w} wdth {d}' for (w, d, r, x), t in shapes.items() if t != shapes.get((w, 100, r, x), t)})
    fixed, kept = len(status.defect & status.fixed), len(status.defect & status.kept)
    return dict(tables=tables, counts={k: counts.get(k, 0) for k in CATEGORIES},
                triples={k: t.table(limit) for k, t in triples.items()}, worst_ordinary=worst_ordinary,
                defects=dict(master_drawings=len(status.defect), fixed=fixed, kept=kept, neither=len(status.defect) - fixed - kept,
                             glyphs=status.defective_glyphs()),
                between_tolerance={k: round(v, 1) for k, v in between_tol.items()})
