from screen import *
import time
from concurrent.futures import ProcessPoolExecutor
FPS=50
def picture(beat):
 if beat<32:
  from opening import story
  story(beat)
 elif beat<80:
  from specimen import demo
  demo(beat)
 else:
  from editions import finish
  finish(beat)
def frame(b,n):
 r.init(n);r.ctx.set_tolerance(.075);r.ctx.set_line_join(ca.LINE_JOIN_ROUND)
 picture(max(b,0))
 r.canvas.flush();return r.canvas
def shoot(args):
 start,end,n=args
 dest=f'picture/{start:03}.mp4'
 h=n*9//16
 cmd=f'ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt bgr0 -s {n}x{h} -r 50 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset ultrafast -threads 1 -crf 11 -pix_fmt yuv420p -g 48 {dest}'
 proc=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 for i in range(start*24,end*24):
  b=i/24
  # Integrate the moving outlines over a short shutter interval.
  samples=3
  if b<1 or 3<=b<4 or 6.58<b<9.7 or 45.9<b<49 or 54<b<57 or 78.2<b<96.1 or 100<b<107.83:samples=5
  # The slider handle crosses a standing scale: fewer samples show as separate bars.
  if 33<b<47.1 or 69<b<70.7:samples=8
  if any(a<b<c for a,c in [(2,3),(4.8,6.5),(9.6,11.9),(28.5,29),(50.5,53.3),(64.12,65),(108.25,112)]):samples=1
  for j in range(samples):
   v=frame(max(floor(b),b+.47*((j+.5)/samples-.5)/24),n)
   if not j:s=v;ctx=ca.Context(s)
   else:ctx.set_source_surface(v);ctx.paint_with_alpha(1/(j+1))
  s.flush()
  proc.stdin.write(s.get_data())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(start)
 return dest
if __name__=='__main__':
 a,z=map(int,sys.argv[1:3]);os.makedirs('picture',exist_ok=True)
 # Build the 3D profile rasterizer once before workers begin.
 if z>104:import turn
 jobs=[(b,b+4,1920) for b in range(a,z,4)]
 tm=time.time()
 with ProcessPoolExecutor(5) as pool:
  for b in pool.map(shoot,jobs):print(b,round(time.time()-tm,1),flush=True)
