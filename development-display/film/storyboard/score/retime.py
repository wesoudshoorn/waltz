"""Story timings for the Waltz Work proofs.

Run python retime.py to render the three WAV files. Each uses the original
DSP and glyph measurements from ../../press/score. The only extra input
is detail.json, a handful of new glyph measurements, derived by running
python retime.py --scan with WALTZ_FONT set to the 0.88 Display TTF.
Timing is in 30 fps picture frames, including fractional-frame sound cues.
"""
import sys
from pathlib import Path
import os
import hashlib
import json
import shutil

# Use the same directory layout in production and the development archive.
# Do not write bytecode, scans or WAVs back to the previous cut.
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PRESS = Path(os.getenv('PRESS_SCORE', HERE.parents[1] / 'press' / 'score'))
sys.path.insert(0, str(PRESS))
import press
import mix
import numpy as np
from mix import (time, phi, put, sin, sm, edge, e, rand, noise, pi, tap, tight,
                 diffuse, begin, wavfile, sr, meter)
from press import (hit, die, rim, clink, chime, snip, hiss, sense, room, bass)

mix.out = HERE
old_keys = frozenset(press.scans)
detail = HERE / 'detail.json'
if detail.exists() and '--scan' not in sys.argv:
    press.scans.update(json.loads(detail.read_text()))

def scale():
    """Reuse the approved master verbatim. Recreate it if the archive omits WAVs."""
    master = PRESS / 'scale.wav'
    if master.is_file():
        shutil.copyfile(master, HERE / 'scale.wav')
    else:
        press.scale()
    digest = hashlib.sha256((HERE / 'scale.wav').read_bytes()).hexdigest()
    print(f'Scale SHA256 {digest}')
    if digest != 'ebfeb09f08712811b8a2680a2be6150cd982120931fad93713c85e5ee5c27022':
        raise ValueError('Render differs from the approved Scale WAV. Check Press dependencies.')

def fold():
    begin('fold', 4.8)
    # Opening notes from the original study stay on their picture marks.
    # The orange rule goes from left to right, before a four-fold reply.
    t = time(.4)
    a = t / .4
    y = noise(t, 1130, 4230) * (.6 + .43 * rand(t, 76)) + .108 * sin(phi(367 + 199 * sm(a)))
    put(.401, y * edge(t, .061, .017), .128, -.59 + 1.18 * a)
    clink(12, .13, -.58, 36)
    snip(24, .317, .53, 22)
    hit(24, .767, .0, 7, .069)
    for j, k in enumerate([36, 31, 27, 24]):
        fr = 24 + j * 6
        p = .32 * (j - 1.5)
        die(fr, .362 + j * .042, p, k - 7)
        if j == 2:
            hit(fr, .916, 0, 0, .067)
        sense(fr, fr + 9, k, .214, p, 'W', 940, 120, -.45, .084)
        clink(fr + 2.93, .11, p, 36 + 2*j)
        if j % 2 == 0:
            rim(fr + 4.5, .065, -p)
    sense(39, 59, 7, .311, .214, 'W', 940, 120, -4, .77)
    hiss(42, 59.4, .081, .131, .78)
    hit(48, .59, -.41, 0, .052)
    snip(48, .238, .14, 24)
    mix.A[:] += diffuse(mix.A, .48, 511, 4381, .021) * .124
    hit(60, 1.16, .0, 0, .144)
    die(60, .593, .0, 10)
    bass(60, 69.8, 0, .49)
    chime(60.02, 31, .179, .24, .14)

    # Let the open W breathe. Two pairs of voices turn with the page.
    # Keep the close-up through frame 90 smooth with no stepped echoes.
    for j, k in enumerate([12, 19, 27, 34]):
        pan = .26 * (j - 1.5)
        sense(70 + j * 1.34, 96 - j, k, .215 - j * .031, pan, 'W', 940, 120, .16, .62)
    hiss(72, 91, .038, -.28, .69, 3520)
    sense(89, 118.7, 19, .245, .14, 'W', 940, 120, -7, .47)
    sense(92, 118.7, 26, .102, -.31, 'W', 940, 120, -7, .53)
    # The remaining four letters register during the fast part of the pull.
    for j, k in enumerate([24, 27, 31, 36]):
        f = 110 + j * 2.35
        p = -.17 + j * .195
        clink(f, .116 + .026 * j, p, k + 6)
        chime(f, k, .102 + .007 * j, p, .038)
    # Seat the word. Release only a small catch when the white ink returns.
    hit(120, 1.06, -.113, 0, .119)
    snip(120, .242, .193, 22)
    sense(120, 130.7, 12, .31, .17, 'W', 940, 120, 0, .04)
    clink(130, .173, -.1, 38)
    tight(130 / 30, .117, .05, 271)
    room(.193, .436, -16.81, .842)

