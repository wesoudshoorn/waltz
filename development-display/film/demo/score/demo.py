"""Seven motion proofs. Run python demo.py for the complete set of masters.
The two returning proofs, Fox and Fold, retain their story/score WAV masters.
All new parts are synthesised directly at 48 kHz. See SOUND.md.
"""
import sys
sys.dont_write_bytecode=True
from session import *

BEAM = ('A',550,100,'ss11=1')

def mark():
    begin('mark',2.4)
    # Inhale before the crop releases. The contact print has a gritty edge.
    t=time(.4)
    x=sm(t/.4)
    dust=noise(t,366,1781)*(.32+.58*rand(t,97))
    dust+=.34*noise(t,2693,6480)+.61*noise(t,116,239)
    put(0,dust*edge(t,.32,.063),.156,.34-.59*x)
    cloud(.02,11.78,12,BEAM,.327,-.14,.78,-5)
    cloud(.1,12,19,BEAM,.241,.35,.717,-7)
    # A split shutter, followed by just the edge of the registration.
    kick(12,1.,0,.086)
    clap(12,.281,.13)
    clink(12.76,.148,-.12,30)
    tap(.437,.192,.27,554,.753)
    voice(12,21,12,BEAM,.278,-.13)
    die(22,.464,-.28,24)
    key(22,31,.236,.21,.103)
    voice(22,37,19,BEAM,.333,.24,decay=.233)
    for j in range(6):
        rim(23+2.25*j,.042+.009*j,(-1)**j*.36,.012)
    hiss(29,37.62,.108,.13,.72,4817)
    # Pull a solid letter from the same projection that supplied the outline.
    hit(38,1.037,-.091,0,.13)
    snip(38,.294,.17,24)
    sub(38.23,48,0,.441)
    key(38,24,.238,.13,.107)
    cloud(45,59.79,7,BEAM,.337,.23,.56,-7)
    cloud(47,59.79,19,BEAM,.185,-.29,.661,-7)
    hiss(48,59.74,.073,-.16,.68)
    cutroom(57.2,59.95,.22)
    kick(60,1.07,0,.087)
    die(60,.378,.0,12)
    for j,k in enumerate((12,19,26,31)):
        voice(60+.072*j,71.83,k,BEAM,.232-j*.026,(j-1.5)*.28,decay=.24)
    printmix(-16.83,.187,.41,.814)

def alphabet():
    begin('alphabet',5.6)
    # The white A holds across the edit. Its upper notes ring back very softly.
    for j,k in enumerate((19,26,31)):
        cloud(.01,11.67,k,BEAM,.145-.017*j,.17*(j-1),.59,-.17)
    ticks(4.5,11.88,6,.074)
    kick(12,.918,0,.084)
    for j,k in enumerate([12,19,24]):
        d='ABC'[j]
        p=.29*(j-1)
        voice(12+.23*j,25,k,(d,430,97),.355,p,decay=.16)
        clink(12+.291*j,.158,p,k+13)
    sub(12.15,19.55,0,.361)
    hiss(21,31.84,.125,.171,.724)
    cloud(20,31.9,19,BEAM,.212,-.143,.62,-7)
    hit(32,1.07,0,0,.122)
    snip(32,.324,.22,27)
    sub(32.24,44,0,.463)
    # Each line of the alphabet gets a quieter answer. A to Z is played
    # once in order, a repeating five-note cell articulated by the outlines.
    tune=(24,31,34,27,31,26,19,22,27,31,36,34,31)
    for j,ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        f=35+j*2.5
        row=(j>=7)+(j>=14)+(j>=20)
        p=.45*((j-(0,7,14,20)[row])/(3 if j<14 else 2.5)-1)
        a=(.121,.055,.066,.049,.078)[j%5]
        k=tune[j%13]-(5 if j>=13 else 0)
        voice(f,f+9,k,(ch,430,(97,103,110,101)[row]),a,p,decay=.118)
        if j%5==0:key(f,k,a*.81,p,.074)
    # Let the eye finish the page.
    mix.A[:] += diffuse(mix.A,.81,295,5310,.017)*.217
    for fr,k,v in [(48,7,.29),(66,3,.227),(84,0,.211)]:
        sub(fr,fr+8.43,k,v)
        tight(fr/30,v*.64,0,pitch(k+12))
    cloud(94,114.86,7,('Z',430,101),.287,.362,.66,-7)
    hiss(102,114.81,.103,.383,.7)
    die(115,.368,.18,12)
    # Acute first, dot second. Each attacks a higher, shorter tine.
    for f,ch,k,p in [(115,'Z',12,.114),(119,'Ź',24,-.21),(124,'Ż',31,.127)]:
        voice(f,f+9,k,(ch,430,101),.41,p,decay=.086)
        key(f,k+.07,.32,p,.078)
        clink(f,.151,p,12+k)
    ticks(127,137.85,7,.094,.39,-.29,41,31)
    cloud(125,137.85,31,('Ż',430,101),.226,.18,.57,-12)
    hiss(126,137.72,.081,-.31,.46)
    kick(138,1.,0,.122)
    die(138,.367,.18,12)
    sub(138.22,149.2,0,.314)
    for j,ch in enumerate('ĄŁŻ7@'):
        k=[12,19,22,27,31][j]
        voice(138+.15*j,163,k,(ch,430,85),.229-.019*j,.194*(j-2),decay=.249)
        key(138+.11*j,k,.095,.24*(j-2),.133)
    printmix(-17.06,.188,.573,.801)

