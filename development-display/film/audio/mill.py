"""Waltz Work // F#  120 BPM
From Steel To Type, living room cut. Generated entirely from first principles, without sample assets.
"""
import sys, time
import numpy as np
from scipy import signal as sig, ndimage as nd, io
now=time.time()
sr=48000; n=sr*48; turn=2*np.pi
rng=np.random.default_rng(1936)
def rnd(a,b):return rng.uniform(a,b)
def roll(x):return int(round(sr*x))
def hz(k):return 440*2**((k-69)/12.)
def tline(d):return np.arange(roll(d))/sr
def fade(x):
    x=np.clip(x,0,1)
    return (3-2*x)*x*x
def env(t,ai=.005,fo=.015):return fade(t/ai)*fade((t[-1]-t)/fo)
def rms(x):return np.sqrt(np.mean(x*x)+1e-15)
def db(x):return np.round(20*np.log10(x+1e-12),2)
def mixbuf():return np.zeros((n,2),np.float32)
def peak(z):return np.max(abs(z))
def pk(x):return x/(np.max(abs(x))+1e-12)
def fil(x,cut,tp='low',order=2):
    return sig.sosfilt(sig.butter(order,cut,btype=tp,fs=sr,output='sos'),x,axis=0).astype(np.float32)
def lp(x,f,o=2):return fil(x,f,'low',o)
def hp(x,f,o=2):return fil(x,f,'high',o)
def bp(x,lo,hi,o=2):return fil(x,[lo,hi],'band',o)
def noise(t,lo=20,hi=14500):
    z=bp(rng.standard_normal(len(t)),lo,hi)
    return z/rms(z)
def wave(ph):return np.sin(turn*ph)
def phase(f):return np.cumsum(f)/sr
def sat(x,drive=1.6):return np.tanh(drive*x)/np.tanh(drive)
def rndpan():return rnd(-.8,.8)
def pan(x,p):
    c=(p+1)*np.pi*.25
    if x.ndim==1: x=np.column_stack([x,x])
    return x*np.sqrt(2.)*np.array([np.cos(c),np.sin(c)])
perc=mixbuf(); lows=mixbuf(); tune=mixbuf(); ath=mixbuf(); fx=mixbuf(); short=mixbuf(); long=mixbuf(); delay=mixbuf(); kc=mixbuf(); bdkey=np.zeros(n,np.float32);skey=bdkey.copy()
def put(store,x,i,a=1.):
    if i<0:x=x[-i:];i=0
    if i>=n:return
    z=store[i:i+len(x)]
    if not len(z):return
    if x.ndim==1 and z.ndim>1: x=x[:,None]
    z+=a*x[:len(z)]
def lay(store,s,x,v,p=0.,r=.06,h=0.,d=0.):
    z=(v*pan(x,p)).astype(np.float32)
    m=roll(s)
    put(store,z,m)
    if r:put(short,z,m,r)
    if h:put(long,z,m,h)
    if d:put(delay,z,m,d)

# Drumheads and beater
def kick(s,v=1.,length=.37,key=30,brute=False):
    t=tline(length)
    f=hz(key)
    freq=f+160*np.exp(-t*56)+47*np.exp(-t*21)+1300*np.exp(-t*1200)
    a=phase(freq)
    movement=wave(a)*.84+.15*wave(2*a+.16)+.13*wave(3*a-.22)*np.exp(-t*22)
    z=sat(movement*(1.13+.46*np.exp(-t*11)),1.3)*np.exp(-t*(2.8 if brute else 5.6))
    strike=noise(t,800,7700)*.22*np.exp(-t*135)+noise(t,2700,12000)*.14*np.exp(-t*680)
    body=wave(phase(165+95*np.exp(-t*88)))*np.exp(-t*38)+.40*wave(223*t)*np.exp(-t*19)
    sound=(z+strike+.20*body)*env(t,.00035,.073)
    lay(kc,s,sound,v*.7,r=.045,h=.03 if brute else 0)
    pulse=fade((t+.001)/.002)*np.minimum(1.,np.exp(-(t-.048)*12))*env(t,.0005,.022)
    put(bdkey,pulse,roll(s),v)
def snare(s,v=1.,tone=185,verb=.15,kind='snare'):
    t=tline(.36)
    ph=phase(tone+115*np.exp(-t*66)+5*np.exp(-t*25))
    hub=(wave(ph)+.39*wave(ph*1.648)+.16*wave(ph*2.38))*np.exp(-t*21)
    snap=noise(t,770,9700)*(.54*np.exp(-t*17)+.36*np.exp(-t*120))
    cl=0
    for sec,k in [(0,.8),(.009,1.),(.015,.73),(.024,.78)]:
        cl+=np.exp(-np.maximum(0,t-sec)*75)*fade((t-sec)/.0009)*k
    clap=cl*(noise(t,920,1770)*.27+noise(t,2020,2820)*.24)
    z=sat((.77*hub+.77*snap+clap)*np.exp(-t*2),1.53)*env(t,.00039,.065)
    lay(perc,s,hp(z,150),v*.315,p=rnd(-.13,.13),r=.33,h=verb)
    put(skey,np.exp(-t*12),roll(s),v)
def hat(s,v=1.,d=.08,p=None,op=1.):
    if p==None:p=rnd(-.38,.38)
    t=tline(d)
    grain=noise(t,4700,14500)
    metal=sum(wave((f*rnd(.98,1.02))*t+rnd(.0,1.)) for f in [3764,4858,6976,7726,8157,12575])*.23
    x=(grain*.73+.22*noise(t,9800,16200)+.77*metal)*np.exp(-t*(4.75/d))*env(t,.00037,.008)
    lay(perc,s,hp(x,3500),.085*v,p,r=.16)
def wood(s,v=.8,tone=270,p=0.):
    t=tline(.17)
    z=(wave(phase(tone*(1+.60*np.exp(-t*130))))*.74+.35*wave(tone*2.218*t)+.19*wave(tone*3.901*t))*np.exp(-t*35)
    z+=(.51*noise(t,660,5400)*np.exp(-t*126)+.32*noise(t,2100,5700)*np.exp(-t*411))
    lay(perc,s,sat(z)*env(t,.00045,.014),v*.21,p,r=.37,h=.12,d=.10)
