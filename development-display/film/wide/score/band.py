"""Waltz Work / The long way round. Stem synths and mix desk.
Pure numpy and scipy with a Waltz Work Display 0.88 font. See cue.py for edit."""
from pathlib import Path
from functools import lru_cache
import os,sys
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
from scipy import signal,ndimage
from scipy.io import wavfile
from PIL import ImageFont
ROOT=Path(__file__).resolve().parent
FONT=next(x for x in [Path(os.getenv('WALTZ_TTF','WaltzWorks-Display.ttf'))]+[folder/x for folder in [ROOT,*ROOT.parents] for x in ('WaltzWorks-Display.ttf','dist/WaltzWorks-Display.ttf','wide/WaltzWorks-Display.ttf')] if x.is_file())
B=.48
SR=48000
N=round(B*112*SR)
rng=np.random.default_rng(283736)
tau=pi*2
level={}
stems={k:np.zeros((N,2),np.float32) for k in ('kit','hats','music','sub','hook','bells','motion','room','echo')}
ducks=np.ones(N)
def T(s):return np.arange(round(SR*s))/SR
def step(t):return np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def gate(t,a=0.002,r=.04):return step(t/a)*step((t[-1]-t)/r)
def freq(n):return 440*2**((n-69)/12)
def ph(f):return np.cumsum(f)*(tau/SR)
def filt(x,lo,hi,n=2):
    if lo==0 and hi==0:return x
    return signal.sosfilt(signal.butter(n,[lo,hi] if lo*hi else lo or hi,btype='bandpass' if lo*hi else 'highpass' if lo else 'lowpass',output='sos',fs=SR),x,axis=0)
def nz(t,lo,hi):
    x=filt(rng.standard_normal(len(t)),lo,hi)
    return x/(np.std(x)+1e-5)
def L(t,hz):return np.interp(t,np.arange(0,t[-1]+1/hz,1/hz),rng.uniform(-1,1,len(np.arange(0,t[-1]+1/hz,1/hz))))
def put(k,b,x,v,p=0,rv=0,dl=0):
    i=round(b*B*SR)
    n=min(N,i+len(x))
    if n<=i:return
    a=np.array(x,np.float32)*v
    if a.ndim==1:a=np.stack((a*sqrt(1-p),a*sqrt(1+p)),axis=1)
    a=a[max(-i,0):n-i]
    s=slice(max(i,0),n)
    stems[k][s]+=a
    if rv:stems['room'][s]+=a*rv
    if dl:stems['echo'][s]+=a*dl
def kick(b,v=1,pump=1):
    t=T(.38)
    angle=tau*(43.65*t+.7*(1-exp(-t/.031))+.87*(1-exp(-t/.009))+.305*(1-exp(-t/.0014)))
    x=sin(angle)*exp(-t/.144)*(1+.35*exp(-((t-.053)/.033)**2))+.145*sin(angle*2+.41)*exp(-t/.060)
    x+=nz(t,626,4112)*exp(-t/.0042)*.122+.31*sin(t*961)*exp(-t/.013)
    put('kit',b,np.tanh(x*1.55)*gate(t,.00028,.099),.68*v,0,.044)
    i=round(b*B*SR)
    t=T(.32)
    d=np.clip(1-min(pump,1)*(.47*step((.225-t)/.21)+.245*step((.108-t)/.082)),0,1)
    z=min(N-i,len(t))
    if z>0:
        ducks[i:i+z]=np.minimum(d[:z],ducks[i:i+z])
        q=min(255,i)
        if q:ducks[i-q:i]=np.minimum(ducks[i-q:i],np.linspace(1,d[0],q))