def axes():
    begin('axes',6.4)
    # Invert the slider's quintic eases. One spring in the rail speaks
    # every time the orange head passes a graduation, including subframes.
    u=np.linspace(0,1,1201)
    su=u**3*(10+u*(-15+6*u))
    def rail(start,stop,left,right,gain=.056):
        for j in range(1,abs(left-right)):
            x=j/abs(left-right)
            z=(left+(right-left)*x)/45
            when=start+(stop-start)*np.interp(x,su,u)
            level=gain*(1+.19*np.cos(2*pi*j/3))
            tap(when/30,level,1.36*z-.68,552+924*z,.512)
    for s,b,left,right in [(12,24,0,15),(24,36,15,30),(36,48,30,45),
                           (60,72,45,35),(84,107,0,20),(109,132,20,45),
                           (144,165,45,0),(166,180,0,45)]:
        rail(s,b,left,right,.101 if s>=84 and s<144 else .072)
    # High wire to full weight. Same MASS proof at the matching instants.
    for j,fr in enumerate([12,24,36,48]):
        w,jk=100+j*300,[31,24,19,12][j]
        p=-.43+j*.279
        amp=.184+.085*j
        voice(fr,fr+11,jk,('MASS'[j],w,80),amp,p,decay=.132)
        key(fr,jk,amp*.59,p,.08)
        clink(fr,.169,p,37-j)
        if j==0:
            cloud(1,12,31,('M',100,80),.109,-.14,.731)
        if j in (1,2):
            kick(fr,.32+.122*j,7 if j==1 else 3,.068)
            sub(fr+.24,fr+5,7 if j==1 else 3,.311)
        if j<3:
            hiss(fr,fr+11.6,.016+j*.011,p,.53,3280)
            hat(fr+6.22,.071,-p,.022)
    kick(48,1.161,0,.153)
    die(48,.402,.1,12)
    sub(48.43,58,0,.454)
    cloud(60,71.55,12,('M',1000,80),.371,.109,.34,7)
    die(72,.409,.31,19)
    key(72,31,.271,.18,.067)
    hit(72,.591,-.22,7,.073)
    # Open up the stereo image on a syncopated bass part.
    for j,(fr,d) in enumerate(zip([84,90,96,102,108,114,120,126,132],
                                    [80,82,90,98,100,103,112,122,125])):
        k=[12,19,22,19,12,27,24,19,12][j]
        p=(-1)**j*(.067+.58*(d-80)/45)
        voice(fr,fr+6.2,k,('MASS'[j%4],800,d),.303,p,decay=.067)
        hat(fr+2.99,.061+.012*(j%2),p,.016)
        if j in (0,3,4,6):
            kick(fr,.674 if j!=4 else .872,0,.057)
            sub(fr+.24,fr+5.64,[0,0,0,3,0,0,7,0,0][j],.379)
        if j in (2,6):clap(fr,.185,-p)
        if j in (0,4):die(fr,.262,p,12)
    # Width lock, sudden reverse and both axes forward in one motion.
    kick(132,1.094,0,.12)
    snip(132,.343,-.31)
    sub(132.22,141.73,0,.348)
    for j,k in enumerate((19,27)):
        cloud(144+j,164.46,k,('MA'[j],800,125),.247,(-1)**j*.324,.33,12)
        cloud(166,179.72,k+12,('MA'[j],1000,125),.261,(-1)**j*.36,.71,-19)
    hiss(144,164.8,.063,.21,.41)
    hiss(166,179.84,.095,-.28,.78)
    cutroom(177.72,179.97,.16)
    hit(180,1.19,-.013,0,.104)
    clap(180,.278,.087)
    for j,k in enumerate((12,19,24,34)):
        voice(180,191.79,k,('MASS'[j],1000,125),.263-.028*j,.24*(j-1.5),decay=.14)
    printmix(-16.48,.153,.371,.932)