def gate(s,v=.8,p=0.,r=.6,h=.15,k=1.):
    t=tline(.47)
    z=(.48*noise(t,470*k,2560*k)+.25*noise(t,2200*k,5600*k))*np.exp(-t*32)
    ph=phase(k*(127+95*np.exp(-t*65)))
    z+=.52*(wave(ph)+.43*wave(ph*1.7))*np.exp(-t*16)
    z+=sum(wave(t*f*k+rnd(0,1))*a*np.exp(-t*d) for f,a,d in [(339,.20,12),(606,.15,23),(1730,.07,34),(2466,.018,11)])
    z=sat(z*1.3)*env(t,.0004,.035)
    lay(perc,s,hp(z,96),v*.42,p,r,h)
def cym(s,v=.7):
    t=tline(1.45)
    def side():
        x=(noise(t,6000,14100)*.85+.5*noise(t,3190,8000))
        ring=sum(wave(t*f*rnd(.996,1.004)+rnd(0,1))*.12 for f in [3802,4158,5510,6650,7382,9193,9423])
        return (.57*x+ring)*np.exp(-t*3.9)*env(t,.005,.08)
    lay(perc,s,np.column_stack([side(),side()]),v*.105,r=.2,h=.28)

# Pitched impact models, related but deliberately not harmonic.
def anvil(s,key,v=.7,length=2.4,p=0.,h=.4,d=.06,gate_time=.0,rolloff=1.,variant='bell'):
    f=hz(key);t=tline(length)
    modes=[(1,.66,1.3),(1.005,.32,1.72),(2.006,.28,2.3),(2.77,.16,2.8),(4.019,.15,3.87),(5.394,.113,2.62),(6.85,.10,4.82),(9.156,.066,4.6),(10.725,.078,6.63),(13.82,.05,5.22),(17.4,.05,5.44)]
    if variant=='plate':
        modes=[(1,.74,1.5),(1.006,.41,2.),(1.474,.23,2.4),(2.17,.15,3.47),(3.807,.24,3.1),(4.552,.1,5),(6.94,.12,4),(8.151,.09,5),(10.67,.041,6),(12.925,.044,5),(17.612,.051,7)]
    aud=0
    for j,(ratio,amp,res) in enumerate(modes):
        if f*ratio>15500:continue
        drift=rnd(-.0014,.0014) if j>2 else 0.
        phase0=f*ratio*(1+drift)*(t-.00034*np.exp(-t*71))
        ph0=rnd(.05,.26) if j>1 else .0
        aud+=wave(phase0+ph0)*amp*np.exp(-t*res*rolloff)
    hit=.52*noise(t,690,7600)*np.exp(-t*95)+.4*noise(t,260,1000)*np.exp(-t*64)
    z=hp(sat(aud+.7*hit,1.21)*env(t,.00054,.15 if length>.65 else .022),120)
    if gate_time: z*=.28+.72*fade(.5+wave(t/gate_time+.1))
    lay(tune,s,z,.30*v,p,r=.28,h=h,d=d)
def hammer(s,v=.85,p=0.,pit=1.,rv=.38):
    t=tline(.81)
    a=(.76*noise(t,400,2350)+.46*noise(t,2780,7600))*np.exp(-t*65)
    a+=.45*noise(t,110,760)*np.exp(-t*21)
    a+=sum(wave(t*f*pit+rnd(0,1))*amp*np.exp(-t*damp) for f,amp,damp in [
        (186,.69,11),(268,.32,6.5),(504,.21,11),(699,.20,14.4),
        (1127,.30,9.8),(1671,.15,8.2),(2346,.096,14.9),(3001,.064,7.6),(5233,.055,7.87)])
    z=hp(sat(a,1.32)*env(t,.0004,.078),110)
    lay(perc,s,z,.32*v,p,r=.48,h=rv)
# Mechanical flutter, key scans, granular steel
def pin(s,v=.44,p=0.,speed=1.,h=.15):
    t=tline(.139)
    p0=speed*phase(1400+900*np.exp(-t*79))
    f=wave(p0)*.58+wave(p0*2.371)*.32+wave(p0*2.979)*.24
    x=(f*.57*np.exp(-t*61)+noise(t,1780,10350)*.52*np.exp(-t*170)+.17*noise(t,700,2200)*np.exp(-t*47))
    lay(perc,s,x*env(t,.00025,.012),.19*v,p,r=.46,h=h,d=.16)
def code(s,k,v=.48,p=0.,length=.077,d=.24):
    t=tline(length)
    f=hz(k)
    z=wave(f*t+wave(f*t*3.01)*(.125*np.exp(-t*65)+.02))+.18*wave(2.008*f*t)+.12*wave(6.994*f*t)*np.exp(-t*33)
    z=lp(sat(z,1.36),6500)*env(t,.0018,.019)*np.exp(-t*4)
    lay(tune,s,z,v*.128,p,r=.08,h=.06,d=d)
def machine(s,l,amp=.6,fast=1.,h=.11):
    # Jaws engage and bounce back
    for j in range(l):
        sec=s+.125*j/fast+rnd(-.005,.005)
        pin(sec,amp*[1,.45,.81,.5][j%4],.4*wave(j/7),[.58,.69,.8,.98][j%4]*rnd(.91,1.10),h)
        if j%3==0:pin(sec+.026,amp*.35,-.23,rnd(.41,.96),.07)
# Particle sweeps / motion textures
def wind(s,span,v=.5,high=7800,lo=390,fall=.11,p=0.,h=.2,wide=True):
    t=tline(span);a=1-t/span;w=np.ones_like(t)
    x=fade(t/(span-fall))**2*fade((span-t)/fall)**1.5
    def side():
        roar=noise(t,lo,lo*2.37)
        breath=noise(t,lo*2,high)
        pipe=wave(phase(lo*(1.2+2*t/span))+.238*noise(t,4,110))*.40
        return x*(.58*roar+(.16+.29*t/span)*breath+pipe)
    zz=np.column_stack([side(),side()]) if wide else side()
    lay(fx,s,zz,v*.16,p,.12,h)
