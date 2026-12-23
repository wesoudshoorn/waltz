from letterpress import *
import letterpress as a
ink_source=Path(__file__).with_name('ink.cpp')
if not Path('ink.so').exists() or ink_source.stat().st_mtime>Path('ink.so').stat().st_mtime:
 subprocess.run(['g++','-O3','-std=c++17','-fPIC','-shared',str(ink_source),'-o','ink.so'],check=True)
printer=ct.CDLL('./ink.so')
printer.print_ink.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]
def riso(im,w,t):
 pixels=np.frombuffer(im.get_data(),dtype=np.uint8);printer.print_ink(pixels.ctypes.data,w,t)

def frame(name,t,w):
 out=ca.ImageSurface(ca.FORMAT_RGB24,w,w);a.ctx=ca.Context(out);a.ctx.scale(w/1080,w/1080)
 a.ctx.set_line_join(ca.LINE_JOIN_ROUND)
 getattr(a,name)(t)
 out.flush();return out
def proof(name,sel,w=240,cols=5):
 out=Image.new('RGB',((w+5)*cols,((len(sel)+cols-1)//cols)*(w+19)),'#363636');dr=ImageDraw.Draw(out)
 for i,f in enumerate(sel):
  im=frame(name,f,w*2)
  if name=='temper':riso(im,w*2,f)
  w2=w*2;m=Image.frombuffer('RGB',(w2,w2),im.get_data(),'raw','BGRX',0,1)
  x=i%cols*(w+5);y=i//cols*(w+19)
  out.paste(m.resize((w,w),Image.Resampling.LANCZOS),(x,y));dr.text((x+4,y+w+3),str(f),fill='white')
 out.save(name+'-proof.jpg',quality=94)
def render(name,frames,w=1080,samples=5):
 dest=subprocess.Popen(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{w}x{w}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-g','30','-movflags','+faststart',name+'.mp4'],stdin=subprocess.PIPE)
 t0=time.time()
 for i in range(frames):
  shutter=.39 if name=='pull' else .32
  for j in range(samples):
   t=i+shutter*j/samples
   fr=frame(name,t,w)
   if j==0:
    dist=fr;out=ca.Context(dist)
   else:
    out.set_source_surface(fr);out.paint_with_alpha(1/(j+1))
  dist.flush()
  im=np.frombuffer(dist.get_data(),dtype=np.uint8)
  if name=='temper':riso(dist,w,i)
  else:raw.grain(im.ctypes.data,w,w,i*57+23,8)
  dest.stdin.write(im)
  if i%20==0:print(i,time.time()-t0,flush=True)
 dest.stdin.close();assert dest.wait()==0
if __name__=='__main__':
 name=sys.argv[1]
 n={'pull':120,'temper':138}[name]
 if len(sys.argv)>2:proof(name,list(map(int,sys.argv[2:])))
 else:render(name,n)
