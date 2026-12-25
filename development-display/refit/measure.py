"""Compare a candidate with a reference font: sizes, and symmetric outline distance in font units.

python measure.py reference.ttf candidate.ttf [random places] [--json out]
Every glyph is resolved through its components at each place, so shared parts are tested in use.
Distances run both ways, from dense samples of one outline to the nearest piece of the other.
"""
import sys,json,io,itertools,random,collections
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
from fontTools.ttLib import TTFont
from fontTools.varLib.models import supportScalar
A,B=sys.argv[1:3];extra=int(sys.argv[3]) if len(sys.argv)>3 else 24
wts=[100,200,400,600,800,900,950,1000]
rng=random.Random(7)
RAW='--raw' in sys.argv   # fonts before sharing and slant: compare drawn glyphs only, once each
places=[('master',dict(wght=w,wdth=d,RNDS=r)) for w in wts for d in (80,100,125) for r in (0,50,60)]
# Every letter, not only those with a crossbar: beam Ø once moved with it and nothing here looked.
places+=[('master',dict(wght=w,wdth=d,RNDS=r,XBAR=x)) for w in wts for d in (80,100,125) for r,x in ((50,100),(50,-100),(60,100),(0,-100))]
places+=[('between',dict(wght=rng.uniform(100,1000),wdth=rng.uniform(80,125),RNDS=rng.uniform(0,60),XBAR=rng.uniform(-100,100),slnt=rng.uniform(-6,6),HAND=rng.uniform(0,100)) if not RAW else dict(wght=rng.uniform(100,1000),wdth=rng.uniform(80,125),RNDS=rng.uniform(0,60))) for _ in range(extra)]
def norm(p):
 w,d,r=p.get('wght',400),p.get('wdth',100),p.get('RNDS',50)
 return dict(wght=(w-400)/(300 if w<400 else 600),wdth=(d-100)/(20 if d<100 else 25),RNDS=(r-50)/(50 if r<50 else 10),XBAR=p.get('XBAR',0)/100,slnt=p.get('slnt',0)/6,HAND=p.get('HAND',0)/100)
class Face:
 def __init__(s,path):
  f=s.f=TTFont(path);s.g=f['glyf'];s.v=f['gvar'].variations;s.d={};s.regions={}
  for n in f.getGlyphOrder():
   g=s.g[n]
   if not g.numberOfContours:continue
   base=np.array([(c.x,c.y) for c in g.components] if g.isComposite() else g.coordinates,float);t=[]
   for tv in s.v.get(n,[]):
    if None in tv.coordinates:
     from fontTools.varLib.iup import iup_delta
     co,ctl=s.g._getCoordinatesAndControls(n,f['hmtx'].metrics);tv.coordinates=iup_delta(tv.coordinates,list(co),ctl.endPts if not g.isComposite() else list(range(len(g.components))))
    t.append((s.regions.setdefault(tuple(sorted(tv.axes.items())),len(s.regions)),np.array(tv.coordinates[:-4],float)))
   s.d[n]=(base,t)
 def at(s,loc):
  k=np.array([supportScalar(loc,dict(r)) for r in s.regions]);return {n:b+sum((k[i]*x for i,x in t if k[i]),np.zeros_like(b)) for n,(b,t) in s.d.items()}
 def rings(s,n,pos):
  g=s.g[n]
  if not g.numberOfContours:return []
  if g.isComposite():
   out=[]
   for c,(x,y) in zip(g.components,pos[n]):
    m=np.array(getattr(c,'transform',[[1,0],[0,1]]),float);out+=[(p@m+[x,y],fl) for p,fl in s.rings(c.glyphName,pos)]
   return out
  out=[];a=0
  for e in g.endPtsOfContours:out.append((pos[n][a:e+1],[z&1 for z in g.flags[a:e+1]]));a=e+1
  return out
def trace(p,fl,k=10):
 n=len(p);on=[]
 for i in range(n):
  on.append((p[i],fl[i]))
  if not fl[i] and not fl[(i+1)%n]:on.append(((p[i]+p[(i+1)%n])/2,1))
 s=next(i for i,(q,z) in enumerate(on) if z);on=on[s:]+on[:s]+[on[s]];out=[];i=0
 while i<len(on)-1:
  a=on[i][0]
  if on[i+1][1]:b=on[i+1][0];c=(a+b)/2;i+=1
  else:c=on[i+1][0];b=on[i+2][0];i+=2
  t=np.linspace(0,1,k+1)[:-1,None];out.append((1-t)**2*a+2*t*(1-t)*c+t*t*b)
 return np.concatenate(out)
