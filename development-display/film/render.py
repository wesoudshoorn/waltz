import reel as r
from reel import *
def render(start,end,W=1920,samples=3):
 pid=None;f=None;T=time.time()
 vid=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr0 -s:v {W}x{W*9//16} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 3 -pix_fmt yuv420p -crf 14 -preset veryfast -g 60 -sc_threshold 0 -movflags +faststart sc{start:02}.mp4'.split(),stdin=subprocess.PIPE)
 if start==0:
  pid=subprocess.Popen("ffmpeg -loglevel error -i metal/metal.mp4 -vcodec rawvideo -pix_fmt bgr0 -f rawvideo -".split(),stdout=subprocess.PIPE)
 for k in range(start*fps,end*fps):
  t=k/fps
  if t<4:
   r.metalframe=bytearray(pid.stdout.read(1920*1080*4))
   if len(r.metalframe)!=1920*1080*4: raise RuntimeError("Truncated steel clip")
  if k==120:r.metalframe=None
  n=samples if (10.4<t<14 or 16<=t<24 or 28<=t<34 or 36<=t<39.75 or 40.22<t<41 or 42.22<t<43 or 44.2<t<45.38) else 1
  if n==1:data=frame(t,W)
  else:
   # Short shutter angle keeps hairlines legible in tracking sequences.
   init(W);compose(t);im=r.canvas
   dst=ca.Context(im)
   for j in range(1,n):
    init(W);compose(t+.46*j/(n-1)/fps)
    dst.set_source_surface(r.canvas,0,0);dst.paint_with_alpha(1/(j+1))
   im.flush();data=np.frombuffer(im.get_data(),dtype=np.uint8)
   raw.grain(data.ctypes.data,W,im.get_height(),k*13252+2026,11)
  vid.stdin.write(data)
  if k%60==0:print(start,'at',t,'sec. elapsed',round(time.time()-T,2),flush=True)
 vid.stdin.close()
 if vid.wait()!=0:sys.exit(1)
 if pid and pid.wait()!=0:sys.exit(1)
 print('done',start,'elapsed',time.time()-T,flush=True)
render(*map(int,sys.argv[1:]))
