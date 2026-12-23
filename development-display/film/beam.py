"""From Steel to Type, picture edit 2. Times are absolute seconds, stage 1920 x 1080."""
import reel as r
from reel import (back, rect, draw, clip, color, pic, photo, refs, root, ca, at, mix,
                  ramp, sm, ease, clamp, trans, sqrt, exp, sin, cos, pi, tau, floor,
                  lru_cache, Image, ImageFilter, ImageOps, np, re, Path)
import rollerfilm
import xml.etree.ElementTree as ET
ink='111210';paper='f7f6ef';fire='ff602a';gray='8b8b84';blue='1839ef';yellow='fff900'
URL='WALTZTYPE.COM'
def L(word,w=670,d=100,**kw):
 return r.L(word,w,d,**{'v':12,**kw})
def typeat(word,x,y,h,c=paper,w=670,d=100,fit=1740,align=.5,alpha=1,angle=0,sw=0,**kw):
 q=L(word,w,d,**kw)
 h=min(h,1000*fit/max(1,q[1]))
 draw(q,x,y,h,c,align=align,angle=angle,alpha=alpha,sw=sw)
 return q[1]*h/1000
def tag(s,x,y,h=32,c=paper,align=.5,a=1,w=600,**kw):
 return typeat(s,x,y,h,c,w,102,align=align,alpha=a,tr=46,**kw)
def wipe(s,x,y,h,delay,t,c=paper,w=900,d=95,tr=0,fit=1730,align=.5,dt=.35):
 u=at(t,delay,delay+dt,ramp)
 if u==0:return
 ctx=r.ctx;ctx.save();clip(0,y-.67*h,1920,h*1.30)
 typeat(s,x,y+(1-u)*h*1.27,h,c,w,d,fit,align,tr=tr)
 ctx.restore()
def letterbox(name,idx,h,opacity=1,lines=0,linecolor=fire,thick=4,tx=960,ty=540):
 _,x,y,w,hh=refs[name]['xywh'][idx]
 photo(name,x+w*.5,y+hh*.5,h/hh,x=tx,y=ty,a=opacity,outline=lines,col=linecolor,weight=thick,sel=[idx])
def loc(s,letter,**params):
 # Locate this glyph within a fully kerned run, rather than eyeballing the zoom.
 q=L(s,**params);g=L(letter,**params)
 feats=r.faces.args_list(params.get('f',''))
 shape=r.font[params.get('v',12)].shape(s,dict(wght=params['w'],wdth=params['d'],RNDS=50),feats)
 i=s.index(letter)
 return sum(k.adv for k in shape[:i])+shape[i].dx+g[2]+g[1]*.5-q[2]-q[1]*.5
