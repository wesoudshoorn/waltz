"""Letters with arcs, written from the drawing's own curves instead of matched polygons.

curves.cjs names every edge of every letter at one master. redraw() puts the 96 masters of each
contour on one schedule by those names, and returns the same tables build_paths() does in build.py.
Straight letters, and the few symbols listed in SPECIAL, stay with build_paths()."""
import os,json,math,subprocess,collections,multiprocessing
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.optimize import linear_sum_assignment
here=Path(__file__).resolve().parent
QUADS=3 # quadratics per quarter turn
WIDE=float(os.environ.get('WIDE',2)) # in the drawing's units, ten font units each
# Contours appear and disappear between masters. Owned by a separate piece of work.
SPECIAL={'uni2473','OSFraction','uni246B','uni246E','uni2470','uni22EE','dollar','percent','uni246D','twothirds'}
loc=[]
# Plain arithmetic: matrix products and hypot may round differently from machine to machine.
def dot(a,b):return float(a[0])*float(b[0])+float(a[1])*float(b[1])
def size2(v):return dot(v,v)**.5
def area(p):q=np.roll(p,-1,0);return ((p[:,0]-q[:,0])*(p[:,1]+q[:,1])).sum()/2
def ring_info(p):lo,hi=p.min(0),p.max(0);a=area(p);return [np.sign(a)*3,*(lo+hi)/200,*(hi-lo)/100,abs(a)**.5/100]
class Misfit(Exception):pass
def fits(a,b):
 """Can these two edges be the same edge of the design? Cost, or None."""
 if a[0]!=b[0]:return None
 away=size2(a[2]-b[2])
 if a[1]&b[1]:return (0 if a[1]!={'?'} else .25*(1-dot(a[3],b[3])))+.05*away
 return .55+away if a[0]=='l' and ('?' in a[1] or '?' in b[1]) and dot(a[3],b[3])>.8 else None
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
def hosts(ref,ms,slots):
 """The vanished arc that each corner stands in for. Where two would do as well, the one most masters choose:
 with one at one roundness and its neighbour at the next, the corner of beam Ų came out as two steps between."""
 n=len(ref);runs=[]
 for j,(m,slot) in enumerate(zip(ms,slots)):
  have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   if m[slot[a]][3] is None:continue
   gone=[k%n for k in range(a+1,b)];runs.append((j,a,gone,host_arc(ref,a,b%n,gone)))
 count=collections.Counter(k for *_,k in runs if k is not None);out={}
 for j,a,gone,k in runs:
  if k is not None:k=max((q for q in gone if ref[q][0]=='a'),key=lambda q:(count[q],q==k,-q))
  out[j,a]=k
 return out
def heading(p):
 """Cosine of the angle a piece of outline turns through."""
 d,e=p[1]-p[0],p[-1]-p[-2];return dot(d,e)/(size2(d)*size2(e) or 1)
def runs(J,e):
 """Where along a corner's quadratic it runs in direction e, from 0 to 1."""
 u,v=J[1]-J[0],J[2]-J[1];x,y=float(u[0])*float(e[1])-float(u[1])*float(e[0]),float(v[0])*float(e[1])-float(v[1])*float(e[0])
 return min(max(x/(x-y),0.),1.) if x!=y else .5
def share(J,t):
 """Cut a corner's quadratic at t. Two quadratics, the same line."""
 u,v=J[1]-J[0],J[2]-J[1]
 a,b=J[0]+t*u,J[1]+t*v;m=a+t*(b-a);return np.array([J[0],a,m]),np.array([m,b,J[2]])
def near(j,seen):
 """The master most like j among those listed."""
 return min(seen,key=lambda i:((loc[i][0]-loc[j][0])/6)**2+(loc[i][1]-loc[j][1])**2+(loc[i][2]-loc[j][2])**2/4+(1e4 if loc[i][3]!=loc[j][3] else 0))
def beside(ms,slots,j,k):
 """Where the vanished arc k was last seen, did a corner beside it turn more than the arc did? Then
 the rounding belongs to that corner, before (-1) or after (1) the arc, and not to the arc alone.
 Also gives the direction the outline had between the two, for either answer."""
 n=len(slots[j]);i=near(j,[i for i in range(len(ms)) if slots[i][k] is not None])
 p=(k-1)%n
 while slots[i][p] is None:p=(p-1)%n
 best=heading(ms[i][slots[i][k]][2]);side=0
 for q,way in ((p,-1),(k,1)):
  J=ms[i][slots[i][q]][3]
  if J is not None and heading(J)<best-1e-6:best=heading(J);side=way
 arc=ms[i][slots[i][k]][2];return side,{1:arc[-1]-arc[-2],-1:arc[1]-arc[0],0:arc[1]-arc[0]}
