"""Add small, independent posture deltas to the shared display outlines.

Every delta is relative to mid-cap, including offsets in composite letters.
Do not change the four phantom points. Advances stay independent of posture.
"""
import math,sys,unicodedata
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
f=TTFont(sys.argv[1],recalcTimestamp=False)
g=f['glyf']
v=f['gvar'].variations
lean=math.tan(math.radians(6))
# Sawn uprights carry the tiny turns. Round bowls keep their construction.
angles=dict(zip('AEFHIKLMNTVWXYZ',[-1.1,.9,-.85,1.1,-1.4,.8,-1.1,.65,-.75,1.35,-.8,.85,-1.15,.95,-.65]))
angles.update({'Ł':angles['L'],'Ħ':angles['H']})
codes={n:unicodedata.normalize('NFD',chr(c).upper())[0] for c,n in f.getBestCmap().items()}
def angle(name):
 return math.radians(1.65*angles.get(codes.get(name.split('.')[0]),0))
def add(ls,axes,dist):
 if any(x or y for x,y in dist):
  ls.append(TupleVariation(axes,dist+[(0,0)]*4))
for n in f.getGlyphOrder():
 glyph=g[n]
 if not glyph.numberOfContours: continue
 ls=v[n]
 degree=angle(n)
 base=f['hmtx'][n][0]/2
 composite=glyph.isComposite()
 if composite:
  # All transformed components are uniformly scaled, or the reflected
  # monospaced arrow. Account for scale when translating about mid-cap.
  pts=[]
  for c in glyph.components:
   _,(sx,b,cross,sy,x,y)=c.getComponentInfo()
   assert not b and not cross
   pts.append((x,y+(sy-1)*500))
 else:
  pts=[(x-base,y-500) for x,y in glyph.coordinates]
 for tv in [None,*ls[:]]:
  axes=tv.axes if tv else {}
  if tv:
   points=tv.coordinates[:-4]
   if degree and not composite:
    l,r=tv.coordinates[-4:-2]; mid=(l[0]+r[0])*.5
    points=[(x-mid,y) for x,y in points]
  else:points=pts
  # OpenType slnt < 0 leans right. Mirror the same shear in each
  # support region, including width and crossbar contributions.
  shear=[(round(y*lean),0) for x,y in points]
  add(ls,{**axes,'slnt':(-1,-1,0)},shear)
  add(ls,{**axes,'slnt':(0,1,1)},[(-dx,0) for dx,_ in shear])
  if degree:
   if composite:
    # Base components carry their own rotation. Follow them with any
    # separate acute, caron or dot. Monospaced cells simply centre the base.
    turn=[(0,0) if angle(c.glyphName) or n.endswith('.mono') else
          (round(degree*(y+(0 if tv else 660))),0) for (x,y),c in zip(points,glyph.components)]
   else:
    turn=[(round(y*degree),round(-x*degree)) for x,y in points]
   add(ls,{**axes,'HAND':(0,1,1)},turn)
f.save(sys.argv[2])
