#!/usr/bin/python3
"""Waltz Work. The HUTA die, pressure section and raised impression."""
import os,sys,math
from motor import *
import rollerfilm as mill
from math import acos
INK='10110f';PAPER='f6f5ef';HOT='ff602a'
R=mill.R
PITCH=mill.PITCH
DEPTH=mill.DEPTH/(1-mill.PROJ**2)**.5
TOP=-mill.THICK/2
BOTTOM=-TOP
THICK=mill.THICK
REDUCTION=6
A0=acos(mill.PROJ)
ENTRY=acos(1-REDUCTION/R)
CAP=107
SHAPE=L('HUTA',860,104)
SPAN=SHAPE[1]*CAP/1000
CUT=.232
MAXDEPTH=8.
def projected_contours():
    tmp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
    tmp.set_tolerance(.24)
    tmp.append_path(SHAPE[0])
    out=[]
    for op,coords in tmp.copy_path_flat():
        if op==ca.PATH_CLOSE_PATH:
            if len(points)>2:out.append(np.asarray(points))
            continue
        x,y=coords
        p=((x-SHAPE[2])*CAP/1000,(y-500)*CAP/1000)
        if op==ca.PATH_MOVE_TO:points=[p]
        elif op==ca.PATH_LINE_TO:
            a,b=points[-1];n=math.ceil(abs(p[0]-a)/1.7)
            points.extend((a+(p[0]-a)*i/n,b+(p[1]-b)*i/n) for i in range(1,n))
            points.append(p)
    return out
CONTOURS=projected_contours()
def groove_shape():
    # A real horizontal section of the physical glyph run defines the die edge.
    # Cutting a hair below the top of HUTA samples seven distinct strokes.
    tmp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
    tmp.append_path(SHAPE[0])
    def on(u):return tmp.in_fill(SHAPE[2]+u*1000/CAP,CUT*1000)
    p=0.;inside=False;extents=[]
    for u in np.arange(-1,SPAN+2,.125):
        flag=on(u)
        if flag!=inside:
            extents.append(u);inside=flag
    assert len(extents)%2==0
    return np.array(extents).reshape(-1,2)
INTERVALS=groove_shape()
def groove(s):
    x=(s+.5*(PITCH-SPAN))%PITCH-.5*(PITCH-SPAN)
    v=0
    for a,b in INTERVALS:
        z=(x-.5*(a+b))/(.5*(b-a))
        w=np.clip((1-np.abs(z))/.45,0,1)
        v+=w*w*(3-2*w)*.78+.22*np.sqrt(np.maximum(1-z*z,0))
    return MAXDEPTH*v
def path(points):
    c=r.ctx;c.new_path()
    for x,y in points:c.line_to(x,y)
def polygon(points,col,edge=None,width=1):
    c=r.ctx;path(points);c.close_path();color(col)
    if edge: c.fill_preserve();color(edge);c.set_line_width(width);c.stroke()
    else:c.fill()
def line(points,col,width):
    path(points);color(col);r.ctx.set_line_width(width);r.ctx.stroke()
def disk(x,y,rad,fill,stroke=None,sw=1):
    if fill:circ(x,y,rad,fill)
    if stroke:circ(x,y,rad,stroke,sw)
def drumline(zeta,t):
    # Cylindrical projection onto the upper, reversed side of the roll.
    c=r.ctx;c.new_path()
    for contour in CONTOURS:
        for k in (-1,0,1):
            X=(contour[:,0]+t+k*PITCH)/R
            if X.min()>1.5*pi or X.max()<.5*pi:continue
            X=np.clip(X,.5*pi,1.5*pi)
            xx=R*np.sin(X)
            yy=(TOP+R*(np.cos(X)-1))*cos(zeta)+contour[:,1]*sin(zeta)
            c.move_to(xx[0],yy[0])
            for a,b in zip(xx[1:],yy[1:]):c.line_to(a,b)
            c.close_path()
    color(INK);c.fill()
def dial(top,theta,section,cut,lw):
    # The front cap from the project’s mill demo. Continue through the section
    # cut with the same index holes and the same angular rotation.
    c=r.ctx
    if top and section>0:
        a=np.linspace(0,tau,1793)
        rho=R-groove(a*R-theta)*section
        outer=list(zip(rho*np.sin(a),rho*np.cos(a)))
        polygon(outer,INK,PAPER,lw*.91)
    else:
        disk(0,0,R,INK,PAPER,lw)
    c.save();c.rotate((-1 if top else 1)*theta/R)
    disk(0,0,R-14,None,PAPER,lw*.86)
    disk(0,0,68,INK,PAPER,lw*.82)
    disk(0,0,40,INK,PAPER,lw)
    for i in range(6):
        disk(114,0,12,HOT if i==0 else INK,PAPER if i else HOT,lw)
        c.rotate(tau/6)
    rect(-8,-40,16,17,PAPER)
    c.new_path();c.arc(0,0,R-14,-.5,.5);color(HOT);c.set_line_width(9);c.stroke();c.restore()
    if top and cut>0:
        c.save()
        lim=(1-2*cut)*(R+5)
        clip(lim,-2*R,3*R,4*R)
        if section>0:polygon(outer,PAPER,INK,lw*.83)
        else:disk(0,0,R,PAPER,INK,lw)
        c.rotate(-theta/R)
        disk(0,0,R-14,None,INK,lw*.78)
        disk(0,0,R-19,None,INK,lw*.44)
        disk(0,0,68,PAPER,INK,lw)
        disk(0,0,40,INK,INK,lw)
        c.rotate(-.215)
        for i in range(12):
            disk(142,0,4.9 if i%2 else 6.7,HOT if i%3==0 else INK)
            c.rotate(tau/12)
        c.rotate(.215)
        rect(-8,-40,16,17,PAPER)
        c.restore()
        if abs(lim)<R-1:
            h=math.sqrt(R*R-lim*lim)
            line([(lim,-h),(lim,h)],HOT,lw*2.6)
