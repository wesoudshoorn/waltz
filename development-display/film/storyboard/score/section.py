"""Four-second architectural drawing score for the NP 28 movement proof.

Run python section.py to render from section.json, retime.py and the Press
instruments. For fresh glyph measurements, set WALTZ_FONT and use --scan.
All sound is generated here. Cue times are 30 fps picture frames.
"""
import sys
sys.dont_write_bytecode = True
import json
import numpy as np
from retime import (HERE, press, mix, time, phi, put, sin, sm, edge, e,
                    rand, noise, pi, tap, tight, diffuse, begin, wavfile,
                    meter, clink, chime, room)

# All six strokes use the measurements of the I-BEAM drawing, including
# cv09 for the barred I. Capture only the additions to the Press archive.
extra = HERE / 'section.json'
old = set(press.scans)
if extra.exists() and '--scan' not in sys.argv:
    press.scans.update(json.loads(extra.read_text()))

def form(ch):
    return press.letter(ch, 820, 100, 50, 'cv09' if ch == 'I' else None)

def bow(ch, start, end, k, v, pan, peak=.5, glide=0):
    """Rub along a steel edge. Its horizontal and vertical ink maps
    exchange prominence while the projection changes."""
    d = (end-start)/30
    t = time(d)
    progress = sm(t/d)
    f = press.pitch(k + glide*progress)
    q = f * (1 + .002*rand(t, 8))
    vol = edge(t, peak*d, (1-peak)*d)
    press.soundprint(start/30, d, q, form(ch), v, vol, progress, pan)

def pencil(start, end, level, p0, p1, count):
    """Dry chatter of the straightedge passing a field of fine hatching."""
    d = (end-start)/30
    t = time(d)
    u = sm(t/d)
    friction = .62+.26*rand(t,54)+.136*sin(count*u)
    z = .81*noise(t,1090,4420)+.23*noise(t,5010,8020)+.34*noise(t,320,780)
    z += .163 * sin(phi(541+193*u+7*rand(t,24)))
    put(start/30, z*edge(t,.48*d,.47*d)*friction, level, p0+(p1-p0)*u)

def witness(f, k, p, v):
    """A pair of quiet points where a witness line meets its end ticks."""
    tap(f/30,.105*v,p,press.pitch(k+12),.58)
    tap(f/30+.013,.041*v,-p,press.pitch(k+17),.39)
    chime(f+.02,k,.119*v,p,.118)
    tight(f/30+.002,.056*v,p*.56,press.pitch(k-12))

def section():
    begin('section',4.)
    # Slow turn to the front elevation. The line crosses the camera at 17.
    bow('I', 2, 32, 12, .078, -.17, .514, .04)
    bow('I', 5, 29, 19, .053, .22, .52, .04)
    bow('I', 9, 25, 31, .049, .31, .5, -.12)
    pencil(6,27,.026,.42,-.14,21)
    # Three small pin sounds, then let the dimension marks stand alone.
    for f,k,p,v in [(24,31,.39,.84), (31,36,-.19,.79), (36,27,0.,.96)]:
        witness(f,k,p,v)
    # The web becomes a barred I. Keep the pressure at the pencil tip.
    bow('I',45,62,19,.063,-.13,.62,-7)
    pencil(46,61.8,.034,-.34,.33,26)
    for j in range(11):
        u = (j+.5)/11
        f = 46+16*(np.arccos(1-2*u)/pi)
        level = .028*np.sin(pi*u)
        tap(f/30,level,-.24+.48*u,816+j*29,.29)
    # A soft pluck for each new outline. The last four form a single
    # ascending triplet figure and remain resonant as the word settles.
    for ch,f,k,p,v in zip('I-BEAM',[62,72,76,80,84,88],
                           [12,31,19,24,27,31],
                           [0,-.34,-.16,.03,.23,.43],
                           [.235,.126,.17,.164,.19,.211]):
        d=.669
        t=time(d)
        freq=press.pitch(k)
        phase=freq*(1+.021*np.exp(-t/.021))
        press.soundprint(f/30,d,phase,form(ch),.61*v,e(t,.102,.0018),.36,p)
        chime(f,k+12,v*.621,p,.193)
        tap(f/30,.052,p,933-3*k,.421)
        if ch in 'IBM':
            tight(f/30+.004,.064,p*.42,press.pitch(k-6))
    # A page sliding under a ruler follows the pullback.
    pencil(63,88,.018,.19,-.31,14)
    bow('I',63,88,7,.049,-.13,.49,5)
    # NP 28, a small bright registration above the drawing.
    witness(92,39,.035,.689)
    bow('M',87.8,114,12,.061,.087,.16)
    room(.249,.753,-19.11,.701)
    rate, audio = wavfile.read(HERE/'section.wav')
    assert rate == 48000 and audio.shape == (192000,2)
    assert not np.any(audio[[0,-1]]) and audio.dtype == np.int16
    level, peak = meter(audio.astype(float)/32768)
    assert -20 < level < -17 and peak < -1.5

if __name__ == '__main__':
    section()
    if '--scan' in sys.argv:
        new = {k:v for k,v in press.scans.items() if k not in old}
        extra.write_text(json.dumps(new,sort_keys=True,separators=(',',':'))+'\n')