def oneway(P,Q):
 """Furthest any sample of rings P sits from rings Q, and where."""
 seg0=np.concatenate([q for q in Q]);seg1=np.concatenate([np.roll(q,-1,0) for q in Q]);d=seg1-seg0;L=np.hypot(*d.T)
 # Slots of no length would fill the nearest-edge search with copies of one point.
 real=L>1e-6;seg0,seg1,d,L=seg0[real],seg1[real],d[real],L[real]
 m=np.maximum(1,np.ceil(L/6)).astype(int);idx=np.repeat(np.arange(len(L)),m);off=np.concatenate([np.arange(x)/x for x in m])
 pts=seg0[idx]+d[idx]*off[:,None];p=np.concatenate([np.concatenate([(r+(np.roll(r,-1,0)-r)*u) for u in (0,.5)]) for r in P])
 # With 6 neighbours a crowd of tiny edges hid the right one, and a font differed from itself by 2.6 units.
 near=idx[cKDTree(pts).query(p,k=min(32,len(pts)))[1]].reshape(len(p),-1)
 a=seg0[near];e=d[near];l=np.maximum((e*e).sum(2),1e-12);t=np.clip(((p[:,None]-a)*e).sum(2)/l,0,1)
 q=np.hypot(*((a+t[...,None]*e)-p[:,None]).transpose(2,0,1)).min(1);i=int(q.argmax());return float(q[i]),p[i].round(1).tolist()
def one(job):
 kind,place=job;a,b=FA.at(norm(place)),FB.at(norm(place));out=[]
 for n in names:
  P=[trace(*r) for r in FA.rings(n,a)];Q=[trace(*r) for r in FB.rings(n,b)]
  if not P or not Q:
   if bool(P)!=bool(Q):out.append((n,999.,[0,0]))
   continue
  out.append((n,*max(oneway(P,Q),oneway(Q,P))))
 return kind,place,out
def start():
 global FA,FB,names;FA,FB=Face(A),Face(B)
 changed=set()
 def same(n):
  x,y=FA.g[n],FB.g[n]
  return x.numberOfContours==y.numberOfContours and not x.isComposite() and list(x.coordinates)==list(y.coordinates) and FA.v.get(n)==FB.v.get(n)
 if RAW:names=[n for n in FA.f.getGlyphOrder() if FA.g[n].numberOfContours>0 and not same(n)];return
 names=[n for n in FA.f.getGlyphOrder() if FA.g[n].numberOfContours and not n.endswith('.mono') and not n.startswith(('shared','part')) and not same(n)]
if __name__=='__main__':
 worst=collections.defaultdict(lambda:(0,None,None));allv={'master':[],'between':[]};tally=collections.Counter()
 with ProcessPoolExecutor(8,initializer=start) as pool:
  for kind,place,out in pool.map(one,places):
   for n,e,at in out:
    allv[kind].append(e)
    if e>worst[n][0]:worst[n]=(e,place,at)
 for k,v in allv.items():v=np.array(v);print(f'{k:8} glyph-places {len(v):6}  median {np.median(v):.2f}  99% {np.percentile(v,99):.2f}  worst {v.max():.2f}  over 2 units {(v>2).mean()*100:.2f}%')
 over=lambda k:sum(1 for x in k if x>2)
 rank=sorted(worst.items(),key=lambda x:-x[1][0]);print('glyphs compared',len(rank),' with any place over 2 units:',sum(x[1][0]>2 for x in rank))
 for n,(e,p,at) in rank[:int(sys.argv[sys.argv.index('--top')+1]) if '--top' in sys.argv else 45]:print(f'  {n:18}{e:7.2f}  {({k:round(v) for k,v in p.items()})} at {at}')
 if '--json' in sys.argv:json.dump({n:[e,p,at] for n,(e,p,at) in rank},open(sys.argv[sys.argv.index('--json')+1],'w'))
