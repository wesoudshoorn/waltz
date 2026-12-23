from press import *
paper='F9F0DC'
orange='FF390F'
red='F7290A'
coal='161310'
cache={}
@lru_cache(30)
def plate(key,kind=0):
 rec=r.refs[key]
 box=[c for c in rec['items'] if c[0]=='A'][0][1:]
 im=Image.open(rec['photo']).convert('L')
 x,y,X,Y=box
 h=Y-y;xa=(x+X)/2;ya=(Y+y)/2
 pad=1.30*h
 tmp=im.crop((xa-pad,ya-pad,xa+pad,ya+pad))
 prep=ImageOps.autocontrast(tmp,cutoff=3)
 size=1360
 arr=np.array(prep.resize((size,size),Image.Resampling.BICUBIC),dtype='f')/255
 # Continuous-tone contact prints with a diagonal screen.
 gy,gx=np.ogrid[:size,:size];gx=gx.astype('f');gy=gy.astype('f')
 a=.267
 dot=(np.sin((gx*cos(a)+gy*sin(a))*1.47)+np.sin((gx*sin(a)-gy*cos(a))*1.47))
 rng=np.random.default_rng(221)
 grit=rng.normal(0,1,arr.shape).astype('f')
 if kind==1: arr=1-arr
 if kind==2:arr=arr*.8+.14
 shade=np.clip((1.14*(arr-.46)+.45+dot*.12+grit*.055),0,1)
 col1=np.frombuffer(bytes.fromhex(coal),dtype='uint8').astype('f')
 col2=np.frombuffer(bytes.fromhex(paper if kind!=2 else orange),dtype='uint8').astype('f')
 data=np.zeros((size,size,4),dtype='uint8')
 for k in range(3):data[:,:,k]=np.round(col1[2-k]+(col2[2-k]-col1[2-k])*shade)
 cache[(key,kind)]=data
 return ca.ImageSurface.create_for_data(data,ca.FORMAT_RGB24,size,size)
def printPhoto(key,h=620,x=540,y=540,angle=0,kind=0):
 c=r.ctx
 im=plate(key,kind); w=im.get_width()
 place(x,y,2.6*h/w,angle)
 c.set_source_surface(im,-w/2,-w/2);c.get_source().set_extend(ca.EXTEND_REFLECT);c.get_source().set_filter(ca.FILTER_BILINEAR);c.paint();pop()
@lru_cache(64)
def fractal(seed,n=420):
 rng=np.random.default_rng(seed)
 return np.sum([amp*np.interp(np.arange(n),np.linspace(0,n,nodes),rng.normal(0,1,nodes)) for amp,nodes in ((9,8),(4,21),(2,50),(1.8,132),(1.3,400))],axis=0)
def scrapedge(seed,x0,y0,x1,y1,n=420,m=1):
 c=r.ctx
 ax=x1-x0;ay=y1-y0
 d=sqrt(ax**2+ay**2)
 for i,x in enumerate(fractal(seed,n)):
  a=i/(n-1)
  c.line_to(x0+ax*a+ay/d*x*m,y0+ay*a-ax/d*x*m)
def scrap(i,w,h,m=1):
 c=r.ctx
 cells=[(-w,-h),(w,-h),(w,h),(-w,h),(-w,-h)]
 c.new_path()
 for j,((x,y),(xx,yy)) in enumerate(zip(cells,cells[1:])):
  scrapedge(i*13+j,x,y,xx,yy,220,m)
 c.close_path()
def loupe(t):
 c=r.ctx
 # Hold the crossbar under the lens as we see further out.
 t=t-4.8 if t>4 else t
 u=at(t,.02,1.28,eased)
 v=at(t,.78,1.22,eased)
 a=-.58*(1-u)+.022*u+.41*sin(pi*t/1.2)*(1-u)
 h=zoom(2480,633,u)
 # off centre, revealing the paint seam at first
 x=540-538*(1-u)+296*t*(1-u)
 y=540+21*(1-u)-163*t*(1-u)
 printPhoto('np28',h,x,y,a,1)
 back(coal,.82)
 rx=505+35*u;ry=509+31*u
 radius=304+177*u+388*v
 circ(rx,ry,radius+17,orange,sw=3.4)
 circ(rx,ry,radius+13,coal,sw=17)
 circ(rx,ry,radius+7,paper,sw=1.6)
 for k in range(2):
  place(rx,ry,1,a+k*pi)
  rect(radius-8,-3,44,6,orange)
  pop()
 c.save();c.new_path();c.arc(rx,ry,radius,0,tau);c.clip()
 printPhoto('np28',h*(1.08-.08*u),x,y,a)
 # Just a fragment of the actual glyph
 draw(F('A',535,f='ss11=1'),x,y,h*(1.08-.08*u),orange,sw=5.8,alpha=1-u,angle=a)
 pop()
 # panning movable inscription locator
 progress=clamp((t-.07)*1.05)
 if 0<progress<1:
  place(rx,ry,1,.36*(1-u))
  x=-radius-96+(radius+96)*progress*2
  rect(x,-radius-40,3,2*radius+80,orange,.88)
  rect(x-11,-radius-40,25,11,orange)
  rect(x-11,radius+29,25,11,orange)
  pop()
