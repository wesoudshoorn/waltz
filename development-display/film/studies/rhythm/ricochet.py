"""Ricochet. A full stop escapes a zero and dances on the numerals."""
from loom import *
bg='f8f3dd'
red='ff3e0a'
plum='103bf0'
cool='9561d3'
def beat(t,a):
 u=t-a
 return 0 if u<0 else min(1,exp(-u*11)*sin(19*u)*2)
keys=[(.0,540,540,0),(.34,540,849,0),(.82,884,443,233),(1.40,196,443,358),(1.98,540,243,245),(2.3,540,485,104),(2.68,540,758,98),(3.18,196,443,234),(3.64,884,443,342),(3.95,540,849,61),(4.37,540,540,75)]
def pos(t):
 if t>=4.37 or t<0:return (540,540)
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:
   u=clamp((t-a[0])/(b[0]-a[0]))
   x=mix(a[1],b[1],u)
   y=mix(a[2],b[2],u)-4*u*(1-u)*b[3]
   if a[0]==0:y=mix(a[2],b[2],u*u)
   return x,y
def piece(s,t):
 s.bg(bg)
 body=glyph('.',810)
 # Between impacts the full stop alternately crosses in front of and behind
 # the type. Its afterimages follow the full stop to preserve the red core.
 def trail(front):
  for j in range(5,-1,-1):
   past=t-.026*j
   if past<0:continue
   behind=(.39<t<.759 or 2.007<t<2.31 or 3.686<t<3.95)
   if front==behind:continue
   x,y=pos(past)
   s.letter(body,x,y,95-7*j,palette[j])
 trail(False)
 fall=beat(t,.34)
 land=beat(t,3.95)
 begin=at(t,.36,.994,sm)
 end=at(t,3.33,3.939,sm)
 zH=758*(1-.062*(land+fall))*(1-.72*(begin-end))
 zY=540+58*(land+fall)+795*(begin-end)
 z=glyph('0',146+140*(land+fall),100+22*(land+fall))
 s.letter(z,540,zY,zH,plum)
 # Two inverted partners switch roles on opposite sides of a tumbling figure eight.
 for i,arrival in enumerate([1.40,.82]):
  p=at(t,arrival-.471,arrival,sm5)
  q=at(t,3.18+.46*i+.039,3.18+.46*i+.361,sm5)
  if p<=0 or q>=1:continue
  flip=(-1)**i
  hit=beat(t,arrival)+beat(t,3.18+.46*i)
  r=(-1+p+q)*-flip*.72
  twirl=at(t,1.971,2.695,sm5)
  rot=pi*twirl*flip+hit*flip*.126
  x=(196 if not i else 884)+flip*244*(-1+p-q)
  shift=at(t,1.462-.23*i,1.831)-at(t,2.703+.11*i,3.14+.15*i)
  y=711-155*shift+hit*35-278*math.sin(twirl*pi)+678*(1-p+q)
  h=445-50*hit+90*shift-205*math.sin(twirl*pi)
  g=glyph('6' if not i else '9',162+157*hit,100+16*hit)
  s.letter(g,x,y,h,plum,r+rot)
 # A figure eight drops from the rafters and catches the escapee.
 in8=at(t,1.123,1.834,sm5)
 out8=at(t,2.762,3.508,sm5)
 if in8>0:
  hit=beat(t,1.98)+beat(t,2.3)+beat(t,2.68)
  ht=535-33*hit-162*(1-in8+out8)
  y=557+20*hit-(1-in8)*1026-1015*out8
  a=(1-in8-out8)*(-.085)
  n=glyph('8',146+150*hit,97+9*hit)
  s.letter(n,540,y,ht,plum,a)
 trail(True)
palette=[tint(red,bg,.87*i/5) for i in range(6)]
if __name__=='__main__':
 if 'mp4' in sys.argv:render(piece,'ricochet',144,samples=6,shutter=.31,noise=6)
 else:sheet(piece,[0,.34,.49,.63,.82,1.05,1.18,1.4,1.61,1.84,1.98,2.18,2.3,2.48,2.68,2.81,3.05,3.18,3.34,3.53,3.64,3.75,3.95,4.15,4.37],'ricochet-preview',5,236)