def choose():
    begin('choose',6.4)
    # A small felt mechanism. Every base tone appears low on focus,
    # then its own alternates answer from the right with different colours.
    def opt(ch,cv):
        tag={'W':'cv04','A':'cv01','L':'cv10','T':'cv11'}.get(ch)
        return (ch,680,92,f'{tag}={cv}' if cv else '')
    cloud(.06,11.9,19,opt('W',0),.101,-.15,.63,5)
    hiss(1,11.85,.034,.13,.53)
    seq=[(12,'W',0,12),(24,'W',1,24),(36,'W',2,31),(48,'W',3,34),
         (60,'A',0,15),(72,'A',1,27),(84,'A',2,31),
         (96,'L',1,12),(108,'L',2,19),(120,'T',0,7),(132,'T',1,26)]
    focus={12,60,96,120}
    for j,(f,ch,cv,k) in enumerate(seq):
        isbase=f in focus
        pan=-.29 if isbase else [.08,.08,.21,.37][cv]
        # A small tail spring follows each registration by 22 ms.
        tight(f/30,.182 if isbase else .111,pan,pitch(k)*.84)
        clink(f,.107,pan,33+.5*(k-24))
        tap(f/30+.022,.071,-pan*.61,1563,.43)
        amp=.322 if isbase else .29
        voice(f,f+11.77,k,opt(ch,cv),amp,pan,decay=.155)
        key(f+.084,k+12 if isbase else k,.16 if isbase else .235,pan,.12)
        if isbase:
            kick(f,.358,0 if f==12 or f==96 else k-12,.045)
            sub(f+.384,f+5.18,k-12,.124)
        else:
            t=time(.194)
            y=sin(phi(331+83*sm(t/.194)))+.47*noise(t,940,2810)
            put((f-6)/30, y*edge(t,.118,.074),.024,-.19+.39*t/t[-1])
            if f in (36,84,108):
                hat(f+6.1,.041,-pan,.024)
    # The five selected characters play a single chord as the panel closes.
    hiss(144,155.87,.047,.116,.76,2950)
    ticks(145,155.77,7,.047,.36,-.36,39,27)
    for j,(ch,cv,k) in enumerate(zip('WALTZ',(3,2,2,1,0),(12,19,24,27,34))):
        p=.216*(j-2)
        voice(156+.147*j,175,k,opt(ch,cv),.204-.017*j,p,decay=.247)
        chime(156+.1*j,k,.127,p,.183)
    kick(156,.547,0,.079)
    # Quiet dial return, leaving the downbeat free for the pangram.
    for j,ch in enumerate('TLAW'):
        cloud(174+j*1.8,191,31-j*5,opt(ch,0),.062,(-1)**j*.21,.39,-4)
    clink(190,.11,-.13,31)
    printmix(-17.58,.204,.476,.754)

