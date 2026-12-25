"""python sheet.py REFERENCE.ttf CANDIDATE.ttf OUT.png glyph[@wght,wdth,RNDS]...: outlines laid over each other.

Black is the reference, blue the candidate. Red dots mark where they differ by over 2 units. Green (DIRECT=1) is the letter drawn
directly at that place. ZOOM=60 shows that many units round the worst spot. With no place, each glyph is
shown where WORST.json (env WORST, from measure.py --json) says it is furthest off."""
import sys,os,json,importlib.util,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
A,B,out,*want=sys.argv[1:];sys.argv=['',A,B];s=importlib.util.spec_from_file_location('m',Path(__file__).with_name('measure.py'));M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
FA,FB=M.Face(A),M.Face(B);worst=json.load(open(os.environ['WORST'])) if 'WORST' in os.environ else {}
old=M.TTFont(Path(__file__).resolve().parents[2]/'dist/WaltzWork-0.71-VF.ttf').getBestCmap()
back={v:chr(k) for k,v in old.items()};R=importlib.util.spec_from_file_location('c',Path(__file__).with_name('check_master.py'));sys.argv=['','.'];C=importlib.util.module_from_spec(R);R.loader.exec_module(C)
def direct(n,loc):
 b,*x=n.split('.');v=next((z[1:] for z in x if z[0]=='v'),'0');ch=back[b];ch=ch if ch in 'ßſ' else ch.upper()
 D=json.loads(subprocess.run(['node',str(Path(__file__).with_name('curves.cjs')),*(str(loc.get(k,d)) for k,d in (('wght',400),('wdth',100),('RNDS',50),('XBAR',0))),'3'],env={**os.environ,'GLYPHS':ch},capture_output=True,check=True).stdout)
 g=D['|'.join((ch,'beam' if 'beam' in x else 'poster',v))];return [M.trace(np.stack([q[:,0]+57,1000-q[:,1]],1),f) for q,f in C.drawn(g['path'])]
def off(p,Q):return M.oneway([np.array([p,p])],Q)[0]
zoom=float(os.environ.get('ZOOM',0))
cols=int(os.environ.get('COLS',4));S=600;rows=-(-len(want)//cols);im=Image.new('RGB',(cols*S,rows*S),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
for i,w in enumerate(want):
 n,_,p=w.partition('@');loc=dict(zip(('wght','wdth','RNDS'),map(float,p.split(',')))) if p else worst[n][1];l=M.norm(loc);P=FA.rings(n,FA.at(l));Q=FB.rings(n,FB.at(l))
 tp=[M.trace(*r) for r in P];tq=[M.trace(*r) for r in Q];al=np.concatenate(tp+tq);lo,hi=al.min(0),al.max(0);k=min(500/max(hi-lo),4);td=direct(n,loc) if 'DIRECT' in os.environ else None;note=''
 (e1,a1),(e2,a2)=M.oneway(tp,tq),M.oneway(tq,tp)
 if td is None and 'DIRECT' in os.environ:print('no direct drawing',n)
 if td:note=f'  spot to direct: 0.88 {off(a1,td):.1f} curves {off(a2,td):.1f}'
 if zoom:c=np.array(a1 if e1>e2 else a2);lo=c-zoom;k=250/zoom
 X=i%cols*S+50;Y=i//cols*S+550
 cell=Image.new('RGB',im.size,'white') if zoom else im;L=ImageDraw.Draw(cell)
 to=lambda q:(X+(q[0]-lo[0])*k,Y-(q[1]-lo[1])*k)
 for R,c in (*(((td,(40,170,80)),) if td else ()),(tp,'black'),(tq,(0,90,255))):
  for q in R:z=[to(x) for x in q];L.line(z+[z[0]],fill=c,width=2)
 if zoom:b=(X-50,Y-520,X+550,Y+50);im.paste(cell.crop(b),b[:2])
 for a,b in ((tp,tq),(tq,tp)):
  e,at=M.oneway(a,b)
  if e>2:x,y=to(at);d.ellipse([x-9,y-9,x+9,y+9],outline='red',width=3)
 d.text((X-40,Y-545),f"{n} {' '.join(str(round(v)) for v in loc.values())}  {max(e1,e2):.1f}{note}",fill='black',font=font)
im.save(out)