def clap(b,v=1):
    t=T(.37)
    a=sin(tau*(183*t+0.42*(1-exp(-t/.007))))+.41*sin(tau*341*t)
    x=exp(-t/.041)*(a+.21*nz(t,455,6543))
    put('kit',b,x*gate(t,.0003,.042),.22*v,.006,.22)
    for n,p in enumerate([-.35,.35]):
        t=T(.38)
        u=0
        for d in [.0,.008,.016,.027]:
            dt=t-d
            u+=np.exp(-np.abs(dt)/(.0055 if d<.026 else .049))*step(dt/.0008)
        wire=nz(t,630,4815)*.72+nz(t,1023,1500)*.43+nz(t,6437,12730)*.17
        a=np.tanh(wire*u*1.31)+nz(t,750,9734)*.105*exp(-t/.099)
        put('kit',b-.012+n*.007,a*gate(t,.00014,.044),.172*v,p,.48)
def hat(b,v,op=False,p=.2):
    d=(.082 if op else .023)*rng.uniform(.88,1.09)
    t=T(d*4.5)
    wire=nz(t,6507,17893)+.29*nz(t,3730,6611)
    for n in [6323,8843,9188,11221,11518,12717,16008]:
        wire+=.13*sin(tau*n*t*rng.uniform(.987,1.013)+rng.uniform(-3,3))
    x=wire*exp(-t/d)*(.77+.21*L(t,154)+.29*exp(-t/.002))
    put('hats',b,gate(t,.00027,.012)*x,.086*v,p,.19)
def shake(b,v=.5,p=-.4):
    t=T(.123)
    x=nz(t,4100,14600)*exp(-((t-.028)/.022)**2)*(.82+.25*L(t,250))
    put('hats',b-.048,x*gate(t,.015),.07*v,p,.17)
def rim(b,v=.4,p=.3,n=66):
    t=T(.182)
    x=0
    for a,d,q in [(1,.034,1),(.6,.024,1.48),(.63,.013,3.9),(.41,.012,5.713),(.25,.024,8.88)]:
        x+=a*sin(tau*freq(n)*q*(t+.00053*(1-exp(-t/.0032))))*exp(-t/d)
    x=x*.62+nz(t,984,7842)*exp(-t/.0078)*.58
    put('kit',b,x*gate(t,.00034,.018),.19*v,p,.37)
def bass(b,n,d=.4,v=1,glide=0,pluck=.5):
    t=T(B*d+.024)
    # 5 harmonics in the body, 26 in the struck transient.
    fu=freq(n)*2**((glide*exp(-t/.034)+.22*exp(-t/.011))/12)*(1+.0007*sin(t*33))
    a=ph(fu)+.03
    x=sin(a)+(.24+.26*exp(-t/.081))*sin(2*a+.45)+(.14+.19*exp(-t/.066))*sin(a*3+.1)
    for h in range(4,27):
        x+=sin(h*a+.0012*h*h+h*.08)*exp(-t*h/1.199)*(.58+pluck)*1.166/h
    x+=.074*nz(t,221,3713)*exp(-t/.012)
    x=np.tanh(x*1.41)*gate(t,.0022,.033)*(.64+.36*exp(-t/.102))
    put('sub',b,x,v*.382)
def key(b,n,d=.4,v=1,p=0,shade=.66,rv=.35,dl=.03):
    t=T(B*d+.074)
    a=tau*freq(n)*t*(1+rng.normal(0,.0007))
    fm=sin(a*1.0013+.041)*(.18+.36*exp(-t/.231))+sin(a*2.002)*(.082+.251*shade*exp(-t/.106))
    x=sin(a+fm)+.36*sin(a*2.003+.4+fm)+.245*sin(a*3-.25+fm)+.26*sin(a*.995+.16+fm)
    x+=.18*shade*sin(a*7.02+.37)*exp(-t/.056)+.052*nz(t,512,3515)*exp(-t/.021)
    x=gate(t,.0016,.099)*(.25+.75*exp(-t/.139))*x
    put('music',b,x,v*.077,p,rv,dl)