def between():
 """Places in and between the plain masters: for each, eight masters and their weights."""
 at={a[:3]:i for i,a in enumerate(loc) if not a[3]};axes=[sorted({a[z] for a in at}) for z in range(3)];out={}
 for lo in [(x,y,z) for x in range(len(axes[0])-1) for y in range(len(axes[1])-1) for z in range(len(axes[2])-1)]:
  for f in [(x,y,z) for x in (0,.25,.5,.75,1) for y in (0,.5,1) for z in (0,.5,1)]:
   here=tuple(axes[z][lo[z]]*(1-f[z])+axes[z][lo[z]+1]*f[z] for z in range(3));c=[(x,y,z) for x in (0,1) for y in (0,1) for z in (0,1)]
   out.setdefault(here,([at[tuple(axes[z][lo[z]+q[z]] for z in range(3))] for q in c],[math.prod(f[z] if q[z] else 1-f[z] for z in range(3)) for q in c]))
 return np.array([v[0] for v in out.values()]),np.array([v[1] for v in out.values()],float)
STEPS=32
def places(ends,corners,pieces,side,start):
 """Where each master cuts the corner it shares between a vanished arc and that arc's neighbour, so that the two
 pieces meet smoothly at the masters and between them. ends: {master: the four handles at the two ends of the arc,
 where it is drawn}. corners: {master: the corner, where it is not}. One place for all did for two masters without the arc, but
 left a step towards a master with it; a place per master did the reverse. So they are chosen together."""
 I,W=between();count=len(loc);H=np.zeros((count,4,2));none=np.zeros(2)
 for j,v in ends.items():H[j]=v
 def handles(J,t):
  one,two=share(J,t)
  if side>0:return none,(one[1]-one[0])/pieces,(one[2]-one[1])/pieces,two[1]-two[0]
  return one[2]-one[1],(two[1]-two[0])/pieces,(two[2]-two[1])/pieces,none
 todo=[j for j in corners if not loc[j][3]];table={j:np.array([handles(corners[j],q/STEPS) for q in range(STEPS+1)]) for j in todo}
 touch={j:np.nonzero((I==j).any(1))[0] for j in todo}
 def cost(H,rows):
  # Written out: sums inside a library may round differently from machine to machine.
  i,w=I[rows],W[rows];m=np.zeros((len(rows),4,2))
  for c in range(8):m=m+w[:,c,None,None]*H[i[:,c]]
  a,b=m[:,(0,2)].reshape(-1,2),m[:,(1,3)].reshape(-1,2);x=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);big=np.maximum(np.sqrt(a[:,0]*a[:,0]+a[:,1]*a[:,1]),np.sqrt(b[:,0]*b[:,0]+b[:,1]*b[:,1]))
  z=x/np.maximum(big,1e-9);return math.fsum((z*z).tolist())
 best=None;every=np.arange(len(I))
 for first in start:
  at={j:min(max(round(first[j]*STEPS),0),STEPS) for j in todo}
  for j in todo:H[j]=table[j][at[j]]
  for _ in range(12):
   moved=False
   for j in todo:
    rows=touch[j];was=at[j];low=None
    for q in [was]+[q for q in range(STEPS+1) if q!=was]:
     H[j]=table[j][q];z=cost(H,rows)
     if low is None or z<low[0]-1e-9:low=(z,q)
    at[j]=low[1];H[j]=table[j][at[j]];moved|=at[j]!=was
   if not moved:break
  z=cost(H,every)
  if best is None or z<best[0]-1e-9:best=(z,dict(at))
 return best[0],{j:q/STEPS for j,q in best[1].items()}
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
    gap=[ref[z%n][0] for z in range(x+1,x+1+(y-x-1)%n)];before,after=gap[0]=='l' and gap[-1]=='a',gap[0]=='a' and gap[-1]=='l'
    # Only the edge that the spot is read from has to be there, beside something of the gap. Asking for both
    # sent the notch of a square Œ to the place it has at another width.
    seen=[i for i in range(len(ms)) if (after or slots[i][x] is not None) and (before or slots[i][y] is not None) and (not (before or after) or any(slots[i][z%n] is not None for z in range(x+1,x+1+(y-x-1)%n)))]
    if not seen:continue
    i=near(j,seen)
    A,B=[ms[i][slots[i][z]][2] if slots[i][z] is not None else None for z in (x,y)]
    if A is None or B is None: # the whole edge, from the one side that is there
     if loc[i][:2]!=loc[j][:2]:
      both=[z for z in seen if slots[z][x] is not None and slots[z][y] is not None]
      if not both:continue
      i=near(j,both);A,B=ms[i][slots[i][x]][2],ms[i][slots[i][y]][2]
    s,e=(A if A is not None else B)[0],(B if B is not None else A)[-1];d=e-s
    # A curve that ends against a straight shrinks towards that straight. Anything else closes in its middle.
    at=B[0] if after else A[-1] if before else (A[-1]+B[0])/2
    f=min(max(dot(at-s,d)/(dot(d,d) or 1),.02),.98)
    q=m[slot[p]];run=q[2][-1]-q[2][0]
    # Same weight and width: the spot itself. Otherwise the same share of the edge.
    if loc[i][:2]==loc[j][:2]:f=min(max(dot(at-q[2][0],run)/(dot(run,run) or 1),.02),.98)
    P=q[2][0]+f*run;first=(q[0],q[1],np.array([q[2][0],P]),None);second=(q[0],q[1],np.array([P,q[2][-1]]),q[3])
    m[slot[p]]=first if way==1 else second;m.append(second if way==1 else first);slot[k]=len(m)-1
