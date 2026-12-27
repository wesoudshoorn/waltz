"""python extrapolate.py BEFORE.ttf AFTER_FEW.ttf REPORT.json NAMES: whole-font size predicted from a few glyphs.

Empties glyphs in the finished font to see what they cost. The few glyphs' own saving rate is then
applied to what all the curved glyphs cost."""
import sys,io,json
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
def size(a):
 p,drop=a;f=TTFont(p,recalcTimestamp=False);g=f['glyf'];drop=set(drop)
 # Shared shapes these glyphs alone use go with them.
 user={}
 for n in g.keys():
  if g[n].isComposite():
   for c in g[n].components:user.setdefault(c.glyphName,set()).add(n)
 more=True
 while more:more={n for n,u in user.items() if u<=drop}-drop;drop|=more
 for n in drop:e=Glyph();e.numberOfContours=0;g[n]=e;f['gvar'].variations[n]=[]
 a=io.BytesIO();f.save(a);b=io.BytesIO();f.flavor='woff2';f.save(b);return len(b.getvalue()),len(a.getvalue())
if __name__=='__main__':
 A,B,rep,few=sys.argv[1:5];few=few.split(',');curved=[n for n,r in json.load(open(rep)).items() if r[2].startswith('curved')]
 with ProcessPoolExecutor(5) as p:full,nofew,after,after0,nocurved=p.map(size,[(A,[]),(A,few),(B,[]),(B,few),(A,curved)])
 for i,k in enumerate(('woff2','ttf')):
  x,y,z=full[i]-nofew[i],after[i]-after0[i],full[i]-nocurved[i]
  print(f'{k}: these glyphs cost {x:,} -> {y:,} ({y/x-1:+.0%}); all {len(curved)} curved glyphs cost {z:,}; whole font {full[i]:,} -> predicted {full[i]-z*(1-y/x):,.0f} ({-z*(1-y/x)/full[i]:+.0%})')
