"""Two camera moves. The paint registers with the Beam A. A watch date
and the issue number on the cover occupy the same frame on the cut."""
from tools2 import *
from pathlib import Path
import timeline.timeline as archive
paper='f5f0de';yellow='ffdf16';blue='0e14ce';carbon='12131a'
def mark(t):
 f=t*30;back(ink)
 h=zoom(1212,376,at(f,1,14,gain))*zoom(1,908/376,at(f,26,46,gain))
 x=540+291*(1-at(f,0,15,punch));y=540+187*(1-at(f,0,14,punch))
 q=L('A',550,100,f='ss11=1')
 spread=at(f,6,16,gain)*(1-at(f,26,39,gain))
 hwin=1080-532*spread
 crop(0,540-hwin/2,1080,hwin)
 archive.stamp('np28',x,y,h)
 reveal=at(f,17,24)
 crop(0,y-h*.57,1080,h*1.14*reveal)
 draw(q,x,y,h,hot,sw=5.6);pop()
 sweep=at(f,33,53,arcstep)
 if sweep>0:
  crop(1080-1080*sweep,0,1080*sweep,1080)
  back(ink);draw(q,x,y,h,light);pop()
 pop()
 if spread:
  crop(0,0,1080,540-hwin*.5)
  text('HUTA KRÓL.',540,142-(1-spread)*225,103,light,870,96,tr=-14);pop()
  crop(0,540+hwin*.5,1080,1080)
  text('NP 28',540,941+(1-spread)*224,103,light,350,100,tr=12);pop()
def fit(s,x,y,span,col,w,d=100,tr=-12,**kw):
 z=L(s,w,d,tr=tr,**kw)
 draw(z,x,y,span*1000/z[1],col)
def tint(x1,y1,x2,y2,tones,X,Y,W,H):
 p=ca.LinearGradient(x1,y1,x2,y2)
 for pos,v,a in tones:p.add_color_stop_rgba(pos,v,v,v,a)
 c=r.ctx
 c.set_source(p);c.new_path();c.rectangle(X,Y,W,H);c.fill()
W=624;H=874;cx=W/2
# Coordinates relative to the binding of the magazine.
def edition(x,y):
 rect(x-58,y-45,116,90,yellow)
 text('28',x,y,58,blue,340,tr=-12)
def jacket(f):
 crop(0,-H/2,W,H)
 im=r.pic(str(r.root/'specimen/posters/worker.webp'))
 sourcepic(im,cx,-H/2,W/im.get_width(),im.get_width()/2,0)
 fit('OVERTIME',cx,-351,584,yellow,945,81)
 text('ON WORK AND PLAY',22,-266,20,yellow,640,100,1,0,25)
 text('NO.',466,-221,17,yellow,650,100,1,1,20)
 edition(540,-221)
 # Barcode sits in the lower right, on the cover itself.
 rect(465,363,137,55,paper)
 rng=random.Random(28);x=473
 while x<591:
  width=rng.choice([1.7,1.7,2.4,4.4])
  rect(x,371,width,39,ink);x+=width+rng.choice([1.5,2.4,3.2])
 text('SUMMER EDITION',22,393,20,yellow,640,100,1,0,25)
 tint(0,0,31,0,[(0,0,.42),(.17,1,.1),(.28,0,.22),(.46,1,.04),(1,1,0)],0,-437,32,874)
 pop()
def watch(f):
 # A six-minute rush to the end of the work day.
 minutes=53+7*at(f,30,74,lambda q:1-(1-q)**2)
 rect(0,-437,W,874,blue)
 text('O/T',27,-391,23,paper,835,100,al=0)
 text('5 PM',597,-391,23,paper,480,100,al=1)
 x=312;y=0
 circ(x,y,279,paper)
 circ(x,y,268,blue,3)
 for ii in range(60):
  u=ii*tau/60
  a=258
  b=238 if ii%5==0 else 248
  line((x+a*sin(u),y-a*cos(u)),(x+b*sin(u),y-b*cos(u)),5 if ii%5==0 else 2,blue)
 for j in range(1,13):
  u=j*tau/12
  text(str(j),x+196*sin(u),y-196*cos(u),47,blue,860,100,tr=2)
 edition(427,0)
 for angle,l,w in [(tau*(4+minutes/60)/12,134,21),(tau*minutes/60,178,13)]:
  move(x,y,1,angle)
  rect(-w/2,-l,w,l+28,ink)
  pop()
 circ(x,y,23,ink);circ(x,y,9,yellow)
 text('THE END OF THE WORKING DAY',312,387,20,paper,510,100,tr=27)