def found(t):
 back(ink)
 ctx=r.ctx
 if t<2.25:
  u=at(t,0,2.2);b=at(t,1.87,2.25,sm)
  strip=341+66*u+682*b
  z=1.51+.16*u+.48*b
  ctx.save();clip(0,540-strip/2,1920,strip)
  photo('np28',642-95*u-56*b,490,z,a=.94)
  photo('np28',642-95*u-56*b,490,z,a=0,outline=.97*at(t,.74,1.28),weight=4,col=paper,sel=[3])
  ctx.restore()
  if b<1:
   y=540-strip/2
   ctx.save();clip(0,0,1920,y)
   typeat('I FELL IN LOVE',960,196-240*b,219,paper,910,96,tr=2)
   ctx.restore()
   ctx.save();clip(0,1080-y,1920,y)
   wipe('WITH AN A.',960,878+240*b,226,.28,t,paper,910,101)
   ctx.restore()
 elif t<4.8:
  # One continuous move reveals the rest of the very first photo.
  u=at(t,2.25,3.29,ramp);e=at(t,4.42,4.8,ease)
  height=1080-676*u-52*e;px=491+534*u;z=2.15-1.18*u+.025*trans(t,3.3,4.8)
  ctx.save();clip(0,540-height/2,1920,height)
  photo('np28',px,490,z,a=.94)
  photo('np28',px,490,z,a=0,outline=1-u,weight=4,col=paper,sel=[3])
  ctx.restore()
  wipe('ON A 90-YEAR-OLD BEAM',960,194,152,2.46,t,paper,895,93)
  wipe('IN MY LIVING ROOM.',960,877,165,2.71,t,paper,895,97)
 elif t<6.50:
  u=at(t,4.8,6.2);z=.994+u*.024;px=1025-26*u;h=368+68*u
  ctx.save();clip(0,540-h/2,1920,h)
  photo('np28',px,490,z,a=.92)
  ctx.save();clip(0,0,1920*at(t,4.8,5.70),1080)
  photo('np28',px,490,z,a=0,outline=.96,col=fire,weight=0);ctx.restore()
  ctx.restore()
  wipe('I TRACED IT TO',960,190,148,4.8,t,paper,565,100)
  wipe('HUTA KRÓLEWSKA',960,874,153,4.96,t,paper,920,95)
  tag('CHORZÓW, POLAND',960,1010,30,fire,a=at(t,5.10,5.34))
 elif t<8.5:
  i=min(3,int((t-6.5)*2))
  name,year=[('ref06a','1934'),('ref06b','1935'),('rail36','1936'),('rail37','1937')][i]
  u=trans(t,6.5+.5*i,7+.5*i)
  n=next(j for j,q in enumerate(refs[name]['xywh']) if q[0]=='A')
  letterbox(name,n,456+32*i+42*ramp(u),.82,1,fire,5,960,518)
  rect(65,59,178,79,fire)
  tag(year,154,99,43,ink,w=890)
  rect(0,909,1920,171,ink)
  typeat('AND FOUND A DOZEN MORE MARKS.',960,995,68,paper,740)
 elif t<10.75:
  # Same optical centre as the A in the photographed inscription and the WALTZ setting.
  u=at(t,8.5,9.15);z=at(t,9.06,9.98,ease)
  h=616+148*u
  kw=dict(f='ss11=1',w=550,d=100)
  if t<9.28:
   letterbox('np28',3,h,1-at(t,8.6,9.12),0,tx=960,ty=518+22*u)
   draw(L('A',**kw),960,518+22*u,h,fire,sw=5,alpha=1-u)
  op=at(t,8.61,9.09)
  if t<=9.06:draw(L('A',**kw),960,518+22*u,h,fire,alpha=op)
  else:
   q=L('WALTZ',**kw);dx=loc('WALTZ','A',**kw)
   size=mix(h,1000*1700/q[1],z)
   x=960-dx*size/1000*(1-z)
   if z<1:
    ctx.save();clip(960-(456+1650*z),0,2*(456+1650*z),1080)
    draw(q,x,540,size,paper,alpha=at(t,9.1,9.56))
    ctx.restore()
   else:draw(q,x,540,size,paper)
   draw(L('A',**kw),x+dx*size/1000,540,size,fire)
   tag('BEAM',89,89,32,fire,0,at(t,9.55,9.90))
   tag('NORMALPROFIL 28',1829,89,32,paper,1,at(t,9.55,9.90))
 elif t<13:
  # Short personal intertitle with a set-in piece of orange stock.
  ctx.save();b=at(t,12.68,13,ease)
  ctx.translate(960,540);ctx.scale(1+.055*(t-10.75)+b*.2,1+.055*(t-10.75)+b*.2);ctx.translate(-960,-540)
  wipe('AI HELPED ME',960,330,168,10.75,t,paper,920,97)
  u=at(t,11.04,11.39,ramp)
  ctx.translate(960,622+490*(1-u));ctx.rotate(mix(-.133,-.038,u))
  if u>0:
   rect(-772-425*b,-137-610*b,1544+850*b,274+1220*b,fire)
   typeat('DRAW THE REST.',0,0,192,ink,915,94,1460,alpha=1-b)
  ctx.restore()
def versions(t):
 # Consecutive saved builds. The old outline survives for just a few frames.
 runs=[(13,0,'HUTA 5.1'),(13.6,1,'WALTZ WORK 0.60'),(14.05,3,'WALTZ WORK 0.71'),(14.42,4,'WALTZ WORK 0.80'),(14.75,7,'WALTZ WORK 0.82'),(15,10,'WALTZ WORK 0.85'),(15.25,11,'WALTZ WORK 0.86'),(15.5,12,'WALTZ WORK 0.88')]
 n=max(i for i,(start,v,label) in enumerate(runs) if t>=start)
 start,v,label=runs[n];d=t-start
 back(fire)
 h=426;w=550
 if n:
  old=runs[n-1][1]
  draw(L('MARK',w,100,v=old),960,533,h,paper,sw=3,alpha=1-at(d,.09,.38))
 draw(L('MARK',w,100,v=v),960,533,h,ink)
 tag(label,89,92,38,ink,0,w=760)
 tag('DRAWING '+str(n+1).zfill(2),1830,92,38,ink,1,w=760)
 tag('FIRST SKETCH' if n==0 else 'REFINING THE LETTERS',89,992,32,ink,0)
 tag('WEIGHT 550',1830,992,32,ink,1)
def slider(label,v,lo,hi,suffix='',c=ink,b=paper,yy=937):
 # The same fine ticks and local falloff as the site's range input.
 left,right=108,1812; x=mix(left,right,(v-lo)/(hi-lo))
 for i in range(101):
  xx=mix(left,right,i/100)
  h=68;alpha=.26+.70*max(0,1-abs(xx-x)/82)**1.6
  rect(xx-2,yy-h/2,4,h,c,alpha)
 rect(x-13,yy-52,26,104,fire)
 tag(label,left,yy-104,37,c,0,w=650)
 tag(str(round(v))+suffix,right,yy-104,37,c,1,w=650)
