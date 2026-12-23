"""One finish-roll turn at 125 BPM. The eight beats include a slow reading phase."""
from print import *
import subprocess,sys
NAME='Waltz-Work-NP28'
def phase(frame):
 # Travel in unrolled units. One circumference = 8 quarter notes.
 # Hold the inscription at a crawl, settle on an open die, then accelerate
 # through the unmarked part of the roll. Velocity is periodic at f = 192.
 pitch=mill.PITCH
 ft=frame%192
 keys=[(0,200,.24),(20,207,.54),(47,355,2.8),(57,368,.9),
       (78,570,16),(99,935,14),(125,1164,6.6),(147,1274,2.5),
       (168,pitch+192,.42),(192,pitch+200,.24)]
 for (a,x,dx),(b,y,dy) in zip(keys,keys[1:]):
  if ft<=b:
   t=(ft-a)/(b-a)
   return x+(y-x)*sm(t)+(b-a)*t*(1-t)*((1-t)*dx-t*dy)
def picture(f,scale=1):
 surf=ca.ImageSurface(ca.FORMAT_RGB24,int(W*scale),int(H*scale))
 r.ctx=ca.Context(surf);r.ctx.scale(scale,scale)
 work(phase(f))
 surf.flush()
 return surf
def review():
 mini=Image.new('RGB',(3*480,4*270))
 for i,f in enumerate([0,20,35,48,62,72,84,97,112,134,150,168]):
  s=picture(f,.5)
  im=Image.frombuffer("RGB",(960,540),s.get_data(),"raw","BGRX",0,1)
  mini.paste(im.resize((480,270),Image.Resampling.LANCZOS),((i%3)*480,(i//3)*270))
 mini.save(OUT/'grid.jpg',quality=93,subsampling=0)
def loop():
 cmd='ffmpeg -v error -y -f rawvideo -r 50 -s 2880x1620 -pix_fmt bgr0 -i - -filter_threads 1 -vf scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv -c:v libx264 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset fast -crf 13 -threads 2 -pix_fmt yuv420p -g 96 -movflags +faststart'
 p=subprocess.Popen(cmd.split()+[str(OUT/(NAME+'.mp4'))],stdin=subprocess.PIPE)
 for f in range(192):
  samples=3 if f<22 or f>=150 else 5
  for j in range(samples):
   img=picture(f+((j+.5)/samples-.5)*.46,1.5)
   if j==0:a=img;ctx=ca.Context(a)
   else:
    ctx.set_source_surface(img);ctx.paint_with_alpha(1/(j+1))
  a.flush()
  p.stdin.write(a.get_data())
 p.stdin.close()
 if p.wait():raise RuntimeError('encoder')
if __name__=='__main__':
 if 'review' in sys.argv:review()
 else:loop()
