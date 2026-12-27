"""python crossbar.py PUBLISHED.ttf NEW.ttf: which letters move with the crossbar, and did they before?

Beam Ø and Ǿ have no crossbar, but one build moved them by up to 37 units with that axis. No comparison
looked there. This reads the movements themselves, so it covers every setting and takes seconds."""
import sys
from fontTools.ttLib import TTFont
def moves(path):
 f=TTFont(path);out={}
 def far(n):
  g=f['glyf'][n];r=max([abs(v) for t in f['gvar'].variations.get(n,[]) if 'XBAR' in t.axes for c in t.coordinates if c for v in c]+[0])
  return max([r]+[far(c.glyphName) for c in g.components]) if g.isComposite() else r
 for n in f.getGlyphOrder():
  if f['glyf'][n].numberOfContours and not n.startswith(('shared','part')):out[n]=far(n)
 return out
old,new=map(moves,sys.argv[1:3])
extra={n:w for n,w in new.items() if w>1 and old.get(n,0)<=1};lost=[n for n,w in old.items() if w>1 and new.get(n,0)<=1]
print('move with the crossbar, but did not before:',extra or 'none');print('no longer move with it:',lost or 'none')
sys.exit(bool(extra or lost))