# Position and surface velocity at the Hermite keyframes from roll.py.
# Read the same curve at audio rate to make the roller drive the soundtrack.
TRAVEL = [
    (0,-835,7), (18,-740,1.1), (32,-726,.75), (46,-714,1.1),
    (70,-525,9.2), (91,-357,7), (96,-319,7.3), (101,-283,7.2),
    (110,-218,7.4), (118,-157,7), (123,-111,6.5), (128,-98.5,.55),
    (136,-93,.99), (144,-67.25,4.5), (156,-9,6.5), (168,127,12),
    (185,249,2), (196,261,.4), (222,274,.7), (240,301,2.9)
]

# Actual horizontal groove sections 23.2% down the 107-unit cap of HUTA.
# A is rolled out first. The two edges of each recess govern its duration.
GROOVES = [
    ('A',309.375,328.5), ('A',273.875,293.0), ('T',209.125,227.75),
    ('U',147.625,166.125), ('U',89.125,107.75),
    ('H',58.25,76.875), ('H',0,18.75)
]

def roll():
    from scipy.interpolate import CubicHermiteSpline
    from scipy.optimize import brentq
    begin('roll', 8.0)
    travel = CubicHermiteSpline(*np.asarray(TRAVEL).T)
    def crossing(d):
        return brentq(lambda f: travel(f) + d, 90, 160)

    # A soft mains tone and a pair of bearings. At the slow reveal the
    # pitch of the drive drops while its 50 Hz power source stays steady.
    t = time(8)
    f = 30*t
    speed = np.clip(travel(f, 1)/11, 0, 1.1)
    advance = sm((f-53)/28)*sm((187-f)/23)
    power = .08 + .49*speed + .28*advance
    mains = sin(t*50) + .44*sin(t*100+.06) + .22*sin(t*200+.11)
    put(0, mains*power*(1+.063*sin(5*t)), .293)
    shaft = (travel(f) + 835) / 1105.840614063607
    for pan in [-.47, .47]:
        phase = phi(88 + 117*speed + .77*rand(t, 15))
        tooth = sin(phase + .21*sin(2.009*phase))
        wool = noise(t, 242, 940) + .36*noise(t, 1240, 4680)
        bearing = .61 + .17*sin(12*shaft+pan) + .13*sin(24*shaft+.12)
        put(0, (.79*tooth + wool)*power*bearing, .087, pan)

    # Reversed cut. Tease the four tones backwards while the roller slows.
    for j,(ch,k) in enumerate(zip('ATUH', [24, 22, 19, 12])):
        fr = [.24, 4.4, 10.12, 18][j]
        pan = -.29 + .20*j
        clink(fr, .16 - .013*j, pan, k+12)
        sense(fr, fr+6+j*1.6, k, .228, pan, ch, 860, 104, 0, .125)
    hit(18, .633, .08, 0, .083)
    chime(21, 36, .127, .06, .116)
    # Air opens for the annotation. A line of hot chalk sweeps right to left.
    t = time(18/30)
    a = sm(t/.6)
    raw = noise(t, 1370, 4260)*(.7+.32*rand(t, 41))
    raw += .172 * sin(phi(731-368*a))
    put(36/30, raw*edge(t,.125,.089), .101, .61-1.22*a)
    clink(36, .169, .57, 40)
    die(54, .267, -.47, 22)
    sense(49, 70.9, 24, .197, -.31, 'A', 860, 104, -12, .51)

    # Flip to the profile. Weld the new rim to the old as the section closes.
    hiss(56.5, 71.5, .104, .076, .84)
    for idx, fr in enumerate([59.3, 64.7, 68.3]):
        clink(fr, .138 + .026*idx, .43 - .364*idx, 34 + 2*idx)
    hit(72, .902, -.11, 0, .087)
    snip(72, .311, .17, 24)
    hiss(72, 82, .077, .14, .056)
    rim(81, .066, .21, .019)
    rim(84, .092, -.28, .036)
    rim(90, .108, .197, .022)
    sense(75, 95.11, 7, .272, -.1, 'A', 860, 104, 5, .733)

    # Seven impressions. The accent comes as the middle of a raised stroke
    # reaches the contact point. This part of the score follows the material,
    # including the long held U, instead of quantising impacts onto the grid.
    for j,(ch,left,right) in enumerate(GROOVES):
        start = crossing(right)
        middle = crossing(.5*(left+right))
        end = crossing(left)
        k = [12, 19, 24, 19, 15, 12, 7][j]
        vol = [.9, .61, .93, .71, 1.22, .89, .62][j]
        pan = -.32+j*.106
        print(f'Contact {ch} at f{middle:.2f}, f{start:.2f} to f{end:.2f}')
        hiss(start, end, .058*vol, pan, .48, 3129)
        tap(start/30, .112, pan, 730, .73)
        die(middle, .396*vol, pan, k)
        sense(middle, end+3.83, k, .437*vol, pan, ch, 860, 104, 0, .093)
        if j in (0,2,4,5):
            hit(middle, .876*vol, pan, 0, .14 if j==4 else .071)
        else:
            rim(middle, .119, -pan, .028)
        clink(end+.09, .117, pan, 34+j)
        if j==4:
            # Resistance builds just before the deepest, slowest contact.
            snip(middle, .319, -.15, 22)
            bass(middle+.18, end+.12, 0, .412)
            sense(start, end+.43, 31, .16, -.28, 'U', 860, 104, -4, .455)
            chime(middle, 27, .179, .21, .132)

    # Swivel and release. Let the pressure go all at once and follow
    # the exit with a friction sound from the stand to the guide rollers.
    snip(159, .318, -.27, 24)
    hiss(158.7, 172, .176, .159, .084)
    sense(159, 179, 12, .237, .09, 'H', 860, 104, -5, .13)
    for index,fr in enumerate([166, 171, 177, 183.5]):
        clink(fr, .15-.016*index, -.31+index*.165, 32-index)
    sense(169, 187.19, 7, .189, .27, 'H', 860, 104, 5, .67)

    # The opening line is now a single chord read left to right.
    hit(188, 1.091, 0, 0, .15)
    die(188, .375, .0, 12)
    for j,(ch,k) in enumerate(zip('HUTA', [12, 19, 22, 24])):
        pan = (j-1.5)*.24
        chime(188+.11*j, k+12, .193-.017*j, pan, .248)
        sense(188+.12*j, 212.8, k, .254-j*.023, pan, ch, 860, 104, 0, .071)
    clink(191, .112, 0, 43)
    # Rest on the type, then go through the H. One brief catch at the cut.
    sense(218, 239.16, 24, .291, -.261, 'H', 860, 104, -12, .739)
    sense(222, 239.15, 19, .148, .236, 'H', 860, 104, -12, .697)
    hiss(220, 239.23, .119, .28, .746)
    tight(239/30, .372, -.12, 152)
    tap(239/30, .156, .08, 871, .548)
    room(.187, .517, -16.85, .814)

def check(name):
    rate, y = wavfile.read(HERE / f'{name}.wav')
    duration = 8.0 if name == 'roll' else 4.8
    assert rate == 48000 and y.dtype == np.int16
    assert y.shape == (round(duration*rate), 2)
    assert not np.any(y[[0,-1]])
    y = y.astype(float)/32768
    level, peak = meter(y)
    corr = np.corrcoef(y.T)[0, 1]
    assert -18 < level < -15 and peak < -1.5 and corr > .55
    print(f'{name}: {duration:.1f}s, {level:.1f} LUFS, peak {peak:.1f} dBTP, L/R {corr:.3f}')

if __name__ == '__main__':
    tracks = {'roll': roll, 'fold': fold, 'scale': scale}
    names = sys.argv[1:]
    fresh = names == ['--scan']
    if fresh:
        names = []
    for name in (names or tracks):
        if name not in tracks:
            raise SystemExit('python retime.py [--scan | roll fold scale]')
        tracks[name]()
        check(name)
    if fresh:
        extras = {k:v for k, v in press.scans.items() if k not in old_keys}
        detail.write_text(json.dumps(extras, sort_keys=True, separators=(',',':'))+'\n')
