"""Original instruments for Waltz Work studies. No samples. Python, numpy/scipy & ffmpeg."""
import numpy as np, math, zlib, sys, subprocess, re
from scipy import signal as sg, ndimage as nd
from scipy.io import wavfile
from pathlib import Path
sr=48000
pi=np.pi
import os
out=Path(os.environ.get('WALTZ_SCORES',Path(__file__).resolve().parent))
def i(x):return int(round(x*sr))
def time(d):return np.arange(i(d))/sr
def hz(m):return 440*2**((m-69)/12)
def rms(y):return np.sqrt(np.mean(y*y)+1e-15)
def norm(y):return y/rms(y)
def sin(q):return np.sin(2*pi*q)
def phi(f):return np.cumsum(f)/sr
def clip(x):return np.clip(x,0.,1.)
def sm(x):
 x=clip(x);return x*x*(3-2*x)
def edge(t,a=.001,b=.004):return sm(t/a)*sm((t[-1]-t)/b)
def e(t,r,a=.00045):return np.exp(-t/r)*edge(t,a,min(.018,t[-1]/8))
def env(t,*pairs):return np.interp(t,pairs[::2],pairs[1::2])
def filt(y,h,mode='low',n=2):return sg.sosfilt(sg.butter(n,h,mode,fs=sr,output='sos'),y,axis=0)
def bp(y,a,b,n=2):return filt(y,[a,b],'bandpass',n)
def noise(t,a,b):return norm(bp(R.standard_normal(t.size),a,b))
def rand(t,rate=50):
 vt=np.arange(0,t[-1]+2/rate,1/rate)
 return np.interp(t,vt,R.uniform(-1.,1.,len(vt)))
def u(a=0,b=1):return R.uniform(a,b)
def begin(name,length):
 global D,N,R,A,S
 S=name;D=length;N=i(D);R=np.random.default_rng(zlib.crc32(S.encode()))
 A=np.zeros((N,2))
def pan(y,p):
 th=np.pi/4*(1+np.asarray(p))
 return np.column_stack([y*np.cos(th),y*np.sin(th)])
def put(s,y,v=1,p=0):
 x=v*(pan(y,p) if y.ndim==1 else y)
 n=i(s)%N
 while len(x):
  le=min(N-n,len(x));A[n:n+le]+=x[:le]
  x=x[le:];n=0
def air(s,d,v,lo,hi,p=0,attack=.1,rate=8):
 t=time(d);put(s,noise(t,lo,hi)*edge(t,d*attack,d*(1-attack))*(.68+.32*rand(t,rate)),v,p)
def comb(y,n,dec=.7):
 y=np.pad(y,(n,0))[:-n]
 return sg.lfilter([1],np.r_[1,np.zeros(n-1),-dec],y)
def ring(t,f=240,tau=.14,rat=(1,1.505,2.32,3.238,5.78),a=.0003):
 y=np.zeros_like(t)
 for k,r in enumerate(rat):
  y+=sin(f*r*t+u(-.21,.21))/(1+.66*k)*e(t,tau/(1+k*.34),a)
 return y
def tap(s,v=1,p=0,f=640,scale=1):
 t=time(.12*scale)
 y=ring(t,f,.009*scale,(1,1.41,2.84,3.25,5.21))+.53*noise(t,460,7200)*e(t,.0019*scale,.0001)+.3*noise(t,3600,9600)*e(t,.006*scale)
 put(s,y,v,p)
def tight(s,v,p,f=95):
 t=time(.20);put(s,(sin(phi(f+320*np.exp(-t/.005)))+.35*noise(t,100,800))*e(t,.032,.0003),v,p)
def knock(s,v,p,f=160,life=.09):
 t=time(life*6)
 y=.76*ring(t,f,life,(1,1.884,2.69,4.13,7.45))+.22*noise(t,50,610)*e(t,life*.65)+.21*noise(t,500,2500)*e(t,.019)
 put(s,y,v,p);tap(s-.0008,v*.49,p,f*5.2)
def drum(s,v=1,p=0,f=50,life=.2):
 t=time(4.7*life)
 a=phi(f+58*np.exp(-t/.032)+149*np.exp(-t/.008))
 y=np.tanh(1.85*(sin(a)+.2*sin(2*a-.13)+.135*sin(3*a-.21)))*e(t,life,.00085)
 y+=.53*noise(t,280,3100)*e(t,.003)
 put(s,y,v,p)
def snap(s,v,p=0,f=173):
 t=time(.30)
 y=(sin(phi(f+89*np.exp(-t/.009)))+.34*sin(2.066*f*t))*e(t,.065)+.46*noise(t,900,6600)*e(t,.051)
 put(s,y,v,p)
 for q in range(3):put(s+q*.008,noise(t,650,2300)*e(t,.007),v*.49,p+u(-.12,.12))
def key(s,m,v,p=0,d=.23):
 t=time(5*d);f=hz(m)
 q=phi(f*(1+.0012*sin(t*5)+.002*np.exp(-t/.13)))
 y=(sin(q+.2*sin(q*2.01)*np.exp(-t/.22))+.18*sin(2.001*q)+.17*sin(3.992*q-.2)*np.exp(-t/.07))*e(t,d,.0042)
 y+=.07*noise(t,350,4900)*e(t,.021)
 put(s,y,v,p)
