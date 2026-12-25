"""harness/check CANDIDATE.ttf [--full]   exit 0 pass, 1 fail, 2 the referee could not judge."""
import argparse, json, math, multiprocessing, os, sys, time, traceback, unicodedata
from pathlib import Path

from . import env

VERSIONS = env.check()

import numpy as np
from fontTools.ttLib import TTFont

from . import geometry as G
from . import causes, judge, layout, meta, reference, report, shapes, size
from .fonts import Font, pixel_difference
from .register import CORRESPONDENCE, SUBSTITUTED
from .locations import MASTER_LOCS, Masters, all_locations, candidate_peaks, label, loc, midpoints

CAP16 = 22.4  # em size in px that gives a 16px cap height
# Glyphs that break first: the ten whose winding changes, B and 8 (19 corner-count
# patterns each), O and Q, the K forms and the Ķ that collides with its own mark.
HARD = ['percent', 'uni2473', 'uni22EE', 'dollar', 'twothirds', 'uni246B', 'uni246D', 'uni246E', 'uni2470', 'OSFraction',
        'O', 'Q', 'eight', 'B', 'uni0136', 'K', 'S']


def quick_glyphs(tt, names):
    cmap = tt.getBestCmap()
    want = set(HARD)
    want.update(cmap[c] for c in map(ord, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ĄĘŁÓŚŻĶØÅŴ.,:;!?&@()[]{}#*+=<>£€¥₹→←‰§©®') if c in cmap)
    pick = set()
    for n in names:
        base = n[:-5] if n.endswith('.mono') else n
        root = base.split('.')[0]
        # every form of the hard glyphs; the other letters in all their alternates
        if root in HARD or base.split('.')[0] in want and not n.endswith('.mono'):
            pick.add(n)
    pick.update(n for n in names if n.startswith('box') or n.endswith('.box'))
    pick.update(n for n in ['A.mono', 'M.v1.mono', 'W.v2.mono', 'Q.mono', 'R.mono', 'arrowright.mono', 'uni2460.mono', 'space'] if n in names)
    return [n for n in names if n in pick]


def named_defects(worker, ref, cand, cfg):
    """The two proven point-pairing defects, at the position that proves them: halfway between
    the square and round masters at weight 600, width 125."""
    out = []
    where = loc(wght=600, wdth=125, RNDS=25)
    for name in ('eight', 'eight.beam'):
        if name not in cand.gid:
            continue
        direct = worker.direct(name, where)[0]
        d = [shapes.visible_distance([G.flatten(c) for c in f.at(where).outline(name)], direct)[0] for f in (cand, ref)]
        status = ('fixed' if d[0] <= cfg['source_tol'] else 'worse than 0.88' if d[0] > d[1] + cfg['max_dev']
                  else 'improved' if d[0] < d[1] - cfg['max_dev'] else 'still there')
        out.append(dict(glyph=name, title=CORRESPONDENCE[name]['title'], status=status, candidate=round(d[0], 2), shipped=round(d[1], 2), at=label(where)))
    return out


def consequence(worker, name, e, where, limit):
    """What a difference does, not just how big it is: is it the whole glyph getting wider,
    or a change of shape, and how much do pixels change at reading and heading sizes."""
    ref = [G.flatten(c) for c in worker.ref.at(where).outline(name)]
    cand = [G.flatten(c) for c in worker.cand.at(where).outline(name)]
    out = []
    if ref and cand and e.get('dist', 0) > limit:
        lo, hi = np.min([r.min(axis=0) for r in ref], axis=0), np.max([r.max(axis=0) for r in ref], axis=0)
        a, b = np.min([r.min(axis=0) for r in cand], axis=0), np.max([r.max(axis=0) for r in cand], axis=0)
        fitted = [(r - a) * ((hi - lo) / np.maximum(b - a, 1)) + lo for r in cand]
        left = shapes.visible_distance(ref, fitted)[0]
        if left <= limit:
            out.append('the whole glyph changed size or position; its shape did not')
        elif left < e['dist'] / 2:
            out.append(f'mostly a change of size or position, with {left:.0f} units of shape change')
        else:
            out.append(f'the shape itself changed ({left:.0f} units after allowing for size)')
    seen = [pixel_difference(worker.ref.bitmap(name, where, s), worker.cand.bitmap(name, where, s))[0] * 100 // 255 for s in (17, 48)]
    out.append(f'strongest pixel changes {seen[0]}% at 17px, {seen[1]}% at 48px')
    return '; '.join(out)


def structural(worker):
    """Places where the design space itself cannot be matched by any font. Context, never a failure."""
    def gap(a, b):
        return round(shapes.visible_distance(a, b)[0], 2)

    def font(f, name, where):
        return [G.flatten(c) for c in f.at(where).outline(name)]

    out = []
    for name, where, k in (('W', loc(wght=958, wdth=112.3), .93), ('M', loc(wght=936, wdth=112.5), .89)):
        drawing = worker.direct(name, where)[0]
        out.append(f'{name} at {label(where)}, the width floor (wdth = 4.9t/{str(k)[1:]}, any roundness): from the drawing, '
                   f'0.88 {gap(font(worker.ref, name, where), drawing)}, candidate {gap(font(worker.cand, name, where), drawing)} units')
    a, b = loc(wght=600, wdth=125, RNDS=.25), loc(wght=600, wdth=125, RNDS=.26)
    out.append(f"8 at weight 600, width 125, the counter flip: from RNDS .25 to .26 the drawing jumps {gap(worker.direct('eight', a)[0], worker.direct('eight', b)[0])} units; "
               f"0.88 moves {gap(font(worker.ref, 'eight', a), font(worker.ref, 'eight', b))}, candidate {gap(font(worker.cand, 'eight', a), font(worker.cand, 'eight', b))}")
    return out


def parse(argv):
    p = argparse.ArgumentParser(prog='harness/check', description='Is this the same typeface as release 0.88, and how much smaller is it?')
    p.add_argument('candidate', type=Path, help='the built variable TTF')
    p.add_argument('--full', action='store_true', help='every glyph and several times the positions')
    p.add_argument('--max-dev', type=float, default=2.0, help='outline distance from 0.88, font units (default 2 = 0.2%% of cap height, 0.02px at 17px)')
    p.add_argument('--source-tolerance', dest='source_tol', type=float, default=4.0, help='how closely a correction must follow the source drawing (default 4; 0.88 itself sits up to 3.4 from it where nothing is wrong)')
    p.add_argument('--between-tolerance', dest='between_tol', type=float, help='same, between masters of a corrected glyph (default: how far healthy 0.88 sits there, per glyph)')
    p.add_argument('--defect-over', type=float, default=5.0, help='0.88 further than this from its source is a known defect (default 5; the real ones are 35 to 220)')
    p.add_argument('--max-advance', type=float, default=1.0)
    p.add_argument('--max-kern', type=float, default=1.0)
    p.add_argument('--pixel-slack', type=float, default=2.0, help='multiplier on the pixel change --max-dev could cause (default 2)')
    p.add_argument('--max-kink', type=float, default=40.0, help='a new turn this sharp within 10 units counts as a kink (degrees)')
    p.add_argument('--max-wiggle', type=float, default=90.0, help='extra total turning in degrees per glyph')
    p.add_argument('--redrawn', default='', help="glyphs with an approved new drawing where 0.88's was broken: names, or 'symbols' for the ten")
    p.add_argument('--declared', type=Path, help="the owner's written list of intentional changes: JSON {source, glyphs: {name: {wdth_below, wght_above}}}")
    p.add_argument('--accept-known-defects', action='store_true', help="do not fail for reproducing 0.88's broken drawings")
    p.add_argument('--new-version', action='store_true', help='allow the version and unique-ID names and the font revision to change')
    p.add_argument('--min-saving', type=float, help='fail unless the WOFF2 is this many percent smaller')
    p.add_argument('--glyphs', help='comma separated, instead of the mode\'s set')
    p.add_argument('--no-shortcut', dest='shortcut', action='store_false', help='measure identical outlines too (to test the referee)')
    p.add_argument('--out', type=Path, help='report folder (default harness/out/<file name>-<mode>)')
    p.add_argument('--jobs', type=int, default=os.cpu_count())
    return p.parse_args(argv)


def run(argv):
    a = parse(argv)
    started = time.time()
    say = lambda s: print(f'[{time.time() - started:5.1f}s] {s}', file=sys.stderr, flush=True)
    cfg = dict(vars(a))
    asked = {n for n in a.redrawn.split(',') if n}
    if 'symbols' in asked:
        asked = asked - {'symbols'} | {n for n in SUBSTITUTED if not n.endswith('.mono')}
    if asked - set(SUBSTITUTED):
        raise SystemExit(f"referee: --redrawn only covers glyphs 0.88 is known to have broken: {', '.join(sorted(asked - set(SUBSTITUTED)))}")
    asked |= {n + '.mono' for n in asked if not n.endswith('.mono')}
    cfg['redrawn'] = {n: {'wdth_below': 100} for n in sorted(asked)}
    declared = json.loads(a.declared.read_text()) if a.declared else None
    if declared:
        cfg['redrawn'].update(declared['glyphs'])
    cfg['declared'] = sorted(declared['glyphs']) if declared else []
    for k in ('candidate', 'out', 'full', 'glyphs'):
        cfg.pop(k)
    sizes = [12, 17, CAP16, 48, 96]
    cfg.update(sizes=sizes, cap16=CAP16, render_all=False)
    limits = {s: min(255, math.ceil(255 * a.max_dev * s / 1400 * a.pixel_slack) + 10) for s in sizes}
    mode = 'full' if a.full else 'quick'
    path = a.candidate.resolve()
    ref_data, cand_data = reference.load(), path.read_bytes()
    ref, cand = Font(ref_data), Font(cand_data)
    out = (a.out or Path(__file__).resolve().parent.parent / 'out' / f'{path.stem}-{mode}').resolve()
    out.mkdir(parents=True, exist_ok=True)

    names = ref.names()
    missing = [n for n in names if n not in cand.gid]
    present = [n for n in names if n in cand.gid]
    if a.glyphs:
        wanted = a.glyphs.split(',')
        unknown = [n for n in wanted if n not in ref.gid]
        if unknown:
            raise SystemExit(f'referee: 0.88 has no glyph {", ".join(unknown)}')
        glyphs = [n for n in wanted if n in cand.gid]
    else:
        glyphs = present if a.full else quick_glyphs(ref.tt, present)

    say('names, licence, metrics, size')
    ref_tt, cand_tt = TTFont(path_or(ref_data)), TTFont(path_or(cand_data))
    meta_problems = meta.compare(ref_tt, cand_tt, a.new_version)
    sibling_problems, siblings, inherited = meta.siblings(ref_tt, path, reference.DIST / 'release' / '0.88')
    published = reference.published_problems(reference.DIST)
    published += [p for p in sibling_problems if 'published' in p]
    meta_problems += [p for p in sibling_problems if 'published' not in p]
    sizes_report = size.compare(ref_data, cand_data)

    say('source drawings at the 96 masters')
    worker = shapes.Worker(ref_data, cand_data, cfg)
    worker.src.prepare(MASTER_LOCS, a.jobs)
    worker.src.scale('percent')
    masters = Masters()
    locations, peaks, peaks_left = all_locations(mode, candidate_peaks(cand.tt))
    ctx = multiprocessing.get_context('spawn')

    def measure(jobs_):
        with ctx.Pool(a.jobs, initializer=shapes.init, initargs=(ref_data, cand_data, cfg)) as pool:
            return pool.map(shapes.measure, jobs_, chunksize=1)

    render_at = set(range(0, 96, 4 if a.full else 8)) | set(range(96, len(locations), 9 if a.full else 17))
    render_at.add(0)
    say(f'outlines: {len(glyphs)} glyphs at 96 masters')
    first = [(locations[i], glyphs, i, i in render_at, {}, set()) for i in range(96)]
    master_rows = measure(first)
    status = judge.Status(master_rows, cfg)
    defective = set(status.defective_glyphs())

    say(f'outlines: {len(glyphs)} glyphs at {len(locations) - 96} positions between and around the masters')
    later = list(range(96, len(locations)))
    worker.src.prepare_mono([locations[i] for i in later if not worker.src.is_master(locations[i])], [n for n in glyphs if worker.src.covers(n)], a.jobs)
    second = []
    for i in later:
        l = locations[i]
        second.append((l, glyphs, masters.at(l), i in render_at, status.supports(glyphs, masters.weights(l)), defective))
    rest = measure(second)
    phase2 = list(zip(later, rest))
    results = list(zip(range(96), master_rows)) + phase2

    tolerances = judge.between_tolerances(locations, phase2, status, masters, cfg)
    middle = {tuple(l.values()) for l in midpoints()}
    found = judge.aggregate(locations, results, status, masters, tolerances, limits, middle, cfg)
    named = named_defects(worker, ref, cand, cfg)
    say('causes of the largest differences')
    for key in (judge.REGRESSION, judge.CORRECTION, 'drawing: candidate only', 'drawing: 0.88'):
        for name, e in report.ranked(found['tables'][key])[:12]:
            e['cause'] = causes.diagnose(worker.src, name, locations[e['li']], masters)
    for key in (judge.REGRESSION, judge.CORRECTION):
        for name, e in report.ranked(found['tables'][key])[:40]:
            e['consequence'] = consequence(worker, name, e, locations[e['li']], cfg['max_dev'])

    say('kerning')
    kern_names = present
    lefts = list(range(len(kern_names))) if a.full else layout.kerned_glyphs(ref.tt, kern_names)
    pua = layout.with_every_glyph(ref_data, kern_names), layout.with_every_glyph(cand_data, kern_names)
    weights = [100, 250, 400, 600, 800, 850, 900, 950, 1000]
    if a.full:
        kern_locs = [loc(wght=w, wdth=d, RNDS=r) for w in (100, 400, 800, 900, 1000) for d in (80, 100, 125) for r in (0, 50, 60)]
        kern_locs += [loc(wght=w, wdth=d, RNDS=r) for w in (250, 600, 850, 950) for d in (90, 112) for r in (25, 55)]
    else:
        kern_locs = [loc(), loc(wght=100, wdth=80), loc(wght=1000, wdth=125), loc(wght=900, wdth=80, RNDS=0), loc(wght=850, wdth=90, RNDS=55),
                     loc(wght=950, RNDS=25), loc(wght=250, wdth=112), loc(wght=800, RNDS=60), loc(wght=600, HAND=100)]
    tokens, words = layout.corpus(ref.tt.getBestCmap())
    settings = layout.feature_settings(ref.tt)
    feature_locs = [loc(), loc(wght=900, wdth=80), loc(wght=100, wdth=125, RNDS=0), loc(wght=700, HAND=100), loc(wght=950, HAND=50, slnt=-6)]
    with ctx.Pool(a.jobs, initializer=layout.init, initargs=(*pua, kern_names, lefts, cfg)) as pool:
        kern = pool.map(layout.kern_at, kern_locs, chunksize=1)
        say('features')
        feats = pool.map(layout.features_at, [(l, settings, tokens, words) for l in feature_locs], chunksize=1)
    kerning = dict(checked=sum(k[0] for k in kern), differences=sum(k[1] for k in kern), examples=[])
    seen = set()
    for l, (_, _, examples, _) in zip(kern_locs, kern):
        for left, right, x, y in examples:
            if (left, right) not in seen and len(seen) < 40:
                seen.add((left, right))
                kerning['examples'].append((left, right, x, y, label(l)))
    features = dict(checked=sum(f[0] for f in feats), problems=[])
    seen = set()
    for l, (_, problems) in zip(feature_locs, feats):
        for setting, n, text, was, now in problems:
            name = ' '.join(f'{k}={v}' for k, v in setting.items()) or 'default features'
            if name not in seen:
                seen.add(name)
                features['problems'].append((name, n, text, was, now, label(l)))

    say('pictures and report')
    pictures = report.Pictures(worker, locations, out)
    titles = {judge.REGRESSION: ('regression', 'REGRESSION', 12), judge.CORRECTION: ('correction', 'CORRECTION — 0.88 is proven wrong here', 10),
              judge.KEPT: ('kept', 'KNOWN DEFECT KEPT — same as 0.88, not as the source', 6), 'integrity': ('integrity', 'TOPOLOGY', 8), 'drawing: candidate only': ('drawing', 'DIAGNOSTIC: misses the drawing where 0.88 meets it', 4),
              'collision': ('collision', 'COLLISION', 4), 'rendering': ('rendering', 'RENDERS DIFFERENTLY', 4)}
    for table, (tag, title, most) in titles.items():
        for key, e in report.ranked(found['tables'][table])[:most]:
            name = e.get('glyph', key)
            why = 'THE DRAWING ITSELF MERGES PARTS HERE: judge by eye. ' + e['why'] if e.get('source_collides') else e['why']
            pictures.draw(tag, name, e, f'{title}: {name}', why)

    result = dict(candidate=path.name, candidate_sha256=reference.sha(cand_data), mode=mode, glyph_count=len(names), glyphs_checked=len(glyphs),
                  missing=missing, positions=[label(l) for l in locations], peaks=(peaks, peaks_left), shapes=found, kerning=kerning, features=features,
                  meta=meta_problems, meta_inherited=inherited, published=published, named=named, structural=structural(worker), size=sizes_report, pixel_limits={f'{k:g}': v for k, v in limits.items()}, versions=VERSIONS,
                  unchecked=([] if a.full else [f'{len(names) - len(glyphs)} glyphs (quick mode)']) + [
                      'K, Ķ, the number frames and .notdef have no drawing: no diagnostic for them, and nothing there can be a correction']
                  + ([f'sibling webfonts checked for licence only: {", ".join(siblings)}'] if siblings else []))
    ok, body, _ = report.write(out, result, {**cfg, 'sizes': sizes})
    print(body)
    print(f'Report: file://{out}/report.html')
    say('done')
    return 0 if ok else 1


def path_or(data):
    import io
    return io.BytesIO(data)


if __name__ == '__main__':
    try:
        sys.exit(run(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        print('ERROR  the referee could not judge this candidate (see above). That is not a pass.')
        sys.exit(2)