def draw(s,span,v=.5,lo=700,hi=3400,p=.2):
    t=tline(span)
    rough=.82+.18*wave(27*t)+.12*wave(63*t)+.22*noise(t,6,87)
    rub=wave(phase(lo*(1.2+.3*wave(t/span-.36)+.07*noise(t,5,48))))*.49
    scrape=.55*noise(t,lo,hi)+.31*noise(t,lo,lo*1.32)+rub
    z=rough*scrape*env(t,.014,.084)*fade(.63+.3*wave(t/span-.2))
    lay(fx,s,z,v*.098,p,r=.23,h=.23)
def thud(s,v=.8,k=30,span=2.):
    t=tline(span)
    f=hz(k)
    ph=phase(f+42*np.exp(-t*15)+110*np.exp(-t*154))
    core=wave(ph)+.3*wave(ph*1.992)*np.exp(-t*.86)+.24*wave(ph*3.023)*np.exp(-t*2)
    storm=noise(t,51,128)*.38*np.exp(-t*1.9)+.22*noise(t,110,405)*np.exp(-t*7.1)
    z=sat(core*.8+storm,1.3)*np.exp(-t*1.41)*env(t,.001,.25)
    lay(lows,s,z,.61*v,r=.042,h=.19)
# Sustained filtered steel air for the mill, low oscillator movement
def air(s,span,v=.6,k=30,pulse=False):
    t=tline(span);f=hz(k);e=env(t,.18,.64);a=t/span
    def side():
        z=.51*noise(t,103,283)+.17*noise(t,320,1520)+.09*noise(t,3780,7700)
        z+=.33*noise(t,2.98*f,3.14*f)+.17*noise(t,7.94*f,8.21*f)
        z+=.28*wave(3*f*rnd(.986,1.015)*t+wave(.43*t)*.61)
        z*=.77+.10*noise(t,.1,6)+.15*wave(1.92*t)
        return z*e
    z=np.column_stack([side(),side()])
    lay(ath,s,z,.106*v,r=.03,h=.23)
# Continuous spectra for moving detuned voices, shaping and closing individual voices
def pad(s,span,keys,v=.5,ai=.46,fo=.79,b=.95,spin=0.):
    t=tline(span)
    e=env(t,ai,fo)
    l=int(span*sr+0.5)
    z=np.zeros((l,2))
    for j,k in enumerate(keys):
        f=hz(k)
        width=.64 if f>=110 else .18
        for m in [-1,1]:
            a=phase(f*(1.0+.0018*m+.00078*wave(rnd(.098,.28)*t+rnd(.0,1.))))+rnd(.0,1.)
            pl=(.81+.21*wave(.297*t+rnd(.0,1.)))
            swell=(.72+.24*wave(t/span-.16))*(.84+.16*pl)*b
            z1=wave(a)+(.54*wave(a*2)+.25*wave(a*3)+.14*wave(a*7))*swell
            z1+=.12*wave(a*4+wave(a*2)*.087)*swell+.13*wave(a*5)*swell
            z+=pan(z1*(pl*(.72+.34*m*wave(.18*t)))*(.79 if j==0 else 1.),width*m)
    z=hp(sat(z*.26,1.),104)
    lay(ath,s,z*e[:,None],v*.238,r=.09,h=.34)
def bass(s,l,k=30,v=1.,bright=.84,bend=0.,glide=.0):
    t=tline(l)
    a=phase(hz(k)*2**((bend*np.exp(-t*42)+glide*fade((t-l+.09)/.09))/12))
    b=(.092+np.exp(-t*12)*.64)*bright
    sub=wave(a)+.31*wave(2*a+.06)+.20*wave(3*a+.09)
    z=wave(2*a+.06+b*(.16*wave(2*a)+.27*wave(a)))*.57+.24*wave(a*3-.19*wave(2*a)*b)
    zz=(wave(4*a)+.69*wave(6*a)+.43*wave(9*a)+.36*wave(11*a)+.28*wave(15*a))
    grit=hp(sat(z+.52*zz*b,2.),176)
    x=(.78*sat(sub*.86,1.4)+.48*grit)*env(t,.005,min(.047,l*.25))*(.78+.22*np.exp(-t*7))
    lay(lows,s,x,v*.51,r=.025,h=.02)
def lead(s,k,length=.32,v=.66,p=.1,b=1.,slide=0.,d=.23):
    t=tline(length)
    f=hz(k)
    a=phase(f*2**((slide*np.exp(-t*33)+.055*wave(5*t)*fade(t/.12))/12))
    edge=b*(.10+.74*np.exp(-t*8))+.12*fade(t/max(.1,length))
    def single(p):
        x=(wave(p)+.52*wave(p*2+.028)+.25*wave(p*3+.06))
        x+=(.22*wave(p*4)+.25*wave(p*5)+.19*wave(p*6)+.16*wave(p*7)+.25*wave(p*9)+.18*wave(p*11))*edge
        x+=wave(p*.5+.03)*.49
        return x
    z=0
    for detune in [-.0037,0.,.0041]:
        z+=pan(single(a*(1+detune)),detune*165)
    z=hp(sat(z*.35,1.27),147)*env(t,.006,min(.107,length*.37))[:,None]*(.53+.49*np.exp(-t*5))[:,None]
    lay(tune,s,z,v*.255,p,r=.28,h=.29,d=d)
def arp(s,k,v=.54,p=.0,length=.31,d=.20):
    t=tline(length)
    a=hz(k)*t
    z=wave(a+wave(a*2.002)*.075*np.exp(-t*31))+.37*wave(2*a+.06)+.26*wave(3.004*a+.18)*np.exp(-t*6)
    z+=.28*wave(a*.5+.11)+.15*wave(a*5.004)*np.exp(-t*9)
    z=sat(z,1.3)*env(t,.003,.036)*np.exp(-t*8.3)
    lay(tune,s,z,v*.18,p,r=.22,h=.37,d=d)
# Arranging
def hit(s,v=1.,pitch=30,metal=1.,length=2):
    kick(s,v,.53,pitch,True)
    thud(s,v,pitch,length)
    hammer(s+.007,metal*.88,-.1,hz(pitch)/hz(30),.41)
    gate(s+.026,v*.64,.24,h=.43,k=.75)
    cym(s,metal*.77)
