"""Six GSUB substitutions in one unbroken take. Every line is re-shaped,
including kerning. Animate to the new positions without stretching any outline."""
from tools2 import *
from pathlib import Path
changes=[('I','cv09=1'),('W','cv04=1'),('L','cv10=2'),('A','cv01=2'),('Y','cv02=2'),('P','cv07=1')]
lines=['THE QUICK','BROWN FOX','JUMPS','OVER THE','LAZY DOG.']
times=[72,78,84,90,96,102]
size=123
def keypath(j):
 return ','.join(z[1] for z in changes[:j])
@lru_cache(256)
def origins(s,w,j):
 f=keypath(j)
 run=r.font[12].shape(s,{'wght':w,'wdth':100,'RNDS':50},r.faces.args_list(f))
 z=L(s,w,100,f=f)
 x=-z[1]/2-z[2];out=[]
 for ch,g in zip(s,run):
  out.append(x+g.dx)
  x+=g.adv
 return out
def scene(f):
 back(light)
 t=at(f,126,158,lambda x:x*x/(x*x+(1-x)*(1-x)))
 w=400+420*t
 j=sum(f>=n for n in times)
 for n,line in enumerate(lines):
  yy=540+(n-2)*172
  if not j or f>110:
   draw(L(line,w,100,f=keypath(j)+(',HSET=1' if t>0 else ''),hd=t*92),540,yy,size,ink)
   continue
  dur=f-times[j-1]
  anim=changes[j-1][0]
  a,b=[origins(line,400,k) for k in (j-1,j)]
  shift=at(dur,0,3,arcstep)
  for g,ch in enumerate(line):
   if ch==' ':continue
   q=L(ch,400,100,f=keypath(j));p=L(ch,400,100,f=keypath(j-1))
   cx=540+hi(a[g]+p[2]+p[1]/2,b[g]+q[2]+q[1]/2,shift)*size*.001
   on=(ch==anim)
   if on and dur<5:
    # The set width changes exactly once. Leave the orange for a few frames.
    tint=blend(hot,ink,at(dur,3,5))
    draw(p if dur<3 else q,cx,yy,size,tint)
   else: draw(q,cx,yy,size,ink)
def frame(f,n=2160):
 surf=make(scene,f,n)
 return Image.frombuffer('RGB',(n,n),surf.get_data(),'raw','BGRX',0,1).resize((1080,1080),Image.Resampling.LANCZOS)
if __name__=='__main__':
 for lab,f in zip('abc',[36,114,174]):
  frame(f).save('../frames/fox-'+lab+'.webp',lossless=True)
 if 'render' in sys.argv:
  proc=subprocess.Popen('ffmpeg -nostdin -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1080 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 3 -crf 13 -preset medium -pix_fmt yuv420p -g 24 fox.mp4'.split(),stdin=subprocess.PIPE)
  for f in range(192):
   if f==0 or 72<=f<=109 or 126<=f<=158:img=frame(f).tobytes()
   proc.stdin.write(img)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('video')
