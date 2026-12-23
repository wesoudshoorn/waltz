import numpy as np
import math,sys
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import gaussian_filter as blur,distance_transform_edt as edt
font=sys.argv[1]
def mask(s,cap,w=760,d=100,feat=None):
 f=ImageFont.truetype(font,round(cap*1.4))
 f.set_variation_by_axes([w,d,50,0,0,0])
 b=f.getbbox(s,features=feat);im=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20))
 ImageDraw.Draw(im).text((10-b[0],10-b[1]),s,255,f,features=feat)
 return im.crop(im.getbbox())
def put(m,L,x,y,a=0):
 if a:L=L.rotate(a,resample=Image.Resampling.BICUBIC,expand=True)
 m.paste(L,(round(x-L.width/2),round(y-L.height/2)))
def sdf(m):
 b=np.asarray(m)>=128
 return (edt(b)-edt(~b)).astype('f')
def noise(n,d):
 p=rg.standard_normal((d,d),dtype='f')
 if d==n:return p
 return np.asarray(Image.fromarray(p).resize((n,n),Image.Resampling.BICUBIC))
def sat(x):return x.clip(0,1)
def relief(n=3072):
 a=mask('A',1480,733,100,['ss11']);print('A',a.size,flush=True)
 m=Image.new('L',(n,n));put(m,a,n/2,n/2+16)
 b=sdf(m);del m
 grain=noise(n,126)*0.62+noise(n,490)*0.45+noise(n,1010)*0.24+noise(n,3072)*.15
 b+=grain*1.18
 slope=sat((b+37)/71)
 h=89*blur(np.sqrt(1-(1-slope)**2),3)
 fac=sat((b-30)/24)
 # machine-cut ring and a second fine concentric hairline
 coord=np.arange(n,dtype='f')-n/2+.5
 r=np.hypot(coord[None,:],coord[:,None])
 edge=np.maximum(16-np.abs(r-1070),4-np.abs(r-1110))
 h+=15*blur(np.sqrt(1-(1-sat((edge+4)/9))**2),1)
 fac=np.maximum(fac,sat((edge-1)*.25))
 # cast plate with milled inscription around the rim
 m=Image.new('L',(n,n))
 def arc(s,arclen,offset,radius,cap):
  L=[mask(c,cap,690) if c!=' ' else None for c in s]
  widths=np.array([l.width if l else cap*.4 for l in L])
  pad=(arclen*radius-widths.sum())/(len(L)-1)
  tsp=np.cumsum(widths+pad)-.5*widths-pad
  below=offset==math.pi
  for a,l in zip((tsp/radius-arclen*.5)*(-1 if below else 1)+offset,L):
   if l:put(m,l,n*.5+radius*math.sin(a),n*.5-radius*math.cos(a),-math.degrees(a)+(180 if below else 0))
 for o,txt,s in [(0,'WALTZ WORK',1.21),(math.pi,'HUTA KRÓLEWSKA',1.55),(math.pi/2,'NP 28',.56),(-math.pi/2,'NP 28',.56)]:
  arc(txt,s,o,1220,114)
 for a in [0.94,2.11,-.94,-2.11]:
  put(m,Image.new('L',(28,28),255),n*.5+1220*math.sin(a),n*.5-1220*math.cos(a),-math.degrees(a))
 blet=sdf(m);del m
 ledge=np.maximum(8-np.abs(r-1333),14-np.abs(r-1367))
 blet=np.maximum(blet,ledge)
 h+=blur(12*np.sqrt(1-(1-sat((blet+6)/11))**2),1.05)
 fac=np.maximum(fac,sat((blet-1)*.2))
 # rim rolloff
 h-=sat((r-1396)/28)**2*36
 # sparse pin holes and coarse inclusions
 p=blur(sat((noise(n,510)-1.69)*.98),1.3)*1.4+sat((noise(n,1276)-1.29)*.9)*.73
 salt=noise(n,n)
 f=noise(n,64)*.9+noise(n,258)*.32+grain*.38+salt*.17
 scratches=Image.new('L',(n,n));pencil=ImageDraw.Draw(scratches)
 for i in range(4600):
  x,y=rg.uniform(0,n,2);ang=rg.normal(.29,.12) if i<1800 else rg.uniform(0,6.28);l=rg.exponential(35)
  pencil.line((x,y,x+math.cos(ang)*l,y+math.sin(ang)*l),int(rg.uniform(50,255)),width=int(1+rg.uniform(0,1)**6*3))
 lines=blur(np.asarray(scratches).astype('f')/255,.68)
 # very fine milled top with circular marks and fine chatter
 br=rg.standard_normal(7000,dtype='f')
 s=np.interp((r+.18*grain)*1.58,np.arange(len(br)),br).astype('f')
 h+=(grain*.71-p*.91+.23*f+salt*.082)*(1-.93*fac)+fac*(.099*s+.018*salt+.036*grain)-lines*(.49+.39*(1-fac))
 h=blur(h,.59)
 v,u=np.gradient(h)
 cavity=blur(h,7)-h
 ambient=sat(.68+.048*f-.143*p-.027*cavity-.1*lines)
 data=np.stack((h,u,v,fac,ambient),axis=2)
 data.astype('f').tofile('die.raw')
def drums():
 # 5 independent rings, each with index characters 0, 3, 6 on the reading line
 seq=['1930S','09271','PRESS','STEEL','HOT32','04277','WALTZ','56789','01234']
 for i,text in enumerate(seq):
  for k,c in enumerate(text):
   g=mask(c,560,870,82)
   S=704
   m=Image.new('L',(S,S))
   put(m,g,S*.5,S*.5)
   b=blur(sdf(m),1)
   f=sat(b*.6+.5)
   h=-np.sin(sat((b+5)/11)*math.pi/2)*7
   v,u=np.gradient(h)
   dat=np.stack([f,u,v],2)
   dat.astype('f').tofile('drum%02d.raw'%(i*5+k))
rg=np.random.default_rng(629038)
if __name__=='__main__':
 if '--drums' in sys.argv or len(sys.argv)<3:drums()
 if '--relief' in sys.argv or len(sys.argv)<3:relief()
