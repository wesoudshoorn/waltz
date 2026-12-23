"""The Waltz Work demonstration band. Pure synthesis. Every timestamp
uses 30 fps picture frames. Each octave is tuned to a 50 Hz motor."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import os, json, math
from functools import lru_cache
import numpy as np
from scipy import signal

BASE = Path(__file__).resolve().parent
PRESS = Path(os.getenv("PRESS_SCORE", BASE.parents[1]/'press'/'score'))
sys.path.insert(0, str(PRESS))
import mix
import press
from mix import (time, phi, sin, sm, pi, e, edge, noise, rand, put,
                 tap, tight, diffuse, echo, begin, ring, bp, meter, wavfile)
from press import (clink, chime, die, snip, rim, hit, hiss, pitch)
# Rendering should never change the archived proofs.
mix.out = BASE
table = BASE/'timbres.json'
bands = json.loads(table.read_text()) if table.exists() else {}

def savebands():
    table.write_text(json.dumps(bands, sort_keys=True, separators=(',',':'), ensure_ascii=False)+'\n')

@lru_cache(288)
def partials(ch, weight=400, width=100, tag='', slant=0):
    """At each real variation location sample the ink of a glyph onto
    a fixed staff. A constant field retains changes of proportion."""
    key = f'{ch}/{weight}/{width}/{tag}/{slant}'
    if key not in bands:
        from PIL import ImageFont, features
        assert features.check('raqm')
        ft = ImageFont.truetype(str(press.locate_font()),768)
        ft.set_variation_by_axes([weight,width,50,0,0,slant])
        bit = ft.getmask(ch,mode='L',features=[tag] if tag else None)
        pixels = np.array(bit,np.float64).reshape(bit.size[::-1])/255
        profile = []
        for i in range(2):
            ink = pixels.sum(axis=i)
            pad = (1280-len(ink))//2
            profile.append(np.fft.rfft(np.pad(ink,(pad,1280-len(ink)-pad)))[1:15])
        h = profile[0] + .76j*profile[1]
        h = h/np.linalg.norm(h) * np.exp(-np.arange(len(h))*.068)
        bands[key] = np.round([h.real,h.imag],8).tolist()
    a,b=bands[key]
    return np.asarray(a)+1j*np.asarray(b)

def voice(f, end, k, glyph, amp=.25, pan=0, attack=.024, decay=.148, bend=0, phase=0):
    # A curved tine gets struck as ink arrives. Upper partials decay
    # faster than the fundamental, and a little metal rings after contact.
    d=(end-f)/30
    t=time(d)
    n=partials(*glyph)
    pitchbend=bend*sm((t/d-.02)*1.09)
    hz=pitch(k+pitchbend)*(1+.0041*rand(t,8)+.03*np.exp(-t/.011))
    q=phi(hz)+phase
    out=.28*sin(q)+.126*sin(2.003*q)*np.exp(-t/.12)
    for i,c in enumerate(n,1):
        out += np.abs(c)*sin(q*i*(1+.000037*i*i)+.25+np.angle(c)/(2*pi))*np.exp(-i*t/(decay*8))
    out+=.157*sin(3.991*q)*np.exp(-t/.037)
    out*=np.exp(-t/decay) * edge(t, max(.0007, attack*d), d*.21)
    put(f/30,out,amp,pan)
    
def cloud(f,end,k,glyph,amp=.2,pan=0,peak=.62,bend=0):
    # A bow moving over the same surface.
    d=(end-f)/30
    t=time(d)
    p=partials(*glyph)
    hz=pitch(k+bend*sm(t/d))*(1+.0028*rand(t,12)+.003*sin(4.1*t))
    q=phi(hz)
    out=.16*sin(q)
    for i,c in enumerate(p,1):
        out+=np.abs(c)*sin(q*i+np.angle(c)/(2*pi)+.25)/(1+.063*i)
    put(f/30,out*edge(t,d*peak,d*(1-peak)),amp,pan)

def key(f,k,v=.3,p=0,tail=.08):
    t=time(tail*5)
    q=phi(pitch(k)*(1+.063*np.exp(-t/.012)-.007*np.exp(-t/.049)))
    y=sin(q+.113*sin(2.012*q)*np.exp(-t/.038))*e(t,tail,.0018)
    y+=.24*sin(q*3.986)*e(t,tail*.42,.001)
    y+=.073*noise(t,213,2410)*e(t,.0053)
    put(f/30,y,v,p)

def kick(f,v=.9,k=0,tail=.091,p=0):
    t=time(6*tail)
    q=phi(pitch(k)+83*np.exp(-t/.026)+126*np.exp(-t/.0052))
    w=sin(q)+.34*sin(2.001*q+.107)+.178*sin(3.03*q)
    body=np.tanh(w*1.94)*e(t,tail,.00084)
    head=.26*noise(t,290,2860)*e(t,.009)
    put(f/30,body+head,v,p*.21)
    tap((f+.33)/30,v*.094,p,375,.71)
    
def sub(f,end,k,v=.49,bend=0,pluck=.65):
    # A bass string with a short, percussive release and enough
    # low-mid harmonics to resolve the note on a small speaker.
    t=time((end-f)/30)
    q=phi(pitch(k+bend*sm(t/t[-1]))*(1+.051*np.exp(-t/.019)+.0017*sin(5.1*t)))
    bridge=sin(q+.17*sin(2.014*q)*np.exp(-t/.091))+.46*sin(q*1.998+.12)+.29*sin(3.01*q)
    bridge+=.24*sin(q*4.997)*np.exp(-t/.14)+.15*sin(q*7.04)*np.exp(-t/.06)
    out=.21*sin(q)+.87*np.tanh(bridge*1.57)
    out*=edge(t,.0035,min(.064,t[-1]*.31))*(1-pluck+pluck*np.exp(-t/.152))
    put(f/30,out,v,0)

def clap(f,v=.36,p=0):
    t=time(.282)
    z=bp(noise(t,421,5400),732,4129)*e(t,.047)
    z+=.61*ring(t,196,.041,(1,1.91,2.051))
    put(f/30,z,v,p)
    for i in range(4):
        q=noise(t,873+i*68,3760)*e(t,.007)
        put(f/30+.0069*i,q,v*.48,.18*(-1)**i)

def hat(f,v=.08,p=0,wide=.037):
    t=time(wide*6)
    q=np.array([sin((4051+431*i+.12*i*i)*t) for i in (1,2,4,6,9)])
    out=.65*noise(t,3320,12100)+.212*np.sum(q,axis=0)+.21*noise(t,1700,3900)
    put(f/30,out*e(t,wide,.0002),v,p)

def ticks(f0,f1,count,v=.115,pan0=-.31,pan1=.31,k0=32,k1=42):
    # Place a pulse wherever the rising cosine passes a whole division.
    for j in range(1,count):
        x=j/count
        fr=f0+(f1-f0)*np.arccos(1-2*x)/pi
        clink(fr,v*(.68+.32*(j%2)),pan0+(pan1-pan0)*x,k0+(k1-k0)*x)

def cutroom(f0,f1,level=.237):
    # A short vacuum before the next hit.
    f=np.arange(len(mix.A))/1600
    depth=sm((f-f0)/(f1-f0))*sm((f1-f)/.37)
    mix.A[:]*=(1-(1-level)*depth[:,None])

def printmix(level=-16.8,wet=.176,tail=.429,glue=.82):
    press.room(wet,tail,level,glue)
