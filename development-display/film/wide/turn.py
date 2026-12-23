"""The stamp on the ticket opens into the actual four-facet W from study 21."""
from screen import *
# Reuse the corrected 0.88 version, including its four UV islands and creases.
# Import in the working directory. The profile rasterizer is built on demand.
panel=module('fold_profile','storyboard/fold/fold.py',w_feature='cv04=1',wa_tuck=60)
end_h=302
end_w=panel.letters[0][1]*end_h*.001
# Compensate for the square study's virtual camera, not the aspect of the glyph.
cam_end=panel.camera*panel.Wheight/end_h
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
 blendout=ev(t,107.76,107.94)
 if blendout<1:
  f,pitch,yaw,roll,width,dist,dx,dy=shot(t)
  # Use a square overscan buffer just around the moving solid.
  view=1424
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
  for run,cy in zip(panel.letters,panel.rows):
   draw(run,960-end_w*.5,540+(cy-540)*end_h/panel.Wheight,end_h,ink,align=0)
  r.ctx.pop_group_to_source();r.ctx.paint_with_alpha(blendout)
 a=ev(t,107.77,108.22)
 if a:
  gap=(panel.letters[0][1]-panel.letters[1][1])*end_h*.001
  edge=gap*.83*a
  baseline=540+(panel.rows[1]-540)*end_h/panel.Wheight+end_h/2
  setlogo(960+end_w/2-edge/2,baseline-edge/2,edge,1,ink)
  text('OLD STEEL',960-end_w/2,baseline+83,43,ink,600,98,a,0,8)
  text('NEW TYPE',960+end_w/2,baseline+83,43,ink,600,98,a,1,8)
if __name__=='__main__':
 preview(finishmark,[104+i*.25 for i in range(16)]+[108,108.25,108.5,111],416,4,'turn.jpg')