def stomp(s,k=30,v=.87):
    kick(s,v,.39,k);gate(s+.004,v*.54,.0,k=.81)

# The same steel is heard three ways. At home it is just a fingernail
# catching the paint. The sympathetic note becomes the melody at 16 s.
def touch(s,key,gain,pan0=0.,hard=.5):
    t=tline(1.58);f=hz(key)
    z=0.
    for a,pitch,damp in [(1.,1.,3.1),(.34,1.006,4.8),(.37,2.002,6.3),(.18,2.769,8.2),(.20,3.947,8.3),(.23,5.399,9.6),(.094,7.031,14),(.12,8.136,11),(.057,11.113,18)]:
        impact=wave(f*pitch*(t-.000055*np.exp(-t*45))+rnd(.0,.064))
        z+=impact*a*np.exp(-t*damp)*(.46+.54*hard if pitch>3 else 1)
    knock=noise(t,410,4200)*.47*np.exp(-t*122)+.32*noise(t,280,620)*np.exp(-t*84)
    z+=knock*(hard+.45)
    lay(tune,s,hp(sat(z,1.17),119)*env(t,.0005,.12),gain*.31,pan0,.31,.12,.034)
def slide(s,v,p,rate):
    # The index finger and return spring are offset by about two frames.
    t=tline(.181);z=np.zeros_like(t)
    for j,(a,u,g) in enumerate([(0,1.,1.),(.0087,.73,.44),(.059,.83,.72),(.074,.58,.23)]):
        x=np.maximum(0,t-a/rate)
        f=447*rate*u
        z+=(.88*wave(f*x)+.28*wave(2.08*f*x)+.22*wave(4.23*f*x)+.76*noise(x,f*1.6,f*9))*np.exp(-x*110)*fade(x/.00048)*g
    z+=.12*noise(t,660,6100)*env(t,.016,.13)
    lay(perc,s,hp(sat(z,1.51),182)*env(t,.00035,.016),.213*v,p,.22,.035)
def comb(s,d,p0,p1,note=61,reverse=False):
    # Graduations pass faster in the middle, softer at both stops.
    t=tline(d); u=fade(t/d); base=hz(note)
    p=1.-u if reverse else u
    f=base*(1.+p)
    k=(.14*wave(phase(f))+.08*wave(phase(f*2.003))+.14*noise(t,1210,3320))*env(t,.052,.099)
    x=(k*np.sin(np.pi*u)*.20)
    lay(fx,s,np.column_stack([x*np.sqrt(1-(p-.5)),x*np.sqrt(1+(p-.5))]),1.,.0,.07,.05)
    for j in range(17):
        q=j/16;t0=.5-np.sin(np.arcsin(1-2*q)/3)
        pin(s+d*t0,.42 if j%4==0 else .26,p0+(p1-p0)*q,.56+(.58*(1-q if reverse else q)),.04)
def feed(s,d):
    # Low shaft vibration decelerates to rest, with a softer ticking top gear.
    t=tline(d);u=fade((t/d-.53)/.47)
    f=34.5*(1-.968*u)*(1+.005*wave(t*3.4)+.004*wave(t*7.7));ph=phase(f)
    z=bp(noise(t,125,1030)*(.54+.29*wave(ph*.25)+.16*wave(ph*3)),138,700)
    z+=.46*wave(ph*5)+.24*wave(ph*10)+.29*wave(ph*2)
    z+=.10*noise(t,710,3460)*(.47+.45*wave(ph*3))
    z=hp(z,70)*env(t,.014,.28)*np.sqrt(1-u)
    lay(fx,s,z,.116,0,.19,.04)
    for j,k in enumerate(np.where(np.diff(np.floor(ph*.25))>0)[0]):
        wood(s+k/sr,.42*(1-.68*u[k])*(1.1 if j%3==0 else .61),224+rnd(-11,11),.35*wave(t[k]*.61))
    slide(s+d-.03,.75,.11,.83)
def opening():
    air(0,9.64,.36);air(4.09,5.77,.34)
    touch(.016,54,1.02,-.09,.68)
    touch(.741,61,.54,.21,.45)
    pad(.024,4.67,[42,49,57,61],.49,.73,1.96,.35)
    draw(.32,.54,.27,640,2260,.08)
    wood(1.234,.23,334,-.17)
    touch(1.498,64,.64,-.19,.41)
    thud(1.994,.26,42,1.45)
    touch(2.008,66,.93,.07,.79)
    pad(1.936,3.22,[45,49,52,61],.42,.42,1.34,.51)
    lead(2.012,54,.72,.32,-.04,.48,0.,.10)
    draw(2.25,.7,.31,451,1850,.37)
    touch(2.745,61,.53,-.17,.62)
    wood(2.994,.31,260,.17)
    arp(3.253,64,.48,.14,.46,.14)
    wind(3.49,.497,.33,3950,433,.068)
    slide(3.993,.78,-.16,.93)
    thud(4.,.45,30,2.1)
    pad(3.78,2.79,[42,49,52,57,64],.67,.65,.77,.56)
    touch(4.015,66,.87,.21,.88)
    draw(4.11,.57,.35,670,2900,-.11)
    touch(4.753,61,.56,-.24,.65)
    wood(4.512,.41,315,-.11)
    kick(5.,.47,.28,30)
    touch(4.998,57,.73,.0,.92)
    arp(5.248,69,.52,.20,.41,.15)
    bass(5.5,.368,30,.4,.42,0.)
    slide(5.5,.52,.17,.77)
    wind(5.441,.56,.41,2730,370,.074)
    for j in range(4):
        slide(6+j*.5,.95+.025*j,[-.23,.16,-.13,.22][j],[.86,.94,.99,1.07][j])
        pin(6.25+j*.5,.59,[.32,-.23,.28,-.21][j],[.93,.54,.72,.79][j])
    stomp(6,26,.71);bass(6,.89,26,.72,.53,4)
    pad(5.82,3.2,[50,57,61,66],.60,.25,1.)
    anvil(6,61,.69,2.39,.05,.59,.12)
    touch(6.988,57,.68,.11,.68)
    anvil(7.49,57,.48,1.61,-.27,.41,.16)
    bass(7.241,.725,26,.6,.41,0,2)
    wind(7.20,.89,.71,7140,410,.13)
    stomp(8,28,.93);bass(8,.93,28,.79,.84,3)
    anvil(8,59,.88,2.4,-.05,.62,.16)
    pad(7.73,2.65,[52,59,62,66],.73,.54,.74)
    zoom(8.67,1.31,.56,47,False);wind(9.01,.635,.59,6700,560,.18)
    bass(9.25,.29,28,.77,.75);bass(9.62,.21,28,.67,.83,0,2)
    for i,k in enumerate([59,61,64,66]):
        arp(9.5+i*.125,k,.44+.07*i,-.58+i*.28)