def typeset(t):
 ctx=r.ctx
 if t<18.5:
  back(ink)
  # Open onto full rows in reading order, like consecutive printing passes.
  groups=['ABCDEFGHI','JKLMNOPQR','STUVWXYZ','ĄĆĘŁŃÓŚŹŻ']
  for i,s in enumerate(groups):
   y=[175,414,653,913][i]
   q=at(t,16+i*.071,16.48+i*.071,ramp)
   a=at(t,18.07+.053*i,18.42+i*.025,sm)
   ww=[910,775,660,520][i]
   h=[214,214,213,140][i]
   ctx.save();clip(0,max(0,y-142),1920,260)
   typeat(s,960+((-1)**i)*(1950*(1-q)-a*1995),y,h,paper if i!=3 else fire,ww,113,fit=1708,tr=42)
   ctx.restore()
 elif t<20:
  back(paper)
  u=t-18.5
  if u<.55:
   p=at(u,.05,.40,sm)
   q=L('TYPE HERE',685,96)
   h=min(260,1540000/q[1]); dx=q[1]*h/2000
   rect(932-dx,438,(56+dx*2)*p,h+75,fire)
   draw(q,960,475+h/2,h,ink)
   rect(932-dx+(56+dx*2)*p,438,10,h+75,ink)
  else:
   n=sum(t>=t0 for t0 in [19.05,19.11,19.17,19.23,19.29,19.38,19.43,19.49,19.55,19.60,19.65,19.7,19.75])
   for i,s in enumerate(('HEAVY'[:n],'INDUSTRY'[:max(0,n-5)])):
    if not s:continue
    z=typeat(s,960,294+303*i,233,ink,100,125)
    if (n<=5 and i==0) or i==1:
     rect(960+z/2+15,294+303*i-145,13,290,fire)
 elif t<22:
  back(paper)
  u=at(t,20.1,21.7)
  w=round((100+900*u)/10)*10
  for i,s in enumerate(['HEAVY','INDUSTRY']):
   typeat(s,960,294+303*i,233,ink,w,125)
  slider('WEIGHT',w,100,1000)
 elif t<24:
  back(ink)
  u=at(t,22.03,23.72)
  d=80+45*u
  a=at(t,22,22.31,ramp)
  # A fixed cap height makes the full width change visible.
  for i,s in enumerate(['PRECISELY','SLICED']):
   typeat(s,960,282+285*i,231,paper,160,d,fit=1735,tr=10)
  slider('WIDTH',d,80,125,'%',paper,ink)
 elif t<26:
  back(paper)
  k=min(3,int((t-24)*2))
  opts=['BASE','CLASSIC','WIDE','EXTRA']
  kw=dict(w=765,d=94,f='cv04='+str(k))
  q=L('WALTZ',**kw)
  h=min(430,1670000/q[1]);cx=960+loc('WALTZ','W',**kw)*h/1000
  draw(q,960,418,h,ink)
  draw(L('W',**kw),cx,418,h,fire)
  for i,opt in enumerate(opts):
   x=960+(i-1.5)*294
   rect(x-141,758,282,182,fire if i==k else ink)
   typeat('W',x,849,118,ink if i==k else paper,620,100,f='cv04='+str(i))
  tag('ALTERNATES',87,94,34,ink,0)
  tag(opts[k],1833,94,34,ink,1)
 elif t<28:
  back(ink)
  u=at(t,26.02,27.55)
  for i,s in enumerate(['LOOSE','SCREWS']):
   typeat(s,960,274+319*i,257,paper,650,100,hd=u*100,f='HSET=1',tr=17)
  slider('HAND SETTING',100*u,0,100,'',paper,ink)
 else:rollerfilm.scene(r,t-28)
# Use the same SVG prints as the gallery. Each layer has one physical size
# and uniform scale. Defocused copies are downsampled before lens filtering.
@lru_cache(15)
def printimage(name,quality):
 im=Image.open('prints/'+name+'.png').convert('RGB')
 if quality=='mid':im=im.resize((888,1256),Image.Resampling.LANCZOS)
 if quality=='far':im=im.resize((354,500),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(6.5))
 return r.imgC(im)
def printat(name,x,y,h,rot=0,quality='mid',alpha=1):
 c=r.ctx;im=printimage(name,quality);s=h/im.get_height()
 c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s)
 c.translate(-im.get_width()/2,-im.get_height()/2)
 clip(0,0,im.get_width(),im.get_height())
 c.set_source_surface(im,0,0);pat=c.get_source();pat.set_filter(ca.FILTER_BILINEAR);pat.set_extend(ca.EXTEND_PAD)
 c.paint_with_alpha(clamp(alpha));c.restore()