def deck(t):
 c=r.ctx
 printPhoto('np28',633,540,540,.022)
 cards=[(1.2,'rail36',1,580,404,-.136,600,0),(1.6,'ref06a',0,320,470,.112,595,1),(1.9,'rail37',2,590,322,-.25,562,2),(2.1,'ref06b',1,365,297,.113,538,3),(2.23,'ref04',0,390,330,-.105,511,2),(2.366,'np28',0,297,358,.042,494,0)]
 # Shared paper jolt from a contact force at the corner of the stack.
 for i,(start,key,kind,w,h,a,size,ang) in enumerate(cards):
  if t<start-.067:break
  e=1-at(t,start-.067,start+.058,eased)
  force=sum(exp(-23*(t-tt))*sin((t-tt)*59+k*.17) for k,(tt,*etc) in enumerate(cards[i:]) if t>=tt)
  dx=1060*e*cos(ang*pi/2);dy=1050*e*sin(ang*pi/2)
  place(540+dx+force*15,540+dy+force*7,1,a+.1*e+force*.025)
  for offset,depth,op in [(19,26,.19),(13,16,.18),(6,11,.24),(4,5,.48),(0,0,1)]:
   place(offset,depth)
   scrap(i,w,h,.71)
   color(coal if offset else paper,op)
   c.fill();pop()
  scrap(i,w-14-i,h-14,.98)
  c.clip()
  printPhoto(key,size,0,0,0,kind)
  pop()
 # pencil loop
 u=at(t,2.093,2.78)
 if u:
  place(540,540,1,-.32)
  c.set_operator(ca.OPERATOR_MULTIPLY)
  c.set_line_cap(ca.LINE_CAP_ROUND);c.set_line_join(ca.LINE_JOIN_ROUND)
  for j in range(6):
   seed=random.Random(13+j); n=400
   dx=seed.gauss(0,3);dy=seed.gauss(0,6)
   c.new_path()
   for k in range(round(n*u)):
    v=k/n
    phi=tau*(v*1.3-.28)
    c.line_to(dx+cos(phi)*(259+25*v+11*sin(11*v))+seed.gauss(0,1),dy+sin(phi)*(320-50*v+16*cos(10*v))+seed.gauss(0,1))
   color('FF2014',.92 if not j else .69);c.set_line_width(8.5 if not j else 2.5);c.stroke()
  pop()
def transfer(t):
 c=r.ctx
 u=at(t,2.606,3.2,eased)
 a=.042*(1-u)
 h=494+259*u
 q=F('A',540,f='ss11=1')
 if t>=3.33:
  u=at(t,3.97,4.72,eased)
  h=753+36*exp(-9*(t-3.33))*sin((t-3.33)*32)
  c.save()
  z=zoom(1,8,u)
  c.translate(540,411+129*(1-1/z));c.scale(z,z);c.rotate(-.31*u);c.translate(-540,-411)
  back(orange)
  # A misregistered second impression settles into place.
  twist=1-at(t,3.33,3.63,snap)
  draw(q,540-34*twist,540+22*twist,h,coal,angle=-.023*twist)
  draw(q,540,540,h,paper)
  c.restore()
  v=at(t,4.0,4.75,eased)
  if v:
   c.save()
   size=zoom(37,1200,v)*at(t,4,4.13)
   cx,cy=540,411+129*(1-1/z)
   c.arc(cx,cy,size,0,tau);c.clip()
   place(540,cy,.32+.68*v,.32*(1-v))
   c.translate(-540,-540)
   loupe(t)
   pop();pop()
 else:
  # Reveal a zippering seam before pulling the print apart.
  split=at(t,2.48,2.606)
  if split<1:
   deck(t)
   c.rectangle(0,0,1080,1080*split)
   c.clip()
  printPhoto('np28',h,540,540,a)
  draw(q,540,540,h,orange,sw=7,angle=a)
  for k in range(2):
   place(540,540,1,-.27+k*pi)
   x=12+782*u
   for offset,col in [(21,coal),(14,paper),(-2,None)]:
    place(x-offset,0)
    c.new_path();scrapedge(24+k,0,-850,0,850)
    c.line_to(1100,850);c.line_to(1100,-850);c.close_path();c.clip()
    if col:back(col,.56 if col==coal else 1)
    else:
     c.translate((x-offset)*.94*at(t,2.606,2.71),0)
     c.rotate((-.27+k*pi)*-1); c.translate(-540-(x-offset)*cos(-.27+k*pi),-540-(x-offset)*sin(-.27+k*pi))
     deck(t)
    pop()
   pop()
def analog(t):
 c=r.ctx
 if t<1.2:loupe(t)
 elif t<2.5:deck(t)
 else:
  transfer(t)
if __name__=='__main__':
 if 'render' in sys.argv:render(analog,'palimpsest',144,lambda t:(3,.37) if t<1.2 or t>4.0 else (2,.24) if 1.2<=t<2.41 or 2.6<t<3.05 else (1,0),grain=10)
 else: proof(analog,[.01,.36,.48,.69,.9,1.17,1.30,1.65,1.95,2.16,2.31,2.43,2.50,2.59,2.67,2.75,2.82,2.96,3.05,3.19,3.34,3.99,4.22,4.37,4.49,4.52,4.56,4.6,4.69,4.8],'pal')
