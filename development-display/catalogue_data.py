"""Regenerate catalogue-data.js from the family cmap and GSUB lookups."""
from pathlib import Path
from collections import defaultdict
from fontTools.ttLib import TTFont
import json
import unicodedata as ud

here=Path(__file__).resolve().parents[1]/'dist'/'specimen'
font=TTFont(here.parent/'WaltzWorks-Display.ttf')
cmap=font.getBestCmap()
ordered=defaultdict(str)
for code, glyph in cmap.items():
    ordered[glyph]+=chr(code)
def upperFirst(pair):
    return ''.join(sorted(pair,key=lambda c:c.islower()))
pairs=[upperFirst(pair) for pair in ordered.values()]
aliases={pair[0]:pair[1] for pair in pairs if len(pair)>1 and pair[0]!=' '}
remaining=set(pair[0] for pair in pairs)|{'\xa0'}
groups={}
def group(title,chars):
    chosen=''.join(c for c in chars if c in remaining)
    if chosen:
        groups[title]=chosen
        remaining.difference_update(chosen)
group('A–Z','ABCDEFGHIJKLMNOPQRSTUVWXYZ')
group('Polish','ĄĆĘŁŃÓŚŹŻ')
group('Accented letters and ligatures',sorted([c for c in remaining if c.isalpha() and c!='ƒ'],key=lambda c:(ud.normalize('NFD',c)[0],c)))
group('Numbers','0123456789¹²³¼⅓½⅔¾')
group('Punctuation','.,:;…!?¡¿·•\'’‘‛‚“”„"‹›«»′″()[]{}-_‐‑–—/\\|^~`*†‡¶§')
group('Currency','€$£¢¥₩₴₹₺₽₿ƒ')
group('Mathematics','+-−±×✕÷=≠<>≤≥≈∞%°⋮')
group('Mill marks','Ⓚⓚ⓪'+''.join(chr(n) for n in range(0x2460,0x2474)))
group('Arrows','←↑→↓↔↗↘↙↖➳')
group('Other symbols','&@#№℅©®™')
group('Spacing',' \xa0')
assert not remaining, remaining
assert sum(map(len,groups.values()))+len(aliases)==len(cmap)
names={c:ud.name(c).removeprefix('LATIN CAPITAL LETTER ').removeprefix('LATIN CAPITAL ') for c in ''.join(groups.values())}
names[' ']='SPACE'
names['\xa0']='NON-BREAKING SPACE'
variantLabels={
'A':['Wide','Extra'], 'Y':['Wide','Extra'], 'M':['Wide','Extra','Classic'], 'W':['Classic','Wide','Extra'],
'V':['Wide','Extra'], 'N':['Projecting','Extra'], 'P':['Open'], 'H':['Extra'], 'I':['Barred'],
'L':['Plain','Returns'], 'T':['Wide'], 'E':['Extra'], '&':['Tick']}
gsub=font['GSUB'].table
variants={}
flat={'ss14':'K','ss15':'X'}
for record in gsub.FeatureList.FeatureRecord:
    # K and X each have their own flat-cut switch. ss13, which moves both, stays in the font
    # for CSS already in use, and the site no longer offers it.
    if record.FeatureTag in flat:
        lookup=gsub.LookupList.Lookup[record.Feature.LookupListIndex[0]].SubTable[0].mapping
        keys=''.join(c for c in names if cmap[ord(c)] in lookup)
        letter=flat[record.FeatureTag]
        assert set(keys)=={'K':{'K','Ķ'},'X':{'X'}}[letter]
        variants[letter]=[record.FeatureTag,keys,['Flat']]
        continue
    if not record.FeatureTag.startswith('cv'):continue
    ft=record.Feature
    letter=chr(ft.FeatureParams.Character[0])
    lookup=gsub.LookupList.Lookup[ft.LookupListIndex[0]].SubTable[0].alternates
    keys=''.join(c for c in names if cmap[ord(c)] in lookup)
    assert all(len(lookup[cmap[ord(c)]])==len(variantLabels[letter]) for c in keys)
    variants[letter]=[record.FeatureTag,keys,variantLabels[letter]]
data=dict(count=len(cmap),groups=groups,aliases=aliases,names=names,variants=variants)
(here/'catalogue-data.js').write_text('// Generated from Waltz Works Display cmap and GSUB.\nwindow.WWCatalogue='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
print('Characters',len(cmap),'glyph buttons',len(names),'alternate bases',len(variants))
import release;release.record(here/'catalogue-data.js')
