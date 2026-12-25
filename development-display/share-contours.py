"""Lossless contour sharing for Waltz Work Display, before IUP optimization.

python share-contours.py input.ttf output.ttf
Each point carries its default coordinates and one full delta per variation
region. Removing a common offset per region makes translated copies match.
No rounding, point dropping or fitting is used. Re-open the file to verify
the reconstructed points, contour boundaries, metrics and variation tuples.
"""
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, GlyphComponent, UNSCALED_COMPONENT_OFFSET
from fontTools.ttLib.tables.TupleVariation import TupleVariation
import numpy as np, sys
from collections import defaultdict
from fontTools.ttLib.tables.ttProgram import Program
from hashlib import sha256
if len(sys.argv)<3 or not sys.argv[2].endswith('.ttf'):
 raise SystemExit('Usage: python share-contours.py input.ttf output.ttf [keep-simple ...]')
keep_simple=set(sys.argv[3:])
f=TTFont(sys.argv[1],recalcTimestamp=False)
glyf=f['glyf'];gvar=f['gvar'].variations
order=list(f.getGlyphOrder())
metrics=f['hmtx'].metrics.copy()
keys={tuple(sorted(t.axes.items())):t.axes for n in order for t in gvar[n]}
slots={k:i+1 for i,k in enumerate(keys)}
def read(n):
 g=glyf[n]
 x=np.zeros((len(g.coordinates)+4,len(keys)+1,2),dtype=np.int32)
 x[:-4,0,:]=g.coordinates
 for t in gvar[n]:
  assert None not in t.coordinates,'run before IUP'
  x[:,slots[tuple(sorted(t.axes.items()))],:]=t.coordinates
 return x
whole=defaultdict(list);contours=defaultdict(list);parts={}
def sig(x,flags):
 norm=x-x[0]
 return (len(x),sha256(norm.tobytes()+bytes(flags)).digest())
for n in order:
 g=glyf[n]
 if g.numberOfContours<=0:continue
 x=read(n);end=g.endPtsOfContours;flags=np.array(g.flags)
 result=[];l=0
 for e in end:
  p=x[l:e+1];t=flags[l:e+1]
  result.append((p,t))
  l=e+1
  contours[sig(p,t)].append((n,len(result)-1))
 p=np.concatenate([z[0] for z in result]);t=np.concatenate([z[1] for z in result])
 whole[(sig(p,t),tuple(len(z[0]) for z in result))].append(n)
 parts[n]=(p,t,result,x[-4:])
def savevar(n, x):
 gvar[n]=[TupleVariation(axes, list(map(tuple,coords.tolist()))) for axes,coords in zip(keys.values(), x.transpose(1,0,2)[1:]) if coords.any()]
def simple(n,p,t,ends,phantoms):
 g=Glyph()
 g.numberOfContours=len(ends)
 g.endPtsOfContours=ends
 g.flags=bytearray(t)
 g.coordinates=GlyphCoordinates(p[:,0,:].tolist())
 g.program=Program();g.program.fromBytecode(b'')
 glyf[n]=g
 savevar(n,np.concatenate([p,phantoms]))
def composite(n,components,phantoms):
 g=Glyph();g.numberOfContours=-1;g.components=[]
 for name,d in components:
  c=GlyphComponent();c.glyphName=name;c.flags=UNSCALED_COMPONENT_OFFSET
  c.x,c.y=map(int,d[0]);g.components.append(c)
 glyf[n]=g;savevar(n,np.concatenate([np.array([d for _,d in components]),phantoms]))
helpers={};new=[];count=0
def part(group):
 p=np.concatenate([q[0] for q in group]);t=np.concatenate([q[1] for q in group])
 ends=np.cumsum([len(q[0]) for q in group])-1;ends=ends.tolist()
 key=sig(p,t),tuple(ends)
 if key not in helpers:
  name=f'shared{len(helpers):03}'
  new.append(name)
  simple(name,p,t,ends,np.zeros((4,len(keys)+1,2),dtype=np.int32))
  f["hmtx"][name]=(max(1,int(p[:,0,0].max()+50)),int(p[:,0,0].min()))
  f["HVAR"].table.AdvWidthMap.mapping[name]=f["HVAR"].table.AdvWidthMap.mapping[".notdef"]
  helpers[key]=(name,p[0])
 name,ref=helpers[key]
 return name,p[0]-ref
for key,names in whole.items():
 n=names[0];p,t,groups,phantoms=parts[n]
 for dup in names[1:]:
  dp,dt,dg,ph=parts[dup]
  composite(dup,[(n,dp[0]-p[0])],ph)
  count+=1
 duplicate=[len(q)>=20 and len(contours[sig(q,z)])>len(names) for q,z in groups]
 if not any(duplicate):continue
 # Adjacent contours form a single component, preserving drawing order.
 runs=[]
 for item,isdup in zip(groups,duplicate):
  if not runs or isdup!=runs[-1][0]:runs.append((isdup,[]))
  runs[-1][1].append(item)
 if len(groups)==1 or n in keep_simple:continue
 components=[part(run) for _,run in runs]
 composite(n,components,phantoms)
 count+=1
# glyf assignment appends each extra glyph
print('new',len(new),'converted',count,'glyph count',len(f.getGlyphOrder()))
if len(sys.argv)>2:
 f.save(sys.argv[2])
 print('bytes',len(open(sys.argv[2],'rb').read()))

 f=TTFont(sys.argv[2]);glyf=f['glyf'];gvar=f['gvar'].variations
 assert all(f['hmtx'][n]==metrics[n] for n in order)
 def unpack(n):
  g=glyf[n]
  if g.numberOfContours>0:
   x=read(n)
   return x[:-4],x[-4:]
  offsets=np.zeros((len(g.components)+4,len(keys)+1,2),dtype=np.int32)
  for i,c in enumerate(g.components):offsets[i,0,:]=(c.x,c.y)
  for tv in gvar[n]:offsets[:,slots[tuple(sorted(tv.axes.items()))],:]=tv.coordinates
  sub=[unpack(c.glyphName)[0]+offsets[i] for i,c in enumerate(g.components)]
  return np.concatenate(sub),offsets[-4:]
 for n,(p,t,groups,ph) in parts.items():
  points,phantom=unpack(n)
  assert np.array_equal(points,p) and np.array_equal(phantom,ph),n
  _,ends,flags=glyf[n].getCoordinates(glyf)
  assert list(ends)==list(np.cumsum([len(q[0]) for q in groups])-1),n
  assert list(flags)==list(t),n
 print("All recovered base coordinates, full variation deltas and four phantom points matched",len(parts),"source glyphs")
