"""Compare two builds of the font, table by table and glyph by glyph.

python scripts/compare-fonts.py A.ttf B.ttf [--allow glyph,glyph]

Exits 1 if anything differs outside the allowed glyphs. The head table is
compared field by field without its timestamps and checksum, which change
with every build. A raw difference in a delta set is point bookkeeping, not
a visible shift: the same shape can be described with its points paired
differently.
"""
import sys
from fontTools.ttLib import TTFont
args=[a for a in sys.argv[1:] if not a.startswith('--')]
allow=set(sys.argv[sys.argv.index('--allow')+1].split(',')) if '--allow' in sys.argv else set()
a=TTFont(args[0]);b=TTFont(args[1]);bad=[]
if a.getGlyphOrder()!=b.getGlyphOrder():bad.append('glyph order')
for t in sorted(set(a.keys())|set(b.keys())-{'GlyphOrder'}):
    if t in ('GlyphOrder','glyf','gvar','loca'):continue
    if t not in a.reader.tables or t not in b.reader.tables:bad.append(f'table {t} is in only one font');continue
    if t=='head':
        skip={'created','modified','checkSumAdjustment'}
        if any(getattr(a['head'],k)!=getattr(b['head'],k) for k in vars(a['head']) if k not in skip and k!='tableTag'):bad.append('table head')
    elif a.reader[t]!=b.reader[t]:bad.append(f'table {t}')
out=[]
for n in a.getGlyphOrder():
    if n not in b['glyf'].glyphs:out.append((n,['missing']));continue
    ga,gb=a['glyf'][n],b['glyf'][n];notes=[]
    if ga.numberOfContours!=gb.numberOfContours:notes.append(f'contours {ga.numberOfContours} vs {gb.numberOfContours}')
    elif ga.numberOfContours>0:
        ca,cb=list(ga.coordinates),list(gb.coordinates)
        if len(ca)!=len(cb):notes.append(f'points {len(ca)} vs {len(cb)}')
        elif ca!=cb:notes.append('default outline moved')
        elif bytes(ga.flags)!=bytes(gb.flags) or list(ga.endPtsOfContours)!=list(gb.endPtsOfContours):notes.append('point types')
    elif ga.numberOfContours<0:
        part=lambda g:[(c.glyphName,c.x,c.y,c.flags,getattr(c,'transform',None)) for c in g.components]
        if part(ga)!=part(gb):notes.append('components')
    va,vb=a['gvar'].variations.get(n,[]),b['gvar'].variations.get(n,[])
    if len(va)!=len(vb):notes.append(f'delta sets {len(va)} vs {len(vb)}')
    else:
        k=sum(x.axes!=y.axes or x.coordinates!=y.coordinates for x,y in zip(va,vb))
        if k:notes.append(f'{k} of {len(va)} delta sets')
    if a['hmtx'][n]!=b['hmtx'][n]:notes.append('metrics')
    if notes:out.append((n,notes))
for n,notes in out:print(('allowed  ' if n in allow else 'DIFFERS  ')+n+': '+'; '.join(notes))
for t in bad:print('DIFFERS  '+t)
wrong=[n for n,_ in out if n not in allow]
print(f'{len(a.getGlyphOrder())-len(out)} of {len(a.getGlyphOrder())} glyphs identical, {len(out)-len(wrong)} allowed to differ, {len(wrong)} unexpected; {len(bad)} other tables differ')
sys.exit(1 if wrong or bad else 0)
