"""python render.py OLD.ttf NEW.ttf OUT.png "TEXT" [wght,wdth,RNDS]...: old above new, at 16, 24 and 120 px.

Drawn by FreeType with normal grey smoothing at a 2x screen, so 16 px here is 32 real pixels."""
import sys
from PIL import Image,ImageDraw,ImageFont
A,B,out,text,*at=sys.argv[1:];at=[tuple(map(float,a.split(','))) for a in at] or [(400,100,50)]
def face(p,px,loc):
 f=ImageFont.truetype(p,px*2);n=[a['name'] for a in f.get_variation_axes()];v={'Weight':loc[0],'Width':loc[1],'Roundness':loc[2]}
 f.set_variation_by_axes([next((x for k,x in v.items() if (m.decode() if isinstance(m,bytes) else m).lower().startswith(k.lower()[:5])),a['default']) for m,a in zip(n,f.get_variation_axes())]);return f
label=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22);rows=[]
for loc in at:
 for px in (16,24,120):rows.append((loc,px))
def height(px):return px*2+(26 if px<100 else 60)
W=max(int(face(A,120,l).getlength(text)) for l in at)+360;H=sum(2*height(p)+24 for _,p in rows)+20
im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);y=14
for loc,px in rows:
 for p,n in ((A,'0.88'),(B,'curves')):
  d.text((16,y+4),f'{n}  {px}px  w{loc[0]:.0f}',fill='#777',font=label);f=face(p,px,loc);d.text((290,y+px*2),text,fill='black',font=f,anchor='ls' if px<100 else 'ls')
  y+=height(px)
 d.line((16,y,W-16,y),fill='#ddd');y+=24
im.save(out)
