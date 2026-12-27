"""python sort.py SHIPPED.ttf CANDIDATE.ttf CURVES DIRECT OUT.json: who is right where the two differ?

At every master and 60 random places between them, each glyph's furthest spot is held against the
letter drawn directly at that place. CURVES holds the masters' own drawings, DIRECT caches the rest.
A miss goes to whichever side is further from the drawing by more than 1.5 units, else to neither."""
import sys,json,subprocess,collections,importlib.util,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import numpy as np
A,B,cur,direct,out=sys.argv[1:6];here=Path(__file__).resolve().parent
def load(n,argv):
 old=sys.argv;sys.argv=argv;s=importlib.util.spec_from_file_location(n,here/(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);sys.argv=old;return m
M=load('measure',['',A,B,'60','--raw']);C=load('check_master',['','.'])
from fontTools.ttLib import TTFont
oldmap=TTFont(here.parent.parent/'dist/WaltzWork-0.71-VF.ttf').getBestCmap()
def keyname(c,cut,v):return (oldmap[ord(c)] if len(c)==1 else 'OSFraction')+('.beam' if cut=='beam' else '')+('.v'+v if v!='0' else '')
places=[(k,p) for k,p in M.places if 'XBAR' not in p]
def drawing(k,p):
 w,d,r=p['wght'],p['wdth'],p['RNDS']
 return Path(cur)/f'3-{w}-{d}-{r}-0.json' if k=='master' else Path(direct)/f'at-{w:.4f}-{d:.4f}-{r:.4f}.json'
def export(a):
 f=drawing(*a)
 if not f.exists():f.write_bytes(subprocess.run(['node',str(here/'curves.cjs'),*(repr(a[1][k]) for k in ('wght','wdth','RNDS')),'0','3'],check=True,capture_output=True).stdout)
def start():M.start()
def one(a):
 kind,p=a;D={keyname(*k.rsplit('|',2)):g['path'] for k,g in json.loads(drawing(kind,p).read_text()).items()};l=M.norm(p);x,y=M.FA.at(l),M.FB.at(l);rows=[]
 for n in M.names:
  if n not in D or n.startswith('part'):continue
  P=[M.trace(*r) for r in M.FA.rings(n,x)];Q=[M.trace(*r) for r in M.FB.rings(n,y)];(e,s),(g,t)=M.oneway(P,Q),M.oneway(Q,P)
  if max(e,g)<=2:rows.append((n,kind,p,max(e,g),0,0));continue
  T=[M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),f) for q,f in C.drawn(D[n])]
  if not T:continue
  far=lambda q:M.oneway([np.array([q,q])],T)[0];rows.append((n,kind,p,max(e,g),far(s),far(t)))
 return rows
if __name__=='__main__':
 Path(direct).mkdir(exist_ok=True)
 with ThreadPoolExecutor(8) as pool:list(pool.map(export,[a for a in places if a[0]!='master']))
 with ProcessPoolExecutor(8,initializer=start) as pool:rows=[r for z in pool.map(one,places) for r in z]
 by=collections.defaultdict(lambda:dict(ours=[],old=[],even=[],fine=0))
 for n,k,p,e,a,b in rows:
  if e<=2:by[n]['fine']+=1;continue
  by[n]['old' if a>b+1.5 else 'ours' if b>a+1.5 else 'even'].append((round(e,1),k,{q:round(v) for q,v in p.items()},round(a,1),round(b,1)))
 top=lambda v:max(v,key=lambda z:z[0]) if v else (0,)
 group=collections.defaultdict(list)
 for n,v in by.items():
  o,s,q=(top(v[k])[0] for k in ('ours','old','even'));bad=sum(len(v[k]) for k in ('ours','old','even'))
  group['never over 2' if not bad else 'ours, over 5' if o>5 else "0.88's, over 5" if s>5 else 'neither, over 5' if q>5 else 'all under 5'].append((n,o,s,q,bad))
 for g,v in group.items():
  print(f'\n{g}: {len(v)} glyphs')
  if g=='never over 2':continue
  for n,o,s,q,bad in sorted(v,key=lambda z:-max(z[1:4]))[:int(os.environ.get('LINES_EACH',30))]:
   w=top(by[n]['ours' if g[0]=='o' else 'old' if g[0]=='0' else 'even' if g[0]=='n' else max(('ours','old','even'),key=lambda k:top(by[n][k])[0])]);print(f'  {n:16} ours {o:5} old {s:5} neither {q:5}  places {bad:3}  {w[1:]}')
 e=np.array([r[3] for r in rows]);print('\nplaces',len(rows),'over 2:',int((e>2).sum()),{k:sum(len(v[k]) for v in by.values()) for k in ('ours','old','even')},'over 5:',{k:sum(z[0]>5 for v in by.values() for z in v[k]) for k in ('ours','old','even')})
 json.dump({n:{k:v[k] if k=='fine' else sorted(v[k],key=lambda z:-z[0])[:5] for k in v} for n,v in by.items()},open(out,'w'))
