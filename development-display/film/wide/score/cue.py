"""Absolute picture beats. 28 bars at 125 BPM. High F lands at 51.84 s."""
from band import *
# Bass, Rhodes and upper voices. Chords shared across sections.
chords={
  'F':(41,[53,57,60,64,67]), 'F6':(41,[53,57,60,62,67]),'FA':(45,[53,57,60,65,67]),
  'Bb':(46,[53,57,60,62,65]),'C':(48,[55,57,60,64,67]), 'Cs':(48,[53,58,62,65,67]),
  'F7':(41,[53,57,60,63,67]),'A':(45,[52,55,60,64,67]),'D':(38,[54,57,60,64,69]),
  'G':(43,[53,57,58,62,65]),'FC':(48,[53,57,60,65,69]),'Fend':(41,[53,57,60,65,69])}
sequence='F Bb F6 C Bb Cs F Cs Bb C F FA Bb C F6 FA Bb C F F7 Bb C A D G Cs FC Fend'.split()
def chord(b,k,d,v=1,u=0,p=0):
    for j,n in enumerate(chords[k][1]):
        key(b+.008*j,n,d,v*(.86 if j in (1,3) else .71),p+(-1)**j*(.13+j*.091),.67+u)
def strings(b,k,d,v=1,att=.17,shine=.4):
    for j,n in enumerate(chords[k][1]):string(b,n,d,v*(.84 if j%2 else .7),(-1)**j*(.46+j*.094),shine,att)
def chank(b,k,d,v,p):
    for j,n in enumerate(chords[k][1][-3:]):
        chop(b+j*.008,n+12,d,v,p+j*.12)
def swing(b):return b+(.029 if (b*4)%2 else .001)+rng.normal(0,.0035)
def slap(b,v=.3,p=.15):
    # Close camera shutter or selection key
    t=T(.096)
    x=(nz(t,824,5336)+.44*sin(tau*899*t))*exp(-t/.0067)
    x+=.74*nz(t,487,5707)*exp(-abs(t-.028)/.006)+.32*sin(tau*367*t)*exp(-t/.022)
    put('motion',b,x*gate(t,.0004,.021),v*.26,p,.33)
def wash(b,v=1):
    t=T(1.97)
    z=np.stack([nz(t,4200,17000)+.19*nz(t,551,5169) for j in range(2)],axis=1)
    put('hats',b,z*(exp(-t/.46)*gate(t,.003,.35))[:,None],v*.071,0,.25)
def rolling():
    t=T(8*B)
    u=np.clip(t/(8*B),0,1)
    # Steel feed passes at a sixteenth-note spacing, with mill rumble tuned to F.
    a=ph(87.307*(.978+.022*step(u*2)+.005*sin(t*12)))
    x=sin(a)*.57+sin(2*a+.27)+.37*sin(4*a+.8)+.98*nz(t,183,390)
    y=nz(t,500,2114)*.56+.34*nz(t,3217,6518)
    z=(x*.043+y*.063)*(.7+.21*L(t,77)+.22*cos(4*tau*t/B))*(.88-.21*cos(tau*u))
    put('motion',16,z*gate(t,.071,.41),1,-.52+u,.39)
    for i in range(32):
        b=16+i/4
        rim(b,.67 if not i%4 else .21 if i%2 else .32,.52*sin(i*.78),53+[0,7,12,7][i%4])
        if i%4==0:slap(b,.51,.19*sin(i*.51))
def rails(b,d,v=.52):
    # Inverse minimum-jerk curve times the clicks at equal spatial intervals.
    u=np.linspace(0,1,1001)
    for x in np.linspace(.038,.96,13):
        t=T(.036)
        f=671+1471*x
        z=(sin(tau*f*t)*.82+.59*nz(t,1631,5955))*exp(-t/.0048)
        put('motion',b+d*np.interp(x,u**3*(10+u*(-15+6*u)),u),z*gate(t,.00027,.007),v*.143,-.58+1.16*x,.22)
