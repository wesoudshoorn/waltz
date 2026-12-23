from tools2 import *
# Orbit the outlines, then zoom into the two real contour endpoints
# at the top/right of the bowl and the tangent guides they define.
@lru_cache(512)
def form(rn):
 return L('O',780,117,rn=rn)
def orbit(f):
 u=(f-108 if f>=108 else f+36)/72
 wave=sin(pi*u)**2
 rn=60*(1-at(u,.29,.77))
 a=form(rn)
 for j in range(5):
  phase=u-(j-2)*wave*.048
  theta=tau*phase
  ang=.62*sin(theta)*wave+(j-2)*.136*wave
  x=540+(j-2)*75*wave+126*wave*sin(theta)
  y=540+(j-2)*58*wave-85*wave*cos(theta)+110*wave
  h=818-300*wave-87*wave*sin(theta-.5)
  draw(a,x,y,h,blend(light,hot,wave) if j==2 else light,3.1,1,angle=ang)
def scene(t):
 f=t*30;back(ink)
 if f<=36 or f>=108:
  orbit(f);return
 rn=60*at(f,60,84,arcstep)
 a=form(rn);p=list(a[0]);t0=a[2]+a[1]*.5
 xa,ya=p[77][1][-2:];xb,yb=p[17][1][-2:]
 z=at(f,36,54,gain)*(1-at(f,84,99,gain))
 density=at(f,40,52)*(1-at(f,100,108))
 orange=at(f,73,83,gain)*(1-at(f,98,104,gain))
 h=zoom(818,hi(3930,2020,at(f,60,84,arcstep)),z)
 sx=540-hi(0,((xa+xb)/2-t0)*h*.001,z)
 sy=540-hi(0,(yb/2-500)*h*.001,z)
 # Follow two on-curve endpoints. The axis moves as the negative space opens.
 def P(x,y):return sx+(x-t0)*h*.001,sy+(y-500)*h*.001
 draw(a,sx,sy,h,blend('292a27',hot,orange),0,density)
 draw(a,sx,sy,h,light,3.1)
 x,y=P(xa,ya);xr,yr=P(xb,yb)
 g=at(f,47,54)*(1-at(f,84,91))
 if g>0:
  group(g)
  line((0,y),(1080,y),2,light,.83,(17,12))
  line((xr,0),(xr,1080),2,light,.83,(17,12))
  line((xr-14,y),(xr+14,y),3,light)
  line((xr,y-14),(xr,y+14),3,light)
  tag('RNDS',56,80,1,0,light,38)
  tag(str(round(rn))+'%',215,78,1,0,hot,48)
  endgroup(g)
 for a,b,d in ((x,y,49),(xr,yr,55)):
  k=at(f,d,d+5,punch)*(1-at(f,85,90))
  if k>0:square(a,b,k*31,light)
if __name__=='__main__':output(scene,'curve',4.8,3,6,.48)