def sketches():
    stomp(10,30,.92);thud(10,.63,30,1.98)
    anvil(10,66,.79,1.7,-.08,.47,.15)
    pad(9.99,5.66,[42,49,52,56],.75,.27,.9,.75)
    air(10.,5.72,.47)
    machine(10,16,.27,1.)
    for i,m in enumerate([0,2,3,5,6,8,11,12,14,15,16,18,19,21,23,24,26,27,28,29,30,31,32,33,34,36,37,38,39]):
        k=[66,78,73,69,76,66,81,73,78,76,66,61,78,69,73,76][i%16]
        code(10+m*.125,k,(.24 if m<24 else .62) if i%3 else (.41 if m<24 else .82),.57*wave(m*.1),.094 if i%4 else .118)
        pin(10+m*.125,.31,-.54*wave(m*.07),1.2)
    for s in [10.5,11.5,12.5,13.5]:
        snare(s,.55,215,.11);wood(s+.011,.74,340,.17)
    for s in [11.,12.,13.,13.75,14.,14.5,15.]:
        stomp(s,30,.74 if s%2 else .94)
    for i in range(8):
        bass(10.25+i*.5,.21,30,.55+.044*i,.58+.063*i,3)
    anvil(12,61,.69,2.51,.08,.42,.17,.25)
    draw(11.4,.47,.6,1520,4900,.26)
    machine(13.0,18,.58,1.5)
    pad(12,3.81,[54,61,64,68,76],.62,.73,.54)
    zoom(12.,3.77,.7,54)
    wind(12.01,3.71,.77,11400,1300,.14)
    bass(14,.63,30,.69,1.,3);bass(14.75,.92,30,.69,1.,0,12.)
    hammer(14,.82,-.13,1.3);anvil(14,73,.69,1.61,.07,.5,.1,.125)
    for i in range(12):
        s=14+i*.125;v=.37+.04*i
        snare(s,v,195+i*7,.065) if i%2==0 or i>7 else wood(s,v,412,.24)
        hat(s+.004,.74,.142,-.3)
    for i in range(12):
        code(15.+i*.0625,[78,90,88,85][i%4],.52+.017*i,.52*wave(i*.18),.044,.06)
        pin(15+i*.0625,.51,.16,1.2)
    for j in range(8):
        hat(15.5+j*.03125,.54+.06*j,.04,-.14)
    draw(15.08,.56,.88,1220,6240)
    wind(15.47,.29,.84,6800,460,.052,-.25)
    gate(15.68,.74,k=1.17)
    pin(15.874,.71,-.19,1.1)
harmonies={
    30:[42,49,57,61,68],
    26:[50,57,61,66,73],
    35:[47,54,57,62,66],
    28:[40,47,54,59,64]
}
def hook(s,keys,offsets,durs,v=.7):
    for i,(k,o,l) in enumerate(zip(keys,offsets,durs)):
        p=[.07,-.10,.12,0.,-.07,.1][i%6]
        lead(s+o,k,l,v,p,1.3,-1.65 if i==0 else 0,.24)
        if i%3==0 or o==2:anvil(s+o,k+12,.47*v,1.12,-p,.36,.18)
        if i%3==2:arp(s+o+.006,k+12,v*.7,-p,.294,.17)
def loop(s,k,part,bar):
    energy=[.94,1.,1.09][part]
    if bar%2==0:cym(s,.82)
    if bar==0 or part==2:hammer(s+.008,.83,.05,hz(k)/hz(30),.37)
    pad(s-.19,2.92,harmonies[k],.77+.12*part,.4,.89,1.+part*.14)
    if part==0:times=([0,.75,1,1.625],[0,.5,1,1.5,1.75],[0,.75,1,1.375,1.75],[0,.5,1,1.5])[bar]
    else:times=[0,.5,1.,1.5]+([1.75] if bar==1 else [])
    for i,o in enumerate(times):
        if s+o>=39.75:break
        kick(s+o,1.02 if o%1.==0. else .92 if o%1.==.5 else .75,.38,30)
        if o%1==0:gate(s+o+.005,.36,.21,.36,.062,.78)
    if part==0:pattern=[(.0,.36,0),(.406,.27,0),(.812,.167,12),(1.,.33,0),(1.375,.21,0),(1.66,.288,7)]
    elif part==1:pattern=[(.0,.204,0),(.215,.254,0),(.53,.157,0),(.712,.263,0),(1.,.199,12),(1.21,.247,0),(1.52,.16,0),(1.74,.213,0)]
    else:pattern=[(.0,.466,0),(.53,.43,0),(1.,.42,0),(1.51,.24,0)]
    for j,(o,l,delta) in enumerate(pattern):
        if s+o>=39.75:break
        if bar%2==1 and j==2:delta=7
        bass(s+o,l,k+delta,energy*.94,1.38 if j%3==0 else .84,5. if j%2==0 else 0.,0.)
    for i,o in enumerate([.5,1.5]):
        snare(s+o,.94,196 if bar%2 else 185,.21)
        gate(s+o+.012,.54,.17,.4,.17,1.12)
        if i==0:wood(s+o+.006,.61,338,-.28)
    if bar%2:snare(s+1.377,.29,249,.07)
    for i in range(16):
        o=i/8
        if s+o>=39.75:break
        if i%4==2:
            hat(s+o,1.02,.211,.16)
            if part:wood(s+o,.51,332,-.28)
        elif i%4==0:hat(s+o,.41,.082,-.2)
        elif i%3 or part:
            hat(s+o+.012,.47 if i%4==1 else .59,.088,-.38 if i%4==1 else .38)
            if i%3==0:pin(s+o+.01,.49,rndpan(),.75)
        if i%4==3 or i%8==0:
            note=harmonies[k][1+(i%4+j+bar)%4]+12
            arp(s+o,note,.39 if part else .25,.56*wave(o*2/3+.22),.225,.17)
    if bar in [1,3]:
        draw(s+1.26,.565,.68,790,4700,p=-.11)
        wind(s+1.31,.67,.68,7100,780,.065)
    elif part:
        wind(s+.76,.26,.42,7100,1370,.043,p=.35)
