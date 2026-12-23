"""WALTZ WORK • Chorzów / 120 BPM / 18 bars / 36 seconds

Original score, Foley and mix for the third cut. Stereo, 48 kHz.
Run python forge.py score.wav with NumPy and SciPy. No audio assets required.
"""
import sys
from pathlib import Path
import numpy as np
from scipy import signal, ndimage as nd
from scipy.io import wavfile

sr = 48000
def ix(s): return round(s * sr)
def time(s): return np.arange(ix(s)) / sr
def note(n): return 440 * 2 ** ((n - 69) / 12)
def sine(p): return np.sin(2 * np.pi * p)
def phase(f): return np.cumsum(f) / sr
def soft(x): return np.tanh(x)
def rms(x): return np.sqrt(np.mean(x * x) + 1e-16)
def norm(x): return x / rms(x)
def clip(x): return np.clip(x, 0, 1)
def curve(x):
    x = clip(x)
    return x * x * (3 - 2 * x)
def env(t, a=.00065, r=.014): return curve(t / a) * curve((t[-1] - t) / r)
def filt(x,f,m='lowpass',n=2):
    return signal.sosfilt(signal.butter(n,f,m,fs=sr,output='sos'),x,axis=0)
def hi(x,f,n=2): return filt(x,f,'highpass',n)
def band(x,a,b,n=2): return filt(x,(a,b),'bandpass',n)
def airy(t,a=90,b=15600): return norm(band(rng.standard_normal(t.size),a,b))
def theta(x): return (1+x)*np.pi/4
def pan(z,p): return np.column_stack([z*np.cos(theta(p)),z*np.sin(theta(p))])*np.sqrt(2)
def bus(): return np.zeros((ix(36), 2), dtype=np.float32)
rng=np.random.default_rng(2848)
u=rng.uniform
def rnd(): return u(-.78,.78)
punch,dry,floor,hook,room,hall,delay,wash=(bus() for _ in range(8))
pump=np.zeros(len(punch))
def hit(bus, s, x, amp=1):
    start=ix(s)
    if start<0: x=x[-start:];start=0
    y=bus[start:start+len(x)]
    if len(y): y+=x[:len(y)]*amp
def lay(s,z,v=1,p=0,send=.13,l=0,d=0,b=dry):
    snd=(pan(z,p)*v).astype(np.float32)
    hit(b,s,snd)
    if send: hit(room,s,snd,send)
    if l: hit(hall,s,snd,l)
    if d: hit(delay,s,snd,d)
def duck(s,a=.84,dur=.245):
    t=time(dur); side=pump[ix(s):ix(s)+len(t)]
    side[:]=np.maximum(side,a*(1-curve((t[:len(side)]-.04)/(dur-.04))) )
def kick(s,v=1,big=False):
    t=time(.52 if big else .345)
    z=phase(48.9+1300*np.exp(-t*835)+139*np.exp(-t*68)+51*np.exp(-t*18))
    x=sine(z)+.24*sine(z*2-.1)*np.exp(-9*t)+.17*sine(z*3+.06)*np.exp(-20*t)
    x*=np.exp(-t*(5.5 if big else 9.1))
    x=soft(x*1.95)+.17*airy(t,820,9000)*np.exp(-180*t)
    x+=.20*sine(phase(127+160*np.exp(-t*65)))*np.exp(-t*19)
    lay(s,x*env(t,.00025,.08),v,send=.08,l=.055 if big else 0,b=punch)
    duck(s,min(1,v)*.92,.31 if big else .237)
def boot(s,v=1):
    # Several shoes strike the loading dock, with a heel/toe doublet.
    for k in range(6):
        t=time(.36); f=u(81,131)
        z=.72*sine(phase(f+f*.88*np.exp(-48*t)))*np.exp(-18*t)
        z+=airy(t,95,385)*.55*np.exp(-15*t)+airy(t,480,u(2100,7600))*.39*np.exp(-58*t)
        z+=airy(t,900,5400)*np.exp(-110*abs(t-u(.021,.043)))*.18
        lay(s+(0 if not k else u(-.009,.023)),soft(z)*env(t),v*(.6 if not k else .28),0 if not k else rnd(),.48,.17,b=punch)
