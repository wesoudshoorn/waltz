"""Join the demo masters, using a single, sample-accurate soundtrack and one
compatible H.264 track. Individual clips retain their original video streams."""
from pathlib import Path
import subprocess as sp, os, shutil, wave
out=Path('frames')
out.mkdir(exist_ok=True)
prior=Path(os.getenv("BOARD_ONE","../story"))
shots=[('mark',72),('alphabet',168),('axes',192),('choose',192),('fox',192),('cover',144),('night',144),('split',144),('fold',144)]
ff=['ffmpeg','-loglevel','error','-nostdin','-y']
def run(args):
 sp.run(list(map(str,ff+args)),check=True)
chapters=[';FFMETADATA1','title=Waltz Work | Type in motion','artist=Waltz Work']
inputs=[];position=0
names=['Beam A','A to Z','Weight and width','Letterforms','The quick brown fox','Overtime','Night Shift','Split','Waltz Work']
with wave.open('mix.wav','wb') as mix:
 mix.setparams((2,2,48000,0,'NONE','not compressed'))
 for j,(shot,n) in enumerate(shots):
  prev=shot in ['fox','fold']
  folder=(prior if prev else Path('.')) / ('magazine' if shot in ['cover','mark'] else 'art' if shot=='fox' else shot)
  video=folder/(shot+'.mp4')
  inputs+=['-i',video]
  num=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',video]))
  assert num==n,(shot,num,n)
  audio=(prior if prev else Path('.'))/'score'/(shot+'.wav')
  with wave.open(str(audio)) as w:
   assert (w.getnframes(),w.getnchannels(),w.getframerate(),w.getsampwidth())==(n*1600,2,48000,2)
   mix.writeframes(w.readframes(n*1600))
  if not prev:
   for l in 'abc':
    shutil.copy2(folder/(shot+'-'+l+'.webp'),out)
   run(['-i',video,'-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out/(shot+'.mp4')])
  chapters+=['[CHAPTER]','TIMEBASE=1/30','START='+str(position),'END='+str(position+n),'title='+names[j]]
  position+=n
assert position==1392
Path('chapters.txt').write_text('\n'.join(chapters)+'\n')
graph=''.join('[%d:v:0]'%k for k in range(9))+'concat=n=9:v=1:a=0,fps=30[film]'
run(inputs+['-i','mix.wav','-i','chapters.txt','-map_metadata','10','-map_chapters','10','-filter_complex',graph,'-map','[film]','-map','9:a:0','-c:v','libx264','-pix_fmt','yuv420p','-threads','5','-crf','14','-preset','medium','-profile:v','high','-level:v','4.1','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bufsize','8400k','-maxrate','6200k','-c:a','aac','-b:a','224k','-movflags','+faststart',out/'Waltz-Work-In-Motion.mp4'])