def drop():
    for i,k in enumerate([30,26,35,28]):
        loop(16+i*2,k,0,i)
    anvil(16,54,.91,2.43,-.09,.51,.13,.0,.95,'plate')
    anvil(18,61,.86,1.93,.21,.5,.15)
    anvil(20,59,.77,2.3,.14,.56,.12)
    anvil(22,64,.8,2.06,-.13,.52,.16)
    hook(16,[66,61,64,66,69,68,66],[0,.75,1.25,2.,2.375,2.75,3.5],[.64,.44,.69,.32,.29,.63,.44],.82)
    hook(20,[62,61,59,57,59,64,61,59],[0,.75,1.25,1.75,2.,2.75,3.25,3.625],[.58,.38,.42,.22,.71,.3,.31,.27],.85)
    zoom(17.39,.64,.43,54)
    slide(18.5,.86,-.2,1.08)
    for j in range(9):
        s=19.+j*.081
        wood(s,.71*(1. if j%2 else .77),rnd(378,440),.21*wave(j/7))
        pin(s+.018,.63,.11,rnd(.78,1.01),.05)
    gate(19.75,.66,-.16,k=1.3)
    comb(20.07,1.59,-.66,.63,59)
    comb(22.08,1.61,.66,-.63,52,True)
    zoom(21.36,.69,.56,52)
    wind(23.46,.51,.66,4000,215,.083)
    for i in range(4):pin(23.75+i*.0625,.88,-.4+.22*i,1.16)
def breath():
    thud(24,1.,30,3.26);kick(24,.74,.54,30,True)
    anvil(24,66,.91,3.8,-.07,.8,.25,0.,.58)
    anvil(24.025,42,.81,3.27,.1,.59,.2,0.,.60,'plate')
    pad(23.82,4.14,[42,49,56,57,61,64],.70,.66,1.01,.63)
    air(24.,3.85,.67)
    zoom(24.,1.62,.51,52,False)
    for j in range(3):
        slide(24.5+.5*j,.71,-.22+.23*j,.86+j*.06)
    draw(24.43,.91,.40,1180,4110,.53)
    pin(24.745,.53,.42,.54,.39);pin(24.79,.54,.23,.41,.37)
    arp(25.0,73,.91,-.31,.74,.48)
    draw(25.57,.44,.62,634,4500,-.36)
    arp(25.755,76,.83,.34,.58,.36)
    gate(26.0,.44,-.24,.61,.52,.53);thud(26.,.61,28,1.7)
    anvil(26.,68,.77,1.69,-.17,.54,.3)
    pad(25.68,2.17,[52,61,64,68,71],.62,.48,.61)
    for j in range(6):arp(26.253+j*.25,[64,68,71,73,76,80][j],.57+.056*j,.41*wave(j*.318),.265,.17)
    zoom(26,1.8,.82,49)
    wind(26.28,1.51,.91,8300,1050,.054)
    comb(26.18,1.29,-.33,.32,64)
    gate(27.5,.74,.22,k=1.2);hammer(27.63,.59,-.16,1.33,.17)
def drive():
    for i,k in enumerate([30,26,35,28]):loop(28+i*2,k,1,i)
    for i,k in enumerate([26,28]):loop(36+i*2,k,2,i)
    anvil(28.,54,.93,2.37,-.1,.5,.13,.0,.87,'plate')
    anvil(30.,69,.69,1.8,.21,.37,.12)
    anvil(32.,59,.82,2.17,-.13,.53,.13,.0,.86,'plate')
    anvil(34.,64,.73,2.17,.19,.46,.09)
    hook(28,[66,61,64,66,69,68,66],[0,.75,1.25,2.,2.375,2.75,3.5],[.64,.44,.69,.32,.29,.63,.44],.93)
    hook(32,[71,73,69,66,68,71,73,76],[0,.75,1.25,1.75,2.,2.75,3.25,3.625],[.59,.38,.44,.22,.68,.31,.31,.27],.84)
    zoom(28.91,.57,.35,45,False)
    wind(29.21,.82,.73,4800,616,.12)
    feed(28.,3.013)
    draw(30.48,.59,.68,1770,7400,p=.3)
    zoom(31.26,.78,.51,52)
    cym(34.,.69);machine(35.5,8,.72,2.)
    anvil(36,62,.83,2.36,.1,.53,.15)
    anvil(38,64,.87,1.84,-.12,.5,.13)
    hook(36,[66,69,73,76,71,73,76,80],[0,.5,1.,1.75,2.,2.5,3,3.5],[.42,.46,.69,.20,.46,.46,.46,.23],.89)
    pad(35.78,2.86,[62,69,73,76],.47,.38,.91)
    pad(37.73,2.04,[64,71,76,80],.56,.38,.49)
    zoom(36.,3.76,.83,56)
    for i in range(14):
        wood(38+i*.125,.5+i*.034,298+i*12,rndpan())
        if i>5:snare(38+i*.125,.33+.017*i,181+8*i,.13)
    wind(37.58,2.13,.9,10500,1140,.097)
    machine(39.0,12,.69,2.)
    for j in range(8):
        s=36+j*.5
        wind(s-.105,.116,.63,4910,911,.032,.21*(-1)**j,.07)
        slide(s,.74,.3*(-1)**j,1.12-.06*j)
    hammer(39.511,.69,.16,1.21,.17)
