from press import *
ink='191820'
cream='F4F3E5'
hot='FE3526'
cool='0A4CFA'
def leg(t,b,d=.3):
 return at(t,b,b+d,eased)
def gate(t,a,b,d=.25):
 return leg(t,a,d)-leg(t,b,d)
def proof_lock(t):
 # Red proofs are the first four cuts, capped by a solid Huta K.
 # Blue proofs from .80 to .85. Black .86 and .88 widened and re-cut.
 c=r.ctx
 back(cream)
 # Camera floats over the arm, the joint and the leg.
 up=leg(t,.59,.47);mid=leg(t,1.21,.326);foot=leg(t,1.746,.336);backout=leg(t,2.31,.45)
 cy=500-392*up+396*mid+389*foot-393*backout
 cx=321+197*up-342*mid+350*foot-205*backout
 m=sin(pi*at(t,3.38,4.17,eased))
 z=exp(log(3.83)*up+log(.88)*mid-log(.98)*foot-log(3.83*.88/.98)*backout)
 z*=1+.04*sin((t-1.05)*9)*(up-backout)+1.73*m
 cy-=40*m
 cx-=106*m
 a=-.18*up+.23*mid+.25*foot-.30*backout-.7*m
 c.set_operator(ca.OPERATOR_OVER)
 h=820*(1+.028*sin(max(0,t-2.8)*28)*exp(-15*max(0,t-2.8)))
 place(540,540,h*z/1000,a)
 c.translate(-cx,-cy)
 for n in range(26):
  i=n%13
  if n<13 and i not in [0,4,12]:continue
  p=i/12
  stage=0 if i<4 else 1 if i<11 else 2
  col=(hot,cool,ink)[stage]
  q=F('K',710,v=i)
  # Actual left edge of the stem is at zero on every plate
  ins=leg(t,.045*i,.44)
  out=leg(t,3.58+.016*i,.38)
  if i==0:ins=1;out=0
  phase=gate(t,.08+.014*i,.59+.014*i,.34)
  x=0
  y=500+(1-ins)*(-1700 if i%2 else 1700)+out*(1800 if i%2 else -1800)
  angle=(-.21+.42*p)*phase+.045*m*(p-.5)
  c.save()
  lock=leg(t,2.38+.018*i,.29)
  if i!=12 and lock:
   if i==0:lock*=1-leg(t,3.36,.28)
   clip(-1000,1200*lock-80,3000,2400)
  sw=3.35/z**.57
  if n<13:
   vision=gate(t,.66+.462*stage,1.18+.474*stage,.24)
   strength=.02+.98*vision
   if i==0:strength+=.98*(1-leg(t,.42,.27)+leg(t,3.37,.32))
   if i==12:strength+=.98*leg(t,2.08,.22)
   draw(q,x,y,1000,col,alpha=strength,align=0,angle=angle)

  else:
   opacity=.96
   if i==12:opacity*=1-leg(t,2.58,.22)
   if i==0:opacity*=gate(t,.05,3.59,.18)
   draw(q,x,y,1000,col,sw=sw*1.3,angle=angle,alpha=opacity,align=0)
  pop()
 # Punch the three build numbers directly into their corresponding ink.
 for txt,x,y,a,progress in [
   ('5.1',414,58,-.809,gate(t,.79,1.18,.16)),
   ('0.80',128,416,-.69,gate(t,1.38,1.69,.13)),
   ('0.88',578,877,.86,gate(t,1.93,2.30,.13))]:
  if progress: draw(F(txt,710),x,y,25,cream,alpha=progress,angle=a)
 pop()
 c.set_operator(ca.OPERATOR_OVER)
if __name__=='__main__':
 if 'render' in sys.argv: render(proof_lock,'register-lock',126,lambda t:(4,.37),grain=5)
 else:proof(proof_lock,[0,.21,.39,.54,.65,.79,.96,1.1,1.24,1.33,1.43,1.55,1.7,1.83,1.90,2.07,2.21,2.37,2.51,2.66,2.8,3.24,3.57,3.7,3.8,3.89,3.96,4,4.07,4.17],'lock')
