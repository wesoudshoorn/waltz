"""python overlay.py REFERENCE.ttf CANDIDATE.ttf OUT.png MODE: before and after with points, or a zoomed overlay."""
import sys,importlib.util,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
A,B,out,mode=sys.argv[1:5];here=Path(__file__).resolve().parent;sys.argv=['',A,B]
def load(n):
 s=importlib.util.spec_from_file_location(n,here/(n+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
M=load('measure');FA,FB=M.Face(A),M.Face(B)
font=lambda z:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',z)
INK=(20,20,20);BLUE=(0,90,255);RED=(230,40,30)
def draw(d,rings,to,fill=None,line=None,w=2,dots=None,r=5):
 for p,fl in rings:
  q=[tuple(to(x)) for x in M.trace(p,fl)];d.line(q+[q[0]],fill=line,width=w,joint='curve')
  if dots:
   for x,f in zip(p,fl):
    a,b=to(x)
    if f:d.ellipse([a-r,b-r,a+r,b+r],fill=dots)
    else:d.ellipse([a-r,b-r,a+r,b+r],fill='white',outline=dots,width=2)
if mode=='points':
 im=Image.new('RGB',(2400,1200),'white');d=ImageDraw.Draw(im);loc=M.norm(dict(wght=400,wdth=100,RNDS=50));a,b=FA.at(loc),FB.at(loc)
 for row,(F,pos,name,col) in enumerate([(FA,a,'0.88',INK),(FB,b,'curves',BLUE)]):
  d.text((40,60+row*580),name,fill=col,font=font(52))
  for i,n in enumerate(['O','B','eight','eight.beam']):
   R=F.rings(n,pos);k=.46;X=330+i*520;Y=535+row*580
   draw(d,R,lambda p:(X+p[0]*k,Y-p[1]*k),line=col,w=3,dots=col,r=5);d.text((X+350,Y-60),str(sum(len(p) for p,_ in R)),fill=col,font=font(48))
else:
 T=json.load(open(mode));im=Image.new('RGB',(2400,1200),'white');d=ImageDraw.Draw(im);C=load('check_master')
 D=C.drawn if hasattr(C,'drawn') else None;loc=M.norm(dict(wght=600,wdth=100,RNDS=25));a,b=FA.at(loc),FB.at(loc)
 direct=[(np.stack([q[:,0]+57,1000-q[:,1]],1),fl) for q,fl in D(T['8|poster|0']['path'])]
 for X,k,cx,cy in ((40,1.0,0,1010),(1000,3.1,250,500)):
  to=lambda p:(X+(p[0]-cx)*k,(60 if k<2 else 0)+(cy-p[1])*k)
  lay=Image.new('RGB',im.size,'white');e=ImageDraw.Draw(lay)
  draw(e,direct,to,line=(40,170,80),w=3);draw(e,FA.rings('eight',a),to,line=INK,w=4);draw(e,FB.rings('eight',b),to,line=BLUE,w=4)
  x0,x1=(0,960) if k<2 else (1000,2400);im.paste(lay.crop((x0,0,x1,1200)),(x0,0))
 for i,(t,c) in enumerate([('0.88',INK),('curves',BLUE),('drawn directly',(40,170,80))]):d.text((60,1090+0*i) if 0 else (60+i*230,1120),t,fill=c,font=font(40))
im.save(out)