def printleft(f):
 move(-312,0)
 rect(-312,-437,W,H,paper)
 text('OVERTIME',-284,-391,26,blue,904,93,al=0,tr=0)
 text('NO. 28',284,-391,24,blue,470,100,al=1,tr=0)
 for j,(s,h,span,weight,d,init) in enumerate([('TIME TO',-212,550,420,95,36),('CLOCK',-58,550,950,94,43),('OFF.',124,550,990,123,49)]):
  u=at(f,init,init+7,punch)
  crop(-280,-335,558*u,600)
  fit(s,0,h,span,blue,weight,d)
  pop()
 text('A SHORT HISTORY OF LEISURE',0,387,21,blue,520,100,tr=20)
 pop()
def journal(f):
 # The cover turns about the binding. Its projection is cos(theta).
 # Ink and highlights follow the paper, so face tone changes with the normal.
 u=at(f,23,44,arcstep)
 back(yellow)
 scale=hi(1.08,.77,at(f,19,44,arcstep))
 tilt=hi(-.083,.034,at(f,15,44,arcstep))
 offset=312*(1-at(f,20,44,arcstep))
 push=at(f,76,95,gain)
 if f>=103:
  z=at(f,107,134,gain)
  tilt=hi(0,-.083,z)
  scale=zoom(8.45,1.08,z)
  x=hi(540,312,z);y=hi(-221,0,z)
  u=0
 else:
  x=hi(offset,427,push);y=0
  scale=zoom(scale,8.45,push)
  tilt*=(1-push)
 move(540,540,scale,tilt,x,y)
 for j in range(14):
  v=2*j
  rect(8-v,-414-v,624+2*v,874+2*v,ink,.033)
 rect(2,-433,W+1,880,ink)
 for b in range(4):rect(.5+b*.5,-435+3*b,623-b,874,blend(paper,ink,.24+.12*b))
 if u>0:
  watch(f)
  tint(0,0,77,0,[(0,0,.32),(.06,0,.21),(.5,0,.05),(1,0,0)],0,-437,77,874)
 cosu=cos(pi*u)
 if abs(cosu)>.00001:
  r.ctx.save();r.ctx.scale(abs(cosu),1)
  if cosu>0:
   jacket(f)
   rect(0,-437,624,874,ink,.3*sin(pi*u))
  else:
   for j in range(12):
    v=j*1.9
    rect(-622-v,-427-v,623+v,876+v*2,ink,.026)
   printleft(f)
   rect(-624,-437,624,874,ink,.36*sin(pi*u))
   tint(-58,0,0,0,[(0,0,0),(.65,0,.08),(1,0,.28)],-58,-437,58,874)
  r.ctx.restore()
 pop()
def cover(t):
 journal(t*30)
def still(fn,f,n=1080):
 surf=make(fn,f/30,n*2)
 return Image.frombuffer('RGB',(n*2,n*2),surf.get_data(),'raw','BGRX',0,1).resize((n,n),Image.Resampling.LANCZOS)
def contact(fn,frames,n=240):
 im=Image.new('RGB',(4*(n+2),int(math.ceil(len(frames)/4))*(n+2)),'#999')
 for j,f in enumerate(frames):im.paste(still(fn,f,n),((j%4)*(n+2),(j//4)*(n+2)))
 im.save(fn.__name__+'.jpg',quality=94)
def render(fn,duration,holds):
 name=fn.__name__
 for letter,f in zip('abc',holds):still(fn,f).save(name+'-'+letter+'.webp',quality=96,method=6)
 enc=subprocess.Popen(f'ffmpeg -v error -nostdin -y -f rawvideo -pix_fmt bgr0 -s 1080x1080 -r 30 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -preset fast -g 24 -maxrate 7600k -bufsize 9000k {name}.mp4'.split(),stdin=subprocess.PIPE)
 for j in range(duration):
  n=5 if (fn==mark and j<55) or (fn==cover and (16<=j<=54 or 76<=j<=95 or 107<=j<=134)) else 1
  for off in range(n):
   v=make(fn,(j+((off+.5)/n-.5)*.38)/30,1620)
   if off==0:s=v;ctx=ca.Context(s)
   else:ctx.set_source_surface(v);ctx.paint_with_alpha(1/(off+1))
  s.flush()
  im=Image.frombuffer('RGB',(1620,1620),s.get_data(),'raw','BGRX',0,1).resize((1080,1080),Image.Resampling.LANCZOS)
  enc.stdin.write(im.tobytes('raw','BGRX'))
 enc.stdin.close()
 if enc.wait():raise RuntimeError(name)
if __name__=='__main__':
 if 'proof' in sys.argv:
  contact(mark,[0,13,23,31,37,42,46,63])
  contact(cover,[0,22,28,31,35,40,48,61,77,86,96,103,115,119,124,136])
 else:
  render(mark,72,[2,23,65])
  render(cover,144,[8,70,96])
