"""Render a time range of the second edit. No browser capture or external fonts."""
import os,sys,time,subprocess,math
import beam
from beam import ca,np,r,Path,Image,ImageFilter
def shutter(t):
 # Keep slide changes, type selections and half-second ticks crisp.
 return any(a <= t < b for a,b in [(1.87,3.26),(9.07,9.95),(10.75,11.39),(12.66,13),(16,16.7),(18.07,18.5),(28,31.03),(32,32.48),(33.67,34.7),(35,35.87),(36.5,37.37),(38,38.86),(39.5,40),(42,42.84),(44,44.73)])
def focus(t):
 # Rack the lens only during the fast pullbacks. All holds land in sharp focus.
 return max([0]+[power*math.sin(math.pi*(t-a)/(b-a))**2 for a,b,power in [(2.2,2.84,4),(9.22,9.75,3.5),(12.7,13,6),(16,16.37,4),(18.09,18.45,4),(33.7,34.41,3.5),(35.16,35.77,4.5),(36.6,37.2,3.5),(38.15,38.68,3.5)] if a<t<b])
def shoot(frame,width=1920,samples=3):
 t=frame/30
 r.init(width);beam.compose(t)
 im=r.canvas
 if shutter(t):
  dst=ca.Context(im)
  for j in range(1,samples):
   r.init(width);beam.compose(t+.49*j/(samples-1)/30)
   dst.set_source_surface(r.canvas,0,0);dst.paint_with_alpha(1/(j+1))
 im.flush()
 h=im.get_height()
 data=np.frombuffer(im.get_data(),dtype=np.uint8)
 f=focus(t)*width/1920
 if f>.36:
  img=Image.frombuffer('RGB',(width,h),im.get_data(),'raw','BGRX',0,1)
  data=np.frombuffer(bytearray(img.filter(ImageFilter.GaussianBlur(f)).tobytes('raw','BGRX')),dtype=np.uint8)
 r.raw.grain(data.ctypes.data,width,h,frame*13252+2026,6)
 return data
def main(start,end,width=1920):
 stamp=time.time()
 cmd=f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr0 -s:v {width}x{width*9//16} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -pix_fmt yuv420p -crf 13 -preset veryfast -g 60 -movflags +faststart sc{start:02d}.mp4'
 p=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 for k in range(start*30,end*30):
  p.stdin.write(shoot(k,width))
  if k%60==0:print(start,'time',k/30,'elapsed',round(time.time()-stamp,1),flush=True)
 p.stdin.close()
 if p.wait():raise RuntimeError('encoding failure')
 print('done',start,round(time.time()-stamp,1),flush=True)
if __name__=='__main__':main(*map(int,sys.argv[1:]))
