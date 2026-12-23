"""Reconstruct the two 0.86 K masters from the frozen 0.85 Poster outline.

The original quadratic contours determine the stroke angles and radii. B has
square cuts across its diagonals. D aligns the ends with the cap and baseline.
Both use the same lightened junctions and the same set of interpolation points.
"""
from functools import lru_cache
from io import BytesIO
from math import tan, hypot, acos
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from fontTools.cu2qu.cu2qu import curves_to_quadratic
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen
from fontTools.ttLib import TTFont

@lru_cache(None)
def source():
 archive=Path(__file__).resolve().parent.parent/'dist'/'WaltzWork-Display-0.85.zip'
 with ZipFile(archive) as src:
  return TTFont(BytesIO(src.read('WaltzWork-Display-0.85.ttf')))

def bounds(p):
 pen=BoundsPen(None)
 p.replay(pen)
 return pen.bounds

def ease_junctions(p,t):
 amt=min(1,max(0,(t-51)/62))
 orig=p.value
 assert len(orig)==23
 adjustments={}
 end=lambda i:np.array(orig[i][1][-1],dtype=float)
 def shoulder(a,b,y,length):
  delta=a-b;dist=np.linalg.norm(delta);unit=delta/dist
  start=b+unit*min(.98*dist,length+t*.7)
  run=np.linalg.norm(start-y)
  return [start,start-.14*run*unit,y+.16*run*unit,y]
 def fillet(i,dx,dy,r,first,second):
  # At each crotch, keep both tangents and ease the inner edges back to their exact lines.
  a,b=end(i-2 if i>1 else -2),end(i-1)
  centre=np.array(orig[i][1][0],dtype=float)
  d,e=end(i),end(i+1)
  apex=centre+amt*np.array([dx,dy])
  ratio=max(.18,1-amt*r)
  v=apex+(b-centre)*ratio;w=apex+(d-centre)*ratio
  pre=shoulder(a,b,v,first)
  segments=[('moveTo' if i==1 else 'lineTo',[pre[0]]),('curveTo',pre[1:]),('qCurveTo',[apex,w])]
  post=shoulder(e,d,w,second)
  segments.append(('curveTo',post[2::-1]))
  adjustments[i-1]=segments;adjustments[i]=[]
 # Inside upper/lower corners. The lower corner is typically steeper.
 for i in (1,13):
  centre=np.array(orig[i][1][0])
  diagonal=end(i if i==1 else i-1)-centre
  slope=diagonal[1]/diagonal[0]
  sign=1 if slope>0 else -1
  taper=min(.071*t,12.5)
  dx=-.013*t
  dy=dx*slope-sign*taper*np.hypot(slope,1)
  fillet(i,dx,dy,.38,212,212)
 # Outer crotch. Shift the meeting point inwards so both arms lighten symmetrically.
 fillet(7,-min(t*.067,10.5),0,.24,240,240)
 new=RecordingPen()
 for i,record in enumerate(orig):
  for method,points in adjustments.get(i,[record]):getattr(new,method)(*[tuple(x) for x in points])
 return new

def unit(p): return p/np.linalg.norm(p)
@lru_cache(None)
def design(w,d,v):
 assert v in ('B','D')
 g=source().getGlyphSet(location={'wght':w,'wdth':d})
 p=DecomposingRecordingPen(g)
 g['K'].draw(p)
 assert len(p.value)==23
 t=g['I'].width-114
 pts=np.array([p.value[i][1][0] for i in range(1,22,2)],float)
 a=pts.copy()
 # Resolve each stroke at the junction of its original two edges.
 # Fit parallel offset edges, preserving the source stroke's measured thickness.
 for sign,inner,cap,outer in [(1,0,1,2),(-1,6,5,4)]:
  ref=57+.86*t
  r,s=a[inner],a[3]
  u,vv=a[cap],a[outer]
  left=(u[0]-r[0])/(u[1]-r[1])
  right=(vv[0]-s[0])/(vv[1]-s[1])
  mid_y=(r[1]+(ref-r[0])/left+s[1]+(ref-s[0])/right)/2
  exact=(s[0]+right*(mid_y-s[1])-r[0]-left*(mid_y-r[1]))/hypot(1,(left+right)/2)
  extra=min(1,t/180)*(1-max(0,d-90)*.006)
  xo=vv[0]+(48 if sign==1 else 61)*extra
  tip=1000 if sign==1 else 0
  z=abs(tip-mid_y)
  factor=abs((left+right)*.5)
  for i in range(24):
   thickness=exact*hypot(1,factor)
   slope=factor if v=='B' else 0
   delta=thickness/(1+slope*factor)
   factor=(xo-ref-thickness/2)/(z-slope*delta)
  pts[outer]=(xo,tip-sign*slope*delta)
  pts[cap]=(xo-delta,tip)
  pts[inner,1]=mid_y+(r[0]-ref+thickness/2)*sign/factor
  if sign==1:m=factor;b=ref+thickness/2-m*mid_y
  else:n=-factor;f=ref+thickness/2-n*mid_y
 y=(f-b)/(m-n);pts[3]=(m*y+b,y)
 # Keep original cutter radii and re-tangent them to the new edges.
 q=RecordingPen()
 for j,P in enumerate(pts):
  if j<=6:
   b,c=a[j-1]-a[j],a[j+1]-a[j]
   u0,u1=unit(b),unit(c)
   prev,nxt=pts[j-1]-P,pts[j+1]-P
   l,r=unit(prev),unit(nxt)
   rad=np.linalg.norm(p.value[2*j][1][-1]-a[j])*tan(acos(u0@u1)/2)
   if j in (1,2,4,5):rad=7
   amt=min(.45*np.linalg.norm(prev),.45*np.linalg.norm(nxt),rad/tan(acos(l@r)/2))
   (q.moveTo if j==0 else q.lineTo)(tuple(P+l*amt))
   q.qCurveTo(tuple(P),tuple(P+r*amt))
  else:
   q.value.extend(p.value[2*j:2*j+2])
 q.closePath()
 edited=ease_junctions(q,t)
 return edited,round(g['K'].width)+round(bounds(edited)[2]-bounds(p)[2])

def paths(variant,loc):
 drawings=[];widths=[]
 for w,d,r,lift in loc:
  q,x=design(w,d,variant)
  drawings.append(q.value);widths.append(x)
 rows=[[] for _ in loc];flags=[]
 for j,seq in enumerate(zip(*drawings,strict=True)):
  op=seq[0][0]
  assert all(s==op for s,_ in seq)
  if op=='closePath':continue
  pp=[v for s,v in seq]
  if op=='curveTo':
   bez=[(row[-1],*p) for row,p in zip(rows,pp)]
   pp=[b[1:] for b in curves_to_quadratic(bez,[.25]*len(bez))]
  flags.extend([0]*(len(pp[0])-1)+[1])
  for row,p in zip(rows,pp):row.extend(p)
 return np.rint(rows).astype(int),flags,[len(flags)-1],widths
