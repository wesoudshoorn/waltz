"""Large 1:1 key art for the storyboard. Run alongside fox.py.
All optical sizes are expressed in terms of the 1,000-unit cap height.
"""
from tools2 import *
import timeline.timeline as archive
import joint.joint as joint
import curve.curve as curve
import stomp.stomp as stomp
from pathlib import Path
def fit(txt,x,y,span,col=light,w=800,d=100,tr=-15,**kw):
 q=L(txt,w,d,tr=tr,**kw)
 draw(q,x,y,span*1000/q[1],col)
def opening(i):
 back(ink)
 if not i:
  # Extreme close-up. The crossbar will come back after the research.
  archive.stamp('np28',235,600,1560)
  return
 if i==1:
  archive.stamp('np28',540,540,774)
  return
 src,u,v,h,_=archive.plate('np28')
 crop(0,392,1080,263)
 sourcepic(src,540,517,1080/2048,1024,503)
 pop()
 fit('I FOUND',540,132,720,light,360,98,5)
 fit('A TYPEFACE',540,298,922,light,912,96,-15)
 fit('IN MY',540,763,476,light,360,98,5)
 fit('LIVING ROOM.',540,932,910,light,883,92,-15)
def search(i):
 back(ink)
 y=508
 key=['ref06a','rail36','rail37'][i]
 q=L(['1934','1936','1937'][i],774,93,tr=-12)
 draw(q,540,311,302,light)
 crop(143,578,794,332)
 archive.stamp(key,540,744,266)
 draw(L('A',[280,225,300][i],100,f='ss11=1'),540,744,266,hot,4)
 pop()
 for k in range(9):
  x=151+k*97.25
  if k%4==0 and k==i*4:rect(x-8,y-28,16,66,hot)
  else:rect(x-2,y-11,4,32,light,.6)
def alpha(i):
 back(ink)
 if i==0:
  archive.stamp('np28',540,540,751)
  draw(L('A',550,100,f='ss11=1'),540,540,751,hot,6)
 elif i==1:
  draw(L('A',550,100,f='ss11=1'),540,540,751,light)
 else:
  # 26 capitals distributed over 4 rows without tracking tricks
  for j,s in enumerate(['ABCDEFG','HIJKLMN','OPQRSTU','VWXYZ']):
   for k,ch in enumerate(s):
    q=L(ch,540,100,f='ss11=1' if ch=='A' else '')
    draw(q,540+(k-.5*(len(s)-1))*(149 if j==3 else 134),540+(j-1.5)*203,145,hot if ch=='A' else light)
def studyK(i):
 joint.scene([32,76,124][i]/30)
def studyO(i):
 if i==0:
  back(ink)
  draw(curve.form(0),540,540,765,light,4)
 elif i==1:
  curve.scene(68/30)
 else:
  back(ink)
  draw(curve.form(60),540,540,765,light)
def width(i):
 back(light)
 d=[80,100,125][i]
 # Let the type sit on a much smaller block of paper than study 18.
 for ix,w in enumerate([195,530,920]):
  q=L('WIDE',w,d,tr=-19)
  draw(q,540,220+ix*253,225,ink)
 for k in range(10):
  x=190+k*700/9
  rect(x-1.8,942,3.6,40,ink)
 rect(190+700*(d-80)/45-9,923,18,78,hot)
 text(str(d)+'%',540,1041,30,ink,600)
def keypress(i):
 back(ink)
 if i==0:
  # A push straight through the same word in the sentence
  back(light)
  for j,txt in enumerate(['THE QUICK','BROWN FOX','JUMPS']):
   draw(L(txt,820,100,f='cv09=1,cv04=1,cv10=2,cv01=2,cv02=2,cv07=1,HSET=1',hd=92),878,540+(j-1)*697,506,ink)
 elif i==1:
  key=362;rows=['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']
  for j,s in enumerate(rows):
   for k,ch in enumerate(s):
    x=540+(k-1)*key+key*[0,.26,.76][j];y=317+j*key
    if x<-202 or x>1280:continue
    move(x,y,.306)
    active=(ch=='W')
    stomp.key(0,0,hot if active else light,hot if active else None,21 if active else 60)
    draw(L(ch,940),0,0,605,ink if active else light)
    pop()
 else:
  # Exactly the same metric position as the first frame of the loop.
  for j,txt in enumerate(['WALTZ','WORK']):
   draw(L(txt,940,100,tr=-12),50.4,402+276*j,256,light,align=0)
def render(scene,i,stem):
 n=2160
 surf=make(scene,i,n)
 im=Image.frombuffer('RGB',(n,n),surf.get_data(),'raw','BGRX',0,1).resize((1080,1080),Image.Resampling.LANCZOS)
 if stem in ('opening','date') or (stem=='alpha' and i==0):
  im.save('../frames/'+stem+'-'+'abc'[i]+'.webp',quality=94)
 else:
  im.save('../frames/'+stem+'-'+'abc'[i]+'.webp',lossless=True)
if __name__=='__main__':
 for stem,scene in [('opening',opening),('date',search),('alpha',alpha),('joint',studyK),('curve',studyO),('width',width),('key',keypress)]:
  if len(sys.argv)>1 and stem not in sys.argv[1:]:continue
  for i in range(3):render(scene,i,stem)