def string(b,n,d,v,p,shine=.37,att=.04):
    t=T(B*d+.107)
    x=0
    for j in [-1,1]:
        vib=sin(.3*rng.random()+tau*t*rng.uniform(4.98,6.72))*.011
        f=freq(n)*(1+j*.0035+.0012*L(t,10)+.003*vib+.0032*exp(-t/.025))
        a=ph(f)+rng.uniform(-.43,.43)
        z=sin(a)
        for h in range(2,13):z+=sin(a*h+.18)*h**(-1.1)*(shine+.38)*exp(-t*h*.24)
        x=x+z*.5
    x=x*gate(t,att,.183)*(.66+.33*exp(-t/.461))
    put('music',b,x,.092*v,p,.52,.04)
def chop(b,n,d=.17,v=1,p=-.36):
    # Muted electric guitar chanks. Slightly stretched harmonics and fret noise.
    t=T(d*B+.018)
    x=nz(t,710,4210)*.36*exp(-t/.0053)
    for i in range(1,15):
        x+=sin(tau*t*freq(n)*i*(1+i*i*.000048)+.2*i)*exp(-t*(4+i*2.71))*sin(.67*i)/(i**.58)
    x=filt(x,468,5700)*gate(t,.00095,.028)
    put('music',b,np.tanh(x*1.57),v*.077,p,.3,.13)
@lru_cache(None)
def wave(ch,w,wd,cv):
    # The two orthogonal ink projections + a diagonal projection. A fresh
    # spectral envelope is calculated from each cut. No external samples.
    ft=ImageFont.truetype(str(FONT),448)
    ft.set_variation_by_axes([w,wd,50,0,0,0])
    m=ft.getmask(ch,mode='L',features=[cv] if cv else None)
    a=np.asarray(m,dtype=float).reshape(m.size[::-1])/255
    y,x=np.indices(a.shape)
    diag=np.bincount((x*.72+y*.6).astype(int).ravel(),a.ravel())
    parts=[]
    for profile in [a.sum(0),a.sum(1),diag]:
        parts.append(np.abs(np.fft.rfft(profile,n=832)[1:17]))
    h=np.sqrt((np.asarray(parts)**2).mean(0))
    h=h/(h[0]+1e-6)
    h=.22/np.arange(1,17)+.78*np.minimum(1,h)
    return h
def glass(b,n,ch='W',d=.55,v=1,p=0,w=650,wd=100,cv='',bend=0,lift=0,rv=.38,dl=.28):
    t=T(.15+B*d)
    parts=wave(ch,w,wd,cv)
    f=freq(n)*2**((.115*exp(-t/.014)+bend*exp(-t/.028)+lift*step((t-.54*B*d)/(.46*B*d))+.04*step(t/.156)*sin(tau*5.86*t))/12)
    a=ph(f)
    x=0
    for i,r in enumerate(parts,1):
        if freq(n)*i>17500:break
        x+=sin(a*i*(1+.000017*(i*i-1))+.34*i)*r*(exp(-t*i*1.23)+.08)/(i**.125)
    x+=.27*sin(2.006*a)*exp(-t/.194)+.089*sin(3.967*a)*exp(-t/.075)
    x+=.082*nz(t,775,6833)*exp(-t/.016)
    x*=gate(t,.0016,.168)*(.41+.59*exp(-t/.119))
    put('bells',b,x,v*.213,p,rv,dl)
def horn(b,n,d=.6,v=1,p=0,bend=-.25,lift=0):
    # Three detuned voices play a tape-brass hook.
    t=T(d*B+.083)
    yy=[]
    for j in [-1,0,1]:
        f=freq(n)*2**((bend*exp(-t/.027)+lift*step((t-.59*d*B)/(.41*d*B))+.088*step(t/.218)*sin(5.28*tau*t+.17*j)+j*.087+.021*L(t,16))/12)
        a=ph(f)+.34*j
        x=sin(a)+.36*sin(2*a+.13)
        for k in range(3,14):
            if freq(n)*k>16650:break
            x+=sin(a*k+.3)*(.38+.78*exp(-t*k*.94))*k**-.97
        x=gate(t,.011,.085)*x*(.61+.39*exp(-t/.16))
        yy.append(x)
    s=np.stack(((yy[1]+yy[0]*.73+yy[2]*.27)/2,(yy[1]+yy[2]*.73+yy[0]*.27)/2),axis=1)
    put('hook',b,s,.184*v,0,.43,.2)