def prints(t):
 ctx=r.ctx
 night='131033';ice='a8aeff';neon='d8ff38'
 names=['shift','weld','balls','temper']
 if t<33.5:
  back(night)
  q=at(t,32,32.46,ramp)
  for i,s in enumerate(('NOCNA','ZMIANA')):
   typeat(s,960+(1-q)*(-1)**i*1830,335+i*400,349,ice if i==0 else neon,870,106,s=-4)
  # The translation is also the fluorescent line in the printed specimen.
 elif t<35:
  back(night)
  z=at(t,33.73,34.66,sm)
  height=2870*exp(logratio(956,2870)*z)
  x=960; y=540-height*.1303*(1-z)
  printat('shift',x,y,height,0,'high')
  # Open on a single line and expose neighbouring weights.
  yy=y+height*.1303
  m=mix(173,1250,at(t,33.67,34.38))
  rect(0,yy-m,1920,-1080,night)
  rect(0,yy+m,1920,1080,night)
 elif t<40:
  # A travelling focal plane. Macro lens on each print, then its complete sheet.
  if t<36.50:key=1;start=35;end=36.5;py=354;big=5350
  elif t<38.0:key=2;start=36.50;end=38;py=493;big=2730
  else:key=3;start=38;end=40;py=247;big=2020
  name=names[key]
  z=at(t,start+.08,start+.82,sm)
  drift=trans(t,start,end)
  b=at(t,39.48,40,sm)
  dest=944
  h=big*exp(logratio(dest,big)*z)
  back(ink)
  printat(name,960+drift*50,542,3180,-.15+.1*drift,'far',.62)
  back(ink,.20)
  for j in [-1,1]:
   near=names[(key+j)%4]
   printat(near,960+j*(1272-141*z)+45*drift,540+j*(198-drift*320),1995-210*z,j*.165+.12*drift,'far',.93)
  x=960+(1-z)*48*sin(pi*drift)
  y=540+h*(.5-py/990)*(1-z)
  printat(name,x,y,h,.034*(1-z)*(-1 if key%2 else 1),'high')
  if b>0:
   back(ink,b)
   wall(b)
 elif t<42:
  back(ink);wall(1,t-40)
 else:
  back(ink)
  # Return to the first shot. The question takes the place of its two lines.
  u=at(t,42,42.55,ramp)
  h=318*u
  ctx.save();clip(0,540-h/2,1920,h)
  photo('np28',510+215*(t-42),490,1.52,a=.86,outline=.95,weight=3.6,col=fire)
  ctx.restore()
  wipe('WHAT WILL',960,209,249,42,t,paper,940,106)
  wipe('YOU MAKE?',960,866,253,42.41,t,paper,940,108)
def logratio(a,b):return r.log(a/b)
def wall(u,d=0):
 q=1-u
 for i,name in enumerate(['temper','balls','weld','shift']):
  x=960+(i-1.5)*(467+390*q+7*d)
  y=540+q*(1 if i%2 else -1)*(260+i*60)
  printat(name,x,y,636+9*d+72*q,(i-1.5)*q*.11,'mid',u)
 tag('WALTZ WORK',42,72,28,paper,0,u)
 tag('IN USE',1878,72,28,paper,1,u)
@lru_cache(1)
def footer():
 tree=ET.parse(root/'signature.svg')
 return [(float(re.search(r'translate\(([-\d.]+)',p.attrib['transform'])[1]),r.svgpath(p.attrib['d'])) for p in tree.iter() if 'd' in p.attrib]
def finish(t):
 back(ink)
 ctx=r.ctx
 # Keep every path and offset from the site's actual signature.
 scale=1722/747.431007
 for i,(x,p) in enumerate(footer()):
  u=at(t,44+.038*i,44.46+i*.038,ramp)
  ctx.save();clip(0,340,1920,274);ctx.translate(99+scale*x,355+283*(1-u));ctx.scale(scale,scale)
  ctx.append_path(p);color(paper);ctx.fill();ctx.restore()
 w=at(t,44.42,44.72,ramp)
 rect(1834,537,48*w,48*w,fire)
 tag('VARIABLE DISPLAY TYPE',98,111,32,paper,0,at(t,44.21,44.62))
 tag('WES OUDSHOORN',1822,111,32,paper,1,at(t,44.24,44.65))
 q=at(t,44.74,45.25,ramp)
 typeat(URL,960,763+45*(1-q),56,fire,603,97,fit=1718,tr=22,alpha=q)
def compose(t):
 if t<13:found(t)
 elif t<16:versions(t)
 elif t<32:typeset(t)
 elif t<44:prints(t)
 else:finish(t)
