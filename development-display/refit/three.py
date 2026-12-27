"""Three references: shipped font, candidate, and the drawing evaluated directly at each place.

python three.py shipped.ttf candidate.ttf SCRATCH [places]
Direct drawings come from curves.cjs (its `path` is the generator's own output). Letters only, unslanted.
"""
import sys,json,random,subprocess,collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import numpy as np
here=Path(__file__).resolve().parent;A,B,scratch=sys.argv[1:4];count=int(sys.argv[4]) if len(sys.argv)>4 else 40
import importlib.util
def load(name,argv):
 old=sys.argv;sys.argv=argv;spec=importlib.util.spec_from_file_location(name,here/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);sys.argv=old;return m
M=load('measure',['',A,B]);C=load('check_master',['','.'])
from fontTools.ttLib import TTFont
oldmap=TTFont(here.parent.parent/'dist/WaltzWork-0.71-VF.ttf').getBestCmap()
def keyname(c,cut,v):return (oldmap[ord(c)] if len(c)==1 else 'OSFraction')+('.beam' if cut=='beam' else '')+('.v'+v if v!='0' else '')
wts=[100,200,400,600,800,900,950,1000];mids=[]
for w in wts:
 for d in (80,100,125):mids+=[(w,d,25),(w,d,55)]
for a,b in zip(wts,wts[1:]):mids+=[((a+b)/2,d,r) for d in (80,100,125) for r in (0,50)]
for w in wts:mids+=[(w,d,r) for d in (90,112.5) for r in (0,50)]
random.Random(3).shuffle(mids);mids=mids[:count]
LET=sys.argv[sys.argv.index('--letters')+1].split(',') if '--letters' in sys.argv else None
def export(p):
 f=Path(scratch)/('direct-%g-%g-%g.json'%p);Path(scratch).mkdir(exist_ok=True)
 if f.exists():return f
 f.write_bytes(subprocess.run(['node',str(here/'curves.cjs'),*map(str,p),'0','2'],check=True,capture_output=True).stdout);return f
def start():
 global FA,FB;FA,FB=M.Face(A),M.Face(B)
def one(p):
 f=Path(scratch)/('direct-%g-%g-%g.json'%p);D=json.loads(f.read_text());loc=M.norm(dict(wght=p[0],wdth=p[1],RNDS=p[2]));a,b=FA.at(loc),FB.at(loc);out=[]
 for k,g in D.items():
  c,cut,v=k.rsplit('|',2);n=keyname(c,cut,v)
  if LET and n not in LET:continue
  if not LET and (len(c)!=1 or not (c in 'ABCDEGIJLMNOPQRSTUVWXYZ0123456789ØÇĄĘÅŒ' and c not in 'AEFHIKLMNTVWXYZ147')):continue
  T=[M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),fl) for q,fl in C.drawn(g['path'])]
  P=[M.trace(*r) for r in FA.rings(n,a)];Q=[M.trace(*r) for r in FB.rings(n,b)]
  d=lambda x,y:max(M.oneway(x,y)[0],M.oneway(y,x)[0]);out.append((n,p,d(P,Q),d(P,T),d(Q,T)))
 return out
if __name__=='__main__':
 with ThreadPoolExecutor(8) as pool:list(pool.map(export,mids))
 with ProcessPoolExecutor(8,initializer=start) as pool:rows=[x for r in pool.map(one,mids) for x in r]
 E=np.array([r[2:] for r in rows])
 print('letter-places between masters',len(rows),'(',len(mids),'places )')
 for i,t in enumerate(['curves vs 0.88','0.88 vs direct drawing','curves vs direct drawing']):print(f'  {t:26} median {np.median(E[:,i]):6.2f}  95% {np.percentile(E[:,i],95):6.2f}  worst {E[:,i].max():6.2f}  over 2: {(E[:,i]>2).sum()}')
 far=E[:,0]>2;print('  where curves and 0.88 differ by over 2:',far.sum(),' curves closer to the drawing in',int((E[far,2]<E[far,1]).sum()))
 bad=(E[:,2]>2)&(E[:,1]<=2);print('  only curves miss the drawing by over 2:',int(bad.sum()),'  only 0.88 does:',int(((E[:,1]>2)&(E[:,2]<=2)).sum()))
 if LET:
  for n in LET:
   v=np.array([r[2:] for r in rows if r[0]==n]);print(f'  {n:11} median/99%/worst  curves-0.88',np.round([np.median(v[:,0]),np.percentile(v[:,0],99),v[:,0].max()],2),' 0.88-direct',np.round([np.median(v[:,1]),np.percentile(v[:,1],99),v[:,1].max()],2),' curves-direct',np.round([np.median(v[:,2]),np.percentile(v[:,2],99),v[:,2].max()],2),' over 2:',(v>2).sum(0))
   for x in sorted([r for r in rows if r[0]==n],key=lambda r:-r[2])[:4]:print('      ',x[1],np.round(x[2:],1))
  sys.exit()
 by=collections.defaultdict(list)
 for r in rows:by[r[0]].append(r)
 print('  worst for the curves, relative to 0.88:')
 for n,v in sorted(by.items(),key=lambda x:-max(r[4]-r[3] for r in x[1]))[:16]:w=max(v,key=lambda r:r[4]-r[3]);print(f'   {n:12} {w[1]}  curves/0.88 {w[2]:.1f}  0.88/direct {w[3]:.1f}  curves/direct {w[4]:.1f}')
