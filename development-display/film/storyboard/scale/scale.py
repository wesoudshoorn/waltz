"""Scale, high-resolution motion study 16.
Run from a prepared press working directory with history/ and raw.so.
PYTHONPATH must include development-display/film. See film/press/build.sh.
Requires the existing renderer dependencies plus scipy.ndimage.
Invoke scale.py stills to make WebP frames and JPEG contact only.
Invoke scale.py to also render the silent H.264 master.
To include the existing sound mix, use video stream copy (-c:v copy).
"""
from pathlib import Path
import sys
import reel
sys.path.insert(0,str(Path(reel.__file__).resolve().parent/'press'))
from motor import *
FAIR=True  # False disables the film-only edge filter, for A/B proofing.
"""Subpixel conditioning for the motion camera only.
The source numerals have many short flat chords between tiny round joins.
Use conservative local fairing *only along curved runs*. No replacement
drawing, fitting to circles, font edits, or change to the typesetting.
"""
from scipy.ndimage import gaussian_filter1d
def soften(points):
 if np.array_equal(points[0],points[-1]): points.pop()
 points=np.array(points+[points[0]],np.float64)
 dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
 n=round(dist[-1]/1.35)
 s=np.arange(n)*dist[-1]/n
 p=np.stack([np.interp(s,dist,x) for x in points.T],axis=1)
 def gaussian(x,w):return gaussian_filter1d(x,w*n/dist[-1],axis=0,mode='wrap')
 # Detect corners at the feature scale. Fade the correction to zero there.
 ahead=np.roll(p,-16,axis=0)-p
 ahead/=np.maximum(1e-10,np.linalg.norm(ahead,axis=1,keepdims=True))
 turn=1.-(ahead*np.roll(ahead,16,axis=0)).sum(1)
 edge=gaussian(turn,3)
 # Reduce the filter radius continuously approaching tight joins.
 pin=np.clip((edge-.034)/.24,0,1)
 dist_to_corner=np.minimum(1.,gaussian(pin,15.)*2)
 keep=dist_to_corner*dist_to_corner*(3.-2.*dist_to_corner)
 # Repeated low-pass residual removes chatter without shrinking the curves.
 low=gaussian(p,27.)
 delta=2*low-gaussian(low,27.)-p
 # A short-radius kernel follows local contour joints without rounding
 # the original sharp point in the waist of the 8.
 near=gaussian(p,7.)
 micro=gaussian(p,2.0)
 corner=np.clip(gaussian(pin,4),0,1)[:,None]
 narrow=(2*near-gaussian(near,7.)-p)*(1-corner)+(micro-p)*corner
 delta=delta*(1.-keep[:,None])+narrow*keep[:,None]
 limit=np.linalg.norm(delta,axis=1)/1.80
 delta*=(1./(1.+limit**8)**.125)[:,None]
 result=p+delta
 return np.clip(result,points.min(0),points.max(0))
@lru_cache(512)
def smooth_path(raw):
 path,*extents=raw
 a=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
 a.set_tolerance(.015)
 a.append_path(path)
 src=a.copy_path_flat()
 a.new_path()
 for op,coord in src:
  if op==0: pts=[coord]
  if op==1: pts.append(coord)
  if op==3:
   result=soften(pts)
   a.move_to(*result[0])
   for xy in result[1:].tolist():a.line_to(*xy)
   a.close_path()
 return (a.copy_path(),*extents)
raw_L=L
def L(text,*args,**kwargs):
 src=raw_L(text,*args,**kwargs)
 return smooth_path(src) if text not in '147' and FAIR else src

coal='10110f'; chalk='f6f5ef'; lava='ff602a'
def s5(t):
 t=clamp(t)
 return t*t*t*(10+t*(6*t-15))
def se(u):
 u=clamp(u)
 return u*u/(u*u+(.88*(1-u))**3)
def step(f,a,b):return at(f,a,b,se)
def logmix(x,y,u):return math.exp(mix(math.log(x),math.log(y),u))
def popper(f,b,amount=.02):
 j=(f-b)
 return 0 if j<0 else amount*math.sin(.68*j)*exp(-j*.34)
number=[24,36,48,54,60,66,72,78,84,96]
@lru_cache(512)
def metrics(text,weight,d,track):
 run=r.font[12].shape(text,dict(wght=weight,wdth=d))
 a=0
 rows=[]
 for ch,g in zip(text,run):
  q=L(ch,weight,d)
  rows.append((q,q[1]*.5+a+q[2]+g.dx))
  a+=g.adv+track
 minx=rows[0][1]-rows[0][0][1]/2
 maxx=rows[-1][1]+rows[-1][0][1]/2
 return maxx-minx,[(q,(x-minx)/1000) for q,x in rows]
def digits(n,d=100,track=-36):return metrics(str(n*100),n*100,d,track)
MASS=1475
X=102
Y=252
def geometry(f):
 p=step(f,4,12)
 q=step(f,15,24)
 r0=step(f,28,36)
 h=logmix(logmix(logmix(MASS,954,p),547,q),474,r0)
 # Counter goes from a complete proof to a detail of one of its glyphs.
 push=at(f,44,81,s5);exit=at(f,85,96,s5)
 h=logmix(logmix(h,1575,push),354,exit)
 a=digits(1)[1]
 initial=mix(mix(a[0][1]-X/MASS,(a[1][1]+.305)*.5,p),digits(1)[0]/2000,q)
 cx=mix(mix(mix(initial,digits(2)[0]/2000,r0),.302,push),digits(10)[0]/2000,exit)
 # Compensate for the difference between moving in screen and cap space.
 cx-=125*math.sin(pi*push)*(1-exit)/h
 cx-=(32*push+70*(at(f,64,71,s5)-at(f,73,78,s5)))*(1-exit)/h
 cy=Y*(1-p)-72*sin(pi*q)
 cy+=(-42*push+314*at(f,63,71,s5)-306*at(f,73,79,s5)+76*at(f,80,85,s5))*(1-exit)
 return h,cx,cy
