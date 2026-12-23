# Every fine tick is a light I. The orange handle is itself the second
# glyph in the proof. Two banks of ticks part, revealing the live wdth.
from motor import *
coal='111110'; chalk='f6f3e8'; lava='ff520e'
@lru_cache(1800)
def glyphs(w,d):
  f=r.font[12];run=f.shape('WIDE',dict(wght=w,wdth=d))
  scale=300/1000
  x=0;zs=[]
  for i,g in enumerate(run):
   q=L('WIDE'[i],w,d)
   zs.append((q,(x+g.dx+q[2]+q[1]*.5)*scale))
   x+=g.adv-26
  centre=(zs[0][1]-zs[0][0][1]*scale*.5+zs[-1][1]+zs[-1][0][1]*scale*.5)/2
  return [(a,540+b-centre) for a,b in zs]
def gauge(t):
 back(coal)
 # The hand stops off-centre to register with WIDE at its narrowest.
 slide=at(t,.075,.695,bend)
 opening=at(t,.83,1.255,snap)
 reset=at(t,3.005,3.72,sm)
 width=at(t,1.62,2.545,lambda k:1-(1-k*k)**2)
 cut=width*(1-at(t,3.045,3.34,sm))
 wd=80+45*cut
 w=765+194*cut
 run=glyphs(w,wd)
 pin=run[1][1]
 x=mix(mix(140,pin,slide)+359*sin(pi*slide)+42*damp(t-.695),pin,opening)
 x=mix(x,140,at(t,3.35,3.81))
 amp=opening*(1-reset)
 # Yoke is made of short I's. Pull it open top and bottom by distance
 # from the moving orange type. The residual wave resolves to a dial.
 travel=180+720*cut
 for j in range(-2,85):
  u=(j+.5)/83
  px=u*1080
  d=abs(px-x)
  for dir in [-1,1]:
   lag=d*.00041
   v=at(t,.791+lag,1.125+lag,snap)*(1-at(t,3.14+lag,3.60+lag,sm))
   intensity=exp(-abs(px-travel)*.018)
   wake=exp(-.008*d)
   gain=exp(-.012*d)
   a=2.5*pi*u+tau*(slide-.43)
   profile=(.5-.5*cos(a))**2
   wave=sin(pi*cut)
   ht=mix(60+135*profile+130*gain,72+145*intensity+wave*92*(.5+.5*sin((u-cut)*5.5*pi)),v)
   h=round(ht)
   edge=mix(42,312,v)+18*damp(t-1.18-lag)
   y=540+dir*(edge+h*.5)
   weight=round(108+75*gain+v*49*intensity)
   col=blend('64645f',chalk,clamp((wake*2+.2+profile*.38)*(1-v)+v*(.28+1.5*intensity)))
   if v>.57 and abs(px-travel)<8:col=lava
   draw(L('I',weight),px,y,h,col)
 # Moving value interrupting the two scales.
 if amp>.01:
  for dir in (-1,1):
   y=540+dir*(249+58*(1-amp))
   draw(L(f'{wd:.0f}%' if dir==1 else 'WDTH',660,95,tr=8),travel,y,45,lava,alpha=at(t,1.109,1.30)*(1-at(t,3.04,3.22)))
 # The collet snaps in on its own beat. Three moving impressions are
 # offset on the film transport, all at their natural aspect.
 h=300+12*damp(t-1.27)+22*damp(t-2.55)
 def align(i):
  a=at(t,[.88,0,.954,1.016][i],1.262,lambda p:1-(1-p)**2.45)
  leave=at(t,3.02+.036*(3-i),3.34+.036*(3-i),last)
  return a*(1-leave)
 for i in [0,2,3]:
  a=align(i)
  if a<=0:continue
  sign=1 if i==0 else -1
  q,xc=run[i]
  y=540+sign*21*damp(t-1.26)
  crop(0,540-h*.56,1080,h*1.12)
  for n in range(4,0,-1):
   drift=n*(1-a)*35
   time=at(t-n*.037,1.62,2.545,lambda p:1-(1-p*p)**2)*(1-at(t,3.045,3.34,sm))
   if abs(time-cut)>.001 or 0<a<1:
    g,tx=glyphs(765+194*time,80+45*time)[i]
    draw(g,tx-sign*(780*(1-a)+drift),y,h,lava,sw=2.1,alpha=(5-n)*.195)
  draw(q,xc-sign*780*(1-a),y,h,chalk)
  pop()
 hi=mix(623+95*sin(pi*slide),h,opening*(1-at(t,3.29,3.70)))+150*damp(t-.83)
 draw(run[1][0],x,540,hi,lava)
output(gauge,'gauge',4,7,5)
