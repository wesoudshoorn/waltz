"""Turbine. A single W opens into an escapement of its own strokes."""
from loom import *
base='141215'
lime='e3ff27'
rose='ff94e0'
hot='fe4c32'
def piece(s,t):
 g=s.g
 # A cocked spring, then one W printed at each step of a moving radial arm.
 spring=pulse(t,.035,.334)
 spread=at(t,.142,1.065,sm)
 gather=0
 open_=spread-gather
 hit1=pulse(t,.965,1.155)
 clicks=[1.305,1.55,1.802]
 def edge(k):return at(t,k-.144,k+.035,sm)
 beats=sum(edge(x) for x in clicks)
 shock=sum(pulse(t,x-.08,x+.13) for x in clicks)
 alt=at(t,1.066,1.365)
 zoom=at(t,1.77,2.58,sm)-.13*at(t,2.62,3.054,sm)
 spin=-.023*spring+(beats/12)+.25*at(t,.16,1.06,sm)+.75*at(t,1.913,3.45,sm)-.25*gather
 blink=at(t,1.79,2.32)-at(t,2.76,3.21)
 inverse=at(t,2.216,2.49)-at(t,2.818,3.016)
 s.bg(base)
 zoom2=at(t,2.936,3.83,sm5)
 focus=lerp(1+.035*hit1+.05*shock+.04*spring+2.48*zoom,775/42,zoom2)
 s.xf(540,540,focus,tau*spin)
 # Per-tooth angular offsets are deliberately asymmetrical during the fan.
 def ring(radius,height,n,rot,col,anim=0,style=''):
  if height<3 or (radius-height*.75)*focus>780:return
  for m in range(n):
   tilt=m/n
   u=tau*(tilt+rot)
   dh=at(t,1.818+.106*(m%2),2.534,sm)-at(t,2.688+.084*(m%2),3.05,sm)
   wt=mix(1000,210+475*(m%2),dh)
   wd=mix(80,100-15*(m%2),dh)
   h=height*(1 +(.12*dh if m%2 else -.12*dh))
   a=-.33*dh
   s.xf(0,0,1,u)
   blade=glyph('W',wt,wd,style)
   s.letter(blade,0,-radius,h,base,a,1,h*.05)
   s.letter(blade,0,-radius,h,col,a)
   s.pop()
 # A negative W inside staggered Ws.
 small=at(t,1.383,1.616)
 tiny=at(t,1.617,1.824)*(1-at(t,3.244,3.81))
 ring(584-21*alt,142*alt,24,-spin*.74,lime)
 ring(167-5*shock,110*small,9,-spin*1.8,rose)
 ring(62-5*shock,53*tiny,6,-spin*.5,lime)
 key=at(t,2.121,2.603)
 if key>.012:
  s.xf(0,0,1,-tau*spin)
  elastic=pulse(t,3.731,3.946)
  h=42*key*(1+.042*elastic)
  wt=940-765*pulse(t,2.86,3.813)+20*at(t,3.62,3.8)
  wd=92+8*at(t,3.26,3.763)
  s.letter(glyph('W',wt,wd),0,0,h,lime)
  s.pop()
 # Main blade fan.
 rad=355*open_
 h=lerp(775,175,open_)*(1-.06*spring+.055*hit1)
 turn=at(t,.21,1.064,sm)
 for i in (range(11,-1,-1) if focus<3.22 else []):
  if i:
   a=1 if open_>.001 else 0
   if a<=0: continue
  else:a=1
  ang=(i/12)*tau
  u=at(t,.16,1.056,sm)
  e=at(t,3.069,3.83,sm)
  lag=u-e
  length=rad
  rot=ang*lag
  wt=960-.5*shock*210+mix(-410,25,i%2)*alt
  wd=100-18*open_+13*blink
  tint1=tint(lime,rose,(i%2)*sm5(alt))
  s.xf(0,0,1,rot)
  blade=glyph('W',wt,wd)
  stroke=12+6*(1-open_)
  s.letter(blade,0,-length,h,base,-.36*blink,a,stroke)
  s.letter(blade,0,-length,h,tint1,-.36*blink,a)
  s.pop()
 s.pop()
if __name__=='__main__':
 if 'mp4' in sys.argv:render(piece,'turbine',120,samples=8,shutter=.39,noise=9)
 else:sheet(piece,[0,.23,.4,.51,.64,.81,.96,1.06,1.28,1.56,1.82,2.05,2.3,2.55,2.81,3.03,3.27,3.48,3.65,3.85],'turbine-preview',5)