def snare(s,v=1,p=.02):
    t=time(.29); f=195*u(.957,1.043)
    tone=sine(phase(f+157*np.exp(-t*93)))*np.exp(-t*19)
    x=.64*tone+.29*sine(t*f*1.69)*np.exp(-t*29)
    x+=.50*airy(t,770,10800)*np.exp(-t*15)+.37*airy(t,950,3450)*np.exp(-t*24)
    lay(s,env(t)*soft(1.54*x),.71*v,p,.28,.12)
    for i,dt in enumerate([-.006,.008,.022]):
        y=airy(t,u(550,900),u(2600,5000))*np.exp(-t*(68 if i<2 else 18))
        lay(s+dt,env(t)*soft(y),v*.29,[-.62,.71,-.04][i],.44,.13)
def hiss(s,v=1,p=.26,dur=.06,open_=False):
    t=time(dur)
    r=airy(t,5200,15700)+.31*(sine(6423*t)*sine(3213*t)+sine(8921*t)*sine(1232*t))
    if open_:r+=.53*airy(t,2700,7900)
    lay(s,r*env(t,.001,.011)*np.exp(-t*4/dur),.150*v,p,.23,.05)
def edge(s,v=1,p=0,ratio=1,l=.06,echo=0,tail=.135,back=False):
    # A stamp on a narrow strip of sheet metal.
    t=time(tail);f=u(.94,1.08)*ratio
    y=airy(t,890,11000)*np.exp(-310*t)*.52+airy(t,530,2000)*np.exp(-t*69)*.39
    for n,(freq,a) in enumerate([(462,.46),(1150,.48),(2741,.38),(4610,.18),(7375,.13)]):
        y+=sine(t*f*freq)*a*np.exp(-t*(4+.95*n)/tail)
    x=env(t,.00019,.013)*soft(y*1.8)
    lay(s,x[::-1] if back else x,v*.45,p,.34,l,echo)
def iron(s,n=43,v=1,p=0,dur=1.45,l=.26,echo=.04,back=False):
    # Tuned I-beam, detuned partial pairs drift against the pitched body.
    t=time(dur);f=note(n);z=np.zeros_like(t)
    for k,(ratio,a,dec) in enumerate([(1,.56,4),(1.97,.26,5),(2.774,.45,3.7),(4.2,.18,6),(5.396,.43,4.7),(8.933,.25,6.4),(13.2,.24,8.8),(19.5,.16,13),(25.57,.115,9),(37,.1,26),(49,.085,21)]):
        if f*ratio>15800:continue
        ph=f*ratio*t+.14*(1-np.exp(-t*125))
        z+=a*(sine(ph)+.6*sine(ph+u(.6,4.2)*t))*np.exp(-t*dec/dur)
    x=.52*airy(t,1270,13500)*np.exp(-112*t)+.8*airy(t,90,730)*np.exp(-44*t)
    x+=.29*airy(t,1830,6500)*np.exp(-t*14)
    a=env(t,.00031,.044)*(soft(z*.99)+soft(x)*.94)
    lay(s,a[::-1] if back else a,v*.56,p,.59,l,echo)
def suck(s,dur=.5,v=.6,p=1,bass=True):
    # Exponential approach, then a stereo fly-by across the cut.
    t=time(dur*1.65);x=t/dur;a=np.exp(-abs(x-1)*4.95)
    f=1250*(1-curve((x-.87)/.3)) + 170
    z=airy(t,420,8200)*.25 + airy(t,135,690)*.36
    z+=sine(phase(f))*.097+airy(t,4200,13000)*.15
    lay(s-dur,env(t)*z*a,v,p*(2*curve((x-.48)/1.06)-1)*.8,.24,.14,b=wash)
    if bass:
        z=sine(phase(50+205*(1-curve((x-.55)/.65))))*.31
        lay(s-dur,z*a*env(t),v,0,.1,0,b=wash)
