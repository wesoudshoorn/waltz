"""Put the arcs from curves.cjs into the variable font and measure the result. Research only.

python assemble.py WORK CURVES OUT.ttf [quads-per-quarter]
WORK is a finished build.py work folder (Unshared.ttf and the drawn masters).
CURVES is scratch for the 96 exports. Straight-only contours keep the points they have.
"""
import sys,json,os,unicodedata,subprocess,itertools,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.optimize import linear_sum_assignment
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import VariationModel
here=Path(__file__).resolve().parent;dist=here.parent.parent/'dist'
work=Path(sys.argv[1]);cur=Path(sys.argv[2]);target=Path(sys.argv[3]);Q=int(sys.argv[4]) if len(sys.argv)>4 else 2
cur.mkdir(parents=True,exist_ok=True)
wts=[400,100,200,600,800,900,950,1000];grid=list(itertools.product(wts,[100,80,125]))
loc=[(w,d,r,lift) for r,lift in [(50,0),(0,0),(60,0),(50,100)] for w,d in grid]
def export(a):
 w,d,r,l=a;p=cur/f'{Q}-{w}-{d}-{r}-{l}.json'
 if not p.exists():
  out=subprocess.run(['node',str(here/'curves.cjs'),str(w),str(d),str(r),str(l),str(Q)],check=True,capture_output=True).stdout
  p.write_bytes(out)
 return json.loads(p.read_text())
with ThreadPoolExecutor(8) as pool:data=list(pool.map(export,loc))
def drawn(a):
 w,d,r,l=a;return json.loads((work/(f'bar-{w}-{d}.json' if l else f'{w}-{d}-{r}.json')).read_text())
old=[drawn(a) for a in loc]
for j in range(24):data[j+72]={**data[j],**data[j+72]};old[j+72]={**old[j],**old[j+72]}
sys.path.insert(0,str(here))
f=TTFont(work/'Unshared.ttf',recalcTimestamp=False);glyf=f['glyf'];gvar=f['gvar'].variations
oldmap=TTFont(dist/'WaltzWork-0.71-VF.ttf').getBestCmap()
def keyname(c,cut,v):return (oldmap[ord(c)] if len(c)==1 else 'OSFraction')+('.beam' if cut=='beam' else '')+('.v'+v if v!='0' else '')
names={keyname(*k.rsplit('|',2)):k for k in data[0]}
jobs=[(n,k,0) for n,k in names.items() if n in glyf.glyphs and glyf[n].numberOfContours>0 and not n.startswith(('K','uni0136')) or n.startswith('K.beam') and glyf[n].numberOfContours>0]
seen=set()
for n,k in names.items():
 if n not in glyf.glyphs:print("not in this font",n);continue
 g=glyf[n]
 if not g.isComposite() or len(g.components)!=2 or not g.components[1].glyphName.startswith('part'):continue
 part=g.components[1].glyphName
 if part in seen or (g.components[1].x,g.components[1].y)!=(0,0):continue
 if any(tuple(t.coordinates[1])!=(0,0) for t in gvar[n]):continue
 seen.add(part);b=g.components[0].glyphName;count=glyf[b].numberOfContours
 if count<0:count=sum(glyf[c.glyphName].numberOfContours for c in glyf[b].components)
 jobs.append((part,k,count))
import outline;outline.loc[:]=loc
from outline import *
stats=collections.Counter()
def norm(w,d,r,l):
 out={'wght':(w-400)/(300 if w<400 else 600),'wdth':(d-100)/(20 if d<100 else 25),'RNDS':(r-50)/(50 if r<50 else 10),'XBAR':l/100}
 return {k:v for k,v in out.items() if v}
model=VariationModel([norm(*a) for a in loc],axisOrder=['wght','wdth','RNDS','HAND','XBAR','slnt'])
# The font stores region bounds in 1/16384ths. Reuse its own values for the same region.
from fontTools.misc.fixedTools import floatToFixedToFloat as fixed
def region(a):return tuple(sorted((k,tuple(round(z,3) for z in v)) for k,v in a.items()))
stored={region(t.axes):t.axes for tvs in gvar.values() for t in tvs}
axes=[stored.get(region(s),{k:tuple(fixed(z,14) for z in v) for k,v in s.items()}) for s in model.supports]
def deltas(X):return model.getDeltas([x.astype(float) for x in X],round=np.rint)
# ONLY=B,eight swaps those glyphs and leaves the rest of the font as it was.
if os.environ.get('ONLY'):jobs=[j for j in jobs if j[0] in os.environ['ONLY'].split(',')]
report={};ready=[];todo={}
for name,key,skip in jobs:
 entry=[d[key]['c'] for d in data];before=len(glyf[name].coordinates)
 if name in SPECIAL:report[name]=(before,before,'special');continue
 if any(e is None for e in entry):report[name]=(before,before,'untracked');continue
 rings=[[[(q[0],frozenset(q[1]),np.array(q[2],float),None if q[3] is None else np.array(q[3],float)) for q in r] for r in e][skip:] for e in entry]
 if not any(q[0]=='a' for m in rings for r in m for q in r):report[name]=(before,before,'straight');continue
 pts=[[np.concatenate([q[2] for q in r]) for r in m] for m in rings]
 infos=[np.array([ring_info(p) for p in m]) for m in pts]
 topo=[tuple(sorted(i[:,0])) for i in infos]
 if len(set(topo))>1:report[name]=(before,before,'contours differ at '+str(sum(t!=topo[0] for t in topo))+' masters');continue
 for i in range(1,96):
  known=[[frozenset().union(*(q[1] for q in r))-{'?'} for r in rings[k]] for k in (0,i)]
  _,o=linear_sum_assignment(np.linalg.norm(infos[0][:,None]-infos[i][None],axis=2)+np.array([[2*(not a&b) for b in known[1]] for a in known[0]]));rings[i]=[rings[i][j] for j in o]
 marks=[]
 for k,ms in enumerate(zip(*rings)):
  # As in build.py: a contour without arcs stays as WORK has it.
  if not any(q[0]=='a' for m in ms for q in m):marks.append(-k-1);continue
  h=stamp(ms);todo.setdefault(h,list(ms));marks.append(h)
 ready.append((name,before,marks))
