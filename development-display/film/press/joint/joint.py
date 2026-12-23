from tools2 import *
ref=L('K',790)
def scene(t):
 f=t*30
 back(ink)
 first=at(f,6,15)*(1-at(f,34,45))
 view=at(f,33,60,gain)*(1-at(f,91,110,gain))
 a=at(f,111,121,gain)*(1-at(f,131,143,gain))
 # Push the camera all the way into a true cubic at the crook of the K.
 slide=at(f,57,84,arcstep)
 w=790-405*at(f,34,61,gain)+565*slide-160*at(f,91,109,gain)
 k=L('K',w)
 coords=list(k[0])
 pts=[coords[30][1][-2:],coords[31][1][:2],coords[31][1][2:4],coords[31][1][4:]]
 x0,y0=pts[0];x3,y3=pts[-1]
 cx=(x0+x3)*.5-k[2]
 cy=(y0+y3)*.5
 H=zoom(917,14600,view)
 word=L('KRÓL.',790,tr=-16)
 H=zoom(H,972000/word[1],a)
 orig=hi(540-k[1]*H/2000,540-(cx-.55*(slide-.5)*34)*H/1000,view)
 orig-=a*(word[1]-k[1])*H/2000
 Y=540+(500-cy)*H*.001*view
 shade=blend(blend(light,'292a27',first),hot,at(f,36,52)*(1-at(f,88,108)))
 draw(k,orig,Y,H,shade,0,1,0)
 if a>.001:
  rem=L('RÓL.',790,tr=-16)
  draw(rem,orig+(word[1]-rem[1])*H*.001+(1-a)*1200,Y,H,light,0,1,0)
 # Earlier silhouettes enter as registration layers, never replacing the current K.
 for j,(ix,start) in enumerate([(1,9),(4,20),(11,27)]):
  u=at(f,start,start+5,punch);v=at(f,33+j*3,41+j*3)
  if u>0 and v<1:
   z=r.L('K',790,100,v=ix)
   draw(z,orig-520*(1-u),Y,H,light if ix!=4 else hot,3.4,u*(1-v),0)
   text(['0.60','0.80','0.86'][j],47,99+j*52,32,hot if ix==4 else light,540,100,u*(1-v),0)
 if first+view>0:
  draw(k,orig,Y,H,light,3.6,max(first,view),0)
 text('0.88',1030,99,32,light,550,100,first,1)
 if view>.1:
  def pt(vec):return (orig+(vec[0]-k[2])*H*.001,Y+(vec[1]-500)*H*.001)
  A,B,C,D=[pt(v) for v in pts]
  u=at(f,43,56,punch)*(1-at(f,92,101))
  if u>0:
   group(u)
   for ii,(P,Q) in enumerate([(A,B),(D,C)]):
    x,y=P
    xx,yy=Q
    line((0,y),(1080,y),1.9,light,.8,(15,14))
    line((x,0),(x,1080),1.9,light,.8,(15,14))
    v=at(f,47+5*ii,60+5*ii,punch)
    X=x+(xx-x)*v;T=y+(yy-y)*v
    line(P,(X,T),4,ink)
    dot(X,T,31*v,ink)
    dot(X,T,22*v,light)
    square(x,y,36,light)
   endgroup(u)
  if view>.82:
   # A single readout stays anchored as the live weight closes the incision.
   A1=at(f,49,57)*(1-at(f,87,96))
   text(str(round(w)),54,82,50,ink,720,100,A1,0)
   text('WGHT',54,150,30,ink,620,100,A1,0)
if __name__=='__main__':output(scene,'joint',4.8,3,6,.45)