def beyond():
 """For every master, the masters it shares a stretch of the axes with."""
 rank=[{v:i for i,v in enumerate(sorted({a[z] for a in loc}))} for z in range(3)]
 return [[i for i,b in enumerate(loc) if all(abs(rank[z][a[z]]-rank[z][b[z]])<2 for z in range(3))] for a in loc]
def slopes(ref,ms,slots):
 """A short slope beside a straight side vanishes by lying down on that side, not by shrinking to a point.
 Nothing moves at the master itself. Shrunk to a point, the leg of Ą got a nick where it meets the tail."""
 n=len(ref);seen=[[slot[k] is not None for k in range(n)] for slot in slots];beside=beyond()
 for k in range(n):
  if ref[k][0]!='l' or '?' not in ref[k][1]:continue
  for j,(m,slot) in enumerate(zip(ms,slots)):
   if slot[k] is not None:continue
   # Only next to a master that draws it. Further off, and across an arc drawn next door, it put a dent in thin Ą.
   at=[i for i in beside[j] if seen[i][k]]
   if not at:continue
   p,q=(k-1)%n,(k+1)%n
   while slot[p] is None:p=(p-1)%n
   while slot[q] is None:q=(q+1)%n
   # Only against a straight that is drawn at the nearest master too, and has the slope as its neighbour there.
   i=near(j,at);S=ms[i][slots[i][k]][2];run=S[-1]-S[0];best=None
   for z,way in ((p,-1),(q,1)):
    if ref[z][0]!='l' or '?' in ref[z][1] or not seen[i][z] or not seen[j][z]:continue
    if any(ref[(k+way*x)%n][0]=='a' and any(seen[b][(k+way*x)%n] for b in beside[j]) for x in range(1,(z-k)*way%n)):continue
    e=m[slot[z]][2];d=e[-1]-e[0];c=dot(d,run)/(size2(d)*size2(run) or 1)
    if c>.8 and size2(d)>2*size2(run) and (best is None or c>best[0]):best=(c,z,way)
   if best is None:continue
   _,z,way=best;e=m[slot[z]];d=e[2][-1]-e[2][0];f=size2(run)/size2(d)
   if way>0:P=e[2][0]+f*d;m.append(('l',ref[k][1],np.array([e[2][0],P]),None));m[slot[z]]=(e[0],e[1],np.array([P,e[2][-1]]),e[3])
   else:P=e[2][-1]-f*d;m.append(('l',ref[k][1],np.array([P,e[2][-1]]),e[3]));m[slot[z]]=(e[0],e[1],np.array([e[2][0],P]),None)
   slot[k]=len(m)-1