def piece(t):
 f=t*30
 back(coal)
 h,cx,cy=geometry(f)
 # Active digit travels vertically, completed zeroes keep the mechanical rhythm.
 steps=[step(f,b-(8 if i<=1 else 3.7 if i<8 else 6.5),b) for i,b in enumerate(number[1:])]
 place=sum(steps)
 weight=round(100*(1+place))
 # Register right edge of each advancing figure to the moving zero column.
 b1=digits(1)[1][1][1]
 b2=digits(2)[1][1][1]
 b10=digits(10)[1][1][1]
 first=mix(mix(b1,b2,steps[0]),b10,steps[-1])
 impulse_size=sum(popper(f,k,.024) for k in [12]+number)+popper(f,96,.062)
 h*=1+impulse_size
 # Macro into the counter of the last zero.
 z=at(f,105,139,s5)
 c10=digits(10)[1][-1][1]
 x0=(c10-cx)*h
 arrival=logmix(1,23,z)
 x=mix(0,x0,at(f,105,130,s5))
 move(540,540+cy,arrival,0,x,0)
 if f<140:
  crop(-20000,-.538*h,40000,1.076*h)
  for i in range(1,11):
   delta=i-1-place
   if abs(delta)>1.1:continue
   q,relative=digits(i)[1][0]
   relative+=first-digits(i)[1][1][1]
   y=h*delta*1.105
   draw(q,h*(relative-cx),y,h,lava)
  pop()
  _,row=metrics('1000' if weight>=901 else '100',weight,100,-36)
  # Advance to the last three zeroes.

  for i in range(3):
   if i==2 and f<84:continue
   q,relative=row[i+1] if i<2 or len(row)>3 else row[-1]
   off=relative-row[1][1] if i<2 or len(row)>3 else 2*(relative-row[1][1])
   # Leading zeros advance horizontally while ramps in weight are perfectly vertical.
   slide=[1-step(f,4,12),1-step(f,15,24),0][i]
   draw(q,h*(first+off-cx)+376*slide,0,h,chalk)
 if f>107:
  hh=MASS*at(f,108,121,s5)*(1+popper(f,137,.028)*(1-at(f,138,144)))
  if hh>1:
   weight1=100+900*(1-at(f,119,135,s5))
   draw(L('1',weight1),x0+X/23,Y/23,hh/23,lava)
 pop()
keys={'a':24,'b':78,'c':100}
def capture(f,res):
 def draw_hi(t):
  r.ctx.set_antialias(ca.ANTIALIAS_BEST)
  r.ctx.set_tolerance(.015)
  piece(t)
 return make(draw_hi,(f%144)/30,1080*res)
def rgb(data,n):
 return Image.frombuffer('RGB',(n,n),data,'raw','BGRX',0,1)
def stills():
 sheet=Image.new('RGB',(3*330,330))
 for i,(name,f) in enumerate(keys.items()):
  img=capture(f,4)
  thumb=rgb(img.get_data(),4320).resize((1080,1080),Image.Resampling.LANCZOS)
  thumb.save('scale-'+name+'.webp',lossless=True,method=5)
  sheet.paste(thumb.resize((330,330),Image.Resampling.LANCZOS),(330*i,0))
 sheet.save('scale.jpg',subsampling=0,quality=96)
def render():
 # Integrate the shutter over the double-size vector render. The last pass
 # folds 2160 px RGB to 1080 px BT.709 and antialiases chroma only once.
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr0',
      '-s','2160x2160','-r','30','-i','-','-filter_threads','1','-vf',
      'scale=1080:1080:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:v','libx264','-threads','2','-crf','12','-preset','slow','-tune','animation',
      '-x264-params','aq-mode=3:aq-strength=0.70:chroma-qp-offset=-2','-pix_fmt','yuv420p',
      '-g','24','-movflags','+faststart','master.mp4']
 out=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for f in range(144):
  fast=next((b for b in number[1:] if b-3<=f<b),0)
  if 60<=fast<=84: samples=55
  elif fast or 88<=f<=94: samples=24
  elif 36<=f<=40 or 24<=f<=28 or 96<f<105 or f>=139: samples=3
  else: samples=9
  # Short shutter when the number locks. Retain exposure on fast sweeps.
  shutter=.10 if f in number or f in (12, 79, 100) else (.28 if fast else .36)
  for j in range(samples):
   im=capture(f+((j+.5)/samples-.5)*shutter,2)
   buf=np.frombuffer(im.get_data(),dtype=np.uint8)
   if j==0: accu=buf.astype(np.uint16)
   else: accu+=buf
  accu+=samples//2
  accu//=samples
  out.stdin.write(accu.astype(np.uint8))
  if f%12==0:print('Rendered',f,flush=True)
 out.stdin.close()
 if out.wait(): raise RuntimeError('scale')
 Path('master.mp4').replace('scale.mp4')
if __name__=='__main__':
 stills()
 if sys.argv[1:]!=['stills']:render()
