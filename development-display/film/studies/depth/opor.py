from typekit import *
soft=ct.CDLL('./optics.so').soften
soft.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]
blue=rgb("393cff")
acid=rgb("E8FF29")
lilac=rgb("E4CBFF")
navy=rgb("070633")
white=rgb("fffeF4")
bleu=rgb("0026FF")
colors=[acid,lilac,acid,lilac]
params=[('O',850,106,0),('P',760,120,50),('Ó',925,111,60),('R',840,114,50)]
def draw(t,n):
 surf=ca.ImageSurface(ca.FORMAT_RGB24,n,n); c=ca.Context(surf); c.scale(n,n)
 c.set_source_rgb(*navy);c.paint()
 # A travelling optical axis keeps the next stroke in its predecessor's hollow.
 tx=.5+.023*sin(pi*t/1.2)
 ty=.5-.027*cos(pi*t/1.2)
 for current in range(floor(t/1.2)-2,floor(t/1.2)+2):
  age=t-current*1.2
  idx=current%4
  v=quint(age,-.27,.22)*(1-quint(age,.45,.94))
  ty-=[0,.173,-.136,.161][idx]*v
 for current in range(floor(t/1.2)+1,floor(t/1.2)-2,-1):
  age=t-current*1.2
  if age>1.68 or age< -1.17:continue
  idx=current%4
  letter,w,d,r=params[idx]
  path,width,left,top,btm=shape(letter,w,d,rnd=r)
  # The camera starts fast and brakes to let each new letter resolve.
  ease=quint(age,-.48,.22)
  away=quint(age,.49,1.52)
  depth=-.308+.235*age-1.85*(1-ease)+3.76*away
  cap=exp(depth)*[1.,1.,.70,1.][idx]
  theta=(-1.27+.12*idx)*(1-ease)+1.59*away+.16*(age-.23)
  # Two consecutive turns in each direction, with a still line across the read.
  if idx==2:theta-=away*3.10
  if idx==3:theta=-theta
  ax=width*.5+left
  ay=[500,275,500,282][idx]
  # Track the actual hole on the fast section, then sight the true silhouette.
  cx=tx
  cy=ty
  color=colors[idx]
  radius=round(n/1080*(7*S(cap,1.18,7.5)+1.8*S(age,-.34,-1.08)))
  store=c
  if radius>0 or age<-.92 or age>1.36:
   nn=round(n*.5) if radius>5 else n
   work=ca.ImageSurface(ca.FORMAT_ARGB32,nn,nn)
   c=ca.Context(work);c.scale(nn,nn)
   radius=max(1,int(radius*nn/n))
  if cap<.13:color=blend(blue,color,sat((cap-.02)*10))
  for layer in range(12,-1,-1):
   s=cap*exp(-layer*.138)
   if s<.009 or s>13:continue
   ang=theta-layer*(.105*cos(tau*(t-.98)/4.8)+.036*sin(tau*t/2.4))
   # Independent letter portraits turn into a common corkscrew.
   c.save();c.translate(cx,cy);c.rotate(ang);c.scale(s/1000,s/1000);c.translate(-ax,-ay)
   c.append_path(path);c.set_line_join(ca.LINE_JOIN_ROUND)
   if layer==0:
    gradient=ca.LinearGradient(ax-250,ay-450,ax+240,ay+400)
    shine=blend(color,white,.22*sat(sin(tau*t/1.2)))
    gradient.add_color_stop_rgb(0,*shine)
    gradient.add_color_stop_rgb(1,*color)
    c.set_source(gradient);c.fill()
   else:
    ink=blend(bleu,navy,(layer/13)**1.45)
    c.set_source_rgb(*ink);c.fill_preserve()
    c.set_line_width(5+.91/s)
    c.set_source_rgb(*blend(lilac if idx%2 else acid,ink,.05+.85*layer/13));c.stroke()
   c.restore()
  if radius>0 or age<-.92 or age>1.36:
   work.flush()
   pixels=np.frombuffer(work.get_data(),np.uint8)
   soft(pixels.ctypes.data,nn,radius);work.mark_dirty()
   c=store;c.save();c.scale(1/nn,1/nn);c.set_source_surface(work,0,0);c.get_source().set_extend(ca.EXTEND_PAD);c.paint_with_alpha(S(age,1.67,1.36)*S(age,-1.17,-.92));c.restore()
 return surf
if __name__=='__main__':
 if len(sys.argv)==1:sheet('opor',[i*.2 for i in range(24)],draw,270,6)
 else:encode('opor',144,draw,sub=4,shutter=.42,noise=15)
