"""python nicks.py PUBLISHED.ttf NEW.ttf [OUT.json]: jags in the new font that the published one does not have.

Every other check here measures distance, and a nick is small: 5.6 and 8.2 units, near the bottom of the list,
and the designer saw both at once. What the eye sees is an outline that turns one way, back, and on again
within a short stretch. This adds up that turning back, in degrees, and compares it at the same spot.
ONLY=Oslash,Aogonek limits it to those glyphs."""
import sys,json,os,collections,importlib.util
from pathlib import Path
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import numpy as np
old,new,*rest=sys.argv[1:]
def load(n,argv):
 keep=sys.argv;sys.argv=argv;s=importlib.util.spec_from_file_location(n,Path(__file__).with_name(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);sys.argv=keep;return m
M=load('measure',['',old,new,'0'])
# FLAT is set by the two nicks the designer saw: both score 22 degrees or more, and 7 or less once fixed.
STRETCH,FLAT,NEAR,TURN=40,.7,30,15 # units, units, units, degrees
# Nicks live between masters: the middles of the weight and width steps, and a quarter of the way in.
W=[100,150,300,400,450,500,700,850,925,975,1000]
places=[dict(wght=w,wdth=d,RNDS=r) for w,d,r in product(W,[80,90,100,112.5,117.5,125],[0,25,50,60])]
def thin(p,flat):
 """Drop points that lie within flat of the line (Douglas-Peucker), so whole-unit rounding is not a turn."""
 keep=np.zeros(len(p),bool);keep[0]=keep[-1]=True;todo=[(0,len(p)-1)]
 while todo:
  a,b=todo.pop()
  if b-a<2:continue
  d=p[b]-p[a];l=np.hypot(*d);q=p[a+1:b]-p[a];e=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/l if l>1e-6 else np.hypot(*q.T);k=int(e.argmax())
  if e[k]>flat:k+=a+1;keep[k]=True;todo+=[(a,k),(k,b)]
 return p[keep]
def turns(ring,stretch=STRETCH,flat=FLAT):
 """Where a ring turns back on itself within a stretch, and by how many degrees."""
 far=int(np.hypot(*(ring-ring.mean(0)).T).argmax());p=thin(np.concatenate([ring[far:],ring[:far+1]]),flat)[:-1]
 if len(p)<3:return []
 d=np.roll(p,-1,0)-p;l=np.hypot(*d.T);b=np.roll(d,1,0);t=np.degrees(np.arctan2(b[:,0]*d[:,1]-b[:,1]*d[:,0],(b*d).sum(1)));n=len(p);out=[]
 for i in range(n):
  up=down=run=0.;k=i
  for _ in range(n):
   if t[k%n]>0:up+=t[k%n]
   else:down-=t[k%n]
   run+=l[k%n];k+=1
   if run>stretch:break
  if min(up,down)>2:out.append((p[i]*.5+p[(k-1)%n]*.5,min(up,down)))
 return out
faces=None
def job(i):
 global faces
 if faces is None:faces=[M.Face(f) for f in (old,new)]
 l=M.norm(places[i]);at=[f.at(l) for f in faces];out=[]
 only=os.environ.get('ONLY');names=only.split(',') if only else [n for n in faces[1].d if not n.startswith(('shared','part')) and n in faces[0].d]
 for n in names:
  b=[z for r in faces[1].rings(n,at[1]) for z in turns(M.trace(*r,6))]
  if not any(z[1]>TURN for z in b):continue
  # The old font is read more generously, so two corners 39 units apart in one and 41 in the other are the same.
  a=[z for r in faces[0].rings(n,at[0]) for z in turns(M.trace(*r,6),STRETCH*1.6)];worst=(0.,None)
  for p,v in b:
   more=v-max([w for q,w in a if np.hypot(*(q-p))<NEAR]+[0.]);worst=max(worst,(more,tuple(map(int,p))),key=lambda z:z[0])
  if worst[0]>TURN:out.append((n,i,round(worst[0],1),worst[1]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(8) as pool:R=[r for b in pool.map(job,range(len(places)),chunksize=4) for r in b]
 if rest:Path(rest[0]).write_text(json.dumps([(n,places[i],v,p) for n,i,v,p in R]))
 by=collections.defaultdict(list)
 for n,i,v,p in R:by[n].append((v,i,p))
 print(f'{len(by)} glyphs with a jag the published font does not have, at {len(places)} settings')
 for n,v in sorted(by.items(),key=lambda z:-max(z[1])[0]):w=max(v);print(f'{n:18}{w[0]:6.1f} degrees at {w[2]} in {list(places[w[1]].values())}, at {len(v)} settings')