def sub(s,v=1,length=1.6,root=31):
    t=time(length);p=phase(note(root)*(1-.28*curve(t/length))+128*np.exp(-22*t))
    x=soft(1.42*sine(p)+.24*sine(2*p)+.22*sine(3*p))*np.exp(-2.75*t/length)
    lay(s,x*env(t,.002,.12),.84*v,0,.06,.1,b=floor)
def bass(s,d,k=31,v=1,slide=0,grit=1):
    t=time(d); f=note(k)*2**((slide*curve((t-.45*d)/(.51*d)))/12)
    p=phase(f+f*.56*np.exp(-t*126))
    # Two operators with slightly detuned distortion harmonics.
    mod=(.21*np.exp(-t*20)+.062)*grit*sine(2*p+.07*sine(3*p))
    x=soft(1.65*sine(p+mod)+.21*sine(p*2.002+.05)+.24*sine(p*3+.07))
    x=.59*x+.66*sine(p)+.08*sine(2*p)
    gritlayer=hi(soft(3.1*(x+.51*sine(2.02*p)+.54*sine(2.99*p))),225)
    y=hi(x+.44*gritlayer*grit,29)
    lay(s,.625*y*env(t,.0026,.028)*(.76+.24*np.exp(-16*t)),v,0,.09,0,b=floor)
def brass(s,d,k=43,v=1,glide=0,mode=0,echo=.1):
    # Breathy, inharmonic attack into a stack of tuned reeds.
    t=time(d)
    cents=glide*curve((t-d*.28)/(.60*d))+u(-.65,-.25)*np.exp(-t*43)
    cents+=.13*sine(5.2*t)*curve(t/.15)
    for j,interval in enumerate(([0,7,12,14] if mode==1 else [0,7,12,15] if mode==0 else [0,12,19,24])):
        f=note(k+interval)*2**(cents/12)
        z=np.zeros_like(t)
        for detune in [-.0052,0,.0054]:
            p=phase(f*(1+detune))+u(0,.33)
            z+=np.mod(p+.5,1)-.5
        y=filt(z,1300+j*300)+.41*filt(z,4900)*np.exp(-t*10)
        y=hi(soft(y*1.73),136)
        y*=env(t,.009,.038)*(.64+.51*np.exp(-16*t))
        lay(s+.002*j,y,[.44,.29,.32,.20][j]*v,[-.16,.41,-.46,.20][j],.24,.16,echo,b=hook)
def plonk(s,d,n=55,v=.78,p=0,echo=.16,glide=0):
    t=time(d)
    ph=phase(note(n)*2**((glide*curve((t-.6*d)/(.35*d))+.8*np.exp(-t*96))/12))
    x=sine(ph+(.28*np.exp(-t*28)+.08)*sine(2*ph+.21*sine(ph*3)))
    x+=.51*sine(2.002*ph+.06*sine(5*ph))+.19*sine(3.01*ph)
    x=hi(soft(x*1.64),128)
    lay(s,x*env(t,.002,.027)*np.exp(-t*1.29/d),.43*v,p,.28,.16,echo,b=hook)
def wheel(s,d=2):
    t=time(d)
    y=phase(25+41*curve(t/d))
    z=airy(t,40,185)*(1+.45*sine(y))*.33+.15*sine(1.5*y)+.11*sine(5*y)
    z+=.09*airy(t,500,4200)*((sine(y)+1)*.5)**5
    lay(s,z*env(t,.13,.13),.84,0,.27,.06,b=wash)
    for k in range(16):
        edge(s+k*.125,.9 if k%4==0 else .36,(-1)**k*.53,.43 if k%2==0 else .8,tail=.17)
def glide(s,d,amp=1):
    t=time(d); a=curve(t/d);n=airy(t,270,4800)
    ph=phase(80*2**(a*3.45));y=sine(ph)*.33+.23*sine(ph*2)+sine(ph*4)*.14
    y+=n*.38+airy(t,2210,13600)*.26
    lay(s,amp*y*a*env(t,.01,.025),.52,(2*a-1)*.5,.15,.055,b=wash)
