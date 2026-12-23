from press import *
ink='14151B'
cream='F5F3E9'
hot='F73134'
cool='1061EE'
def register(t):
 c=r.ctx
 back(cream)
 # revolve the thirteen optical proofs like the blades of a lens
 release=at(t,.07,.76,eased)
 fan=at(t,.44,1.19,eased)
 roll=at(t,1.10,2.24,eased)
 hold=at(t,2.79,2.95)*(1-at(t,3.36,3.62))
 a=at(t,0,1.6,slide)*.27 + roll*1.87 + at(t,2.11,2.8)*(.01-2.14)
 h=747
 shift=254*release
 # use the common type scale, cap line and baseline of each font
 c.set_operator(ca.OPERATOR_MULTIPLY)
 for i in range(13):
  j=i-6;p=j/6
  # positions move from a line, into a fan, around a circle and back to a line
  u=at(t,1.94+.024*i,2.58+.017*i,eased)
  b=fan*(1-u)
  angle=a*(1-u)+p*(tau*6/13*b+.08*release*(1-fan)*(1-u))
  flyout=sin(roll*pi)**1.1
  radius=308*b-150*flyout
  dx=radius*sin(angle)+shift*p*(1-fan)*(1-u)
  dy=-radius*cos(angle)+70*p*(1-fan)*release*(1-u)
  # unfold in a cascade
  kh=mix(h,272,b)
  x=540+dx
  y=540+dy
  shade=hot if i<6 else cool if i>6 else ink
  # open a gliding aperture through the rose
  pulse=1+2*flyout**2.5
  x=540+(x-540)*pulse
  y=540+(y-540)*pulse
  kh*=pulse
  if t>=2.8:kh*=1+.028*sin((t-2.8)*28)*exp(-15*(t-2.8))
  glyph=F('K',710,v=i)
  # 2 key shapes fill with ink in the rosette
  width=3.85-1*b
  c.save()
  if i!=12 and hold>0:clip(0,1080*hold,1080,1080)
  if i==12: shade=blend(shade,ink,hold)
  m=sin(pi*at(t,3.39,4.16,eased))
  c.translate(540,540);c.rotate(-.785*m);c.scale(1+m*1.3,1+m*1.3);c.translate(-540+81*m+124*m*p,-540)
  if i in (0,6,12):
   draw(glyph,x,y,kh,shade,alpha=1-.98*flyout**3,angle=angle)
   if flyout>0:draw(glyph,x,y,kh,shade,sw=width*pulse,alpha=flyout**3,angle=angle)
  else:
   draw(glyph,x,y,kh,shade,alpha=b*.99*(1-flyout**2),angle=angle)
   draw(glyph,x,y,kh,shade,sw=width*pulse,alpha=1-b*.95*(1-flyout**2),angle=angle)
  c.restore()
 c.set_operator(ca.OPERATOR_OVER)
if __name__=='__main__':
 if 'render' in sys.argv: render(register,'register',126,lambda t:(5,.39),grain=5)
 else:proof(register,[.01,.25,.36,.50,.60,.67,.75,.83,.95,1.13,1.22,1.33,1.51,1.66,1.74,1.87,2.01,2.25,2.44,2.59,2.69,3.2,3.58,3.67,3.8],'reg')
