"""Everything a rebuild can silently drop: names, licence, embedding rights,
vertical metrics, axes, instances, the character map and the feature list."""
import io
from pathlib import Path

from fontTools.ttLib import TTFont

from . import reference

LICENCE_IDS = {0: 'copyright', 13: 'licence', 14: 'licence address'}


def names(tt):
    return {(r.nameID, r.platformID, r.platEncID, r.langID): r.toUnicode() for r in tt['name'].names}


def licence_problems(ref, cand, what='candidate'):
    """Licence records and fsType are exact, whatever else is allowed to change."""
    out = []
    a, b = names(ref), names(cand)
    for k, text in sorted(a.items()):
        if k[0] in LICENCE_IDS and b.get(k) != text:
            platform = {1: 'Mac', 3: 'Windows'}.get(k[1], k[1])
            out.append(f'{what}: the {LICENCE_IDS[k[0]]} record (name {k[0]}, {platform}) is {"missing" if k not in b else "changed"}')
    if cand['OS/2'].fsType != 0:
        out.append(f'{what}: fsType is {cand["OS/2"].fsType}, must be 0 (installable)')
    return out


def features(tt):
    out = {}
    for tag in ('GSUB', 'GPOS'):
        if tag not in tt:
            continue
        table = tt[tag].table
        for s in table.ScriptList.ScriptRecord:
            systems = [('dflt', s.Script.DefaultLangSys)] + [(l.LangSysTag, l.LangSys) for l in s.Script.LangSysRecord]
            for lang, system in systems:
                if system:
                    out[f'{tag} {s.ScriptTag}/{lang.strip()}'] = sorted({table.FeatureList.FeatureRecord[i].FeatureTag for i in system.FeatureIndex})
        for r in table.FeatureList.FeatureRecord:
            p = r.Feature.FeatureParams
            if p is None:
                continue
            ids = [getattr(p, 'UINameID', None), getattr(p, 'FeatUILabelNameID', None)]
            first = getattr(p, 'FirstParamUILabelNameID', 0)
            ids += [first + i for i in range(getattr(p, 'NumNamedParameters', 0) if first else 0)]
            out[f'{tag} {r.FeatureTag} label'] = [tt['name'].getDebugName(i) for i in ids if i]
    return out


def variation(tt):
    name = tt['name'].getDebugName
    out = {f'axis {a.axisTag}': (a.minValue, a.defaultValue, a.maxValue, name(a.axisNameID), a.flags) for a in tt['fvar'].axes}
    out['axis order'] = [a.axisTag for a in tt['fvar'].axes]
    for i in tt['fvar'].instances:
        out[f'instance {name(i.subfamilyNameID)}'] = sorted(i.coordinates.items())
    if 'avar' in tt:
        out['avar'] = {k: sorted(v.items()) for k, v in tt['avar'].segments.items() if v}
    if 'STAT' in tt:
        stat = tt['STAT'].table
        out['STAT axes'] = [(a.AxisTag, a.AxisOrdering) for a in stat.DesignAxisRecord.Axis]
        values = stat.AxisValueArray.AxisValue if stat.AxisValueArray else []
        out['STAT values'] = sorted((name(v.ValueNameID), getattr(v, 'Value', None)) for v in values)
    return out


FIELDS = {
    'head': ['unitsPerEm', 'flags', 'macStyle', 'lowestRecPPEM'],
    'hhea': ['ascent', 'descent', 'lineGap', 'caretSlopeRise', 'caretSlopeRun', 'caretOffset'],
    'OS/2': ['usWeightClass', 'usWidthClass', 'fsType', 'fsSelection', 'sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'usWinAscent',
             'usWinDescent', 'sxHeight', 'sCapHeight', 'achVendID', 'ulUnicodeRange1', 'ulUnicodeRange2', 'ulCodePageRange1',
             'ySubscriptYSize', 'ySuperscriptYOffset', 'yStrikeoutPosition', 'yStrikeoutSize', 'sFamilyClass', 'usDefaultChar', 'usBreakChar'],
    'post': ['italicAngle', 'underlinePosition', 'underlineThickness', 'isFixedPitch'],
}


def compare(ref, cand, new_version=False):
    out = licence_problems(ref, cand)
    a, b = names(ref), names(cand)
    for k in sorted(set(a) | set(b)):
        if k[0] in LICENCE_IDS or (new_version and k[0] in (3, 5)):
            continue
        if a.get(k) != b.get(k):
            out.append(f'name {k[0]} (platform {k[1]}): {a.get(k)!r} became {b.get(k)!r}')
    for table, fields in FIELDS.items():
        for field in fields:
            x, y = getattr(ref[table], field, None), getattr(cand[table], field, None)
            if x != y:
                out.append(f'{table}.{field}: {x!r} became {y!r}')
    if not new_version and ref['head'].fontRevision != cand['head'].fontRevision:
        out.append(f'font revision {ref["head"].fontRevision:.3f} became {cand["head"].fontRevision:.3f} (--new-version allows this)')
    for tag in sorted(set(ref.keys()) - set(cand.keys())):
        out.append(f'table {tag} is gone')
    ca, cb = ref.getBestCmap(), cand.getBestCmap()
    if ca != cb:
        lost, added = sorted(set(ca) - set(cb)), sorted(set(cb) - set(ca))
        moved = sorted(c for c in set(ca) & set(cb) if ca[c] != cb[c])
        out.append(f'character map: {len(lost)} lost {[f"U+{c:04X}" for c in lost[:8]]}, {len(added)} added, {len(moved)} remapped {[f"U+{c:04X}" for c in moved[:8]]}')
    for title, fn in (('features', features), ('variation', variation)):
        x, y = fn(ref), fn(cand)
        for k in sorted(set(x) | set(y)):
            if x.get(k) != y.get(k):
                out.append(f'{title}: {k}: {x.get(k)} became {y.get(k)}')
    if 'GDEF' in cand and 'GDEF' in ref:
        classes = lambda tt: dict(tt['GDEF'].table.GlyphClassDef.classDefs) if tt['GDEF'].table.GlyphClassDef else {}
        x, y = classes(ref), classes(cand)
        differ = sorted(n for n in x if x[n] != y.get(n) and not n.startswith('part'))
        if differ:
            out.append(f'GDEF: {len(differ)} glyphs changed class, e.g. {differ[:5]}')
    return out


def siblings(ref, path, published_dist):
    """The other files handed out beside the candidate: same licence, and published ones untouched.
    Returns (problems, files looked at, problems the published file already has)."""
    out, seen, inherited = [], [], []
    for other in sorted(path.parent.glob('WaltzWork-Display*.woff*')):
        if other == path:
            continue
        seen.append(other.name)
        found = licence_problems(ref, TTFont(other), other.name)
        shipped = published_dist / other.name
        had = set(licence_problems(ref, TTFont(shipped), other.name)) if shipped.is_file() else set()
        out += [p for p in found if p not in had]
        inherited += [p for p in found if p in had]
    out += reference.published_problems(path.parent)
    return out, seen, inherited
