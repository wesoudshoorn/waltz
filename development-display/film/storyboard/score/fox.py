"""Six switches and a loose ending for the Waltz Work pangram.

python fox.py builds the 6.4-second WAV. Uses retime.py, the previous
Press instruments, and fox.json. To rebuild the scan from the actual
0.88 font, set WALTZ_FONT to the Display TTF and run python fox.py --scan.
No recorded samples. Times are 30 fps picture frames.
"""
import sys
sys.dont_write_bytecode = True
import json
import numpy as np
from retime import (HERE, press, mix, time, phi, put, sin, sm, edge, e,
                    rand, noise, pi, tap, tight, diffuse, begin, wavfile,
                    meter, hit, die, rim, clink, chime, hiss, bass, room)

# The six switches, in order. Pitch is in semitones above the mill's 50 Hz hum.
# Pan follows the horizontal centroid of each orange letter, in screen order.
SWITCH = (
    ('I', 'cv09=1', 24,  .22),
    ('W', 'cv04=1', 31, -.11),
    ('L', 'cv10=2', 27, -.44),
    ('A', 'cv01=2', 34, -.29),
    ('Y', 'cv02=2', 38,  .00),
    ('P', 'cv07=1', 36,  .12)
)
ARCHIVE = HERE / 'fox.json'

def scan():
    from PIL import ImageFont, features
    assert features.check('raqm'), 'RAQM required to shape variants'
    face = ImageFont.truetype(str(press.locate_font()), 768)
    data = {}
    for ch, feature, _, _ in SWITCH:
        stamps = []
        for weight, hand, features_ in [
                (400, 0, []),
                (400, 0, [feature]),
                (820, 92, [feature, 'HSET=1'])]:
            face.set_variation_by_axes([weight, 100, 50, hand, 0, 0])
            bit = face.getmask(ch, mode='L', features=features_)
            ink = np.array(bit, float).reshape(bit.size[::-1])/255
            # Keep both axes on a common, fixed-size field so a wider W
            # changes its tone even if it covers every row equally.
            parts = []
            for axis in range(2):
                y = ink.sum(axis)
                side = (1024-len(y))//2
                y = np.pad(y, (side, 1024-len(y)-side))
                parts.append(np.fft.rfft(y)[1:11])
            spectrum = parts[0] + .7j*parts[1]
            spectrum /= np.linalg.norm(spectrum)
            stamps.append(np.round(np.array([spectrum.real, spectrum.imag]), 8).tolist())
        assert stamps[0] != stamps[1] and stamps[1] != stamps[2], (ch, feature)
        data[ch] = stamps
    ARCHIVE.write_text(json.dumps(data, separators=(',', ':'))+'\n')

def fox():
    data = json.loads(ARCHIVE.read_text())
    begin('fox', 6.4)

    def pluck(f, pitch, index, state, amp, pan, decay=.082, bend=0):
        # One soft hammer, six custom resonators. As the type loosens up,
        # a slight shift in pitch adds a little give to the attack.
        ch = SWITCH[index][0]
        a, b = data[ch][state]
        t = time(decay*6)
        frequency = press.pitch(pitch)
        frequency *= 1 + (.046+bend)*np.exp(-t/.012) - .012*np.exp(-t/.046)
        q = phi(frequency)
        tone = np.zeros_like(t)
        for n, (u, v) in enumerate(zip(a,b), 1):
            z = n*q*(1+.000031*n*n)
            partial = u*sin(z+.25) - v*sin(z)
            tone += partial*e(t,decay/(1+.46*(n-1)),.001)
        tone += .39*sin(q)*e(t, decay, .0021)
        tone += .16*sin(3.986*q)*e(t, .024, .0013)
        tone += .107*noise(t, 270, 3450)*e(t, .009)
        put(f/30, tone, amp, pan)

    # 0 to 72. Open space, with the default I, W and L playing muted
    # fragments of the six-note motif in the lower register.
    for fr, k, v, i in [(0.4, 12, .19, 0), (18, 19, .148, 1),
                         (36, 15, .17, 2), (48, 12, .145, 0)]:
        pluck(fr, k, i, 0, v, -.13+.11*i, .116)
        tight(fr/30, v*.72, .0, press.pitch(k))
        if i==0:
            hit(fr, .23, 0, 0, .05)
    for j,fr in enumerate([12, 30, 42, 57]):
        rim(fr, .019+.003*j, .22*(-1)**j, .024)
    # Take a breath before the six orange flashes.
    hiss(60, 71.55, .046, -.07, .81, 3800)
    for j, (ch, tag, k, p) in enumerate(SWITCH):
        f = 72 + 6*j
        amp = [.57,.47,.53,.56,.46,.595][j]
        # Orange strike and the tiny catch as the letter returns to white.
        clink(f, .16, p, k+10)
        pluck(f, k, j, 1, amp, p, .094 if j<5 else .148)
        tight(f/30+.003, .238, -.4*p, press.pitch(k-10))
        tap((f+3)/30, .095, .76*p, 614+42*j, .43)
        if j in [0, 2, 4]:
            hit(f, [.71,.54,.67][j//2], 0, [0,3,7][j//2], .061)
        else:
            die(f, .235, p, k-7)
    # Let the last P ring through the hold.
    bass(102.25, 110, 0, .225)
    chime(102, 31, .139, -.14, .187)

    # 126 through 158. The lines begin to dance. Shortening the spaces
    # between attacks lets the melody tumble into a clipped final chord.
    notes = [
        (126,12,0), (132,19,1), (136.5,15,2), (139.5,24,0),
        (143,22,3), (145.5,27,2), (148,31,1), (150,29,4),
        (151.75,31,1), (153.25,34,3), (154.6,38,4), (155.85,43,5)
    ]
    for j,(f,k,i) in enumerate(notes):
        u = j / (len(notes)-1)
        off = (-1)**j
        p = .29*off + .12*(u-.5)
        pluck(f, k, i, 2, .175+.235*u, p, .063-.038*u, .129*off*u)
        tap(f/30+.002, .067+.043*u, p, 722+637*u, .45)
        if j in (0,1,4):
            hit(f,.346+.164*u,0,7 if j==1 else 0,.052)
        if j in (2,5,8):
            rim(f,.059+.018*u,-p,.035-.013*u)
    hiss(135,157.74,.071,.103,.756,4310)
    # A single impact, with all six hand-set glyphs caught in one chord.
    hit(158, .983, 0, 0, .131)
    die(158, .311, -.12, 19)
    for i,k in enumerate([12,19,24,27,31,36]):
        p = .14*(i-2.5)
        pluck(158+.09*i, k, i, 2, .334-i*.022, p, .179, .051*(-1)**i)
    room(.157,.478,-17.38,.793)
    rate,y = wavfile.read(HERE/'fox.wav')
    assert rate == 48000 and y.shape == (307200,2)
    assert not np.any(y[[0,-1]]) and y.dtype == np.int16
    level,peak = meter(y.astype(float)/32768)
    assert -19 < level < -15 and peak < -1.5

if __name__ == '__main__':
    if '--scan' in sys.argv:
        scan()
    fox()