def skid(s,d,v,pan_dir=1):
    # Friction clusters locking into and out of resonance.
    t=time(d); a=t/d; f=810+196*sine(a*1.3)+215*a+10*sine(t*26)
    m=.4+.6*clip(.5+.48*sine(13*t)+.23*sine(36*t)+.32*sine(3.5*t))
    x=.51*airy(t,320,2300)+.27*airy(t,6000,14800)
    x+=.39*sine(phase(f+.49*airy(t,5,280)*f))+.28*sine(phase(f*1.86))*m
    lay(s,env(t,d*.21,d*.3)*m*x,v,pan_dir*(2*a-1)*.78,.55,.43,b=wash)
def bed(s,d,keys,v,wide=.68,angry=False):
    t=time(d)
    for j,n in enumerate(keys):
        f=note(n)
        ph=phase(f*(1+.0017*sine(u(.26,.54)*t)))
        y=.6*sine(ph)+.55*sine(ph*1.003)+.13*sine(ph*2.002)
        if angry:y=soft(y*2.1)
        lay(s,y*env(t,.23,.32)*(.75+.18*sine(.41*t+j)),v,wide*(-1)**j,.13,.22,b=hook)
def boom(s,v=1,n=43,deep=True):
    kick(s,v,True);boot(s,v*1.02);iron(s,n,v*.84,0,1.38,.49)
    if deep:sub(s+.04,v*.93,1.42,n-12)
    hiss(s,v*.91,-.28,.94,True)
def hatline(s,w=1):
    for i,v in enumerate([.27,.27,.95,.33,.21,.28,.96,.54,.42,.30,1,.22,.42,.32,1,.31]):
        hiss(s+i*.125+(.013 if i%2 else 0),w*v,(-.42 if i%2 else .36),.17 if i%4==2 else .053,i%4==2)
def house(s,weight=1,pattern=0):
    for i in ([0,4,7,10,12] if pattern==2 else [0,3,6,8,12,14] if pattern==1 else [0,4,8,12]):
        kick(s+i*.125,weight*(1 if i%4==0 else .72))
    for i in (4,12):
        snare(s+i*.125+.007,weight)
        edge(s+i*.125,.6*weight,(-.35 if i<8 else .36),1.51)
    hatline(s,weight*.91)
    for i in [3,6,10,15]: edge(s+i*.125+(.015 if i%2 else 0),.5*weight,rnd(),u(.42,1.31))
    snare(s+1.370,.22*weight,-.37)
def punct(s,step=.25,v=1):
    for j in range(5):
        edge(s+j*step,v*(1-j*.13),-.63+j*.32,1.72**(j/4),.05,.16,.088)

# 00–08. Far room, near metal. Three attacks establish the rhythm before the kick.
t=time(7.91)
lay(0,env(t,.13,.7)*(.079*airy(t,49,140)+.026*airy(t,150,2600)),1,0,.37,.17,b=wash)
bed(0,3.94,[31,43,50,58,69],.092)
iron(0,45,.91,-.2,1.24,.82,.09);edge(.002,.76,.12,.45,.27,tail=.54)
skid(.03,.66,.26); sub(.001,.53,1.11,31)
iron(.75,50,.87,.32,1.35,.61,.1);edge(.75,.67,.3,.91,tail=.43)
skid(.68,.69,.24,-1);iron(1.5,43,1,-.25,.62,.52);boot(1.5,.63)
suck(2,.69,.73,-1);iron(1.62,62,.45,.16,.38,back=True)
boom(2,1.04);bed(2,2,[43,50,53,57,67],.116,.46,True)
skid(2.11,1.4,.21)
for j,k in enumerate([43,46,50]):
    edge(2.47+j*.25,.64,(-1)**j*.55,.58+j*.2,l=.25,echo=.12)
    plonk(2.47+j*.25,.36,k,.43,rnd(),.31)
