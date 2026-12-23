"""Check the seven new stereo cues; include Fox and Fold if available.
Usage: python audit.py [previous_story_score_directory]
"""
import sys
sys.dont_write_bytecode=True
from demo import BASE, new_tracks, meter, wavfile, np, Path

def main():
    prev=Path(sys.argv[1]) if len(sys.argv)>1 else BASE.parents[1]/'story'/'score'
    expected={**new_tracks,'fox':192,'fold':144}
    combined=[]
    for name in 'mark alphabet axes choose fox cover night split fold'.split():
        src=BASE if name in new_tracks else prev
        path=src/f'{name}.wav'
        if not path.is_file() and name not in new_tracks and len(sys.argv)==1:
            continue
        sr,v=wavfile.read(path)
        assert sr==48000 and v.dtype==np.int16 and v.shape==(1600*expected[name],2)
        assert not np.any(v[[0,-1]])
        x=v.astype(float)/32768
        loud,peak=meter(x)
        mono=np.corrcoef(x.T)[0,1]
        print(f'{name:<10} {expected[name]:3}f   {loud:>5.1f} LUFS  {peak:>4.1f} dBTP  L/R {mono:.2f}')
        assert -19<loud<-15 and peak< -1.6 and mono>.45
        combined.append(x)
    if len(combined)==9:
        reel=np.concatenate(combined)
        assert len(reel)==2227200
        loud,peak=meter(reel)
        print(f'Full reel  {len(reel)/48000}s   {loud:>5.1f} LUFS  {peak:>4.1f} dBTP')
if __name__=='__main__':
    main()
