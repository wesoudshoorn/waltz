"""python truth.py CURVES DIRECT OUT.json FONT.ttf...: every font against the letter drawn directly.

sort.py looks only where two fonts disagree. This one also finds places where both are wrong. For each
glyph and place it takes the furthest distance, both ways, between the font and the drawing.
ONLY=Oslash,question limits it to those glyphs; THIN=3 takes every third place. All of it takes minutes.
GRID=1 uses every drawing in DIRECT, made by grid.sh, so nothing between the masters is skipped."""
import sys,os,json,functools,importlib.util
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
cur,direct,out,*fonts=sys.argv[1:];here=Path(__file__).resolve().parent
def load(n,argv):
 old=sys.argv;sys.argv=argv;s=importlib.util.spec_from_file_location(n,here/(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);sys.argv=old;return m
M=load('measure',['',fonts[0],fonts[-1],'60','--raw']);C=load('check_master',['','.'])
from fontTools.ttLib import TTFont
oldmap=TTFont(here.parent.parent/'dist/WaltzWork-0.71-VF.ttf').getBestCmap()
def keyname(c,cut,v):return (oldmap[ord(c)] if len(c)==1 else 'OSFraction')+('.beam' if cut=='beam' else '')+('.v'+v if v!='0' else '')
places=[(k,p) for k,p in M.places if 'XBAR' not in p][::int(os.environ.get('THIN',1))]
if os.environ.get('GRID'):places=[q for q in places if q[0]=='master']+[('between',dict(zip(('wght','wdth','RNDS'),map(float,q.stem.split('-')[1:])))) for q in sorted(Path(direct).glob('at-*.json'))]
@functools.lru_cache(None)
def Face(path):
 # Only the glyphs asked for, with their parts: moving all of them at every place is the slow half.
 F=M.Face(path)
 if os.environ.get('ONLY'):
  keep=set();todo=os.environ['ONLY'].split(',')
  while todo:
   n=todo.pop()
   if n in keep or n not in F.d:continue
   keep.add(n);g=F.g[n];todo+=[c.glyphName for c in g.components] if g.isComposite() else []
  F.d={n:F.d[n] for n in keep}
 return F
def drawing(k,p):
 w,d,r=p['wght'],p['wdth'],p['RNDS']
 return Path(cur)/f'3-{w}-{d}-{r}-0.json' if k=='master' else Path(direct)/f'at-{w:.4f}-{d:.4f}-{r:.4f}.json'
def job(i):
 kind,p=places[i];D=json.loads(drawing(kind,p).read_text());l=M.norm(p);res=[]
 faces=[Face(f) for f in fonts];at=[F.at(l) for F in faces]
 for key,g in D.items():
  n=keyname(*key.rsplit('|',2))
  if os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','):continue
  if not any(q[0]=='a' for c in g['c'] or [] if c for q in c) or any(n not in F.f.getGlyphOrder() for F in faces):continue
  t=[M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),f) for q,f in C.drawn(g['path'])];e=[]
  for F,a in zip(faces,at):
   r=[M.trace(*z) for z in F.rings(n,a)];e.append(max(M.oneway(r,t),M.oneway(t,r)))
  res.append((n,kind,p,e))
 return res
if __name__=='__main__':
 with ProcessPoolExecutor(8) as pool:R=[r for b in pool.map(job,range(len(places)),chunksize=4) for r in b]
 Path(out).write_text(json.dumps(R));P={(n,i):max((x for x in R if x[0]==n),key=lambda x:x[3][i][0]) for n in {r[0] for r in R} for i in range(len(fonts))} if os.environ.get('ONLY') else {};R=[(*r[:3],[x[0] for x in r[3]]) for r in R];names=sorted({r[0] for r in R})
 for kind in ('master','between'):
  for i,f in enumerate(fonts):
   v=np.array([r[3][i] for r in R if r[1]==kind]);w={n:max(r[3][i] for r in R if r[0]==n and r[1]==kind) for n in names}
   print(f"{kind:8}{Path(f).name:16} median {np.median(v):5.2f}  99% {np.percentile(v,99):5.1f}  worst {v.max():5.1f}  places over 5: {(v>5).mean()*100:4.1f}%  glyphs over 5: {sum(x>5 for x in w.values())} of {len(w)}")
 for (n,i),r in sorted(P.items()):
  v=np.array([q[3][i] for q in R if q[0]==n]);print(f"{n:10}{Path(fonts[i]).name[:14]:15} worst {r[3][i][0]:5.1f} at {r[3][i][1]} in {[round(x,1) for x in r[2].values()]}  median {np.median(v):4.2f}  over 5 in {(v>5).mean()*100:4.1f}% of {len(v)}")