def swish(b,d,v=.5,low=480,high=12450,p=.18,up=True):
    t=T(d*B)
    u=t/t[-1]
    if not up:u=1-u
    s=np.stack([(nz(t,low,min(high,2800))*(1.23-u)+nz(t,max(low,2264),high)*u)*(.28+.12*L(t,43)) for j in range(2)],axis=1)
    x=s*(gate(t,.008,.008)*u**2)[:,None]
    put('motion',b,x,.23*v,p,.37)
def zipup(b,d,v=.7,end=77):
    t=T(d*B)
    u=t/t[-1]
    a=ph(freq(end-12+12*step(u)))
    x=sin(a)+.36*sin(2*a+.21)+.18*sin(a*3)
    put('motion',b,x*gate(t,.03,.017)*u**1.51,.108*v,-.18+.52*u,.31,.28)
def metal(b,n=77,v=.66,p=.17,d=.37):
    t=T(.11+B*d)
    a=tau*freq(n)*t
    x=sum(sin(a*f)*exp(-t/r)*v0 for v0,r,f in [(1,.125,1),(.35,.033,1.983),(.24,.043,3.01),(.21,.078,5.154),(.12,.009,6.53)])
    x+=nz(t,851,8822)*exp(-t/.007)*.38
    put('motion',b,x*gate(t,.00029,.073),.167*v,p,.5,.125)
def delay(s,d):
    n=round(SR*d)
    return np.pad(s[:-n],((n,0),(0,0)))
def echo(x):
    out=np.zeros_like(x)
    for j in range(1,5):
        z=delay(x,j*B*.75)
        if j%2:z=z[:,::-1]
        out+=z*np.array([.76,1][::-1 if j%2 else 1])*.56**(j-1)
    return filt(out,226,4318)
def plate(x):
    # Predelay + early reflections + exponential multiband stereo tail.
    x=filt(x,240,7950)
    y=np.zeros_like(x)
    for c in (0,1):
        t=T(1.72)
        z=nz(t,190,7400)*exp(-t/.174)+nz(t,280,2660)*exp(-t/.323)*.61
        z*=gate(np.maximum(0,t-.024),.054,.21)
        z*=.91/np.linalg.norm(z)
        for dt,v in zip([.013,.023,.029,.037,.051],[.29,-.23,.18,-.15,.17]):
            z[round(SR*dt*rng.uniform(.87,1.21))]+=v
        y[:,c]=signal.oaconvolve(x[:,c]*.72+x[:,1-c]*.28,z)[:N]
    return y
