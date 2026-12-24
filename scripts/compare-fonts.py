# Compare two builds glyph by glyph: default outline, every variation, metrics.
import sys
from fontTools.ttLib import TTFont
a=TTFont(sys.argv[1]);b=TTFont(sys.argv[2])
print('A',sys.argv[1],'B',sys.argv[2])
print('glyph order equal',a.getGlyphOrder()==b.getGlyphOrder())
for t in sorted(set(a.keys())|set(b.keys())):
    if t in ('GlyphOrder',):continue
    ia,ib=t in a.reader.tables,t in b.reader.tables
    if not(ia and ib):print(' table',t,'only in','A' if ia else 'B');continue
    da,db=a.reader[t],b.reader[t]
    if da!=db:print(' table',t,'differs',len(da),len(db))
out=[]
for n in a.getGlyphOrder():
    ga,gb=a['glyf'][n],b['glyf'][n];notes=[]
    if ga.numberOfContours!=gb.numberOfContours:notes.append(f'contours {ga.numberOfContours} vs {gb.numberOfContours}')
    elif ga.numberOfContours>0:
        ca,cb=list(ga.coordinates),list(gb.coordinates)
        if len(ca)!=len(cb):notes.append(f'points {len(ca)} vs {len(cb)}')
        elif ca!=cb:notes.append('default outline moved up to %d units'%max(max(abs(p[0]-q[0]),abs(p[1]-q[1])) for p,q in zip(ca,cb)))
        elif bytes(ga.flags)!=bytes(gb.flags):notes.append('flags')
    elif ga.numberOfContours<0:
        if [(c.glyphName,c.x,c.y) for c in ga.components]!=[(c.glyphName,c.x,c.y) for c in gb.components]:notes.append('components '+str([(c.glyphName,c.x,c.y) for c in ga.components])+' vs '+str([(c.glyphName,c.x,c.y) for c in gb.components]))
    va,vb=a['gvar'].variations.get(n,[]),b['gvar'].variations.get(n,[])
    if len(va)!=len(vb):notes.append(f'delta sets {len(va)} vs {len(vb)}')
    else:
        m=0;k=0
        for x,y in zip(va,vb):
            if x.axes!=y.axes:notes.append('different regions');break
            if x.coordinates!=y.coordinates:
                k+=1
                if len(x.coordinates)==len(y.coordinates):
                    for p,q in zip(x.coordinates,y.coordinates):
                        if p!=q:
                            p=p or (0,0);q=q or (0,0);m=max(m,abs(p[0]-q[0]),abs(p[1]-q[1]))
        if k:notes.append(f'{k} of {len(va)} delta sets differ, up to {m} units')
    if a['hmtx'][n]!=b['hmtx'][n]:notes.append(f"metrics {a['hmtx'][n]} vs {b['hmtx'][n]}")
    if notes:out.append((n,notes))
print(len(out),'glyphs differ')
for n,notes in out:print(' ',n,'|',' ; '.join(notes))
