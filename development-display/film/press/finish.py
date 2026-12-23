"""Web versions for the motion review. Call from the directory containing the renders."""
from pathlib import Path
import json,sys,subprocess,wave,concurrent.futures
out=Path('web');out.mkdir(exist_ok=True)
cfg={'section': ('section', 6, 16), 'timeline': ('timeline', 63, 17), 'curve': ('curve', 14, 16), 'scale': ('scale', 78, 17), 'roll': ('roll', 65, 17), 'width': ('width', 64, 17), 'joint': ('joint', 83, 16), 'stomp': ('stomp', 57, 17), 'fold': ('fold', 48, 17)}
def info(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
def render(key):
 folder,k,q=cfg[key]
 v=Path(folder)/(key+'.mp4');snd=Path('score')/(key+'.wav')
 n=wave.open(str(snd)).getnframes()
 meta=info(v)[0]
 assert int(meta['nb_frames'])*1600==n and meta['width']==meta['height']==1080, key
 cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-i',str(v)]
 file=out/v.name
 subprocess.run(cmd+['-i',str(snd),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-g','24','-keyint_min','5','-preset','fast','-pix_fmt','yuv420p','-crf',str(q+2),'-maxrate','5400k','-bufsize','5800k','-threads','2','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=Waltz Work / '+key,str(file)],check=True)
 subprocess.run(cmd+['-ss',str(k/30),'-frames:v','1','-vf','scale=600:600:flags=lanczos','-quality','93',str(out/(key+'.webp'))],check=True)
 m=info(file);assert len(m)==2 and m[1]['codec_name']=='aac' and abs(float(m[1]['duration'])-n/48000)<.021 and int(m[0]['nb_frames'])==n//1600 and m[0]['r_frame_rate']=='30/1'
 print(key,n/48000,file.stat().st_size,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  list(pool.map(render,sys.argv[1:] or cfg.keys()))
