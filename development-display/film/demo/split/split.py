#!/usr/bin/python3
"""SPLIT. Sprint broadcast, bib to clock to photo finish and back."""
from tools2 import *
from functools import lru_cache
Y='eaff28';K=ink;P=light
@lru_cache(None)
def face(s,w=985,d=103,tr=0,sl=-6):
    return r.L(s,w,d,v=12,s=sl,tr=tr)
def settype(s,x,y,h,c,w=840,d=104,tr=0,sl=-6,al=.5):
    draw(face(s,w,d,tr,sl),x,y,h,c,align=al)
def nrange(t,a,b):
    return clamp((t-a)/(b-a))
def fast(t,a,b):
    v=nrange(t,a,b)
    return .66*gain(v)+.34*sm(v)
def path(p,c):
    k=r.ctx;k.new_path();k.move_to(*p[0])
    for a in p[1:]:k.line_to(*a)
    k.close_path();color(c);k.fill()
def dash(x,y,s,c):
    # Paired split blades, the same shear as the timing masks.
    move(x,y,s)
    for j in [0,.55]:
        path([(j-.11,-.5),(j+.31,-.5),(j+.63,-.04),(j+.21,-.04)],c)
        path([(j+.20,.04),(j+.62,.04),(j+.11,.5),(j-.31,.5)],c)
    pop()
def logo(x,y,h,c):
    dash(x+.32*h,y,1.08*h,c)
    settype('SPLIT',x+1.93*h,y,h,c,980,115,-15,-6,0)
def course(f):
    back(K)
    move(506,540,1,-.39+f*.0021)
    k=r.ctx
    # A moving bend on the track seen in plan.
    cx=-810+f*13;cy=1600
    for j in range(8):
        radius=681+j*280
        k.new_path();k.arc(cx,cy,radius,-pi/2,0)
        color(P);k.set_line_width(10);k.stroke()
        line((-1300,cy-radius),(cx,cy-radius),10,P)
        angle=-.39+f*.019
        for a in [-1.47+angle,-.79+angle,-.17+angle]:
            if a>0 or a<-pi/2:continue
            a-=.02*j
            move(cx,cy,1,a+pi*.5)
            line((0,-radius-280),(0,-radius),14,P)
            path([(0,-radius-255),(110,-radius-255), (0,-radius-182)],Y)
            pop()
    pop()
def cutrect(x0,y0,x1,y1,radius):
    c=r.ctx;c.new_path()
    for i,(x,y) in enumerate([(x1-radius,y0+radius),(x1-radius,y1-radius),(x0+radius,y1-radius),(x0+radius,y0+radius)]):
        c.arc(x,y,radius,(i-1)*pi/2,i*pi/2)
    c.close_path()
def pair(x,y,h,col):
    for dx,z in zip([-110/254,110/254],'08'):
        draw(face(z),x+h*dx,y,h,col)
def bib(f):
    early=at(f,0,13)
    pull=1-fast(f,0,15)
    split=fast(f,29,43)
    z=hi(1.028,.969,at(f,9,36))
    h=hi(433*z,1264,pull)
    a=hi(-.18,-.064,at(f,9,39))*early*(1-split)
    x=540+11*sin(f*.162)*early
    y=540+17*cos(f*.149)*early
    sc=h/433
    if f<43:
        course(f)
        move(x,y,sc,a)
        k=r.ctx
        left=-400-1700*split;right=-left
        top=-383-900*split;btm=383+900*split
        cutrect(left,top,right,btm,11)
        k.save();k.clip()
        rect(left-1,top-1,right-left+2,btm-top+2,Y)
        for xx in [left+32,right-32]:
            circ(xx,top+32,11,K)
        k.restore()
        pop()
    # Registration throughout the transition is in world space. The
    # blade on the bib becomes the right-pointing leading edge of lane 08.
    def loc(dx,dy,tx,ty):
        return hi(x+sc*(dx*cos(a)-dy*sin(a)),tx,split),hi(y+sc*(dx*sin(a)+dy*cos(a)),ty,split)
    move(*loc(-326,-318,61,91),1,a)
    logo(0,0,hi(58*sc,70,split),K)
    pop()
    move(*loc(327,-318,1018,91),1,a)
    cap=hi(45*sc,42,split)
    clip(-1000,-100,1002,200)
    fin=hi(72,0,split)+face('FINAL',910,106)[1]*cap*.001
    settype('100 M',-split*(.55*cap+fin),0,cap,K,910,106,0,-6,1)
    settype('FINAL',(1-split)*(.55*cap+fin),0,cap,K,910,106,0,-6,1)
    pop()
    if f<43:
        move(*loc(0,0,285,350),1,a)
        pair(0,0,hi(h,254,split),K)
        pop()
    # Detachable tail and the centre lane label share their typography.
    return loc,sc,a,split
