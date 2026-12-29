"""The stamp on the ticket opens into the actual four-facet W from study 21, and the sheet lands as the site mark."""
from screen import *
# Reuse the corrected 0.88 version, including its four UV islands and creases.
# Import in the working directory. The profile rasterizer is built on demand.
panel=module('fold_profile','storyboard/fold/fold.py',w_feature='cv04=1',wa_tuck=60)
# The card carries the site mark in one line and one ink. The block turns orange when the card lands.
one,two,block_at,two_at,mark_w=mark()
end_h=158
end_w=mark_w*end_h*.001
# The mark spans 985 of the card's 1047 pixels, a little above the middle to leave room for the line below.
card_h=985000/mark_w
rise=-12
def printed():
 factor=1.5
 width=round(panel.W*factor);height=round(panel.H*factor)
 tex=ca.ImageSurface(ca.FORMAT_A8,width,height)
 pen=ca.Context(tex)
 pen.translate(width/2,height/2)
 pen.scale(factor/panel.scale,factor/panel.scale)
 pen.set_source_rgb(1,1,1)
 k=card_h*.001;x=-mark_w*k/2
 for (path,w,a,top,bot),at in ((one,0),(two,two_at)):
  pen.save();pen.translate(x+at*k,rise);pen.scale(k,k);pen.translate(-a,-500)
  pen.append_path(path);pen.fill();pen.restore()
 pen.rectangle(x+block_at*k,rise-card_h/2,MARK_BLOCK*k,card_h);pen.fill()
 tex.flush()
 return np.frombuffer(tex.get_data(),np.uint8).copy().reshape(height,width)
panel.tex=printed()
# Compensate for the square study's virtual camera, not the aspect of the glyph.
cam_end=panel.camera*card_h/end_h
cam_start=1080*1000/820
def shot(t):
 # At rest the projected section is identical to the printed W.
 # The first beat leaves the face visible, even as the thickness appears.
 b=t-104.
 lead=ev(b,.02,1.69)
 lift=ev(b,.01,1.51)
 peel=ev(b,1.47,3.24)
 roll=lift*(1-ev(b,2.31,4.))
 lean=ev(b,.04,1.47)*(1-ev(b,2.27,4.))
 swing=ev(b,2.34,4.)
 fold=1-.19*peel-.81*ev(b,2.30,4.)
 pitch=pi/2-.401*lead-.24*peel-(pi/2-.641)*swing
 depth=lead*(1-ev(b,2.5,4.))
 # The lens comes closer for the physical fold, then pulls out for the mark.
 width=mix(cam_start,2480,lead)+166*sin(pi*lift)+250*peel
 width=mix(width,cam_end,swing)+192*sin(pi*swing)
 d=8650/(.00012+depth)
 return (fold,pitch,.405*lean,-.477*roll,width,d,(33+30*peel)*roll,(-11+45*peel)*roll)
def finishmark(t):
 back(light)
 k=end_h*.001;cy=540+rise*end_h/card_h
 blendout=ev(t,107.76,107.94)
 if blendout<1:
  f,pitch,yaw,roll,width,dist,dx,dy=shot(t)
  # Use a square overscan buffer around the moving solid. The sheet lands 1620 wide.
  view=1920
  n=round(view*r.scale*2)
  base=ca.ImageSurface(ca.FORMAT_RGB24,n,n)
  arr=np.frombuffer(base.get_data(),np.uint8)
  pts=panel.bend(f)
  panel.engine(arr.ctypes.data,n,pts.ctypes.data,len(pts),panel.idx,panel.tex.ctypes.data,panel.tex.shape[1],panel.tex.shape[0],pitch,yaw,roll,width*view/1080,dist,f,0.,panel.H,2)
  base.mark_dirty()
  c=r.ctx
  move(960+dx,540+dy,view/n,0,n/2,n/2)
  c.set_source_surface(base,0,0);c.get_source().set_filter(ca.FILTER_GOOD);c.get_source().set_extend(ca.EXTEND_PAD)
  c.paint()
  pop()
 if blendout>0:
  r.ctx.push_group()
  back(light)
  brand(960-end_w/2,cy,end_h,ink,1,0,ink)
  r.ctx.pop_group_to_source();r.ctx.paint_with_alpha(blendout)
 a=ev(t,107.77,108.22)
 if a:
  # A registration wipe turns the block orange as the mark lands.
  rect(960-end_w/2+block_at*k,cy-end_h/2,MARK_BLOCK*k*a,end_h,hot)
  text('OLD STEEL',960-end_w/2,cy+end_h/2+72,40,ink,600,98,a,0,8)
  text('NEW TYPE',960+end_w/2,cy+end_h/2+72,40,ink,600,98,a,1,8)
if __name__=='__main__':
 preview(finishmark,[104+i*.25 for i in range(16)]+[108,108.25,108.5,111],416,4,'turn.jpg')