def cover():
    begin('cover',4.8)
    def page(a,b,p,v):
        t=time((b-a)/30)
        x=sm(t/t[-1])
        # Grain across stiff stock: rubbing, fibre flex and flutter at the edge.
        r=noise(t,344,2170)*(.58+.29*rand(t,49))+.28*noise(t,2520,7840)
        r+=.54*noise(t,130,418)+.089*sin(phi(331-146*x))
        r*=.81+.16*sin((6.2+1.9*x)*x)
        put(a/30,r*edge(t,t[-1]*.623,t[-1]*.372),v,p*(1-2*x))
        for j in range(8):
            fr=a+(b-a)*(.38+.075*j)
            tap(fr/30,.043-.002*j,p*(.49-j*.14),722+j*51,.48)
    def tick(fr,j):
        tap(fr/30,.148,.36-.12*(j%2),984+291*(j%2),.922)
        key(fr,36-5*(j%2),.132,.31,.034)
        tight(fr/30+.003,.112,.164,251)
    # The working day still has a few minutes to go. Count down in miniature.
    for j,fr in enumerate((.18,12,24)):
        tick(fr,j)
        voice(fr,fr+9,[12,19,22][j],('OVE'[j],945,81),.258,-.22+j*.14,decay=.131)
        if j==0:kick(fr,.708,0,.066)
    hat(18,.058,.04,.031)
    page(22,44,.56,.182)
    sub(24.6,35.91,7,.244,-7)
    # 04:53 to 05:00, easing with the minute hand on the printed watch.
    for j in range(1,8):
        when=30+44*(1-math.sqrt(1-j/7))
        tick(when,j+3)
    # Three blocks of type set down on the left-hand leaf.
    for j,(fr,k,ch,w,d) in enumerate([(42,19,'T',420,95),(48,12,'C',950,94),(54,7,'O',990,123)]):
        voice(fr,fr+9,k,(ch,w,d),.419,-.25,decay=.146)
        if j!=0:kick(fr,.92,.0,.079)
        else:die(fr,.387,-.27,19)
        if j==2:
            clap(fr,.231,-.18)
            sub(fr+.42,64,0,.371)
        tap(fr/30+.021,.121,-.31,543,.56)
    # Ring the hour, then match the watch date to the cover number.
    for j,k in enumerate([24,31,36]):
        chime(74+.14*j,k,.17-j*.014,.15+j*.08,.163)
    page(76,90,.17,.072)
    for j,ch in enumerate('28'):
        cloud(76,92,19+j*7,(ch,340,100),.243,-.26+.52*j,.44,-7)
        voice(84+.06*j,102,12+j*7,(ch,340,100),.344,.17*(-1)**j,decay=.188)
    kick(84,.913,0,.118)
    # The date holds. Pull back to the cover and bring up the club groove.
    clink(103,.157,.06,36)
    page(108,130,-.41,.164)
    for j,ch in enumerate('RTIME'):
        k=(12,19,22,27,31)[j]
        voice(108+j*4,120+j*4,k,(ch,945,81),.171,.16*(j-2),decay=.104)
    hit(128,.907,0,0,.076)
    snip(128,.221,.18,22)
    sub(132,137,7,.283)
    hat(138,.091,.27,.057)
    hat(141.4,.053,-.27,.016)
    printmix(-16.91,.148,.394,.877)