def end():
    for j,k in enumerate([30,26,28,30]):
        s=[40.,40.5,42.,42.5][j]
        hit(s,.94 if j%2==0 else 1.08,k,.86,1.77 if j%2 else .69)
        anvil(s,[54,57,59,61][j],.97,1.42,(-1)**j*.16,.5,.11)
        anvil(s+.018,[66,69,71,73][j],.49,1.48,-(-1)**j*.27,.55,.14)
        bass(s,.422 if j%2==0 else .881,k,.54,1.51,0)
        if j%2:
            pad(s-.066,1.48,harmonies[k],1.18,.1,.72,1.29)
            lead(s,[54,57,59,61][j],1.16,1.06,.04,1.21,-.32,.22)
            wind(s+.77,.58,.66,6100,630,.087)
        else:snare(s+.016,.64,178,.33)
    draw(41.095,.56,.59,520,3380,-.32)
    pin(41.253,.69,.22,.64);pin(41.505,.56,-.44,1.)
    zoom(42.76,1.15,.72,51)
    wind(43.19,.75,.72,5300,410,.095)
    hit(44.,1.06,30,.97,3.82)
    anvil(44.003,54,1.,3.92,-.09,.66,.17,0.,.59,'plate')
    anvil(44.011,66,.77,3.94,.13,.54,.19,0.,.57)
    anvil(44.021,73,.43,3.92,-.32,.69,.19,.0,.63)
    pad(43.97,3.99,[42,49,57,61,66,68],1.03,.065,2.89,.81)
    air(44.,3.91,.59)
    zoom(44.04,2.07,.62,46,False)
    lead(44.,54,1.31,.97,.05,.87,0,.21)
    pin(45.26,.47,.19,.46,.28);pin(45.296,.34,-.12,.68)
    arp(45.5,78,.61,.16,.68,.39)
    pin(45.51,.34,.1,.88)
def iron(s,gain=1.,p=0.,f=1.,span=1.45):
    # hard blows on a massive beam, steel-scatter sidebands with late strike
    t=tline(span)
    z=.39*noise(t,374,5700)*np.exp(-t*99)+.38*noise(t,1700,11900)*np.exp(-t*214)
    for k,amp,dec in [(245,.35,39),(585,.155,27),(887,.139,26),(1117,.162,7.4),(1672,.103,19.4),(2111,.119,13.),(2573,.131,12.3),(3053,.087,24.),(3666,.099,14.),(4427,.054,5.3),(5041,.024,11.1),(6596,.036,16.),(8311,.032,18.8)]:
        k=k*rnd(.998,.9995)*f
        z+=(wave(k*t+rnd(.0,1.))+.66*wave(k*t*(1.+rnd(.001,.004))+rnd(.0,1.)))*amp*np.exp(-t*dec)
    z=hp(sat(z,1.42)*env(t,.0003,.065),338)
    lay(perc,s,z,.337*gain,p,r=.63,h=.24)
    pin(s+.111,.42*gain,-.17,1.21)
    pin(s+.166,.18*gain,.31,1.06)
def zoom(s,span,v=.65,key=42,up=True,p=.0):
    t=tline(span)
    # focused noise traversing octave shifts
    def side():
        a=(t/span if up else 1-t/span)
        z=.51*noise(t,110,448)+.14*noise(t,490,2418)
        gr=0
        for j in range(7):
            f=100.*2.**(j*.97)*hz(key)/hz(53)
            res=noise(t,f*.81,f*1.16)
            lfo=wave((7.+j*1.1)*t+rnd(.0,.1))
            gr+=(1.+.21*lfo)*.44*res*np.exp(-((a-.1667*j)/.235)**2)
        z=(z*(.84+.18*wave(12*t+.11))+.72*gr)*fade(a*1.35)*env(t,.018,.047)
        return hp(sat(z*.95,1.58),99)
    z=np.column_stack([side(),side()])
    lay(fx,s,z,.235*v,p,r=.18,h=.136)
def forge():
    for t,a,m,rate in [(0.,1.,-.1,.86),(2.,.54,.21,.713),(4.,1.,.04,1.),(5.,.75,-.24,.791),(6.,.58,-.03,.7),(7.,.82,.21,1.),(8.,.74,.04,.908),(9.,.70,.18,.93),(10.,.66,.08,1.14),(12.,.49,-.15,1.36),(14.,.61,.03,.811),(16.,.99,-.12,1.),(18.,.58,.12,.87),(20.,.87,.19,.82),(22.,.64,-.33,.87),(24.,.76,.26,1.2),(28.,.93,-.05,1.),(30.,.67,-.23,.912),(32.,.8,.12,.721),(34.,.71,-.26,.97),(36.,.82,.2,.86),(38.,.85,-.24,.954),(40.,1.,.21,.69),(40.5,1.,-.11,.98),(42.,.89,.22,.752),(42.5,1.,.04,1.05),(44.,1.05,.0,.948)]:
        if t>=8:iron(t+.003,a*(.71 if t<16 else 1.),m,rate)
    for t in np.r_[16.5:24.:1.,28.5:40.:1.]:
        iron(t+.003,.38,-.26,rnd(.63,.97),.38)
    for s,v in [(1.14,.31),(2.51,.32),(3.46,.44),(4.28,.69),(5.72,.37),(7.6,.42),(8.99,.27),(10.25,.39),(12.89,.29),(24.64,.62),(25.91,.26),(40.77,.41),(41.0,.37),(42.74,.36),(44.15,.18)]:
        if s<8:continue
        p=rndpan()
        for j in range(5):
            pin(s+j*.028+.003*j*j,v*.64,p,rnd(.79,1.08))
            wood(s+j*.028+.003*j*j,v*.57,rnd(427.,485.),p)
    # staccato club responses
    for a in [16.,28.,36.]:
        for i in range(7 if a<36 else 3):
            s=a+i+.625
            k=[30,30,26,26,35,35,28][i] if a<36 else [26,26,28][i]
            t=tline(.166)
            ph=phase(hz(k)*(2.03+.11*np.exp(-t*11)))
            z=0
            for j in range(1,34):
                z+=wave(j*ph+.1)*(.86/(j+.2)**.69)*np.exp(-t*(3+j*.54))
            z=hp(sat(z,1.84)*env(t,.002,.062),139)
            lay(tune,s,z,.213,.17*(-1)**i,r=.26,h=.079,d=.18)

