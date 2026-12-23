"""Four archive marks share a fixed optical centre. The NP 28 becomes a Beam A."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from motor import *

from math import exp,log
black='10110f';white='f6f5ef';orange='ff602a'
def smooth(u):
 u=clamp(u)
 return u*u*u*(u*(u*6-15)+10)
def step(t,a,b):return smooth((t-a)/(b-a))

def mixy(f,items):
 y=items[0][1]
 for (a,q),(b,r) in zip(items,items[1:]): y+=(r-q)*step(f,a,b)
 return y
def logscale(f,items):return exp(mixy(f,[(i,log(x)) for i,x in items]))
@lru_cache(10)
def plate(key):
 ref=r.refs[key];file=r.root/'specimen'/ref['src']
 l,t,q,b=[p[1:] for p in ref['items'] if p[0]=='A'][0]
 # Use the actual optical registration. Keep the original horizontal proportions.
 x=(l+q)*.5; y=(t+b)*.5; h=b-t
 img=Image.open(file).convert('L')
 # Local density compensation in the active printing area
 box=(x-2*h,y-h,x+2*h,y+h)
 pg=img.crop(tuple(map(round,box)))
 hist=np.percentile(np.array(pg),[1.8,98.5])
 arr=np.asarray(img,dtype=np.float32);a,b=hist
 arr=np.clip((arr-a)/(b-a),0,1)
 if key=='rail36':arr=1-arr
 arr=arr*.87+.03
 d=np.zeros((img.height,img.width,4),np.uint8)
 for k,(a,b) in enumerate(zip(bytes.fromhex(black)[::-1],bytes.fromhex(white)[::-1])):
  d[:,:,k]=(a+arr*(b-a)).astype('uint8')
 surf=ca.ImageSurface.create_for_data(d,ca.FORMAT_RGB24,img.width,img.height)
 return surf,x,y,h,d
def stamp(key,x,y,h):
 p,a,b,c,_=plate(key)
 sourcepic(p,x,y,h/c,a,b)
def date(f,n,bound):
 # Letters draw at the same actual cap height during the three registered dates.
 # Only the final digit moves. The whole line then leaves for the source profile.
 h=428
 y=252+(bound-529)
 left=50
 thick=790
 a=max(0,n-2)
 slot=520
 crop(0,0,1080,max(0,bound-48))
 if a<1:
  yc=y-a*slot
  draw(L('193',thick,87,tr=-16),left,yc,h,white,align=0)
  for i in range(3):
   d=min(2,n)-i
   if abs(d)>=1:continue
   q=L(('4','6','7')[i],thick,87,tr=-16)
   q2=L(('1934','1936','1937')[i],thick,87,tr=-16)
   dx=(q2[1]-q[1])*h/1000
   draw(q,left+dx,yc-d*slot,h,white,align=0)
 if a>0:
  q=L('NP 28',818,80,tr=-30)
  draw(q,540,y+(1-a)*slot,980000/q[1],white)
 pop()
def timeline(t):
 f=t*30
 # First three short beats, a slower fourth, then one hard lock.
 n=step(f,16,24)+step(f,28,36)+step(f,46,60)
 reset=step(f,124,142)
 n*=1-reset

 x=64+952*n/3
 full=step(f,61,78)*(1-step(f,120,132))
 bound=529-529*full
 mid=(bound+1080)*.5
 scan=step(f,79,96)*(1-step(f,115,123))
 height=logscale(f,[(0,205),(1,205),(12,330),(17,330),(24,374),(32,374),(36,395),(43,395),(57,436),(61,436),(74,1584),(81,1510),(96,908),(111,908),(121,1832),(128,552),(132,385),(142,205)])
 # Keep the photographic and vector forms in exactly the same optical space.
 first=(1-step(f,0,12))+step(f,136,143)
 sx=540+357*first+334*step(f,60,75)*(1-step(f,78,94))-256*step(f,112,122)*(1-step(f,122,129))
 sy=mid-35*first+7*step(f,56,73)*(1-step(f,78,96))
 index=round(n)
 key=('ref06a','rail36','rail37','np28')[index]
 back(black)
 if bound>36:date(f,n,bound)
 crop(0,bound,1080,1080-bound)
 w=mixy(f,[(0,280),(18,280),(23,225),(30,225),(36,300),(47,300),(57,550),(123,550),(132,280)])
 q=L('A',w,100,f='ss11=1')
 if scan<1:
  stamp(key,sx,sy,height)
  reveal=step(f,1,10)*(1-step(f,123,142))
  if reveal>0:
   # Uncover the engineering line as each impression comes into focus.
   crop(0,sy-height*.55,1080,height*1.1*reveal)
   draw(q,sx,sy,height,orange,sw=max(4.5,height*.008),alpha=.94)
   pop()

 if scan:
  crop(1080-1092*scan,0,1092*scan,1080)
  back(black)
  draw(q,sx,sy,height,white)
  pop()

 pop()
 if full<1:
  y=bound
  rect(0,y-42,1080,84*(1-full),black)
  for j in range(13):
   tx=64+952*j/12
   mag=exp(-abs(tx-x)*.028)
   rect(tx-2.8,y-17,5.6,34,white,(.5+mag*.5)*(1-full))
 # The handle pulls out and becomes the comparison wipe.
 pull=step(f,71,79)*(1-step(f,123,128))
 x+=64*pull-1092*scan
 width=26-15*pull
 rect(x-width/2,bound-49,width,98+1120*pull,orange)
if __name__=='__main__':
 if 'proof' in sys.argv:
  times=[0,7,12,20,24,30,36,45,52,60,64,70,75,82,87,90,93,96,102,114,119,123,128,132,138]
  n=260;sheet=Image.new('RGB',(n*5,n*5),"#10110f")
  for i,f in enumerate(times):
   v=make(timeline,f/30,n*2)
   im=Image.frombuffer('RGB',(n*2,n*2),v.get_data(),'raw','BGRX',0,1).resize((n,n),Image.Resampling.LANCZOS)
   sheet.paste(im,(n*(i%5),n*(i//5)))
  sheet.save('timeline.jpg',quality=92)
 else:output(timeline,'timeline',4.8,grain=3,samples=12,shutter=.36)
