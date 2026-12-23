"""Frame renderer, variable shutter intervals and exposure sampling at 30 fps."""
import sys, os, time, subprocess
import numpy as np
import reel as r
import strike
def render(start,end,width=1920,steps=4):
 tic=time.monotonic()
 h=round(width*9/16)
 frames=start*30
 if not start:
  macro=subprocess.Popen(['ffmpeg','-loglevel','error','-i','macro.mp4','-vf',f'scale={width}:{h}','-vcodec','rawvideo','-f','rawvideo','-pix_fmt','bgr0','-'],stdout=subprocess.PIPE)
 opts=f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr0 -s:v {width}x{h} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -pix_fmt yuv420p -crf 12 -preset veryfast -g 60 -movflags +faststart strike{start:02d}.mp4'
 out=subprocess.Popen(opts.split(),stdin=subprocess.PIPE)
 for k in range(frames,end*30):
  t=k/30
  if k<75:
   data=bytearray(macro.stdout.read(width*h*4))
   assert len(data)==width*h*4
   r.init(width)
   r.canvas=r.ca.ImageSurface.create_for_data(data,r.ca.FORMAT_RGB24,width,h)
   r.ctx=r.ca.Context(r.canvas);r.ctx.scale(width/1920,width/1920)
   strike.timeline(t)
   im=r.canvas
  else:
   # Use short shutter for type impacts and slightly longer for whip moves.
   shutter=.48 if 2.57<t<3.24 or 3.78<t<4.51 or 5.7<t<7.91 or 11.55<t<12.46 or 23.5<t<24 or 25.45<t<26 or 27.4<t<28 or 31.5<t<32.38 else .29
   n=steps if shutter>.4 else min(steps,3)
   for j in range(n):
    r.init(width)
    strike.timeline(t+shutter/30*j/max(1,n-1))
    if not j:
     im=r.canvas
     dst=r.ca.Context(im)
    else:
     dst.set_source_surface(r.canvas,0,0)
     dst.paint_with_alpha(1/(j+1))
  im.flush()
  plane=np.frombuffer(im.get_data(),dtype=np.uint8)
  r.raw.grain(plane.ctypes.data,width,h,k*13252+2026,10)
  out.stdin.write(plane)
  if k%60==0:print(start,round(t,1),round(time.monotonic()-tic,1),flush=True)
 if not start and macro.wait():raise RuntimeError('plate decode failed')
 out.stdin.close()
 if out.wait():raise RuntimeError('encode failed')
 print('finished',start,round(time.monotonic()-tic,1),flush=True)
if __name__=='__main__':render(*map(int,sys.argv[1:]))