def roller(top,zeta,t,section,cut,lw):
    c=r.ctx
    q=cos(zeta);d=DEPTH*sin(zeta)
    y=(TOP-R if top else BOTTOM+R)*q
    if d>0:
        c.save();c.translate(0,y-d*.5)
        c.scale(1,q)
        c.new_path();c.arc(0,0,R,pi,tau);c.arc(0,d/q,R,0,pi);c.close_path()
        c.restore();color(PAPER if top else INK);c.fill_preserve();color(PAPER);c.set_line_width(lw);c.stroke()
        if top:drumline(zeta,t)
    c.save();c.translate(0,y+d/2);c.scale(1,q)
    dial(top,t,section,cut,lw)
    c.restore()
def web(zeta,t,section,lw):
    c=r.ctx
    q=cos(zeta);d=DEPTH*sin(zeta);entry=-R*sin(ENTRY)
    if d:
        rect(-1400,q*TOP-d/2,2800,d,HOT)
        polygon([(-1400,q*(TOP-REDUCTION)-d/2),(entry,q*(TOP-REDUCTION)-d/2),(0,q*TOP-d/2+.5),(-1400,q*TOP-d/2+.5)],HOT)
        c.save();clip(0,TOP*q-d/2,1500,d)
        for x in [t-PITCH,t,t+PITCH]:
            if x+SPAN<0 or x>1500:continue
            # Unroll the same master onto the outgoing, foreshortened strip.
            c.save();c.translate(x,TOP*q);c.scale(1,sin(zeta))
            # Raised printed face, offset in projection by the section height.
            # In plan the height disappears; in the oblique view it shows up
            # as the same thin outlined stock as the front edge of the bar.
            lift=MAXDEPTH*q/sin(zeta)
            if lift>0.1 and lift<100:
                draw(SHAPE,0,0,CAP,INK,sw=1.7*lw,align=0)
                draw(SHAPE,0,0,CAP,HOT,align=0)
            draw(SHAPE,0,-lift,CAP,INK,align=0);c.restore()
        c.restore()
    # Magnified profile near the bite. Steel enters thick and flows into each
    # recess. The groove on the roll and the steel profile coincide at x=0.
    f=np.linspace(0,1,115)
    a=ENTRY*(f-1)
    rad=R-(groove(a*R-t)*section*f*f*(3-2*f) if section else 0)
    points=[(-1400,q*(TOP-REDUCTION)+d/2)]
    points.extend(zip(rad*np.sin(a),q*(TOP-R+rad*np.cos(a))+d/2))
    if section:
        x=np.arange(0,640,.33)
        points.extend(zip(x,q*(TOP-section*groove(x-t))+d/2))
    points.extend([(1400,q*TOP+d/2),(1400,q*BOTTOM+d/2)])
    points.extend(zip(R*np.sin(a[::-1]),q*(BOTTOM+R-R*np.cos(a[::-1]))+d/2))
    points.append((-1400,q*(BOTTOM+REDUCTION)+d/2))
    polygon(points,HOT,INK,lw*min(1.,q*7))
    # Small feed chevrons echo the website. These are deliberately stationary.
    if d>5:
        for i in range(-4,0):
            x=-R-31+i*25
            line([(x,-19*sin(zeta)),(x+12,0),(x,19*sin(zeta))],INK,4)
    if section>.94:
        x=-58
        line([(x-12,0),(x+12,0)],INK,1.3)
        line([(x+6,-5.1),(x+12,0),(x+6,5.1)],INK,1.3)
def guide(x,zeta,t,lw):
    c=r.ctx;c.save();c.translate(x,DEPTH*.5*sin(zeta)+(BOTTOM+44)*cos(zeta))
    c.push_group()
    c.scale(1,cos(zeta));c.rotate(t/44)
    disk(0,0,44,INK,PAPER,lw)
    disk(0,0,14,INK,PAPER,lw)
    rect(-3,-44,6,13,PAPER);c.pop_group_to_source();c.paint_with_alpha(at(cos(zeta),.052,.19));c.restore()
