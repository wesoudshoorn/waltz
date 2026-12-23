from tools2 import *
from math import *
from pathlib import Path
import sys,os
from functools import lru_cache
import importlib.util
def module(src,where,**options):
 spec=importlib.util.spec_from_file_location(src,Path(r.__file__).parent/where)
 m=importlib.util.module_from_spec(spec);m.__dict__.update(options);spec.loader.exec_module(m);return m
def ev(t,a,b):return at(t,a,b,lambda t: t**3*(10+t*(-15+6*t)))
def fast(t,a,b):return at(t,a,b,snap)
def glide(t,a,b):return at(t,a,b,lambda u: u**2/(u*u+(1-u)**3.4))
def bump(t,a,lead=.24,tail=.5):return at(t,a-lead,a)-at(t,a,a+tail)
def fit(s,x,y,width,col=ink,w=800,d=96,tr=-20,al=.5,a=1,**kw):
 q=L(s,w,d,tr=tr,**kw)
 h=1000*width/q[1];draw(q,x,y,h,col,alpha=a,align=al)
 return h
def setlogo(x,y,h,a=1,c=hot):
 if h<=0 or a<=0:return
 move(x,y,h/1000)
 k=r.ctx
 k.new_path()
 for i,(mx,my) in enumerate(((377,-377),(377,377),(-377,377),(-377,-377))):
  k.arc(mx,my,123,(i-1)*pi/2,i*pi/2)
 k.close_path()
 # Knock out both real alternate Ws so their interiors show the stock below.
 p,w,left,_,_=L('WW',940,100,tr=-42,f='cv04=1')
 k.save();k.scale(824/w,824/w);k.translate(-left-w/2,-500);k.append_path(p);k.restore()
 k.set_fill_rule(ca.FILL_RULE_EVEN_ODD);color(c,a);k.fill()
 pop()
def centers(s,w=500,d=100,tr=0,f='',hd=0,rn=50,xb=0):
 run=r.font[12].shape(s,dict(wght=w,wdth=d,RNDS=rn,XBAR=xb,slnt=0,HAND=hd),r.faces.args_list(f))
 q=L(s,w,d,tr=tr,f=f,hd=hd,rn=rn,xb=xb)
 x=-q[2]-q[1]*.5
 coords=[]
 for ch,g in zip(s,run):
  p=L(ch,w,d,f=f,hd=hd,rn=rn,xb=xb)
  coords.append((p,(x+p[2]+g.dx+p[1]*.5)*.001))
  x+=g.adv+tr
 return coords
def preview(func,beats,n=400,cols=4,path='inspect.jpg'):
 h=int(n*9//16); out=Image.new('RGB',(cols*(n+2)-2,(h+2)*ceil(len(beats)/cols)-2),'#666')
 for i,b in enumerate(beats):
  r.init(2*n);func(b);r.canvas.flush()
  im=Image.frombuffer('RGB',(2*n,2*h),r.canvas.get_data(),'raw','BGRX',0,1).resize((n,h),Image.Resampling.LANCZOS)
  out.paste(im,((n+2)*(i%cols),(h+2)*(i//cols)))
 out.save(path,quality=91)
