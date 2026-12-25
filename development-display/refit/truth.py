"""python truth.py CURVES DIRECT OUT.json FONT.ttf...: every font against the letter drawn directly.

sort.py looks only where two fonts disagree. This one also finds places where both are wrong. For each
glyph and place it takes the furthest distance, both ways, between the font and the drawing.
ONLY=Oslash,question limits it to those glyphs; THIN=3 takes every third place. All of it takes minutes."""
import sys,os,json,importlib.util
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
def drawing(k,p):
 w,d,r=p['wght'],p['wdth'],p['RNDS']
 return Path(cur)/f'3-{w}-{d}-{r}-0.json' if k=='master' else Path(direct)/f'at-{w:.4f}-{d:.4f}-{r:.4f}.json'
def job(i):
 kind,p=places[i];D=json.loads(drawing(kind,p).read_text());l=M.norm(p);res=[]
 faces=[M.Face(f) for f in fonts];at=[F.at(l) for F in faces]
 for key,g in D.items():
  n=keyname(*key.rsplit('|',2))
  if os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','):continue
  if not any(q[0]=='a' for c in g['c'] or [] if c for q in c) or any(n not in F.f.getGlyphOrder() for F in faces):continue
  t=[M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),f) for q,f in C.drawn(g['path'])];e=[]
  for F,a in zip(faces,at):
   r=[M.trace(*z) for z in F.rings(n,a)];e.append(max(M.oneway(r,t)[0],M.oneway(t,r)[0]))
  res.append((n,kind,p,e))
 return res
if __name__=='__main__':
 with ProcessPoolExecutor(8) as pool:R=[r for b in pool.map(job,range(len(places))) for r in b]
 Path(out).write_text(json.dumps(R));names=sorted({r[0] for r in R})
 for kind in ('master','between'):
  for i,f in enumerate(fonts):
   v=np.array([r[3][i] for r in R if r[1]==kind]);w={n:max(r[3][i] for r in R if r[0]==n and r[1]==kind) for n in names}
   print(f"{kind:8}{Path(f).name:16} median {np.median(v):5.2f}  99% {np.percentile(v,99):5.1f}  worst {v.max():5.1f}  places over 5: {(v>5).mean()*100:4.1f}%  glyphs over 5: {sum(x>5 for x in w.values())} of {len(w)}")