def seconds(f):
    # Use fixed optical centres. No tnum substitution or horizontal scaling.
    ticker=max(808,min(1008,round(808+(round(f)-42)*10/3)))
    s='%04d'%ticker
    if f>=43:
        for ch,x in zip(s[:2],(175,395)):
            settype(ch,x,350,254,K,985,103)
    enter=fast(f,36,43)
    if enter:
        crop(488,145,592,375)
        settype('.',536,350+375*(1-enter),254,K,985,103)
        for j,(ch,x) in enumerate(zip(s[2:],(685,905))):
            settype(ch,x,350+(1-2*j)*375*(1-enter),254,K,985,103)
        pop()
def ribbon(x,y,width,h,c):
    # Two positive and two negative edges make the same SPLIT silhouette.
    path([(x-width,y-h*.5),(x-.34*h,y-h*.5),(x,y),(x-.45*h,y+h*.5),(x-width,y+.5*h)],c)
def sprint(f,loc,sc,angle,e):
    a=fast(f,102,110)
    y0=hi(1250,552,e)
    if e>0:
        rect(0,y0,1080,1080-y0+5,K)
        crop(0,552,1080,600)
        line((942,y0),(942,1080),5,P,1-a)
        for j,(name,n) in enumerate([('WEBER','07'),('SATO','09')]):
            k=[-1,1][j]
            y=816+k*(153+249*a)
            race=nrange(f,42,102)
            x=hi([519,434][j],[905,853][j],race)
            x+=[7,-33][j]*sin(pi*race)
            x-=1180*(1-fast(f,33+k*2,45+k*2))
            x+=218*a
            ribbon(x,y,2150,119,P)
            settype(name,x-58,y,52,K,940,113,-4,-6,1)
            settype(n,26-(1-fast(f,42+k*2,47+k*2))*500,y,48,K,640,100,0,-6,0)
        pop()
    if f>=108:return
    # The runner in lane eight pulls ahead in the last ten metres.
    race=nrange(f,42,102)
    xpos=hi(427,942,race)-41*sin(pi*race)
    laneY=816
    name=face('NOWAK',940,113,-4,-6)
    namecenter=xpos-58-name[1]*.026
    move(*loc(0,318,namecenter,laneY),1,angle)
    if e<1:
        edge=hi(400*sc,126,fast(f,33,43))
        c=r.ctx
        cutrect(-400*sc,-65*sc,edge,65*sc,10)
        color(Y);c.fill()
        for xx in range(-373,396,23):
            if xx*sc<edge:circ(xx*sc,-65*sc,4.5*sc*(1-e),K)
        for xx in [-368,368]:
            circ(xx*sc,34*sc,11*sc*(1-e)**5,K)
    if e>0:
        ribbon(hi(325,xpos-namecenter,e),0,hi(654,1560,e),hi(90,119,e),Y)
    pop()
    if f<44:
        move(*loc(323,318,1480,816),1,angle)
        settype('POL',0,0,49*sc,K,730,99,10,-6,1)
        pop()
    move(*loc(-322,318,26,816),1,angle)
    settype('08',0,0,hi(53*sc,48,e),K,640,100,0,-6,0)
    pop()
    if f>=102:return
    move(*loc(0,318,namecenter,816),1,angle)
    draw(name,0,0,hi(53*sc,52,e),K)
    pop()
