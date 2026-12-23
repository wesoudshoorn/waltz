#!/usr/bin/python3
"""Waltz Work. A single engraved roll and the coincident section of a WALTZ."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
SHAPE=L('WALTZ',900,84)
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
    # Cutting a hair below the top of the W samples eight distinct strokes.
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
        for i in range(12):
            disk(142,0,4.9 if i%2 else 6.7,HOT if i%3==0 else INK)
            c.rotate(tau/12)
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
            draw(SHAPE,0,0,CAP,INK,align=0);c.restore()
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
# Hermite keys in surface units per motion frame, with a matched seam velocity.
def curve(f,k):
    for (a,x,v),(b,y,w) in zip(k,k[1:]):
        if f<=b:
            u=clamp((f-a)/(b-a))
            return x+(y-x)*sm(u)+(b-a)*u*(1-u)*((1-u)*v-u*w)
    return k[-1][1]
def travel(f):
    return curve(f,[(0,-760,2.9),(14,-711,6.1),(34,-506,10),(48,-348,12.9),(54,-268,12.5),(60,-200,8),(66,-158,7),(75,-89,7.6),(84,-10,10),(96,213,10),(108,277,2),(124,301,1.3),(144,PITCH-760,2.9)])
def shot(f):
    t=travel(f)
    cut=at(f,24,34)-at(f,84,91)
    section=at(f,32,36)-at(f,86,90)
    zeta=A0*(1-at(f,16,32))+1.561*at(f,88,101)-(1.561-A0)*at(f,131,144)
    w=curve(f,[(0,667,0),(12,428,-2),(16,424,0),(30,773,1),(34,768,-3),(47,202,-2),(55,187,-1),(74,208,1),(85,195,-2),(87,194,2),(100,437,1),(108,410,0),(114,407,0),(125,90,-1),(130,87,0),(143,667,0),(144,667,0)])
    x=curve(f,[(0,-16,0),(12,-10,0),(32,15,0),(48,19,0),(78,24,0),(86,35,4),(99,420,7),(108,459,2),(114,468,1.4),(125,352,1.49),(131,362,0),(143,-16,0),(144,-16,0)])
    y=curve(f,[(0,0,0),(13,-150,0),(32,0,0),(46,0,0),(78,0,0),(96,-6,0),(114,0,0),(128,0,0),(144,0,0)])
    return t,zeta,x,y,w,section,cut
def scene(sec):
    f=sec*30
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
    # Plane of the slice, traced directly along the rotating upper die.
    mark=at(f,12,21)-at(f,22,30)
    if mark:
        q=cos(zeta);d=sin(zeta);z=(CUT-.5)*CAP
        a=np.linspace(pi*.5,pi*(.5+mark),200)
        xx=R*np.sin(a)
        yy=(TOP+R*(np.cos(a)-1))*q+z*d
        line(list(zip(xx,yy)),HOT,lw*2.25)
    pop()
if __name__=='__main__':output(scene,'roll',4.8,grain=3,samples=12,shutter=.35)
