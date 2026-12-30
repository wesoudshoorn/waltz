"""The picture sounds of the film on their own: shutters, slider clicks, mill, page, clock, record, posters, tickets, stamp, fold.

These are the timed accents of cue.py without its music, voiced by band.py from the letters of the font.
Run `OPENBLAS_NUM_THREADS=1 python effects.py` to write effects.wav; breaks.py lays it over the music."""
from cue import *
def press(b):
    # The stamp of cue.py with half the body, so that it does not sit on the bass of the music.
    t=T(.44)
    phi=tau*(142*t+.98*(1-exp(-t/.008)))
    body=((sin(phi)+.33*sin(2.78*phi))*exp(-t/.051)+.41*nz(t,280,883)*exp(-t/.062))
    thunk=.37*nz(t,1200,4122)*exp(-t/.023)
    put('motion',b,(.45*body+thunk)*gate(t,.00029,.076),.29,0,.5)
    slap(b+.086,.79)
def boom(b,v=1):
    t=T(.9)
    x=sin(tau*(43.65*t+3.24*(1-exp(-t/.019))))*exp(-t/.16)
    put('kit',b,x*gate(t,.0005,.3),.3*v,0,.2)
def effects():
    for j in range(4):slap(j,.39)                      # four printed marks
    swish(6.38,1.62,.66);zipup(6.94,1.06,.78,72)
    slap(8,.84);rails(9.15,1.65,.41)                   # photograph, year counter
    for j in range(4):slap(12+j,.84,.25*(-1)**j)
    rolling()                                          # the mill, beats 16-24
    slap(28,.52);zipup(29,1,.77,74);metal(30,74,.79)   # section becomes the I
    for j in range(8):                                 # width and weight sliders
        if j%4:rails(32+j-.74,.74,.27+.03*j)
    for j in range(1,8):rails(39+j+.47,.53,.29)
    for b in [33,34,35,37,38,39,41,42,43,44,45,46,47]:slap(b,.38+.09*(b%4),(-1)**b*.41)
    for j in range(26):slap(49+j*.25,.16+.1*(j%4==0),-.58+.15*(j%8))   # A to Z
    for j in range(8):slap(56+j,.54)                   # alternates
    for j in range(6):slap(66+j*.5,.42)                # six swaps
    rails(69,1.6,.3)                                   # hand setting slider
    for j in range(8):slap(72+.5*j,.72,-.37+.105*j)    # typing OVERTIME
    for j in range(4):slap(76+j,.65)
    swish(81.93,.34,.91);slap(82.25,.86);swish(82.25,.38,.69,up=False)   # page turn
    for j in range(7):rim(83+.3*j,.34,(-1)**j*.28,84 if j%2 else 79)     # minute hand
    swish(85.57,.43,.65);swish(86,1.19,.84,up=False)   # record
    swish(88,.85,.6)                                   # the record comes down onto the steel ball
    for j in range(5):slap(89.25+.25*j,.6,.45*(-1)**j) # five posters go up on sixteenths
    slap(90.5,.85)                                     # ROOM lands
    for j in range(5):slap(91+.25*j,.4+.06*j,-.3+.15*j) # its five lines
    slap(93,.85);swish(93.08,.9,.5)                    # the mark poster lands, its rules are drawn
    slap(94,.62)                                       # the block arrives
    swish(95.1,.93,.75)                                # the wall leaves, the tickets rise
    for j in range(4):ticket(96+j,.119,-.51+j*.34)
    press(100)
    swish(102,1.97,.67,727,8660);zipup(102.19,1.606,.49,77)
    for j in range(4):slap(104+j,.68)                  # four facets
    zipup(107,.998,.84,77);swish(107,1,.58)
    slap(108,.8);metal(108,77,.5);boom(108);wash(108,1.1)   # the mark lands
if __name__=='__main__':
    effects()
    level.update(kit=.783,hats=1.48,music=1.27,sub=.89,hook=1.38,bells=.84,motion=1.23,room=.451,echo=.78)
    master('effects.wav')