def win(f):
    if f<102:return
    # The winning name is the physical label. Invert it at the same blade
    # as the outgoing ribbon, then grow it to its full optical measure.
    wipe=fast(f,102,108)
    w=fast(f,105,114)
    k=r.ctx
    z=face('NOWAK',940,113,-4,-6)
    wall=hi(1320,-180,wipe)
    x=hi(942-58-z[1]*.026,540,w)
    y=hi(816,764,w)
    h=hi(52,207,w)
    if f<108:
        k.save()
        k.new_path();k.move_to(-20,752);k.line_to(wall,752);k.line_to(wall+42,816)
        k.line_to(wall-12,880);k.line_to(-20,880);k.close_path();k.clip()
        draw(z,x,y,h,K)
        k.restore()
    k.save()
    k.new_path();k.move_to(wall-130,552);k.line_to(1800,552);k.line_to(1800,1080)
    k.line_to(wall-205,1080);k.line_to(wall+42,816);k.close_path();k.clip()
    rect(-10,552,1140,600,K)
    result=face('NOWAK',round(940+40*w),round(113-3*w,1),round(-4-13*w,1),-6)
    draw(result,x,y,h,P)
    k.restore()
    b=fast(f,107,116)
    logoY=984+(1-b)*223
    settype('1ST',60,logoY,61,Y,960,111,-3,-6,0)
    settype('POL',540,logoY,61,Y,780,110,15)
    settype('PB',1015,logoY,61,Y,950,111,-2,-6,1)
def scene(sec):
    f=sec*30
    back(Y)
    # Match the final two timing cells into the first macro.
    ret=fast(f,130,144)
    t=zoom(1,1264/254,ret)
    move(540,540,t,0,hi(540,795,ret),hi(540,350,ret))
    loc,sc,angle,e=bib(f)
    if f>=36:seconds(f)
    sprint(f,loc,sc,angle,e)
    win(f)
    pop()
def image_at(f,n=1080,aa=1):
    a=make(scene,f/30,n*aa)
    im=Image.frombuffer('RGB',(n*aa,n*aa),a.get_data(),'raw','BGRX',0,1)
    return im.resize((n,n),Image.Resampling.LANCZOS) if aa>1 else im
def sheet(frames,n,cols,out):
    contact=Image.new('RGB',(cols*n,math.ceil(len(frames)/cols)*n))
    for i,f in enumerate(frames):
        contact.paste(image_at(f,n,2),((i%cols)*n,i//cols*n))
    contact.save(out,quality=93)
def video():
    args='ffmpeg -v error -y -f rawvideo -s 1080x1080 -r 30 -pix_fmt rgb24 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset medium -crf 14 -pix_fmt yuv420p -g 48 -movflags +faststart split.mp4'
    out=subprocess.Popen(args.split(),stdin=subprocess.PIPE)
    for f in range(144):
        moving=(2<=f<=12 or 32<=f<=47 or 103<=f<=115 or 132<=f<=143)
        n=13 if moving else (4 if f<115 else 1)
        shutter=.285 if moving else .32
        dim=2160
        for j in range(n):
            im=make(scene,((f+((j+.5)/n-.5)*shutter)%144)/30,dim)
            if not j:
                canvas=im;avg=ca.Context(canvas)
            else:
                avg.set_source_surface(im);avg.paint_with_alpha(1/(j+1))
        canvas.flush()
        data=Image.frombuffer('RGB',(dim,dim),canvas.get_data(),'raw','BGRX',0,1)
        out.stdin.write(data.resize((1080,1080),Image.Resampling.LANCZOS).tobytes())
    out.stdin.close()
    if out.wait():raise RuntimeError('H.264 encoding failed')
if __name__=='__main__':
    sheet([0,6,10,14,17,24,30,34,36,39,42,46,52,64,72,82,94,102,105,109,114,119,133,137,141],228,5,'split.jpg')
    for f,tag in zip([17,81,122],'abc'):
        image_at(f,1080,2).save(f'split-{tag}.webp',lossless=True,method=6)
    assert np.array_equal(np.array(image_at(0)),np.array(image_at(144)))
    if 'proof' not in sys.argv:video()