# Accented letters repeat their base letter's contours: solve each distinct one once, on all cores.
import multiprocessing
with multiprocessing.get_context('fork').Pool(8) as pool:solved=dict(zip(todo,pool.map(attempt,todo.values(),chunksize=2)))
stats['distinct contours']=len(solved);stats['every edge present at all 96']=sum(not isinstance(v,str) and v[2] for v in solved.values())
from fontTools.varLib.models import supportScalar
def kept(name,k):
 g=glyf[name];a=g.endPtsOfContours[k-1]+1 if k else 0;b=g.endPtsOfContours[k]+1;base=np.array(g.coordinates,float)[a:b]
 at=[base+sum((supportScalar(norm(*m),t.axes)*np.array(t.coordinates[a:b],float) for t in gvar[name]),np.zeros_like(base)) for m in loc]
 return np.rint(at).astype(int),np.array([z&1 for z in g.flags[a:b]],np.uint8),True
for name,before,marks in ready:
 done=[solved[h] if h in solved else kept(name,-h-1) for h in marks]
 if any(isinstance(d,str) for d in done):report[name]=(before,before,next(d for d in done if isinstance(d,str)));continue
 X=np.concatenate([d[0] for d in done],1);fl=np.concatenate([d[1] for d in done]);ends=np.cumsum([len(d[1]) for d in done])-1
 out=deltas(X);phantom={region(t.axes):t.coordinates[-4:] for t in gvar[name]}
 g=Glyph();g.numberOfContours=len(ends);g.endPtsOfContours=ends.tolist();g.flags=bytearray(int(z) for z in fl)
 g.coordinates=GlyphCoordinates([tuple(map(int,p)) for p in out[0]]);g.program=Program();g.program.fromBytecode(b'')
 tv=[]
 for sup,dl in zip(axes[1:],out[1:]):
  ph=phantom.pop(region(sup),[(0,0)]*4);co=[tuple(map(int,p)) for p in dl]+[tuple(p) for p in ph]
  if not any(x or y for x,y in co):continue
  tv.append(TupleVariation(dict(sup),co))
  if 'XBAR' in sup:tv.append(TupleVariation({**sup,'XBAR':(-1,-1,0)},[(-x,-y) for x,y in co]))
 left=[k for k,v in phantom.items() if any(x or y for x,y in v) and dict(k).get('XBAR')!=(-1,-1,0) ]
 assert not left,(name,left[:2])
 glyf[name]=g;gvar[name]=tv;report[name]=(before,len(fl),'curved' if all(d[2] for d in done) else 'curved, some edges vanish')
broken=[(n,r[2]) for n,r in report.items() if r[2] not in ('straight','later','special') and not r[2].startswith('curved')]
if broken:sys.exit('cannot put on one schedule: '+repr(broken))
f.save(target)
c=collections.Counter(r[2] for r in report.values());print('kept as polygons:',[(n,r[2]) for n,r in report.items() if r[2] not in ('straight',) and not r[2].startswith('curved')]);print('glyphs',dict(c));print('contours',dict(stats))
print('points in refitted glyphs',sum(r[0] for r in report.values() if r[2].startswith('curved')),'->',sum(r[1] for r in report.values() if r[2].startswith('curved')))
print('points in all drawn glyphs',sum(len(glyf[n].coordinates) for n in glyf.glyphs if glyf[n].numberOfContours>0))
for n in ['O','B','S','A','W','V','Q','two','eight','D','C','G','Eogonek']:
 if n in report:print(n,report[n])
print('points still polygonal:',sum(r[0] for r in report.values() if r[2] in ('later','special')))
if not os.environ.get('ONLY'):(cur/f'report-{Q}.json').write_text(json.dumps(report))
