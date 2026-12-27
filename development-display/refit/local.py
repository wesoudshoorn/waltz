"""GRID=1 ONLY=at,ampersand python local.py CURVES DIRECT OUT.json OLD.ttf NEW.ttf

Where is the new font further from the drawing than the old one, at the same spot? truth.py takes the worst
of a whole glyph, so an old fault in one corner hides a new one in another. This compares spot by spot."""
import sys,json,collections,importlib.util
from pathlib import Path
s=importlib.util.spec_from_file_location('truth',Path(__file__).with_name('truth.py'));T=importlib.util.module_from_spec(s);s.loader.exec_module(T)
import numpy as np
from scipy.spatial import cKDTree
M,C=T.M,T.C
def dense(rings,step):
 """Points no more than step apart along each ring."""
 out=[]
 for r in rings:
  q=np.roll(r,-1,0);l=np.hypot(*(q-r).T);m=np.maximum(1,np.ceil(l/step)).astype(int);i=np.repeat(np.arange(len(r)),m);t=np.concatenate([np.arange(k)/k for k in m])
  out.append(r[i]+(q-r)[i]*t[:,None])
 return np.concatenate(out)
def job(i):
 kind,p=T.places[i];D=json.loads(T.drawing(kind,p).read_text());l=M.norm(p);out=[];F=[T.Face(f) for f in T.fonts];at=[f.at(l) for f in F]
 for key,g in D.items():
  n=T.keyname(*key.rsplit('|',2))
  if n not in T.os.environ['ONLY'].split(','):continue
  t=dense([M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),f) for q,f in C.drawn(g['path'])],1.5)
  a,b=[dense([M.trace(*z) for z in f.rings(n,x)],1.5) for f,x in zip(F,at)];ta,tb,tt=map(cKDTree,(a,b,t))
  # At each bad spot of the new font, how bad is the old one within 25 units of it? Both ways round.
  dn,do=tb.query(t)[0],ta.query(t)[0];en,eo=tt.query(b)[0],tt.query(a)[0];best=(0.,[0,0],0.,0.)
  for bad,where,tree,old in ((dn,t,tt,do),(en,b,ta,eo)):
   for k in np.argsort(-bad)[:4000:5]:
    if bad[k]<=best[0]:break
    near=tree.query_ball_point(where[k],25);was=float(old[near].max()) if near else 0.
    if bad[k]-was>best[0]:best=(float(bad[k]-was),where[k].round().tolist(),float(bad[k]),was)
  back=float((ta.query(t)[0]-tb.query(t)[0]).max());out.append((n,kind,p,best,back))
 return out
if __name__=='__main__':
 with T.ProcessPoolExecutor(8) as pool:R=[r for b in pool.map(job,range(len(T.places)),chunksize=8) for r in b]
 Path(T.out).write_text(json.dumps(R));by=collections.defaultdict(list)
 for n,k,p,e,back in R:by[n].append((e,tuple(round(x,1) for x in p.values()),k,back))
 for n,v in sorted(by.items()):
  w=[x for x in v if x[0][0]>3];m=max(v);h=max([x for x in v if x[2]=='master'])
  print(f"{n:10} new worse by >3: {len(w)/len(v)*100:5.1f}% of {len(v)}, worst {m[0][0]:4.1f} ({m[0][3]:.1f} -> {m[0][2]:.1f}) at {m[0][1]} in {m[1]} | masters worst {h[0][0]:4.1f} at {h[0][1]} in {h[1]} | better by up to {max(x[3] for x in v):4.1f}")
