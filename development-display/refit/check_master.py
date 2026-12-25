"""Arcs from curves.cjs against the facets the generator drew, one master at a time, before any matching.

python check_master.py CURVES [quads-per-quarter] [limit]      distances in font units
"""
import sys,json,collections,re
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import importlib.util
spec=importlib.util.spec_from_file_location('m',Path(__file__).with_name('measure.py'));src=Path(__file__).with_name('measure.py').read_text()
cur=Path(sys.argv[1]);Q=sys.argv[2] if len(sys.argv)>2 else '2';limit=float(sys.argv[3]) if len(sys.argv)>3 else 2
from scipy.spatial import cKDTree
scope={'np':np,'cKDTree':cKDTree};exec(src[src.index('def trace('):src.index('def one(')],scope);trace,oneway=scope['trace'],scope['oneway']
def drawn(path):
 out=[]
 for s in filter(None,re.split(r'\s*Z\s*',path.strip())):
  p=[];f=[]
  for q in filter(None,re.split('[ML]',s)):
   v=np.array(re.split('[ Q]+',q.strip()),float).reshape(-1,2);p+=list(v*10);f+=[1,0,1] if len(v)==3 else [1]
  out.append((np.array(p),f))
 return out
def rebuilt(r):
 p=[];f=[]
 for kind,_,q,joint in r:
  p+=q;f+=[1]+[0]*(len(q)-2)+[1]
  if joint:p+=joint;f+=[1,0,1]
 return np.array(p)*10,f
def job(path):
 out=[];known={}
 for k,g in json.loads(path.read_text()).items():
  if g['c'] is None or re.search('[CHV]',g['path']):continue
  best=(0.,None)
  # Contours pair one to one, and many letters share one: measure each once.
  for s,r in zip(filter(None,re.split(r'\s*Z\s*',g['path'].strip())),g['c']):
   if all(e[0]!='a' for e in r):continue
   if s not in known:
    P=[trace(*q) for q in drawn(s)];C=[trace(*rebuilt(r))]
    known[s]=max(oneway(P,C),oneway(C,P))
   best=max(best,known[s],key=lambda x:x[0])
  out.append((k,path.stem,*best))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(8) as pool:rows=[x for r in pool.map(job,sorted(cur.glob(f'{Q}-*-*-*-0.json'))) for x in r]
 e=np.array([r[2] for r in rows]);print('drawings',len(e),'median %.2f  99%% %.2f  worst %.2f'%(np.median(e),np.percentile(e,99),e.max()),'over limit',int((e>limit).sum()))
 if len(sys.argv)>4:rows=[r for r in rows if r[0][0].isalnum() and r[0][0] not in 'Ⓚ₴' and not '①'<=r[0][0]<='⓿'];print('letters and digits only: over limit',sum(r[2]>limit for r in rows),'of',len(rows))
 by=collections.defaultdict(list)
 for r in rows:
  if r[2]>limit:by[r[0]].append(r)
 for k,v in sorted(by.items(),key=lambda x:-max(r[2] for r in x[1]))[:40]:w=max(v,key=lambda r:r[2]);print(f'  {k:16} at {len(v):2} masters, worst {w[2]:.1f} in {w[1]} at {w[3]}')