# Hermite keys in surface units per motion frame, with matched shot velocities.
def curve(f,k):
    for (a,x,v),(b,y,w) in zip(k,k[1:]):
        if f<=b:
            u=clamp((f-a)/(b-a))
            return x+(y-x)*sm(u)+(b-a)*u*(1-u)*((1-u)*v-u*w)
    return k[-1][1]
def travel(f):
    return curve(f,[
        (0,-835,7),(18,-740,1.1),(32,-726,.75),(46,-714,1.1),
        (70,-525,9.2),(91,-357,7),(96,-319,7.3),(101,-283,7.2),
        (110,-218,7.4),(118,-157,7),(123,-111,6.5),(128,-98.5,.55),
        (136,-93,.99),(144,-67.25,4.5),(156,-9,6.5),
        (168,127,12),(185,249,2),(196,261,.4),(222,274,.7),(240,301,2.9)])
def shot(f):
    t=travel(f)
    cut=at(f,58,70)-at(f,156,167)
    section=at(f,66,72)-at(f,158,168)
    zeta=A0*(1-at(f,50,70))+1.235*at(f,158,186)
    w=curve(f,[
        (0,707,-16),(18,452,-3.2),(48,428,-.7),(70,766,0),
        (94,220,-3),(118,180,-2),(128,160,-1),(139,156,0),
        (155,248,9),(171,630,0),(188,431,-1.8),(222,403,-.45),(240,403,0)])
    x=curve(f,[
        (0,-91,4.5),(18,-3,.28),(46,2,.12),(70,8,0),(96,5,0),
        (110,0,0),(141,0,0),(150,16,1.8),(159,48,6.5),(172,301,17),
        (188,travel(188)+SPAN/2,1.6)])
    if f>188:x=t+SPAN/2
    y=curve(f,[
        (0,-9,-5),(18,-184,-1.5),(48,-187,0),(70,0,0),
        (97,-4,0),(128,-5,0),(156,-4,0),(179,3,0),(240,3,0)])
    # The outgoing H crossbar grows out past every edge of the frame.
    punch=at(f,218,239,lambda u:sm(u)**1.42)
    if punch>0:
        w*=1-.979*punch
        x=mix(x,t+38,punch)
        y=mix(y,(-THICK/2-MAXDEPTH)*cos(zeta),punch)
    return t,zeta,x,y,w,section,cut
def label(title,f,t1,t2,t3,t4,u,v,paper=False,finished=False):
    # Annotations stay attached to their measured features, even on the push.
    a=at(f,t1,t2)-at(f,t3,t4)
    if a<=.001:return
    st=PAPER if not paper else INK
    tc=(PAPER if finished else HOT) if not paper else INK
    c=r.ctx;c.push_group()
    
    draw(L(title,580,98,tr=70),540,110,41,st)
    y0=162
    y1=mix(y0,v,a)
    if paper:line([(540,y0),(mix(540,u,a),y1)],PAPER,7.0)
    line([(540,y0),(mix(540,u,a),y1)],tc,3.0)
    disk(mix(540,u,a),y1,8,tc)
    c.pop_group_to_source();c.paint_with_alpha(a)
def scene(sec):
    f=min(239.9,max(0,sec*30))
    t,zeta,x,y,w,section,cut=shot(f)
    back(INK)
    move(540,540,1080/w,0,x,y)
    lw=w/324
    roller(False,zeta,t,section,cut,lw)
    if cos(zeta)>.052:
        for i in range(7):
            gx=R+73+i*137
            if abs(gx-x)<w*.5+46:guide(gx,zeta,t,lw)
    web(zeta,t,section,lw)
    roller(True,zeta,t,section,cut,lw)
    mark=at(f,36,53)-at(f,56,66)
    if mark:
        q=cos(zeta);d=sin(zeta);z=(CUT-.5)*CAP
        a=np.linspace(pi*.5,pi*(.5+mark),200)
        xx=R*np.sin(a)
        yy=(TOP+R*(np.cos(a)-1))*q+z*d
        line(list(zip(xx,yy)),HOT,lw*2.25)
    pop()
    def note(s,a,b,c,d,xx,yy,paper=False,finished=False):
        label(s,f,a,b,c,d,540+1080*(xx-x)/w,540+1080*(yy-y)/w,paper,finished)
    spot=(t+INTERVALS[3].mean())/R
    if f<53:note('REVERSED CUT',12,21,42,49,R*sin(spot),(TOP+R*(cos(spot)-1))*cos(zeta)+(CUT-.5)*CAP*sin(zeta))
    if 100<f<150:note('HOT STEEL',100,111,141,150,0,TOP+5-8*(at(f,120,128)-at(f,132,139)),True)
    note('RAISED LETTERS',181,191,212,219,t+202,(TOP-MAXDEPTH)*cos(zeta)-CAP*.436*sin(zeta),False,True)
if __name__=='__main__':output(scene,'roll',8,grain=3,samples=12,shutter=.35)
