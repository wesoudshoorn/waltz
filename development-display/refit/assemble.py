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
 g=glyf[n]
 if not g.isComposite() or len(g.components)!=2 or not g.components[1].glyphName.startswith('part'):continue
 part=g.components[1].glyphName
 if part in seen or (g.components[1].x,g.components[1].y)!=(0,0):continue
 if any(tuple(t.coordinates[1])!=(0,0) for t in gvar[n]):continue
 seen.add(part);b=g.components[0].glyphName;count=glyf[b].numberOfContours
 if count<0:count=sum(glyf[c.glyphName].numberOfContours for c in glyf[b].components)
 jobs.append((part,k,count))
def area(p):q=np.roll(p,-1,0);return ((p[:,0]-q[:,0])*(p[:,1]+q[:,1])).sum()/2
def ring_info(p):lo,hi=p.min(0),p.max(0);a=area(p);return [np.sign(a)*3,*(lo+hi)/200,*(hi-lo)/100,abs(a)**.5/100]
class Misfit(Exception):pass
def fits(a,b):
 """Can these two edges be the same edge of the design? Cost, or None."""
 if a[0]!=b[0]:return None
 away=float(np.hypot(*(a[2]-b[2])))
 if a[1]&b[1]:return (0 if a[1]!={'?'} else .25*(1-float(a[3]@b[3])))+.05*away
 return .55+away if a[0]=='l' and ('?' in a[1] or '?' in b[1]) and a[3]@b[3]>.8 else None
GAP=.35
def align(ref,seq):
 """Match by name, in order round the contour. Pairs (ref index or None, seq index or None)."""
 n,m=len(ref),len(seq);C=[[fits(a,b) for b in seq] for a in ref]
 pick=[(C[i][j],i,j) for i in range(n) for j in range(m) if C[i][j] is not None and '?' not in ref[i][1] and sum(C[k][j] is not None for k in range(n))==1 and sum(z is not None for z in C[i])==1]
 starts=[min(pick)[1:]] if pick else [(0,j) for j in range(m)]+[(1%n,j) for j in range(m)]
 best=None
 for b,s in starts:
  D=[[(i+j)*GAP if not i or not j else 0. for j in range(m+1)] for i in range(n+1)]
  for i in range(n):
   c=C[(i+b)%n];u=D[i];v=D[i+1]
   for j in range(m):
    z=c[(j+s)%m];v[j+1]=min(u[j]+z if z is not None else 1e9,u[j+1]+GAP,v[j]+GAP)
  if best is None or D[n][m]<best[0]-1e-9:best=(D[n][m],b,s,D)
 cost,b,s,D=best;i,j=n,m;out=[]
 while i or j:
  z=C[(i-1+b)%n][(j-1+s)%m] if i and j else None
  if z is not None and abs(D[i][j]-D[i-1][j-1]-z)<1e-9:i-=1;j-=1;out.append(((i+b)%n,(j+s)%m))
  elif i and abs(D[i][j]-D[i-1][j]-GAP)<1e-9:i-=1;out.append(((i+b)%n,None))
  else:j-=1;out.append((None,(j+s)%m))
 out=out[::-1];k=next(x for x,(i,_) in enumerate(out) if i==0);return out[k:]+out[:k]
def split(p,k):
 """The same quadratic in k equal pieces: start, k controls, end. Exact."""
 a,c,z=p
 return np.array([a]+[(1-j/k)*((1-(j+1)/k)*a+(j+1)/k*c)+j/k*((1-(j+1)/k)*c+(j+1)/k*z) for j in range(k)]+[z])