def master(filename='master.wav'):
    stems['echo']=echo(stems['echo'])
    stems['room']=plate(stems['room']+.29*stems['echo'])
    mix=np.zeros((N,2))
    beats=np.arange(N)/(B*SR)
    # The stereo field follows the type as it opens. Brief rests before a
    # new attack pull the dry parts down while the stereo send keeps ringing.
    wid=np.interp(beats,[0,4,8,16,24,30,31.91,32,33,34,35,36,37,38,39,40,41,48,56,64,71,72,76,80,96,104,108,112],[.58,.85,1,1.1,.93,.83,.87,.28,.42,.59,.78,.86,1.1,1.33,1.79,1.57,1.12,1.38,1.09,.99,1.09,.58,1.49,1.31,1.24,.98,1.51,1.72])
    cut=np.ones(N)
    for b,length,amount in [(8,.153,.72),(16,.12,.57),(32,.31,.85),(48,.15,.76),(64,.22,.56),(72,.29,.82),(80,.19,.84),(88,.18,.61),(96,.162,.56),(104,.26,.72),(108,.15,.66)]:
        i=round(b*B*SR)
        d=round(length*B*SR)
        cut[i-d:i]*=1-amount*step(np.linspace(0,2.8,d))*step(np.linspace(4,0,d))
    slow=step((beats-71.63)/.35)*step((76.73-beats)/1.36)
    thin=step((beats-29.47)/.56)*step((32-beats)/.42)
    bright=step((beats-31.63)/.33)*step((40.19-beats)/.25)
    rise=step((beats-40)/7.31)*step((48-beats)/.37)
    for name,x in stems.items():
        p={'music':.84,'sub':.92,'echo':.52,'hook':.36,'bells':.17,'room':.39,'motion':.13}.get(name,0)
        if p:x*=1-p*(1-ducks[:,None])
        x*=level.get(name,1)
        if name in ('music','sub','kit','hats','room','echo'):
            x*=(1-.52*slow-.26*thin)[:,None]
        if name in ('bells','motion'):x*=(1+.085*rise+.04*bright+.097*slow)[:,None]
        if name in ('motion','echo','room'):x*=(.66+.34*cut)[:,None]
        else:x*=cut[:,None]
        print('%-9s %5.2f peak, %5.2f RMS dB'%(name,20*np.log10(max(1e-7,np.max(abs(x)))),10*np.log10(np.mean(x*x)+1e-10)))
        mix+=x
    side=(mix[:,0]-mix[:,1])*.5
    mix[:,0]+=side*(wid-1)
    mix[:,1]-=side*(wid-1)
    # Leave room around the question, then peak with the finished work.
    u=np.array([0,4,12,16,24,31,32,47,50,63,64,72,76,80,96,103,104,108,109,111,112])
    trim=np.array([-.8,-.5,-.1,0,.2,.3,.57,.71,.16,.26,-.55,-.64,.06,.73,.77,.55,-.23,.33,.32,-1.8,-4])
    mix*=10**(np.interp(np.arange(N)/(B*SR),u,trim)/20)[:,None]
    mix=filt(mix,27,18400)
    # Modest bus compression, slow enough to let the transients breathe.
    u=np.sqrt(np.mean(mix.reshape(-1,240,2)**2,axis=(1,2)))
    u=ndimage.gaussian_filter1d(u,4)
    z=signal.lfilter([.04],[1,-.96],u)
    u=np.maximum(z,.69*u+.31*z)
    gr=np.maximum(1,u/.198)**(-.51)
    mix*=np.interp(np.arange(N)/240,np.arange(len(gr)),gr)[:,None]
    gain=float(os.getenv('TRIM','.953'))
    mix=np.tanh(mix*gain*.74)/.74
    # 4 ms lookahead with a transparent falloff.
    z=np.max(abs(mix),axis=1)
    z=ndimage.maximum_filter1d(z,427)
    env=np.maximum(z,1.033*ndimage.gaussian_filter1d(ndimage.maximum_filter1d(z[::48],58),15).repeat(48))
    env=ndimage.gaussian_filter1d(env[::12],6).repeat(12)
    gain=1/np.maximum(1,env/.818)
    mix*=gain[:,None]
    mix[-8192:]*=step(np.linspace(1,0,8192))[:,None]
    print('Final     %5.2f peak, %.2f RMS, %.3f corr'%(20*np.log10(np.max(abs(mix))),10*np.log10(np.mean(mix*mix)),np.corrcoef(mix.T)[0,1]))
    pcm=np.rint(mix*32767+rng.random(mix.shape)-rng.random(mix.shape)).clip(-32767,32767).astype(np.int16)
    wavfile.write(str(ROOT/filename),SR,pcm)