def ticket(b,x,p):
    # airy paper friction followed by perforated edge rattling past reader
    swish(b-.186,.175,.66,1149,11960,p)
    slap(b,.86,p)
    rim(b+.03,.46,p*.67,65)
    t=T(.153)
    z=.18*nz(t,992,3988)
    for i in range(7):
        dt=t-.013*(i+1)
        z+=nz(t,2318,10392)*np.exp(-abs(dt)/.0014)
    put('motion',b+.018,z*gate(t,.005,.057),x,p,.17)
def stamp(b):
    t=T(.44)
    phi=tau*(142*t+.98*(1-exp(-t/.008)))
    body=((sin(phi)+.33*sin(2.78*phi))*exp(-t/.051)+.41*nz(t,280,883)*exp(-t/.062))
    thunk=.37*nz(t,1200,4122)*exp(-t/.023)
    put('motion',b,(body+thunk)*gate(t,.00029,.076),.29,0,.5)
    slap(b+.086,.79)
    metal(b+.094,67,.49)
def band():
    # Small changes of kick, swing, bass and harmony run across the picture cuts.
    for m,k in enumerate(sequence[:-1]):
        b=m*4
        root=chords[k][0]
        fullness=.78 if b<16 else .89 if b<32 else .82 if b in (64,72) else 1
        kicks={0:[0,3.5],4:[0,2],8:[0,1.5,3],12:[0,2,3.5],16:[0,1,2,3],20:[0,1,2,2.75],
          28:[0,1,2],44:[0,1,2,3,3.5],52:[0,1,2,3.5],60:[0,1,2,2.5],64:[0,1.5,3],
          72:[0,2],76:[0,1,2,2.75,3.5],84:[0,1,2],92:[0,1,2,2.75,3],100:[0,1,2,2.5],104:[0,1,2]}
        for j in kicks.get(b,[0,1,2,3]):
            a=.94 if j==0 else .81 if j%1==0 else .54
            kick(b+j,a*fullness,fullness)
        if b>=8:
            for j in ([1] if b in (28,60,72,100,104) else [1,3]):
                a=(.71 if b<24 else .91)*fullness
                clap(b+j,a)
                rim(b+j+.005,.25,0,62)
            if b in (12,24,40,56,80,88):
                rim(swing(b+3.75),.39,-.33,70)
                rim(swing(b+2.25),.28,.31,65)
        if b>=4:
            for i in range(4):
                if b+i in (31,63,75,87,103,106,107):continue
                o=i%2==0 if b<28 else True
                hat(swing(b+i+.5),(.57 if o else .43)*fullness,o,.22+.13*sin(b*.73+i))
                if b>=12:shake(swing(b+i+.25),.49*fullness,-.41)
                if b>=24:shake(swing(b+i+.75),.73*fullness,-.27)
                if b>=32 and b!=72:
                    hat(swing(b+i),.24,False,-.31)
                    if i in (1,2):hat(swing(b+i+.75),.37,False,.49)
        if b<16:
            chord(b,k,2.31,.81)
            strings(b,k,3.72,.49,.29,.21)
            if b>=4:chord(b+2.5,k,.55,.55)
            if b>=8:chank(b+1.5,k,.21,.64,.34)
            bass(b+.018,root,1.36,.75)
            if b>=4:bass(b+2.51,root+7,.53,.55)
            continue
        if b in (64,72,104):
            chord(b,k,1.84,1.08)
            strings(b,k,1.91,.74,.072)
            bass(b+.02,root,1.02,.85)
            bass(b+1.55,root+7,.34,.53)
            if b==104:k='Cs'
            strings(b+2,k,1.54,.58)
            chank(b+2.51,k,.41,.84,-.57)
            bass(b+2,root,.68,.78)
            continue
        strings(b,k,3.66 if b not in (28,60,76,100) else 2.95,.65 if b>=32 else .46,.083)
        for o,d,v in ([(0,.84,.87),(1.5,.39,.86),(2.75,.39,.65)] if m%2==0 else [(0,.56,.78),(.75,.43,.72),(1.5,.26,.52),(2.5,.39,.67),(3.5,.22,.7)]):
            if b+o in [31.5,63.5,87.5,103.5]:continue
            chord(swing(b+o),k,d,v*fullness)
        for j,(o,d,v) in enumerate([(.5,.18,.71),(1.75,.08,.43),(2.5,.22,.79),(3.25,.16,.46),(3.75,.09,.42)]):
            if b in (28,60,76,100) and o>2.5:continue
            if b<24 and j%2:continue
            chank(swing(b+o),k,d,v*fullness,.35 if j%2 else -.58)
        grooves=[
          [(0,.69,0,1),(.77,.19,12,.51),(1.5,.37,0,.83),(2,.46,7,.73),(2.77,.19,12,.6),(3.49,.31,7,.63)],
          [(0,.45,0,.85),(.51,.46,12,.76),(1.27,.19,7,.46),(1.51,.46,0,.93),(2.51,.52,0,.8),(3.26,.15,12,.61),(3.53,.18,7,.59)],
          [(0,.74,0,.89),(1,.31,7,.82),(1.51,.21,12,.71),(1.78,.16,12,.48),(2,.79,0,.92),(3.29,.23,7,.52),(3.54,.37,12,.66)],
          [(0,.47,0,.93),(.5,.43,7,.74),(1.51,.44,12,.71),(2,.28,0,.67),(2.52,.55,0,.88),(3.54,.33,7,.69)]]
        for j,(o,d,q,v) in enumerate(grooves[m%4]):
            if b in (28,60,76,84,100) and o>2.56:continue
            if b==92 and o>3:continue
            bass(b+o+.007,root+q,d,(v*fullness),-1.35 if j==0 and m%3==0 else -.16,.71 if q else .34)
    for j in [16,32,48,80,88,96]:wash(j,.7 if j not in (32,80) else .91)
    for j in [15,23,31,47,55,63,71,79,87,95,103]:
        swish(j-.59,1.59,.45 if j not in (31,79) else .83)
        if j in (31,47,79,103):
            for a,v in [(0,.36),(.5,.57),(.75,.47)]:
                if j==103 and a==.75:continue
                clap(j+a,v)
