"""Run in the prepared render folder with its normal PYTHONPATH."""
import cairo as ca
import numpy as np
from opening import r, Q, cap, die, roll, rollers, profile

def area(p):
 x,y=np.asarray(p).T
 return .5*np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))

# Signed area confirms the subdivision preserved each straight edge, curve,
# and counter in its original orientation prior to the cylinder projection.
c=ca.Context(ca.RecordingSurface(ca.CONTENT_ALPHA,None))
c.set_tolerance(.15)
c.append_path(Q[0])
areas=[]
for kind,pt in c.copy_path_flat():
 if kind==ca.PATH_MOVE_TO: pts=[]
 if kind==ca.PATH_CLOSE_PATH:
  areas.append(area(pts)*(cap*.001)**2)
 else: pts.append(pt)
assert len(areas)==len(die)==20
for contour,a in zip(die,areas):
 assert np.allclose(contour[0],contour[-1])
 assert np.max(np.abs(np.diff(contour[:,0])))<=1.600001
 assert abs(area(contour)-a)<.0001

def surface():
 r.canvas.flush()
 return np.frombuffer(r.canvas.get_data(),dtype=np.uint8).reshape(1080,1920,4).copy()

def projection(phase):
 r.init(1920)
 r.ctx.translate(960,800);r.ctx.scale(3,3)
 roll._engrave(r,die,phase)
 return surface()
assert np.array_equal(projection(0),projection(roll.PITCH))

# The ink on the strip must line up with the beam in the next shot.
def strip(draw):
 r.init(1920);draw(24.75)
 return surface()[360:690,90:-90]
delta=np.abs(strip(rollers).astype(float)-strip(profile))
assert np.mean(delta)<.02,np.mean(delta)
print('All 20 contours preserved. Wrap exact. Mean channel delta at handover',round(float(np.mean(delta)),5))
