"""Validate the twelve sound masters or AAC muxes. Usage: python check.py [video_directory]."""
from score import tracks
from audio import out,sr,meter,wavfile,np,sys,subprocess,Path
import json

def run(*cmd):
 return subprocess.run(cmd,check=True,capture_output=True).stdout
def check(track,folder):
 from_file=out/(track+'.wav')
 expected=dict(pull=120,temper=138,opor=144,pleat=132,relief=144,detent=120,palimpsest=144,register=126,turbine=120,ricochet=144,gauge=120,arc=135)[track.replace('-lock','')]
 size=int(expected*sr/30)
 if from_file.is_file():
  fs,samples=wavfile.read(from_file)
  assert samples.shape==(size,2) and fs==sr and samples.dtype==np.int16
  samples=samples.astype('float64')/(2**15)
 else:assert folder is not None,'No WAV masters or MP4s found'
 if folder is not None:
  file=folder/(track+'.mp4')
  probe=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',str(file)))
  picture=next(s for s in probe['streams'] if s['codec_type']=='video')
  assert abs(float(picture['duration'])-size/sr)<.001 and int(picture['nb_frames'])==expected
  if any(s['codec_type']=='audio' for s in probe['streams']):
   sound=next(s for s in probe['streams'] if s['codec_type']=='audio')
   assert abs(float(sound['duration'])-size/sr)<.022 and int(sound['sample_rate'])==sr and sound['channels']==2
   pcm=run('ffmpeg','-loglevel','error','-i',str(file),'-vn','-ac','2','-ar','48000','-f','f32le','-')
   decoded=np.frombuffer(pcm,dtype='<f4').reshape(-1,2)[:size]
   if from_file.is_file():assert np.corrcoef(samples.ravel(),decoded.ravel())[0,1]>.94,'AAC and WAV differ'
   samples=decoded
 loud,peak=meter(samples)
 mono=np.corrcoef(samples.T)[0,1]
 jump=np.abs(samples[-1]-samples[0]).max()
 print(f'{track:<16} {size/sr:.2f}s {loud:>5.1f} LUFS {peak:>5.1f} dBTP L/R {mono:.3f} jump {jump:.5f}',flush=True)
 assert -20<=loud<=-14.5 and peak<-.4 and mono>.15 and jump<.05

if __name__=='__main__':
 folder=Path(sys.argv[1]) if len(sys.argv)>1 else None
 for track in tracks:check(track,folder)
