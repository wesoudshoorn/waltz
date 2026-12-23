"""Decode entire H.264 masters and measure frame continuity including the loop."""
from pathlib import Path
import numpy as np
from PIL import Image
import subprocess,json
for stem,n in [('register-lock',126),('register',126),('palimpsest',144)]:
 src=stem+'.mp4'
 r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',src]))['streams'][0]
 assert (r['width'],r['height'],r['r_frame_rate'],r['codec_name'],int(r['nb_frames']))==(1080,1080,'30/1','h264',n)
 data=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',src,'-vf','scale=160:160','-pix_fmt','rgb24','-f','rawvideo','-'])
 x=np.frombuffer(data,dtype='uint8').reshape(n,160,160,3)
 z=np.mean(np.abs(np.diff(x.astype('f'),axis=0,prepend=x[-1:].astype('f'))),axis=(1,2,3))
 print(stem,n,'frames, max Δ',round(float(z.max()),2),'at',round(z.argmax()/30,3),'s. Seam Δ',round(float(z[0]),2),'levels. Average Δ',round(float(z.mean()),2))
 Image.fromarray(x[::3].reshape(-1,6,160,160,3).transpose(0,2,1,3,4).reshape(-1,960,3)).save(stem+'-master.jpg',quality=90)