def slide(s,t,f,v,vol,p=0,col=.3):
 q=phi(f)
 y=sin(q)+col*sin(2*q)+col**2*sin(3*q)+col**3*sin(5*q)
 put(s,y*vol*edge(t),v,p)
def soft(s,m,d,v,p,attack=.25):
 t=time(d);f=hz(m)
 a=phi(f*(1+.0012*sin(t*3.2)+.002*rand(t,3)))
 y=sin(a)+.31*sin(2.002*a)+.12*sin(2.996*a)+.035*noise(t,f,2400)
 put(s,y*edge(t,d*attack,d*(1-attack)),v,p)
def string(s,m,d,v,p=0,drive=1,mute=.5,bend=0):
 # Picked string with inharmonic bridge partials, pick position and tube soft clipping.
 t=time(d);f=hz(m);pos=u(.13,.20);b=u(-.003,.003)
 q=phi(f*2**((bend*sm((t-.013)/.08))/12)*(1+b+.008*np.exp(-t/.022)+.0032*sin(t*5.48)*sm(t/.092)+.0012*rand(t,45)))
 y=np.zeros_like(t)
 for k in range(1,min(23,int(13500/f))):
  y+=sin(q*k*(1+.000029*k*k)+u(-.06,.06))*sin(k*pos*.5)/(k**.78)*np.exp(-t/mute*(1+k*.15+k*k*.012))
 y+=.023*noise(t,800,5600)*np.exp(-t/.013)
 y=np.tanh(y*drive)*edge(t,.00042,min(.05,d*.19))
 put(s,bp(y,59,5200),v,p)
def clouds(y,t60=.65,low=200,high=4750,gap=.009):
 n=i(t60);t=np.arange(n)/sr
 impulse=bp(R.standard_normal(n),low,high,1)*np.exp(-6*t/t60)*sm((t-gap)/.012)
 impulse/=np.linalg.norm(impulse)
 tmp=sg.oaconvolve(y,impulse)
 return np.add.reduceat(np.pad(tmp,(0,(-len(tmp))%N)).reshape(-1,N),[0],axis=0)[0]
def diffuse(y,t60=.64,low=125,high=6200,gap=.008):
 return np.stack([clouds(.8*y[:,j]+.2*y[:,1-j],t60,low,high,gap) for j in range(2)],axis=-1)
def echo(dt,amount,tm=3,lo=240,hi=3700):
 x=bp(A,lo,hi)
 for m in range(1,tm+1):A[:]+=np.roll(x[:,::-1 if m%2 else 1],i(dt*m),axis=0)*amount**m
def highpass(y,f=28):
 return filt(np.tile(y,(2,1)),f,'highpass')[N:]
def meter(y):
 result=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=y.astype('<f4').tobytes(),capture_output=True)
 raw=result.stderr.decode().split('Summary:')[-1]
 return tuple(float(re.search(rf'{item}:\s+([\-\.\d]+)',raw).group(1)) for item in ('I','Peak'))
def end(room=.18,t60=.55,lufs=-17,hpf=31,glue=0.86):
 # Circular room, mono low end, soft master bus and stereo-linked peak ceiling.
 x=A.copy()
 if room>0:x+=diffuse(A,t60)*room
 x=highpass(x,hpf)
 s=(x[:,0]-x[:,1])*.5
 x[:,0]-=s-highpass(s[:,None],115)[:,0];x[:,1]+=s-highpass(s[:,None],115)[:,0]
 x=np.tanh(x/rms(x)*.216*glue)
 def limit(x):
  n=i(.0027); rel=i(.021); peak=nd.maximum_filter1d(np.max(np.abs(x),axis=1),2*n+1,mode='wrap')
  gain=np.minimum(1,.775/(.00001+peak))
  # Fast lookahead, gentle release.
  follow=sg.lfilter([1/rel],[1,1/rel-1],np.tile(gain,2))[N:]
  return x*nd.uniform_filter1d(np.minimum(gain,follow),n,mode='wrap')[:,None]
 y=x*10**((lufs-meter(x)[0])/20)
 for _ in range(2):
  audio=limit(y)
  loud,peak=meter(audio)
  if abs(loud-lufs)<.3:break
  y*=10**((lufs-loud)/20)
 audio*=min(1.,10**((-1.6-peak)/20))
 loud,peak=meter(audio)
 # OPÓR has tone on both sides of the seam. A 5 ms taper also accounts
 # for the pause that some phone players insert when seeking back to zero.
 seam=np.max(np.abs(audio[-1]-audio[0]))
 if seam>.025 or S=="opor":
  n=i(.005) if S=="opor" else 75
  t=np.arange(n)/n
  audio[:n]*=sm(t[:,None]);audio[-n:]*=sm(t[::-1,None])
  seam=np.max(np.abs(audio[-1]-audio[0]))
 print(f'{S:<16} {D:>5.2f}s  {loud:>5.1f} LUFS  {peak:>4.1f} dBTP  slope {seam:.4f}  mono corr {np.corrcoef(audio.T)[0,1]:.2f}',flush=True)
 wavfile.write(out/(S+'.wav'),sr,np.int16(np.round(audio*32767)))