for part in [opening,sketches,drop,breath,drive,end,forge]:
    part();print(part.__name__,round(time.time()-now,2),flush=True)
# Room response built from density ramp and multi-band colored reflections.
def room(buf,len0=1.,pred=.01,freq=5600,filter0=180):
    t=tline(len0)
    h=[]
    for ch in range(2):
        ir=(noise(t,270,2600)*.75+noise(t,2800,7400)*.44*np.exp(-t*3.4))*np.exp(-t*6.6/len0)*fade(t/(len0*.024))
        ir*=.88/np.linalg.norm(ir)
        for z in [.014,.022,.036,.044,.058,.071,.089]:
            ir[roll(z*rnd(.83,1.06))]+=rnd(.048,.13)*rng.choice([1.,-1.])
        h.append(ir)
    h=np.array(h).T
    out=np.zeros_like(buf)
    a=roll(pred)
    for j in range(2):out[a:,j]=sig.fftconvolve(buf[:,j]*.77+buf[:,1-j]*.23,h[:,j],mode='full')[:n-a]
    return bp(out,filter0,freq)
def tap():
    inp=bp(delay,255,5550)
    for t,amount,lr in [(.375,.90,-.61),(.75,.56,.61),(1.125,.32,-.42),(1.5,.178,.54)]:
        x=pan(inp[:,::-1],lr)
        put(tune,x,roll(t),amount*.81)
        put(long,x,roll(t),amount*.37)
def glue(x,up=.018,down=.185,ratio=.38,th=.27):
    power=np.mean(x*x,axis=1)
    y=np.sqrt(np.maximum(nd.uniform_filter1d(power,size=roll(up)),0))
    held=nd.maximum_filter1d(y,size=roll(up))
    m=1/(sr*down)
    fall=sig.lfilter([m],[1,m-1],held)
    h=np.maximum(y*.80,fall)
    return x*(np.minimum(1.,th/(h+.000001))**ratio)[:,None]
def limit(x,target):
    look=roll(.005)
    peak=nd.maximum_filter1d(np.max(abs(x),axis=1),size=look*3)
    m=1/(sr*.073)
    fall=sig.lfilter([m],[1,m-1],peak)
    g=np.minimum(1.,target/np.maximum(peak,fall+.00001))
    g=nd.uniform_filter1d(g,size=look*2)
    return x*g[:,None]
def master():
    tap()
    A=room(short,.501,.007,7210,201)
    B=room(long,2.91,.037,5180,174)
    print('Renders',round(time.time()-now,2),flush=True)
    # print bus levels
    for a,x in [('kick',kc),('beats',perc),('low',lows),('tune',tune),('pad',ath),('fx',fx),('room',A),('hall',B)]:
        print(a, db(rms(x)), db(peak(x)),flush=True)
    bd=np.minimum(bdkey,1.)
    sd=np.minimum(skey,1.)
    gate1=np.ones(n)
    for at,to,depth in [(15.749,15.997,.039),(27.757,27.997,.057),(39.76,39.997,.025),(41.82,41.996,.21),(43.79,43.997,.07)]:
        i=roll(at-.03);j=roll(to)
        gate1[i:j]*=1-(1-depth)*env(np.arange(j-i)/sr,.035,.003)
    tails=(.56*A+.326*B)*(1-.25*bd-.06*sd)[:,None]
    p1=glue(tune,.024,.148,.53,.126)
    p2=glue(perc,.016,.16,.42,.141)
    b1=glue(lows,.044,.24,.46,.219)
    mix=(kc*.985 + p2*1.09 + b1*(1-.86*bd)[:,None]*1.10+p1*(1-.33*bd-.13*sd)[:,None]*.94
        +ath*.81*(1-.33*bd-.14*sd)[:,None] +fx*(1-.31*bd)[:,None]*.91+tails)
    mix*=gate1[:,None]
    mix=hp(mix,28,3)
    mid=np.mean(mix,axis=1)
    width=hp((mix[:,0]-mix[:,1])/2,101)
    mix=np.column_stack((mid+width,mid-width))
    # broad smile
    mix+=hp(mix,5200,1)*.146-.09*bp(mix,265,520,1)
    mix=glue(mix,.026,.19,.20,.287)
    # dose soft saturation into dry signal
    mix=.7*mix+.3*np.tanh(mix*1.2)/1.2
    t=tline(48); trim=env(t,.0009,.584)
    # applied gain contour in dB
    pts=[(0.,3.04),(.5,2.82),(1.85,2.48),(2.,2.59),(3.6,2.24),(4.,.46),(5.,.24),(8.,-.78),(10.,-.91),(11.,-1.5),(13.,-1.23),(15.61,-.39),(15.75,0),(16.,.41),(23.93,.35),(24.,-.81),(24.5,-3.3),(25.8,-4.3),(26.,-2.9),(27.5,-2.),(27.8,.0),(28.,.66),(36.,.69),(39.57,.89),(40.,.52),(41.77,-.5),(42.,.6),(43.77,-.6),(44.,.92),(44.72,.0),(46.,-1.7),(47.94,-4.0)]
    trim*=10**(np.interp(t,*zip(*pts))/20)
    mix*=trim[:,None]
    mix = mix.astype(np.float32)
    mix += .32*(mix-mix.mean(1)[:,None])
    print('end',peak(mix),db(rms(mix)),flush=True)
    return mix
def output(x,amp=.742):
    signal=limit(x*amp,.72)
    for i in range(24):
        p=signal[i*2*sr:(i+1)*2*sr];print(i*2,'rms',db(rms(p)), 'peak', db(peak(p)), 'corr', np.round(np.corrcoef(p.T)[0][1],2))
    print('headroom',peak(signal),flush=True)
    rng=np.random.default_rng(1936)
    dither=(rng.random(signal.shape)-rng.random(signal.shape))*.7
    io.wavfile.write(sys.argv[1] if len(sys.argv)>1 else 'score.wav',sr,np.clip(np.round(signal*32767+dither),-32768,32767).astype('int16'))
output(master())
print(time.time()-now)