def contour(ms):
 """One contour at 96 masters on one schedule: every arc and every straight keeps its slot, even at no length."""
 seqs=[]
 for m in ms:
  P=np.concatenate([q[2] for q in m]);lo,hi=P.min(0),P.max(0);s=np.maximum(hi-lo,1);S=[]
  for k,n,p,_ in m:d=p[-1]-p[0];S.append((k,n,(p.mean(0)-lo)/s,d/(size2(d) or 1)))
  seqs.append(S)
 # Most letters do not change with the crossbar. Their crossbar masters must then be the very same points as
 # the plain ones: solved on their own they once borrowed from other neighbours, and broke beam Ø and Ǿ.
 def alike(a,b):return len(a)==len(b) and all(p[0]==q[0] and p[1]==q[1] and np.array_equal(p[2],q[2]) and (p[3] is None)==(q[3] is None) and (p[3] is None or np.array_equal(p[3],q[3])) for p,q in zip(a,b))
 plain={a[:3]:i for i,a in enumerate(loc) if not a[3]};twin=[plain[a[:3]] if a[3] and alike(ms[i],ms[plain[a[:3]]]) else i for i,a in enumerate(loc)]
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
 ms=[list(m) for m in ms]
 # Two edges that meet without a corner are read off the drawing separately and can miss by a unit or so.
 # They meet halfway, or the outline doubles back there: a sliver in the tail of Ą.
 for m in ms:
  for q in range(len(m)):
   e,f=m[q],m[(q+1)%len(m)];gap=f[2][0]-e[2][-1]
   if e[3] is None and 0<size2(gap)<.3:
    P=e[2][-1]+gap/2;x,y=e[2].copy(),f[2].copy();x[-1]=P;y[0]=P;m[q]=(e[0],e[1],x,None);m[(q+1)%len(m)]=(f[0],f[1],y,f[3])
 islands(ref,ms,slots);slopes(ref,ms,slots)
 if os.environ.get('SHOW'):
  rows={}
  for i,slot in enumerate(slots):rows.setdefault(' '.join('.' if j is None else ('=' if np.abs(ms[i][j][2][0]-ms[i][j][2][-1]).max()<1e-6 else 'x')+('J' if ms[i][j][3] is not None else '') for j in slot),[]).append(loc[i][:3])
  print('\n'.join('   %-60s %2d %s'%(k,len(v),v[:5]) for k,v in rows.items()),flush=True)
 # A corner between neighbours needs its own slot. One that swallowed an arc lives in that arc's slot.
 host_at=hosts(ref,ms,slots);cut=[False]*n;late=[]
 for j,(m,slot) in enumerate(zip(ms,slots)):
  have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   if m[slot[a]][3] is None:continue
   gone=[k%n for k in range(a+1,b)]
   if not gone:cut[a]=True
   elif host_at[j,a] is None:late.append([k%n for k in range(a,b)])
 for ks in late:
  if not any(cut[k] for k in ks):cut[ks[len(ks)//2]]=True
 # Sharing a corner between an arc and its neighbour costs bytes. Do it where the rounding is wide
 # enough to see: 20 units or more at some master.
 wide=set()
 for j,(m,slot) in enumerate(zip(ms,slots)):
  have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   J=m[slot[a]][3];k=host_at.get((j,a))
   if k is not None and size2(J[2]-J[0])>=WIDE:wide.add(k)
 # Whose rounding it is has one answer for the whole contour, the most common one. Answered master by
 # master, the same corner sat in the arc at one width and beside it at the next, and beam Ø dented between.
 votes={};cutat={}
 for j,(m,slot) in enumerate(zip(ms,slots)):
  have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   k=host_at.get((j,a))
   if k in wide:
    side,ways=beside(ms,slots,j,k);votes.setdefault(k,collections.Counter())[side]+=1
    cutat.setdefault(k,{})[j]=m[slot[a]][3],{z:runs(m[slot[a]][3],w) for z,w in ways.items()}
 sides={k:max(v,key=lambda z:(v[z],z)) for k,v in votes.items()}
 for k,v in cutat.items():
  if not sides[k]:continue
  tried=[]
  for side in (sides[k],-sides[k]):
   ends={}
   for j,(m,slot) in enumerate(zip(ms,slots)):
    if slot[k] is None or loc[j][3]:continue
    p=(k-1)%n
    while slot[p] is None:p=(p-1)%n
    arc=m[slot[k]][2];I,J=m[slot[p]][3],m[slot[k]][3];none=np.zeros(2)
    ends[j]=I[2]-I[1] if I is not None else none,arc[1]-arc[0],arc[-1]-arc[-2],J[1]-J[0] if J is not None else none
   own={j:w[side] for j,(_,w) in v.items()};mid=sorted(own.values())[len(own)//2]
   tried.append((*places(ends,{j:J for j,(J,_) in v.items()},size[k]-2,side,[own,dict.fromkeys(own,mid)]),side,own))
  # The side most masters choose, unless the other one is clearly smoother.
  if os.environ.get('SHOW'):print('sides of',k,ref[k][1],'vote',sides[k],[(q[2],round(q[0],2)) for q in tried],flush=True)
  _,at,side,own=tried[1] if tried[1][0]+.1<tried[0][0] else tried[0];sides[k]=side
  plain={loc[j][:3]:z for j,z in at.items()}
  cutat[k]={j:plain.get(loc[j][:3],own[j]) for j in v}
 rows=[]
 for j,(m,slot) in enumerate(zip(ms,slots)):
  body=[None]*n;joint=[None]*n;have=[i for i in range(n) if slot[i] is not None]
  for a,b in zip(have,have[1:]+[have[0]+n]):
   e=m[slot[a]];f=m[slot[b%n]];body[a]=e[2];J=e[3];gone=[k%n for k in range(a+1,b)];here=[k%n for k in range(a,b)]
   pre,post=(J[0],J[2]) if J is not None else (e[2][-1],f[2][0]);host=None;arc=host_at.get((j,a))
   side=sides[arc] if J is not None and arc in wide else 0;parts={}
   z=here.index(arc) if side else 0
   near_arc=[k for k in here[:z] if cut[k]][-1:] if side<0 else [k for k in here[z:] if cut[k]][:1] if side else []
   if near_arc:one,two=share(J,cutat[arc][j]);host=('both',);parts={arc:one,'joint':two} if side>0 else {arc:two,'joint':one}
   elif J is not None:host=('arc',arc) if arc is not None else ('cut',next(k for k in here if cut[k]))
   # A corner that is two corners elsewhere, with a short edge between them, is shared by both.
   cuts=[k for k in here if cut[k]];mid=None
   if host and host[0]=='cut' and gone and len(cuts)>1:h=split(J,2);mid=(h[1]+h[2])/2
   at=pre
   for k in here:
    if k!=a%n:
     if k==arc and k in parts and host==('both',):body[k]=split(parts[k],size[k]-2);at=parts[k][-1]
     elif host==('arc',k):body[k]=split(J,size[k]-2);at=post
     else:body[k]=np.repeat(at[None],size[k],0)
    if cut[k]:
     if host==('both',) and near_arc[0]==k:joint[k]=parts['joint'];at=joint[k][-1]
     elif mid is not None and k==cuts[0]:joint[k]=np.array([J[0],h[1],mid]);at=mid
     elif mid is not None and k==cuts[-1]:joint[k]=np.array([mid,h[2],J[2]]);at=post
     elif mid is None and host==('cut',k):joint[k]=J;at=post
     else:joint[k]=np.repeat(at[None],3,0)
  rows.append(np.concatenate([z for k in range(n) for z in ([body[k]]+([joint[k]] if cut[k] else []))]))
 flags=np.concatenate([[1]+[0]*(size[k]-2)+[1]+([1,0,1] if cut[k] else []) for k in range(n)])
 X=np.array(rows)[twin];X=np.stack([X[:,:,0]*10+57,1000-X[:,:,1]*10],2);R=np.rint(X).astype(int)
 # A stretch under three units that hardly turns is a point. Rounded piece by piece it becomes a step of a whole
 # unit, as in the tail of Ę.
 for j in range(len(X)):
  i=0
  while i<len(flags)-1:
   e=i
   for q in range(i+1,len(flags)):
    if size2(X[j,q]-X[j,i])>=3:break
    if flags[q]:e=q
   d=[v for v in (X[j,q+1]-X[j,q] for q in range(i,e)) if size2(v)>1e-6] if flags[i] else []
   if d and dot(d[0],d[-1])>.97*size2(d[0])*size2(d[-1]):R[j,i:e+1]=np.rint((X[j,i]+X[j,e])/2).astype(int);i=e
   i+=1
 X=R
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
def attempt(ms):
 try:return contour(ms)
 except Misfit as e:return str(e)
def stamp(ms):return hash(tuple(tuple((q[0],q[2].tobytes()) for q in m) for m in ms))
def export(work,at,workers):
 """The named edges at every master. The crossbar masters hold only the letters with a crossbar."""
 def one(a):
  w,d,r,l=a;p=Path(work)/f'curves-{w}-{d}-{r}-{l}.json'
  if not p.exists() or not os.getenv('WW_CACHE'):
   p.write_bytes(subprocess.run(['node',str(here/'curves.cjs'),*map(str,(w,d,r,l,QUADS))],check=True,stdout=subprocess.PIPE).stdout)
  return json.loads(p.read_text())
 with ThreadPoolExecutor(workers) as pool:data=list(pool.map(one,at))
 n=at.index(next(a for a in at if a[3]));first=[at.index((w,d,50,0)) for w,d,_,l in at[n:]]
 for j,k in enumerate(first):data[n+j]={**data[k],**data[n+j]}
 return data
def redraw(names,data,at,polygons):
 """{glyph: key} to {glyph: (points at every master, flags, contour ends, widths)}, for the letters with arcs.
 Only the contours with arcs are redrawn. A straight one, such as the A in Å, stays as the polygon build has it,
 so it is still the same shape as in the plain letter and can be shared with it."""
 loc[:]=at;ready=[];todo={};out={}
 for name,key in names.items():
  if name in SPECIAL:continue
  entry=[d[key]['c'] for d in data]
  if any(e is None for e in entry):raise ValueError(f'{key}: an outline without named edges')
  rings=[[[(q[0],frozenset(q[1]),np.array(q[2],float),None if q[3] is None else np.array(q[3],float)) for q in r] for r in e] for e in entry]
  if not any(q[0]=='a' for m in rings for r in m for q in r):continue
  infos=[np.array([ring_info(np.concatenate([q[2] for q in r])) for r in m]) for m in rings]
  topo=[tuple(sorted(i[:,0])) for i in infos]
  for a,t in zip(at,topo):
   if t!=topo[0]:raise ValueError(f'{key} at {a}: expected winding {topo[0]}, got {t}')
  for i in range(1,len(at)):
   known=[[frozenset().union(*(q[1] for q in r))-{'?'} for r in rings[k]] for k in (0,i)]
   _,o=linear_sum_assignment(np.linalg.norm(infos[0][:,None]-infos[i][None],axis=2)+np.array([[2*(not a&b) for b in known[1]] for a in known[0]]));rings[i]=[rings[i][j] for j in o]
  marks=[]
  for ms in zip(*rings):
   if not any(q[0]=='a' for r in ms for q in r):marks.append(None);continue
   h=stamp(ms);todo.setdefault(h,list(ms));marks.append(h)
  ready.append((name,key,marks,rings[0]))
 # Accented letters repeat their base letter's contours: solve each distinct one once, on all cores.
 with multiprocessing.get_context('fork').Pool() as pool:solved=dict(zip(todo,pool.map(attempt,todo.values(),chunksize=2)))
 for name,key,marks,default in ready:
  if None in marks:
   pos,fl,ends,_=polygons[name];starts=[0,*(e+1 for e in ends)]
   if len(ends)!=len(marks):raise ValueError(f'{key}: {len(ends)} contours as polygons, {len(marks)} as curves')
   for k,h in enumerate(marks): # both list the contours in the order of the default drawing
    if h is None:
     p=np.concatenate([z for q in default[k] for z in (q[2],q[3]) if z is not None]);p=np.stack([p[:,0]*10+57,1000-p[:,1]*10],1);q=pos[0,starts[k]:starts[k+1]]
     if max(abs(p.min(0)-q.min(0)).max(),abs(p.max(0)-q.max(0)).max())>2:raise ValueError(f'{key}: contour {k} is not the same one in both drawings')
  done=[(pos[:,starts[k]:starts[k+1]],np.frombuffer(bytes(fl),np.uint8)[starts[k]:starts[k+1]]) if h is None else solved[h] for k,h in enumerate(marks)]
  for d in done:
   if isinstance(d,str):raise ValueError(f'{key}: {d}')
  flags=np.concatenate([d[1] for d in done]).astype(np.uint8)
  ends=[int(e) for e in np.cumsum([len(d[1]) for d in done])-1]
  out[name]=(np.concatenate([d[0] for d in done],1),bytes(flags),ends,[round(d[key]['w']*10+114) for d in data])
 return out
