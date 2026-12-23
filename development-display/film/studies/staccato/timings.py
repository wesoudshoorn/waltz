"""Read the rendered clips back to measure motion timing and unplanned discontinuities."""
import numpy as np,subprocess
for name,count,t in [('pull',120,[8,14,18,21,40,49,65,71,95,111]),('temper',138,[7,19,28,41,45,48,51,83,91,95,128])]:
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',name+'.mp4','-vf','scale=160:160','-vcodec','rawvideo','-pix_fmt','rgb24','-f','rawvideo','-'])
 frames=np.frombuffer(raw,dtype='uint8').reshape(-1,160,160,3).astype(np.float32)
 assert len(frames)==count
 amt=np.abs(frames-np.roll(frames,1,axis=0)).mean(axis=(1,2,3))
 print(name,'length',len(amt),'peak',amt.argmax(),'seam',amt[0].round(1),'median',np.median(amt).round(1),'top 15',list(np.argsort(amt)[::-1][:15]))
 print(''.join(' .:-=+*#%@'[int(min(9,i/4))] for i in amt))
 print(''.join('^' if n in t else ' ' for n in range(count)))
 print('blank',np.nonzero(np.std(frames,axis=(1,2)).mean(axis=1)<5))