def night():
    begin('night',4.8)
    # Cut a small loop into vinyl here. Sweep the read head back through
    # the same audio to reverse the consonant and chord on the ticket slips.
    t=time(.64)
    groove=np.zeros_like(t)
    for j,ch in enumerate("NIGHT"):
        c=partials(ch,960,80)
        k=[19,24,27,34,38][j]
        q=pitch(k)*t
        for i,h in enumerate(c,1):
            groove+=abs(h)*sin(i*q+np.angle(h)/(2*pi)+.25)/(1+.193*i)
    groove+=.6*noise(t,421,3831)
    groove=bp(np.tanh(groove),245,3880)
    def scratch(f,frames,span,pan,amp):
        t=time(frames/30)
        u=t/t[-1]
        path=.298+span*sin(.5*u)*(.86+.11*sin(u))
        x=np.interp(path,np.arange(len(groove))/48000,groove)
        y=x*(.33+.67*np.abs(np.cos(pi*u))**.35)
        put(f/30,y*edge(t,t[-1]*.23,t[-1]*.22),amp,pan*(1-2*u))
    scratch(8.21,9.13,.148,-.39,.251)
    scratch(20,10.45,-.124,.39,.262)
    scratch(93,16.3,.261,-.32,.301)
    t=time(4.8)
    put(0,noise(t,3170,8210)*(.7+.3*rand(t,50)),.0078,0)
    for _ in range(58):
        sec=mix.u(.1,4.74)
        tap(sec,mix.u(.011,.033),mix.u(-.71,.71),mix.u(471,2301),.22)
    # A short, syncopated bass hook. The kicks are suspended for the spin.
    drums=(.04,12,24,48,60,72,84,108,120,132)
    for j,fr in enumerate(drums):
        kick(fr,1.11 if fr in (48,120) else .984,0,.095)
        if fr in (12,60,84,108,132):
            clap(fr+.014,.303,.14)
        if fr!=84:hat(fr+6.14,.133,.23*(-1)**j,.043)
        hat(fr+3.38,.055,-.26,.017)
        if fr!=132:hat(fr+9.32,.074,.13,.019)
    for fr,k,d in [(3.14,0,7.3),(15.1,7,6.8),(27,3,5.61),(34,0,3.66),
                   (51,0,7.64),(63,7,4.26),(69.15,10,2.62),(75.1,3,6.75),
                   (81.5,7,2.46),(87,0,6.84),(111,7,4.17),(117,10,2.57),
                   (123,0,6.83),(135,7,3.27),(139.5,0,4.18)]:
        sub(fr,fr+d,k,.637,pluck=.274)
    # The title changes weight at the same time as the record is scratched.
    for f,ch,w,d in [(.08,'N',960,80),(12,'G',450,95),(24,'S',450,99),(120,'N',960,80),(126,'S',960,91)]:
        for j,k in enumerate([19,24,27,34]):
            voice(f+.05*j,f+8,k,(ch,w,d),.216-j*.023,(j-1.5)*.221,decay=.108)
    # End of the intro. The visible record label rotates into place.
    hiss(31,47.91,.151,.12,.71)
    for j,k in enumerate((12,19,27)):
        cloud(34+j*.67,46.73,k,('GHT'[j],960,80),.239-j*.031,.31*(j-1),.64,7)
    cutroom(45,47.96,.08)
    die(48,.311,0,19)
    for j,(f,ch,k) in enumerate([(48,'2',24),(54,'3',31),(60,'0',34),(66,'6',31),
                                (72,'P',27),(78,'B',31),(84,'A',24)]):
        g=(ch,906,95) if j<4 else (ch,935,89)
        voice(f,f+6.17,k,g,.423,.21*(-1)**j,decay=.083)
        key(f,k,.13,.148*(-1)**j,.051)
        if j in (4,5):clink(f,.117,.21*(-1)**j,k+8)
    # Needle follows the rotating label. Backspinning to the two-word lock.
    cloud(90,107.94,24,('S',960,91),.229,-.14,.32,-17)
    hiss(93,107.96,.106,-.09,.51)
    sub(96,103.22,0,.342,-7)
    snip(120,.296,.21,22)
    die(126,.361,-.23,19)
    printmix(-16.15,.126,.287,.847)

