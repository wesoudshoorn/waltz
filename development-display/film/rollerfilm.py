"""Cairo translation of the site's mill-motion.js for the film.

The finish roll and impression share one run of HarfBuzz outlines. We use
cylindrical projection for the top tool instead of raster texture sampling.
"""
from math import pi, tau, ceil
from functools import lru_cache
import cairo as ca
import numpy as np

INK='141513'
PAPER='F6F5EF'
BOX='272825'
HOT='FF602A'
R=176
PITCH=tau*R
PROJ=.57
DEPTH=154
THICK=21
HEIGHT=620
WIDTH=1920*HEIGHT/1080
CX=260
CY=300

@lru_cache(2)
def _work(r):
    # Use the film's actual font instance, just as in the homepage's
    # Playground style. Set an 80-unit cap so one impression fits at 16:9.
    outline=r.L('WALTZ WORK',810,100,v=12)
    scale=80/1000
    tmp=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
    tmp.set_tolerance(.15)
    tmp.append_path(outline[0])
    polygons=[]
    points=[]
    for op,coords in tmp.copy_path_flat():
        if op==ca.PATH_CLOSE_PATH:
            if len(points)>2:
                polygons.append(np.asarray(points))
            points=[]
            continue
        x,y=coords
        p=((x-outline[2])*scale,(y-500)*scale)
        if op==ca.PATH_MOVE_TO:
            points=[p]
        elif op==ca.PATH_LINE_TO:
            a,b=points[-1]
            n=ceil(abs(p[0]-a)/3)
            points.extend((a+(p[0]-a)*i/n,b+(p[1]-b)*i/n) for i in range(1,n))
            points.append(p)
    return outline, polygons

def _engrave(r,polygons,d):
    c=r.ctx
    c.new_path()
    # Only the upper half of the die faces the camera. Collapse contours
    # beyond either silhouette to its tangent. Clipping preserves counters.
    for points in polygons:
        for x0 in (d-PITCH,d):
            x=points[:,0]+x0
            if max(x)<PITCH*.25 or min(x)>PITCH*.75:continue
            arc=np.clip(x/R,pi/2,pi*1.5)
            X=R*np.sin(arc)
            Y=(np.cos(arc)-1)*R*PROJ+points[:,1]
            c.move_to(X[0],Y[0])
            for u,v in zip(X[1:],Y[1:]):c.line_to(u,v)
            c.close_path()
    r.color(INK)
    c.fill()

def _line(r,pts,col,weight=2,fill=False):
    c=r.ctx
    c.new_path()
    c.move_to(*pts[0])
    for point in pts[1:]:c.line_to(*point)
    r.color(col)
    if fill:c.close_path();c.fill()
    else:c.set_line_width(weight);c.stroke()

def _disk(r,x,y,radius,fill,border=PAPER):
    if fill:r.circ(x,y,radius,fill)
    if border:r.circ(x,y,radius,border,2)

def _roller(r,top,d,polygons=None):
    c=r.ctx
    y=-R*PROJ if top else R*PROJ+THICK
    c.new_path()
    c.save()
    c.translate(0,y-DEPTH/2)
    c.scale(1,PROJ)
    c.arc(0,0,R,pi,tau)
    c.arc(0,DEPTH/PROJ,R,0,pi)
    c.close_path()
    c.restore()
    r.color(PAPER if top else BOX)
    c.fill_preserve()
    r.color(PAPER);c.set_line_width(2);c.stroke()
    if top:_engrave(r,polygons,d)
    c.save()
    c.translate(0,y+DEPTH/2)
    c.scale(1,PROJ)
    c.rotate((-1 if top else 1)*d/R)
    _disk(r,0,0,R,INK)
    _disk(r,0,0,R-14,None)
    _disk(r,0,0,68,BOX)
    _disk(r,0,0,40,INK)
    for i in range(6):
        _disk(r,114,0,12,BOX if i else HOT,PAPER if i else HOT)
        c.rotate(tau/6)
    r.rect(-8,-40,16,17,PAPER)
    c.new_path();c.arc(0,0,R-14,-.5,.5);r.color(HOT);c.set_line_width(9);c.stroke()
    c.restore()

def scene(r,t):
    """Render the 4-second travelling mill, t in local seconds."""
    c=r.ctx
    outline,polygons=_work(r)
    # One turn, a steady feed and an ease out toward a readable impression.
    # Both rolls and the guide wheels use this same travel in surface units.
    a=min(4,max(t,0))
    # The last second leaves the entire imprint on screen.
    progress=a/(2+2/3) if a<2 else 1-.25*((4-a)/2)**3
    travel=211+(progress-1)*PITCH
    d=travel%PITCH
    r.back(INK)
    c.save()
    c.scale(1080/HEIGHT,1080/HEIGHT)
    c.translate(CX,CY)
    c.set_line_join(ca.LINE_JOIN_MITER)
    _roller(r,False,d-193)
    for i in range(7):
        x=R+73+i*137
        c.save();c.translate(x,DEPTH/2+THICK+44*PROJ);c.scale(1,PROJ);c.rotate((travel-193)/44)
        _disk(r,0,0,44,BOX)
        _disk(r,0,0,14,INK)
        r.rect(-3,-44,6,13,PAPER)
        c.restore()
    r.rect(-CX-1,-DEPTH/2,WIDTH+2,DEPTH+THICK,HOT)
    r.rect(-CX-1,DEPTH/2,WIDTH+2,THICK,'000000',.35)
    _line(r,[(-CX-1,-DEPTH/2-12),(-56,-DEPTH/2-12),(0,-DEPTH/2+.5),(-CX-1,-DEPTH/2+.5)],HOT,fill=True)
    c.save()
    r.clip(0,-DEPTH/2,WIDTH-CX+1,DEPTH)
    for x in [d-PITCH,d]:
        if x+outline[1]*.08>0 and x<WIDTH-CX:
            r.draw(outline,x,0,80,INK,align=0)
    c.restore()
    _roller(r,True,d,polygons)
    for x in range(-CX+22,-R-13,25):
        _line(r,[(x,-20),(x+14,0),(x,20)],INK,5)
    # Original paired annotations. Give the engraving priority, then its mark.
    f=r.at(t,.02,.36,r.ramp)
    if f:
        _line(r,[(119,-201),(119+(WIDTH*.45-CX-119)*f,-201)],PAPER)
        _line(r,[(119,-201),(119+52*f,-201)],INK)
        _disk(r,119,-201,6*f,HOT,INK)
        r.txt('REVERSED CUT',WIDTH*.48-CX,-201,17,PAPER,470,100,align=0,tr=30,a=r.at(t,.10,.38),v=12)
    f=r.at(t,1.35,1.71,r.ramp)
    if f:
        callout=R+73+137*1.5
        bottom=DEPTH/2-8
        _line(r,[(callout,bottom),(callout,bottom+(221-bottom)*f),(callout+(WIDTH*.665-CX-callout)*f,bottom+(221-bottom)*f)],PAPER)
        _disk(r,callout,bottom,6*f,INK,None)
        r.txt('RAISED LETTERS',WIDTH*.69-CX,221,17,PAPER,470,100,align=0,tr=30,a=r.at(t,1.43,1.73),v=12)
    c.restore()
