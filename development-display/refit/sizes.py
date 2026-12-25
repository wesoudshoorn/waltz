"""python sizes.py FONT.ttf...: points, TTF and WOFF2 bytes, as built and with inferred movements (IUP).

IUP is applied to a copy, last. Tolerance 0, so shapes are unchanged. A variation keeps its full list where that is shorter."""
import sys,io,multiprocessing
from fontTools.ttLib import TTFont
def packed(f):
 a=io.BytesIO();f.flavor=None;f.save(a);b=io.BytesIO();f.flavor='woff2';f.save(b);return len(a.getvalue()),len(b.getvalue())
def slim(n):
 co,ctl=G._getCoordinatesAndControls(n,F['hmtx'].metrics);comp=G[n].isComposite();ends=ctl.endPts
 for t in F['gvar'].variations[n]:t.optimize(co,ends,tolerance=0,isComposite=comp)
 return n,F['gvar'].variations[n]
def one(p):
 global F,G
 F=TTFont(p,recalcTimestamp=False);G=F['glyf'];pts=sum(len(G[x].coordinates) for x in G.keys() if G[x].numberOfContours>0)
 plain=packed(TTFont(p,recalcTimestamp=False));names=[n for n in G.keys() if F['gvar'].variations.get(n)]
 with multiprocessing.get_context('fork').Pool(4) as pool:done=pool.map(slim,names,chunksize=8)
 for n,ts in done:F['gvar'].variations[n]=ts
 return p.split('/')[-1],pts,plain,packed(F)
for p in sys.argv[1:]:
 n,k,a,b=one(p);print(f'{n:14} points {k:6}  as built ttf {a[0]:9,} woff2 {a[1]:9,}   with IUP ttf {b[0]:9,} woff2 {b[1]:9,}',flush=True)