stats=collections.Counter()
def kin(a,b):return a[0]==b[0]=='l' and bool((a[1]&b[1])-{'?'})
def host_arc(ref,a,b,gone):
 """The vanished arc a corner stands in for: the one that joins these same two edges elsewhere."""
 n=len(ref);best=[]
 for k in gone:
  if ref[k][0]!='a':continue
  p,q=(k-1)%n,(k+1)%n;best.append(-((p==a or kin(ref[p],ref[a]) or p in gone and ref[p][0]=='a')+(q==b or kin(ref[q],ref[b]) or q in gone and ref[q][0]=='a')))
 arcs=[k for k in gone if ref[k][0]=='a']
 if not arcs or min(best)==0:return None
 good=[k for k,s in zip(arcs,best) if s==min(best)];return good[len(good)//2]
def islands(ref,ms,slots):
 """One straight edge at some masters is two at others, where something pokes through it or cuts it.
 Cut it there at every master, so what vanishes does so in place and not at a corner."""
 n=len(ref)
 for k in range(n):
  for way in (1,-1):
   for j,(m,slot) in enumerate(zip(ms,slots)):
    if slot[k] is not None:continue
    p=(k-way)%n
    while p!=k and slot[p] is None:p=(p-way)%n
    if p==k or (k-p)*way%n<2 or not kin(ref[p],ref[k]):continue
    x,y=(p,k) if way==1 else (k,p)
    seen=[i for i in range(len(ms)) if slots[i][x] is not None and slots[i][y] is not None]
    if not seen:continue
    i=min(seen,key=lambda i:((loc[i][0]-loc[j][0])/6)**2+(loc[i][1]-loc[j][1])**2+(loc[i][2]-loc[j][2])**2/4+(1e4 if loc[i][3]!=loc[j][3] else 0))
    A,B=ms[i][slots[i][x]][2],ms[i][slots[i][y]][2];s,e=A[0],B[-1];d=e-s;gap=[ref[z%n][0] for z in range(x+1,x+1+(y-x-1)%n)]
    # A curve that ends against a straight shrinks towards that straight. Anything else closes in its middle.
    at=B[0] if gap[0]=='a' and gap[-1]=='l' else A[-1] if gap[0]=='l' and gap[-1]=='a' else (A[-1]+B[0])/2
    f=float(np.clip((at-s)@d/(d@d or 1),.02,.98))
    q=m[slot[p]];run=q[2][-1]-q[2][0]
    # Same weight and width: the spot itself. Otherwise the same share of the edge.
    if loc[i][:2]==loc[j][:2]:f=float(np.clip((at-q[2][0])@run/(run@run or 1),.02,.98))
    P=q[2][0]+f*run;first=(q[0],q[1],np.array([q[2][0],P]),None);second=(q[0],q[1],np.array([P,q[2][-1]]),q[3])
    m[slot[p]]=first if way==1 else second;m.append(second if way==1 else first);slot[k]=len(m)-1
def contour(ms):
 """One contour at 96 masters on one schedule: every arc and every straight keeps its slot, even at no length."""
 seqs=[]
 for m in ms:
  P=np.concatenate([q[2] for q in m]);lo,hi=P.min(0),P.max(0);s=np.maximum(hi-lo,1);S=[]
  for k,n,p,_ in m:d=p[-1]-p[0];S.append((k,n,(p.mean(0)-lo)/s,d/(np.hypot(*d) or 1)))
  seqs.append(S)
 first=max(range(len(ms)),key=lambda i:(len(seqs[i]),-i));ref=list(seqs[first])
 for q in seqs:
  new=[]
  for i,j in align(ref,q):new.append(q[j] if i is None else ref[i] if j is None else (ref[i][0],ref[i][1]|q[j][1] if '?' not in ref[i][1]|q[j][1] else ref[i][1],*ref[i][2:]))
  ref=new
 if os.environ.get('SHOW'):print('order',[('/'.join(sorted(r[1])) if r[0]=='a' else ','.join(sorted(r[1]))) for r in ref],'from master',loc[first],flush=True)
 n=len(ref);size=[2]*n;slots=[];same=True
 for m,q in zip(ms,seqs):
  pairs=align(ref,q)
  if any(i is None for i,_ in pairs):raise Misfit('no common order')
  slot=[j for _,j in pairs];slots.append(slot);same&=None not in slot
  for i,j in enumerate(slot):
   if j is not None and ref[i][0]=='a':size[i]=max(size[i],len(m[j][2]))
 ms=[list(m) for m in ms];islands(ref,ms,slots)
 if os.environ.get('SHOW'):
  rows={}
  for i,slot in enumerate(slots):rows.setdefault(' '.join('.' if j is None else ('=' if np.abs(ms[i][j][2][0]-ms[i][j][2][-1]).max()<1e-6 else 'x')+('J' if ms[i][j][3] is not None else '') for j in slot),[]).append(loc[i][:3])
  print('\n'.join('   %-60s %2d %s'%(k,len(v),v[:5]) for k,v in rows.items()),flush=True)
 # A corner between neighbours needs its own slot. One that swallowed an arc lives in that arc's slot.
 cut=[False]*n;late=[]
 for m,slot in zip(ms,slots):
  have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   if m[slot[a]][3] is None:continue
   gone=[k%n for k in range(a+1,b)]
   if not gone:cut[a]=True
   elif host_arc(ref,a,b%n,gone) is None:late.append([k%n for k in range(a,b)])
 for ks in late:
  if not any(cut[k] for k in ks):cut[ks[len(ks)//2]]=True
 rows=[]
 for m,slot in zip(ms,slots):
  body=[None]*n;joint=[None]*n;have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   e=m[slot[a]];f=m[slot[b%n]];body[a]=e[2];J=e[3];gone=[k%n for k in range(a+1,b)];here=[k%n for k in range(a,b)]
   pre,post=(J[0],J[2]) if J is not None else (e[2][-1],f[2][0]);host=None;arc=host_arc(ref,a,b%n,gone)
   if J is not None:host=('arc',arc) if arc is not None else ('cut',next(k for k in here if cut[k]))
   # A corner that is two corners elsewhere, with a short edge between them, is shared by both.
   cuts=[k for k in here if cut[k]];mid=None
   if host and host[0]=='cut' and gone and len(cuts)>1:h=split(J,2);mid=(h[1]+h[2])/2
   at=pre
   for k in here:
    if k!=a%n:
     if host==('arc',k):body[k]=split(J,size[k]-2);at=post
     else:body[k]=np.repeat(at[None],size[k],0)
    if cut[k]:
     if mid is not None and k==cuts[0]:joint[k]=np.array([J[0],h[1],mid]);at=mid
     elif mid is not None and k==cuts[-1]:joint[k]=np.array([mid,h[2],J[2]]);at=post
     elif mid is None and host==('cut',k):joint[k]=J;at=post
     else:joint[k]=np.repeat(at[None],3,0)
  rows.append(np.concatenate([z for k in range(n) for z in ([body[k]]+([joint[k]] if cut[k] else []))]))
 flags=np.concatenate([[1]+[0]*(size[k]-2)+[1]+([1,0,1] if cut[k] else []) for k in range(n)])
 X=np.array(rows);X=np.stack([X[:,:,0]*10+57,1000-X[:,:,1]*10],2);X=np.rint(X).astype(int)
 # Two on-curve points that share a place at every master are one point. So is a corner never rounded.
 changed=True
 while changed:
  changed=False;N=len(flags)
  for i in range(N):
   a,b=i-1,(i+1)%N
   if flags[i] and flags[a] and np.abs(X[:,i]-X[:,a]).max()<=1:X=np.delete(X,i,1);flags=np.delete(flags,i);changed=True;break
   if not flags[i] and flags[a] and flags[b] and N>3 and np.abs(X[:,a]-X[:,b]).max()<=1:
    drop=[i,b];X=np.delete(X,drop,1);flags=np.delete(flags,drop);changed=True;break
 # Rounding must not leave a loop: a corner whose ends share a place is a point.
 N=len(flags)
 for i in range(N):
  if not flags[i] and flags[i-1] and flags[(i+1)%N]:z=(X[:,i-1]==X[:,(i+1)%N]).all(1);X[z,i]=X[z,i-1]
 # Start at the lowest, then leftmost on-curve point of the default, so repeated shapes stay identical.
 on=[i for i in range(N) if flags[i]];s=min(on,key=lambda i:(X[0,i,1],X[0,i,0]))
 return np.roll(X,-s,1),np.roll(flags,-s),same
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
def attempt(ms):
 try:return contour(ms)
 except Misfit as e:return str(e)
 except Exception as e:return 'failed: '+repr(e)[:90]
# Contours appear and disappear between masters. Owned by a separate piece of work; left as they were.
SPECIAL={'uni2473','OSFraction','uni246B','uni246E','uni2470','uni22EE','dollar','percent','uni246D','twothirds'}
# ONLY=B,eight swaps those glyphs and leaves the rest of the font as it was.
if os.environ.get('ONLY'):jobs=[j for j in jobs if j[0] in os.environ['ONLY'].split(',')]
report={};ready=[];todo={}
def stamp(ms):return hash(tuple(tuple((q[0],q[2].tobytes()) for q in m) for m in ms))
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
 for ms in zip(*rings):h=stamp(ms);todo.setdefault(h,list(ms));marks.append(h)
 ready.append((name,before,marks))
# Accented letters repeat their base letter's contours: solve each distinct one once, on all cores.
import multiprocessing
with multiprocessing.get_context('fork').Pool(8) as pool:solved=dict(zip(todo,pool.map(attempt,todo.values(),chunksize=2)))
stats['distinct contours']=len(solved);stats['every edge present at all 96']=sum(not isinstance(v,str) and v[2] for v in solved.values())
for name,before,marks in ready:
 done=[solved[h] for h in marks]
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