boot(2.75,.72);kick(2.75,.63);iron(3.5,41,.85,.16,.7,.51)
suck(3.5,.26,.49);suck(4,.49,.77);glide(3.26,.68,.65)
wheel(3.95,2.01);boom(4,.91,43,False)
for i in [2,3,6,7]:
    t=4+i*.25;boot(t,.72 if i%2==0 else .46);kick(t,.63 if i%2==0 else .41)
for t,n in [(4,43),(4.75,46),(5.5,41)]:
    iron(t,n,.81,.13,.91,.27);bass(t+.08,.51,n-12,.76)
skid(5.3,.65,.32);suck(6,.44,.8,-1)
boom(6,.91,43,False);bass(6.08,.48,31,.89)
for j in range(4):
    a=6+j*.5
    if j:kick(a,.8)
    if j%2:snare(a,.69);boot(a,.74)
    hiss(a+.25,.83,rnd(),.16)
for i,n in [(0,55),(3,58),(6,53),(8,50),(10,53),(12,43)]:
    at=6+i*.125;plonk(at,.31,n,.96,rnd()*.49,.23);edge(at,.72,rnd(),.74)
    if i>=3:bass(at,.215,n-24 if n>=52 else n-12,.82)
glide(7.12,.78,.69);suck(8,.43,.87,-1)

# 08–12. Version wheel on a tightly gated ratchet. Double the clock twice.
house(8,.84,1);iron(8,43,.85,0,.82,.27)
for i,k,length in [(0,31,.35),(3,34,.32),(6,29,.215),(8,31,.33),(11,38,.19),(13,34,.21),(15,29,.11)]:
    t=8+i*.125
    bass(t,length,k,.95);plonk(t,length,k+24,.76,rnd()*.54,.17)
for j,(start,dt,count) in enumerate([(8,.5,2),(9,.25,4),(10,.125,8),(11,.0625,12)]):
    for i in range(count):
        a=start+i*dt
        edge(a,.87 if i%2==0 else .49,sine((a-8)*1.35)*.52,.67+(.23*(a-8)),.07,0,.12)
        if i%2==0: hiss(a,.73,-.22,.06)
for j in range(7):
    a=10+j*.25
    if j%2==0:kick(a,.91)
    bass(a,.22,31 if j<4 else 38,.85,0 if j<4 else j-2)
    if j%2==0:snare(a,.84)
    else:boot(a,.59)
for i in range(6):snare(11+i*.125,.36+.09*i,rnd()*.5)
brass(10,.59,46,.82,0,1);brass(10.75,.96,41,.91,7)
glide(10.23,1.53,1)
edge(11.75,.72,-.2,1.37,tail=.064)
suck(12,.13,.78,1)

# 12–20. The widened voice answers the low reeds.
boom(12,1.16,43,False)
for j in range(4):
    start=12+2*j
    if j: house(start,.96,2 if j==3 else 0)
    else:
        for i in [4,8,12]: kick(start+i*.125,1)
        for i in [4,12]:snare(start+i*.125,.94)
        hatline(start)
    if j:iron(start,[43,46,41,48][j],.77,.11,.94,.27)
    for k in [0,3,6]:
        boot(start+k*.25,.86 if k==0 else .64)
    if j in [0,1]:
        for i,k,d in ([(0,31,.37),(3,31,.28),(6,34,.32),(9,31,.27),(12,29,.32),(15,26,.122)] if not j else
                      [(0,31,.58),(5,31,.11),(6,34,.29),(9,38,.17),(11,36,.11),(12,34,.32),(15,29,.115)]):
            bass(start+.125*i,d,k,1.04,2 if i==12 and j else 0)
        for i,n,d,bend in ([(0,43,.31,0),(6,46,.43,0),(12,41,.38,2)] if not j else [(0,43,.59,0),(6,46,.31,0),(9,50,.24,-2),(12,46,.37,-3)]):
            brass(start+i*.125,d,n,1.15,bend,1 if n in [41,46] else 0)
            edge(start+i*.125,.84,rnd(),.56)
    else:
        for i,k,d in [(0,29,.4),(4,29,.2),(6,36,.27),(9,29,.31),(12,29,.38)]:
            bass(start+.125*i,d,k+(2 if j==3 else 0),1,5 if i==12 else 0)
        if j==2:
            brass(start,.55,41,1.06,0,1)
            brass(start+.75,.83,41,.95,7,2)
            for i in range(7):
                plonk(start+i*.25,.32,[65,69,72,74,72,69,65][i],.67,(-1)**i*.125*i,.21)
        else:
            for i,key in enumerate([55,58,62,60]):
                at=start+i*.5
                iron(at,key,.72,(-1)**i*.55,.45,.13,.12)
                brass(at,.235,key-12,.93,0,2)
                plonk(at+.25,.21,key+12,.64,.38*(-1)**i,.21)
    suck(start+2,.31,.63,(-1)**j)
    if j%2:hiss(start+1.75,.69,-.54,.36,True)

