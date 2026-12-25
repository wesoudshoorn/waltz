"""Kerning, features, alternates, ligatures, frames, mono and hand setting,
judged by what HarfBuzz does with text, not by how the tables are written.
A candidate may reorganise GPOS and GSUB as it likes; the result must not change."""
import io, itertools

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from .fonts import Font, DEFAULT
from .register import SUBSTITUTED

PUA = 0xF0000  # one private codepoint per glyph, so any pair of glyphs can be typed
QUIET = {'calt': False, 'rclt': False, 'liga': False, 'dlig': False, 'clig': False, 'kern': True}
W = None


def with_every_glyph(data, names):
    tt = TTFont(io.BytesIO(data), recalcTimestamp=False, lazy=True)
    mapping = dict(tt.getBestCmap())
    mapping.update({PUA + i: n for i, n in enumerate(names) if n in tt.getReverseGlyphMap()})
    table = CmapSubtable.newSubtable(12)
    table.platformID, table.platEncID, table.language, table.cmap = 3, 10, 0, mapping
    cmap = tt['cmap']
    cmap.tables = [t for t in cmap.tables if (t.platformID, t.platEncID) != (3, 10)] + [table]
    out = io.BytesIO()
    tt.save(out, reorderTables=False)
    return out.getvalue()


def shape(font, text, features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font.hb, buf, features)
    return buf.glyph_infos, buf.glyph_positions


def init(ref_pua, cand_pua, names, lefts, cfg):
    global W
    W = dict(ref=Font(ref_pua), cand=Font(cand_pua), names=names, lefts=lefts, cfg=cfg)


def kern_at(loc):
    """Every ordered pair among the glyphs: compare the space HarfBuzz adds after the first."""
    names, lefts, limit = W['names'], W['lefts'], W['cfg']['max_kern']
    ref, cand = W['ref'].at(loc), W['cand'].at(loc)
    index = [i for i in lefts if names[i] in cand.gid]
    adv = {}
    for f in (ref, cand):
        adv[f] = {f.gid[names[i]]: f.hb.get_glyph_h_advance(f.gid[names[i]]) for i in index}
    bad, checked, worst = [], 0, 0
    for k, a in enumerate(index):
        ids = []
        for b in index[k:]:
            ids += (PUA + a, PUA + b)
        ids.append(PUA + a)
        text = ''.join(map(chr, ids))
        kerns = []
        for f in (ref, cand):
            infos, positions = shape(f, text, QUIET)
            kerns.append([(p.x_advance - adv[f].get(g.codepoint, p.x_advance), p.x_offset) for g, p in zip(infos, positions)])
        x, y = kerns
        checked += len(x) - 1
        if x == y:
            continue
        for i, (p, q) in enumerate(zip(x, y)):
            off = max(abs(p[0] - q[0]), abs(p[1] - q[1]))
            if off > limit:
                left, right = chr(ids[i]), chr(ids[i + 1]) if i + 1 < len(ids) else ''
                if right:
                    bad.append((names[ord(left) - PUA], names[ord(right) - PUA], p[0], q[0]))
                    worst = max(worst, off)
    return checked, len(bad), bad[:40], worst


def feature_settings(tt):
    """Every feature on its own, each alternate, and the combinations people can switch on together."""
    values = {}
    records = {r.FeatureTag: r for r in tt['GSUB'].table.FeatureList.FeatureRecord}
    for tag, r in sorted(records.items()):
        if tag.startswith('cv'):
            params = r.Feature.FeatureParams
            values[tag] = list(range(1, 1 + (params.NumNamedParameters if params else 1)))
    singles = [{}, {'ss11': 1}, {'ss12': 1}, {'ss13': 1}, {'dlig': 1}, {'calt': 0}, {'kern': 0}]
    singles += [{tag: v} for tag, vs in values.items() for v in vs]
    combos = [{a: 1, **s} for a in ('ss11', 'ss12') for s in singles if s and a not in s]
    combos += [{'ss11': 1, 'ss12': 1, **s} for s in singles if s and next(iter(s)).startswith('cv')]
    known = {'ss11', 'ss12', 'ss13', 'dlig', 'calt', 'rclt', 'HSET', 'kern'} | set(values)
    others = sorted(set(records) - known)
    return singles + combos + [{t: 1} for t in others]


def corpus(cmap):
    chars = [chr(c) for c in sorted(cmap) if c > 32]
    tokens = [c + c for c in chars]
    digits = '0123456789'
    frames = [digits[i:] + digits[:i] for i in range(10)]
    tokens += [f'[{f[:n]}]' for f in frames for n in (1, 2, 3, 4, 5)]
    tokens += [f'[{f[:a]}-{f[a:a + b]}]' for f in frames[:4] for a in (1, 2, 3, 4) for b in (0, 1, 2, 3, 4)]
    tokens += ['O/S', 'o/s', 'O/SO/S', '[]', '[a]']
    words = ['THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG', 'AVATAR TYPE WAVY RYE', 'ZAŻÓŁĆ GĘŚLĄ JAŹŃ', 'HUTA KRÓLEWSKA N.P.28',
             'KILN ĶĻŅ KLAXON', 'WOOOP UQ0ÓD', 'FORGED FROM STEEL.', '1234567890 $4,50 £7 €12 %‰', 'АVAVATLTYLY']
    return tokens, words


def features_at(job):
    loc, settings, tokens, words = job
    ref, cand = W['ref'].at(loc), W['cand'].at(loc)
    out, checked = [], 0
    for setting in settings:
        wrong = []
        for text in tokens + words:
            got = []
            for f in (ref, cand):
                infos, positions = shape(f, text, setting)
                # The ten symbols have known-wrong advances, judged glyph by glyph against their
                # drawings. Here only what shaping adds on top of the glyph's own width matters.
                got.append([(f.order[g.codepoint], p.x_advance - (f.advance(f.order[g.codepoint]) if f.order[g.codepoint] in SUBSTITUTED else 0),
                             p.y_advance, p.x_offset, p.y_offset) for g, p in zip(infos, positions)])
            checked += 1
            a, b = got
            limit = W['cfg']['max_advance']
            if len(a) != len(b) or any(x[0] != y[0] or any(abs(i - j) > max(limit, W['cfg']['max_kern']) for i, j in zip(x[1:], y[1:])) for x, y in zip(a, b)):
                wrong.append((text, a, b))
        if wrong:
            text, a, b = wrong[0]
            first = next(((x, y) for x, y in zip(a, b) if x != y), (len(a), len(b)))
            out.append((setting, len(wrong), text, str(first[0]), str(first[1])))
    return checked, out


def kerned_glyphs(tt, names):
    """Glyphs that 0.88's kern feature mentions on either side."""
    gpos = tt['GPOS'].table
    seen = set()
    for r in gpos.FeatureList.FeatureRecord:
        if r.FeatureTag != 'kern':
            continue
        for i in r.Feature.LookupListIndex:
            for st in gpos.LookupList.Lookup[i].SubTable:
                st = getattr(st, 'ExtSubTable', st)
                if st.LookupType != 2:
                    continue
                if st.Format == 1:
                    seen.update(st.Coverage.glyphs)
                    seen.update(v.SecondGlyph for ps in st.PairSet for v in ps.PairValueRecord)
                else:
                    seen.update(st.ClassDef1.classDefs)
                    seen.update(st.ClassDef2.classDefs)
    return [i for i, n in enumerate(names) if n in seen]
