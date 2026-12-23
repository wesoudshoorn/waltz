from tools2 import *
def slider(x):
 keys=[(0,80),(12,80),(24,85),(36,85),(48,95),(60,100),(72,110),(84,120),(96,125),(145,125)]
 for (t,d),(t2,d2) in zip(keys,keys[1:]):
  if x<=t2:return hi(d,d2,at(x,t,t2,arcstep))
 return 125
def handle(u):
 h=hi(760,91,u);x=hi(540,90,u);y=hi(540,962,u)
 rect(x-hi(38,11,u),y-h/2,hi(76,22,u),h,hot)
def scene(t):
 f=t*30;back(light)
 if f>=136:
  handle(0);return
 d=slider(f);j=at(f,0,12,gain)
 h=276
 q=at(f,106,136,gain)
 x=(d-80)*20+90
 label=at(f,5,13)
 # Center a punch through the last D. Its empty space becomes the new page.
 mid=L('WIDE',540,125,tr=-22)
 dx=540+(.5*mid[1]-L('DE',540,125,tr=-22)[1]+342)*h*.001
 move(540,540,zoom(1,16,q),0,hi(540,dx,at(f,106,119)),hi(540,458,at(f,106,119)))
 if j>0:
  crop(hi(540,0,j),0,1080*j,1080)
  for idx,(w,y) in enumerate(((185,158),(540,458),(915,758))):
   dv=d
   a=L('WIDE',w,dv,tr=-22)
   cx=540+(-1+idx)*(992-a[1]*h/1000)*.5
   draw(a,cx,y,h,ink)
  pop()
 # A ten-stop width control. No decorative second track.
 if label>0:
  for i in range(10):
   xx=90+i*100;ww=3;hh=46+15*max(0,1-abs(xx-x)/120)
   rect(xx-ww/2,962-hh*label*.5,ww,hh*label,ink)
  tag('WIDTH',76,1039,label,0,ink,32)
  tag(str(round(d))+'%',1003,1034,label,1,ink,44)
 if f<12:handle(j)
 else:rect(x-11,916,22,92,hot)
 if f>104:
  # The next slider is already hiding in the D counter.
  u=at(f,104,118)
  rect(dx-38/16,458-380/16,76/16,760/16,hot,u)
 pop()
if __name__=='__main__':output(scene,'width',4.8,3,5,.4)