# 20–24. Unsteady shuffle then the alphabet gathers speed and cuts to air.
boot(20,1);kick(20,.9);iron(20,55,.85,0,.84,.24)
for i,k in enumerate([55,62,58,65,62,53,57,60]):
    a=20+i*.25+[0,.024,-.012,.033][i%4]
    plonk(a,.16,k,.93,(-1)**i*.35,.19,-2 if i%2 else 0)
    edge(a,.81,rnd(),1.75 if i%2 else .71,.14,.08,.13)
    edge(a+.128,.41,rnd(),1.64,tail=.084,back=True)
    if i in [2,6]:snare(a,.79)
    if i in [0,3,5]:bass(a,.22,31 if i!=5 else 29,.8)
    if i in [3,5]:kick(a,.82)
    hiss(a+.12,.49,rnd())
suck(22,.32,.73)
boot(22,1);kick(22,.94);iron(22,43,.79,.12,1.1,.35)
for i in range(26):
    t=22+1.73*(i/26)**.84
    edge(t,.65+(i%4==0)*.25,(-1)**i*.52,.58+1.35*i/26,tail=.11)
    if not i%2:plonk(t,.113,55+[0,3,7,10,12,15,19][i//4],.63,rnd(),.09)
for i in range(7):
    if i in [2,4]: kick(22+i*.25,.86)
    snare(22+i*.25,.53+i*.062)
brass(22,.48,43,.86);brass(22.5,1.23,43,.87,12)
glide(22.12,1.63,1.17)
suck(24,.16,.93,-1)
# 24–32. Full chorus. G minor, Bb, F, then C and D.
for j,base in enumerate([31,34,29,36]):
    a=24+2*j
    house(a,1.08,0 if j<2 else 1 if j==2 else 2)
    boot(a,1.2);iron(a,base+12,1.07,.09,1.53,.45)
    hiss(a,1.13,-.49,1.18,True)
    for i,n,d in [(0,0,.34),(3,0,.29),(6,7,.22),(8,0,.31),(11,12,.12),(12,0,.23),(14,7,.20)]:
        t=a+i*.125
        bass(t,d,base+n-(12 if base+n>43 else 0),1.04,-5 if i==14 else 0,1.32)
        if i in [0,6,12]:
            boot(t,.68)
            edge(t,.73,rnd(),.57)
    for i,n in enumerate([[67,70,65,62],[70,74,72,70],[65,69,72,77],[72,75,74,69]][j]):
        t=a+[0,.75,1.25,1.5][i]
        plonk(t,[.42,.36,.19,.31][i],n,.98,.17*(-1)**i,.22,-2 if i==3 else 0)
        if i in [0,1,3]:
            brass(t,[.48,.31,.2,.29][i],base+12 if i!=3 or j<3 else 50,1.12,0,0 if j in (0,3) else 1,.10)
        if i<2:plonk(t+.375,.19,n-12,.66,-.25,.16)
    suck(a+2,.51 if j<3 else .24,.82,(-1)**j)
    if j==2:punct(29.36,.125,.75)
skid(31.1,.65,.24)
glide(31.05,.68,.81)

# 32–36. Logo strikes steel. A final stamp excites the original beam.
boom(32,1.29,43,True);brass(32,.56,43,1.31,-2)
iron(32,31,.94,.3,2.23,.81);edge(32,1,-.21,.62,.6,tail=.35)
edge(32.47,.62,-.4,.76,.15,tail=.1)
iron(32.6,62,.64,-.31,.4,.25,back=True);suck(33,.26,.62)
boot(33,.98);kick(33,.82,True);sub(33,.82,2.73)
iron(33,43,1.13,.03,2.86,.91);iron(33.004,62,.68,-.28,2.6,.81)
edge(33.003,1.17,.11,.74,.35,tail=.37)
bed(32,3.92,[43,50,55,62],.091)
skid(33.3,1.83,.052)

# Small early reflections, much larger steel room and tape echoes.
def space(track,t60,pre):
    z=bus()
    for i in (0,1):
        t=time(t60);ir=airy(t,240,7200)*np.exp(-6.91*t/t60)*curve(t/.019)
        ir/=np.linalg.norm(ir)
        mono=.63*track[:,i]+.37*track[:,1-i]
        hit(z[:,i],pre+i*.001,signal.oaconvolve(mono,ir),.63)
        for r in range(5):
            hit(z[:,i],pre+u(0,.056),mono,.12)
    return hi(z,147)
for i in range(4):
    hit(wash,.375*(i+1),band(delay[:,::-1] if i%2==0 else delay,315,5400),.64**i)
wash+=space(room,.69,.009)+space(hall,3.3,.027)
gate=np.ones(len(pump))
for b in [11.755,23.759,31.76]:
    t=time(.24)
    gate[ix(b):ix(b)+len(t)]=1-.956*env(t,.032,.039)
def ducked(bus,strength):return bus*(1-strength*pump[:,None])
mix=(punch*.95+dry+ducked(hook,.4)+ducked(floor,.78)+ducked(wash,.37))*gate[:,None]
mix-=.17*signal.sosfiltfilt(signal.butter(2,104,fs=sr,output="sos"),mix,axis=0)
mix=signal.sosfiltfilt(signal.butter(2,105,'highpass',fs=sr,output='sos'),mix,axis=0)*.24+.76*mix
left,right=mix.T
side=(left-right)*.093
mix+=np.column_stack([side,-side])
mix=hi(mix,27)
mix=filt(mix,17800)
mix+=.12*band(mix,1600,7500)
# Soft bus compression and lookahead limiting. Preserve attack even on smaller speakers.
def level(track):
    rms2=np.mean(track**2,axis=1)
    rms2=nd.uniform_filter1d(rms2,ix(.24))
    return nd.uniform_filter1d(np.sqrt(np.maximum(0,rms2)),ix(.17))
gain=np.clip((.36/(level(mix)+.001))**.39,.48,1.27)
mix*=gain[:,None]
dynamics=np.interp(time(36),[0,1.7,2,3.6,4,7.8,8,11.7,12,19.7,20,22,23.7,24,31.7,32,33.1,35.6],[.58,.68,.88,.78,.89,.82,.87,.93,1.03,1,.79,.76,.89,1.12,1.12,1,.98,.42])
mix=soft(mix*.85*dynamics[:,None])
lim=nd.maximum_filter1d(np.max(np.abs(mix),axis=1),ix(.025))
lim=nd.uniform_filter1d(np.minimum(1,.903/(lim+1e-8)),ix(.011))
mix*=lim[:,None]
mix*=env(time(36),.00051,.42)[:,None]
mix=hi(mix,20)
mix*=.769/np.max(abs(mix))
target=Path(sys.argv[1] if len(sys.argv)>1 else 'score.wav')
target.parent.mkdir(exist_ok=True,parents=True)
wavfile.write(target,sr,np.rint(mix*32767).astype('int16'))
print(target,len(mix)/sr,'s, peak',20*np.log10(abs(mix).max()),'RMS',20*np.log10(rms(mix)))
