"""Choose. 16 beats in a single typecase.
Run from this folder with development-display/film on PYTHONPATH.
The local history/ and raw.so links are the same ones used by ../press.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'press'))
from tools2 import *
from PIL import ImageDraw

WEIGHT,WIDTH,TRACK=680,92,-31
AXES=dict(wght=WEIGHT,wdth=WIDTH,RNDS=50,XBAR=0,HAND=0,slnt=0)
CHARS='WALTZ'
FEATURES=['cv04','cv01','cv10','cv11']
# The L's first option in the Playground is its plain alternate, same drawing as base.
OPTIONS=[[(0,'BASE'),(1,'CLASSIC'),(2,'WIDE'),(3,'EXTRA')],
         [(0,'BASE'),(1,'WIDE'),(2,'EXTRA')],
         [(1,'PLAIN'),(2,'RETURNS')],
         [(0,'BASE'),(1,'WIDE')]]
BEATS=(12,60,96,120)
INSET=48
MEASURE=1080-2*INSET
PANEL=289
GY=367
PY0=592

# Lift the kerning and glyphs together out of a single HarfBuzz run.
@lru_cache(None)
def proofstate(choices):
 ft={FEATURES[i]:o[n][0] for i,(o,n) in enumerate(zip(OPTIONS,choices))}
 ft.update(kern=1,calt=1,dlig=0)
 key=','.join('%s=%d'%it for it in ft.items())
 run=r.font[12].shape(CHARS,AXES,ft)
 word=L(CHARS,WEIGHT,WIDTH,tr=TRACK,f=key)
 placed=[]
 off=-word[2]
 for j,(c,g) in enumerate(zip(CHARS,run)):
  assert r.font[12].shape(c,AXES,ft)[0].name==g.name
  shape=L(c,WEIGHT,WIDTH,f=key)
  placed.append((shape,off+g.dx+shape[2]))
  off+=g.adv+TRACK
 assert abs(placed[-1][0][1]+placed[-1][1]-word[1])<.2
 return placed,word[1]

def bisect(c):
 # Exact de Casteljau subdivision, for W's single vs double-cornered joins.
 z=np.array(c,dtype=float).reshape(4,2)
 a=(z[:-1]+z[1:])*.5;b=(a[:-1]+a[1:])*.5;m=(b[0]+b[1])*.5
 return (tuple(np.array([z[0],a[0],b[0],m]).ravel()),
         tuple(np.array([m,b[1],a[2],z[3]]).ravel()))
def extra(x,y):return [(x,y)*4]*2

@lru_cache(None)
def topology(glyph,option):
 # Path correspondences used only while a selection travels. All stops, including
 # every held frame, render directly from the production font.
 q=L(CHARS[glyph],WEIGHT,WIDTH,f=FEATURES[glyph]+'='+str(OPTIONS[glyph][option][0]))
 curves=[];ring=[]
 for n,p in q[0]:
  if n in (0,1):pt=p
  elif n==2:ring.append(pt+p);pt=p[-2:]
  elif n==3:curves.append(ring);ring=[]
 if glyph==0:
  targets={13:[0,3,8],14:[0,3],16:[]}[len(curves[0])]
  curves[0]=[s for i,p in enumerate(curves[0]) for s in (bisect(p) if i in targets else (p,))]
 if glyph==2 and not option:
  u=curves[0]
  curves[0]=extra(u[0][0],135)+u[:2]+extra(u[1][6],135)+[u[2]]+extra(u[3][6]-135,865)+u[3:]
 if glyph==3 and not option:
  u=curves[0]
  curves[0]=extra(u[0][0]-135,135)+u[1:5]+extra(u[5][6]+135,135)+u[5:]+u[:1]
 return [np.array(c) for c in curves]

def linked(j,a,b,u,qa,qb):
 if a==b or u<=0:return qa
 if u>=1:return qb
 k=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 for A,B in zip(topology(j,a),topology(j,b)):
  assert A.shape==B.shape
  body=A*(1-u)+B*u
  k.move_to(*body[0,:2])
  for seg in body:
   k.line_to(*seg[:2]);k.curve_to(*seg[2:])
  k.close_path()
 return (k.copy_path(),0,mix(qa[2],qb[2],u),0,1000)

def curve(x):
 x=clamp(x)
 return x*x/(x*x+(1-x)**2)
def season(t):
 old=(0,0,0,0)
 for j,o in enumerate(OPTIONS):
  for k in range(1,len(o)):
   tick=BEATS[j]+12*k
   new=old[:j]+(k,)+old[j+1:]
   if t<tick:return old,new,at(t,tick-(6 if j<2 else 7),tick,curve)
   old=new
 return old,(0,0,0,0),at(t,174,191,curve)

def mask(left,right,lit,base):
 # A hard-edged travelling selection window. Repaint the strokes once,
 # preserving the antialiasing of the original paths around the mask.
 mat=ca.LinearGradient(left,0,max(left+.0001,right),0)
 for x,c in ((0,base),(0,lit),(1,lit),(1,base)):
  mat.add_color_stop_rgb(x,*r.val(c))
 return mat
def paint(q,x,y,h,mat,align=.5):
 draw(q,x,y,h,ink,align=align,mode='path')
 r.ctx.set_source(mat);r.ctx.fill()

def hero(t,opening):
 a,b,u=season(t)
 A,wa=proofstate(a);B,wb=proofstate(b)
 H=1000*MEASURE/mix(wa,wb,u)
 y=mix(540,GY,opening)
 for j,((qa,xa),(qb,xb)) in enumerate(zip(A,B)):
  q=linked(j,a[j],b[j],u,qa,qb) if j<4 else qa
  x=INSET+mix(xa,xb,u)*H*.001
  # One moving lacquer mask holds the active glyph in orange. Never fade
  # the two inks into brown. Wipe into the next glyph as the plate advances.
  if j<4:
   start=BEATS[j];end=BEATS[j+1] if j<3 else 156
   head=at(t,start-8,start,curve)
   tail=at(t,end-(8 if j<3 else 11),end,curve)
   if head>tail:
    span=mix(qa[1],qb[1],u)*H*.001+2
    paint(q,x,y,H,mask(x-1+span*tail,x-1+span*head,hot,ink),align=0)
    continue
  draw(q,x,y,H,ink,align=0)

@lru_cache(None)
def options(j):
 out=[]
 for n,label in OPTIONS[j]:
  q=L(CHARS[j],WEIGHT,WIDTH,f='%s=%d'%(FEATURES[j],n))
  out.append((q,label))
 h=(164,177,179,179)[j]
 widths=[q[1]*h*.001 for q,_ in out]
 padding=(MEASURE-sum(widths))/len(widths)
 edges=[0]
 for amount in widths:edges.append(edges[-1]+amount+padding)
 return out,h,edges

def row(t,j,enter,exit):
 dx=(1-enter-exit)*(MEASURE+6)
 forms,h,edges=options(j);gap=6
 move(INSET+dx,PY0)
 crop(0,0,MEASURE,PANEL)
 # A single orange shuttle advances across the typecase. Its front moves
 # one frame before its rear, then the selected letter locks into the word.
 pos=0;end=edges[1]
 for i in range(1,len(forms)):
  hit=BEATS[j]+12*i
  span=6 if j<2 else 7
  pos+=(edges[i]-edges[i-1])*at(t,hit-span+.33,hit,curve)
  end+=(edges[i+1]-edges[i])*at(t,hit-span-.66,hit-.33,curve)
 # The orange selection moves freely across the join between plates, even
 # as the letter count changes. Exactly one choice stays illuminated.
 if enter<1:end*=enter
 if exit>0:pos=mix(pos,MEASURE,exit)
 rect(0,0,MEASURE,PANEL,ink)
 rect(pos,0,end-pos,PANEL,hot)
 mat=mask(pos,end,ink,light)
 for i,(q,name) in enumerate(forms):
  x=(edges[i]+edges[i+1])*.5
  paint(q,x,121,h,mat)
  paint(L(name,540,99,tr=38),x,239,30,mat)
 for x in edges[1:-1]:rect(x-gap/2,0,gap,PANEL,light)
 pop();pop()

def scene(sec):
 t=sec*30
 back(light)
 opening=at(t,1,12,curve)-at(t,144,156,curve)
 hero(t,opening)
 if opening>0:
  show=at(t,2,12,curve)-at(t,144,155,curve)
  if show:
   crop(INSET,PY0+(1-show)*PANEL*.5,MEASURE,show*PANEL)
   for j in range(4):
    enter=at(t,BEATS[j]-8,BEATS[j],curve) if j else 1
    exit=at(t,BEATS[j+1]-8,BEATS[j+1],curve) if j<3 else 0
    if enter>0 and exit<1:row(t,j,enter,exit)
   pop()

def still(f,n):
 v=make(scene,f/30,n)
 return Image.frombuffer('RGB',(n,n),v.get_data(),'raw','BGRX',0,1)
def proof(seq):
 n=235
 k=Image.new('RGB',(5*(n+4),math.ceil(len(seq)/5)*(n+24)),'#454545')
 p=ImageDraw.Draw(k)
 for i,f in enumerate(seq):
  x=i%5*(n+4);y=i//5*(n+24)
  k.paste(still(f,n),(x,y));p.text((x+5,y+n+4),str(f),fill='white')
 k.save('choose.jpg',quality=95)
if __name__=='__main__':
 if len(sys.argv)>1:
  seq=list(map(int,sys.argv[2:])) if len(sys.argv)>2 else [0,12,24,36,48,58,64,72,84,96,108,120,132,156,183]
  proof(seq)
  for c,f in zip('abc',[38,86,110]):still(f,1080).save('choose-'+c+'.webp',quality=100,lossless=True)
 else:output(scene,'choose',6.4,grain=0,samples=6,shutter=.285)