def lead():
    # Left room for a question. Same ascending shape eventually returns in full.
    for j,n in enumerate([53,57,60,65]):
        glass(j,n,'CANT'[j],.76,.89,-.37+j*.21,w=430+135*j,dl=.41)
        slap(j,.39)
    for j,n in enumerate([65,69,72]):
        metal(4+.016*j,n,.48,-.42+j*.41)
    glass(4,58,'9',1.74,1.17,0,w=889)
    glass(5.5,65,'0',.37,.76,.14)
    glass(6,69,'Y',.82,.88,-.18)
    zipup(6.94,1.06,.78,72)
    swish(6.38,1.62,.66)
    for j,n in enumerate([60,65,69,72]):
        glass(8+[0,1.5,2,2.75][j],n,'HUTA'[j],.48,.9,.38-j*.26,w=320)
    slap(8,.84)
    rails(9.15,1.65,.41)
    for j,n in enumerate([60,64,67,69]):
        glass(12+j,n,'HUTA'[j],.51,.9,-.33+j*.22)
        slap(12+j,.84,.25*(-1)**j)
    rolling()
    for j,n in enumerate([53,57,60,62,65,69,72]):
        b=16+[0,1.5,2,3.5,4,5.5,6][j]
        glass(b,n,'HUTAKRL'[j],.6,.79,.26*sin(j))
        if b==22:
            metal(b,72,.8)
            horn(b,65,1.05,.83,bend=-1.7)
    for j,n in enumerate([53,57,60,65,69,72,74,76]):
        b=[24,25.5,26,27.5,28,29.5,30,31.5][j]
        glass(b,n,'NP28IIII'[j],.81 if j%2==0 else .29,.88,.34*(-1)**j)
        if j in (0,2,4,6):horn(b,n-5 if j==2 else n-12,.72,.58)
    slap(28,.52)
    zipup(29,1,.77,74)
    metal(30,74,.79)
    # Two climbs, the second wider than the first. Let the field itself open.
    for j,n in enumerate([62,65,69,72,67,72,74,76]):
        b=32+j
        d=.68 if j%4!=3 else .92
        p=(-1)**j*(.034+.081*j)
        glass(b,n,'WIDE'[j%4],d,.99,p,w=820,wd=[100,100,110,125,80,92,106,125][j])
        if j%4!=0:rails(b-.74,.74,.27+.03*j)
        horn(b,n-12,d,.67,bend=-.5 if j!=3 else -1.8)
        if j%4==3:
            horn(b,n-5,.85,.62)
            metal(b,n,.67,p)
    for j,n in enumerate([53,55,57,60,62,65,69,72]):
        w=[100,220,350,490,610,750,880,1000][j]
        glass(40+j,n,'WEIGHT!!'[j],.56,.98,.24*sin(j),w=w)
        if j:
            rails(39+j+.47,.53,.29)
            if j>=3:horn(40+j,n,.58,.47+j*.055,bend=-.43)
        if j==7:metal(47,n,.7)
    # Light alphabet cascade. Profile of each glyph applied in turn.
    for j,ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        n=[53,57,60,62,65,69,72,74][j%8] if j<16 else [55,57,60,64,67,69,72,76,79,81][j-16]
        glass(49+j*.25,n,ch,.291,.69 if j%4==0 else .51,-.58+.15*(j%8),dl=.14)
    for o,n,d in [(0,62,.7),(1.5,65,.32),(2,69,.65),(3.5,67,.31),(4,64,.72),(5.5,67,.33),(6,72,.94)]:
        horn(48+o,n,d,.86,bend=-.42 if o%1 else -1.31)
    for j,(n,ch,cv) in enumerate([(53,'W',''),(57,'W','cv04=1'),(60,'W','cv04=2'),(65,'W','cv04=3'),(65,'A','cv01=1'),(69,'A','cv01=2'),(72,'L','cv10=2'),(77,'T','cv11=1')]):
        glass(56+j,n,ch,.62,1.06,(j%4-1.5)*.26,680,92,cv)
        slap(56+j,.54)
        if j in (3,7):horn(56+j,n-12,.73,.84)
        if j==7:metal(63,n,.62)
    # One sentence, six substitutions, then a swing into the hand-drawn option.
    for j,(ch,n) in enumerate(zip('IWL AYP'.replace(' ',''),[57,60,62,65,67,69])):
        glass(66+j*.5,n,ch,.39,1.04,-.28+.11*j,w=540)
        slap(66+j*.5,.42)
    for b,n,d in [(64,65,.83),(65.5,62,.38),(68.75,64,.24),(69.5,67,.38),(70,69,.83),(71.5,72,.35)]:
        horn(b,n,d,.86,bend=-1.55)
    # OVERTIME. Spectral accents and mallet double the actual typing.
    for j,n in enumerate([53,57,60,65,67,69,72,77]):
        b=72+.5*j
        glass(b,n,'OVERTIME'[j],.39 if j<7 else .79,1.17,-.42+.12*j,w=920,wd=81)
        slap(b,.72,-.37+.105*j)
        if j in [3,5,6,7]:horn(b,n-12,.45,.71)
    for j,n in enumerate([60,63,65,69]):
        glass(76+j,n,'VTIM'[j],.64,1.08,-.24+j*.18,920,81,['cv05=1','cv11=1','cv09=1','cv03=1'][j])
        metal(76+j,n+12,.49)
        slap(76+j,.65)
    # The first letter returns an octave up just above the final keystroke.
    metal(75.5,77,.51,.47,.62)
    # Printed work. Full hook in brass, high answers still come from the type.
    for b,n,d,x in [(80,65,1.15,1),(81.5,69,.32,.76),(82,72,.63,.87),(82.76,74,.24,.82),
       (83,72,.55,.76),(83.75,69,.24,.78),(84,67,.98,1),(85.5,64,.35,.76),(86,67,.39,.85),
       (86.5,69,.41,.83),(87,72,.67,.93),(87.75,74,.17,.68),(88,76,1.16,.97),(89.5,72,.32,.86),
       (90,69,.78,.88),(91.5,67,.37,.84),(92,66,.76,1),(93,69,.36,.76),(93.75,72,.31,.72),
       (94.5,74,.66,.91),(95.5,72,.37,.69),(96,70,.86,.91),(97.5,67,.33,.81),
       (98,65,.61,.79),(99.5,62,.37,.68),(100,65,.83,.87),(101,67,.33,.79),(101.5,69,.43,.81),(102,70,1.24,.97)]:
        horn(b,n,d,x,bend=-1.47 if b%4==0 else -.49)
        if b%2==0:glass(b,n,'OVERNIGHTRACE'[int(b-80)//2],d,.74,.28*(-1)**int(b/2),w=900)
        if b%4==0:horn(b,n-12,d,.71)
    swish(82.57,.45,.91)
    slap(83,.86)
    swish(83,.5,.69,up=False)
    for j in range(8):metal(86+.25*j,[72,76,79,81][j%4],.39,.5*cos(j*pi/4))
    swish(87.42,.58,.65)
    swish(88,1.19,.84,up=False)
    for j in range(3):slap(92+.25*j,.93,-.3+.3*j)
    for j in range(4):
        ticket(96+j,.119,-.51+j*.34)
        glass(96+j,[55,62,67,70][j],'TICK'[j],.56,.62,-.46+.31*j)
    stamp(100)
    swish(102,1.97,.67,727,8660)
    zipup(102.19,1.606,.49,77)
    # Four hinged facets then the full word. Final F held for the whole bar.
    for j,n in enumerate([53,57,60,67]):
        b=104+j
        glass(b,n,'WORK'[j],.76,1.17,(-1)**j*.24,w=872)
        horn(b,n,.66,.89)
        slap(b,.68)
    zipup(107,.998,.84,77)
    swish(107,1,.58)
    kick(108,.95,.71)
    wash(108,.89)
    bass(108.04,41,2.88,.81)
    chord(108,'Fend',2.7,1.17)
    strings(108,'Fend',3.12,.85,.076,.61)
    for j,(n,ch) in enumerate(zip([57,60,65,69,77],'WALTZ')):
        glass(108+j*.014,n,ch,2.83,.66 if n<77 else .96,(-1)**j*(.17+.09*j),w=921,dl=.11,rv=.71)
    horn(108,65,2.25,.67,bend=-.72)
    horn(108,77,2.34,.91,bend=-.47)
    metal(108,77,.53)
    # Warm high, upper chord spreading as the last two W stems lock.
    for j,(n,v) in enumerate([(72,.39),(77,.49),(81,.41),(84,.37),(89,.27)]):
        string(108+.058*j,n,2.96-j*.03,v,(-1)**j*.54,.05,.194+.018*j)
    # Percussive follow-through on the two staircases.
    for b in [33,34,35,37,38,39,41,42,43,44,45,46,47]:
        slap(b,.38+.09*(b%4),(-1)**b*.41)
    for b in (32,39,47,60,80,88,96,104,108):
        t=T(.49)
        x=sin(tau*(43.65*t+3.24*(1-exp(-t/.019))))*exp(-t/.067)
        put('kit',b,x*gate(t,.0005,.18),.163,0,.12)
    # Chopped guitar responses make the syncopation obvious between the steps.
    for b in (16,20,24,32,36,40,44,48,52,56,60,64,68,80,84,88,92,96,100):
        k=sequence[b//4]
        for j in [1.26,2.78]:
            chank(swing(b+j),k,.167,.58 if b<32 else .77,-.63 if j<2 else .45)
if __name__=='__main__':
    band()
    lead()
    print(wave.cache_info())
    level.update(kit=.783,hats=1.48,music=1.27,sub=.89,hook=1.38,bells=.84,motion=1.23,room=.451,echo=.78)
    for k in stems:level[k]=float(os.getenv(k.upper()+'_LEVEL',str(level[k])))
    master()