def split():
    begin('split',4.8)
    def digit(c):
        return (c,985,103,'',-6)
    # Number 08 caught in the turn, then the bib catches the wind.
    cloud(.1,11.91,12,digit('0'),.331,-.172,.64,-5)
    cloud(2,11.47,22,digit('8'),.17,.193,.59,-3)
    hiss(.28,11.97,.143,-.31,.71)
    kick(12,1.099,0,.079)
    clap(12,.273,.138)
    sub(12.35,21.8,0,.43)
    for i,ch in enumerate('08'):
        voice(12+.21*i,24,19+i*5,digit(ch),.401,.18*(2*i-1),decay=.143)
    # Spikes grip, load the track and release as a second dry sound.
    def step(fr,vol,p):
        t=time(.131)
        q=phi(122+241*np.exp(-t/.011))
        y=sin(q)*e(t,.024,.00073)+.41*noise(t,72,672)*e(t,.021)
        y+=.52*noise(t,840,4470)*e(t,.0072)
        put(fr/30,y,vol,p)
        tap((fr+.57)/30,vol*.34,p,917,.54)
        r=noise(t,610,3820)*edge(t,.013,.107)
        put((fr+.84)/30,r,vol*.148,p)
    for j,fr in enumerate((18,24.36,30,36.11)):
        step(fr,.323+j*.027,.27*(-1)**j)
        if j%2:sub(fr+.3,fr+4.72,7-j*2,.271)
    # Yellow card slices into the timing gate. Two seconds on the clock.
    hiss(33,42,.111,.074,.83)
    hit(42,.924,-.18,0,.069)
    snip(42,.382,.21,27)
    voice(42,51,19,digit('8'),.354,-.18)
    t=time(2.)
    x=t/2
    body=noise(t,219,967)*(.62+.31*rand(t,11))
    air=noise(t,1280,4360)*(.69+.22*sin(4.97*t))
    w=.6+.4*sm(x)
    put(42/30, (body+.397*air)*w*edge(t,.88,.107),.096,.88*x-.44)
    for j in range(10):
        fr=42.35+6*j
        pan=-.32+.053*j
        step(fr,.318+.0126*j,pan)
        step(fr+1.63,.105+j*.007,pan-.164)
        if j<9:step(fr+3.62,.167,pan+.23)
        if j in (1,3,5,7):
            kick(fr-.35,.733,0 if j!=5 else 3,.047)
            sub(fr,fr+5.48,[0,0,0,7,0,3,0,7][j],.393)
        if j in (3,7):clap(fr-.355,.186,-.163)
    # The on-screen hundredths go from 08.08 to 10.08. One short
    # escapement tick for every tenth. Accents at whole seconds.
    for j in range(20):
        fr=42.6+3*j
        p=.24+(-1)**j*.13
        clink(fr,.141 if j%5==4 else .073,p,35+j*.46)
    for f,ch,k in [(69.6,'9',31),(99.6,'1',36)]:
        voice(f,f+7.3,k,digit(ch),.36,.214,decay=.074)
        key(f,k,.273,-.18,.084)
    cloud(81,101.61,12,digit('0'),.246,.17,.75,7)
    cutroom(100.3,101.92,.118)
    # Photo finish. Counter stops; the results and logos land separately.
    die(102,.453,-.132,22)
    kick(102,1.03,0,.102)
    key(102,24,.22,.13,.153)
    snip(108,.314,.179,19)
    voice(108,119,19,('N',980,110,'',-6),.332,-.19,decay=.181)
    hit(114,1.02,0,0,.126)
    for j,ch in enumerate('SPLIT'):
        k=[12,19,22,26,31][j]
        voice(114+.12*j,137,k,(ch,980,115,'',-6),.227-.021*j,.19*(j-2),decay=.234)
        chime(114+.11*j,k,.161-.012*j,-.21*(j-2),.163)
    # Dive back into the same 8, then the W of Fold has air around it.
    cloud(131,143.87,19,digit('8'),.287,.21,.477,-12)
    hiss(132,143.76,.085,-.28,.64)
    printmix(-16.42,.142,.344,.922)

new_tracks={'mark':72,'alphabet':168,'axes':192,'choose':192,'cover':144,'night':144,'split':144}
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description='Generate Waltz Work proof scores')
    ap.add_argument('cues',nargs='*')
    ap.add_argument('--scan',action='store_true',help='rescan all letter measurements and replace timbres.json')
    args=ap.parse_args()
    if args.scan:
        if args.cues:ap.error('Scan all tracks at once.')
        bands.clear()
    for name in (args.cues or new_tracks):
        if name not in new_tracks:ap.error(f'Unknown cue {name}')
        globals()[name]()
    if args.scan:savebands()
