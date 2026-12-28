"""A3 poster press. HarfBuzz positioning + archived variable outlines. Run node posters.cjs.

Requires Python with fontTools, numpy and Pillow, libharfbuzz, ImageMagick and Inkscape.
The photographs in specimen/posters/ remain untouched: each poster crops and tones
its own copy and embeds it.

Eight posters are made here: waltz, shift, weld, balls, temper, room, metal and mark.
The other eight SVGs in specimen/posters/ (after, beam, coil, nerve, pressure, roll,
scrap, stress) are prints from a 0.87 build. Their recipes are no longer in this file
or anywhere in the repository, so they cannot be regenerated and do not follow
the font. They are archive artwork. Do not look for their source.
"""
import base64, io, json, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from html import escape
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent/'film'))
import release;release.pinned()
import numpy as np
from PIL import Image, ImageOps
from faces import Font
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

root=Path(__file__).resolve().parents[1]/'dist'
out=root/'specimen/posters'
thumbs=root/'specimen/thumbs'
font=root/'WaltzWorks-Display.ttf'
tt=TTFont(font)
hb=Font(font)
edition=tt['name'].getDebugName(5)
font_id=sha256(font.read_bytes()).hexdigest()
cap=tt['OS/2'].sCapHeight
runs=[]
posters={}
meta={}
ids=iter(range(10**6))
B='#111012'; Y='#fff600'; O='#ff531b'; W='#fff7df'
def num(x):return ('%.3f'%x).rstrip('0').rstrip('.')
def box(x,y,w,h,fill,rx=0):return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{fill}"'+(f' rx="{num(rx)}"' if rx else '')+'/>'
def rule(x1,y1,x2,y2,ink,sw=.6):return f'<path d="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}" stroke="{ink}" stroke-width="{sw}"/>'
def logo(x,y,size,ink):
 # The site mark exactly as logo.py draws it. x is its left edge, y its baseline, size its cap height.
 art=(root/'logo.svg').read_text().split('>',1)[1].rsplit('</svg>',1)[0].replace('currentColor',ink)
 return f'<g transform="translate({num(x)} {num(y-size)}) scale({size/1000:.8f})">{art}</g>'
def clipped(shape,art):
 n=next(ids);return f'<defs><clipPath id="c{n}">{shape}</clipPath></defs><g clip-path="url(#c{n})">{art}</g>'
def embed(im,kind='jpeg',**how):
 data=io.BytesIO();im.save(data,kind,**how)
 return f'data:image/{kind};base64,'+base64.b64encode(data.getvalue()).decode()
def tone(im,stops,lo=0,hi=1,gamma=1):
 # A gradient map: the darkest grey takes the first colour, the lightest the last.
 g=np.clip((np.asarray(ImageOps.grayscale(im),float)/255-lo)/(hi-lo),0,1)**gamma
 at=np.linspace(0,1,len(stops));rgb=[[int(c[i:i+2],16) for i in (1,3,5)] for c in stops]
 return Image.fromarray(np.stack([np.interp(g,at,[c[i] for c in rgb]) for i in range(3)],-1).astype('uint8'))
def photo(name,x=0,y=0,w=700,h=990,*,at=(.5,.5),zoom=1,stops=None,lift=1,rx=0,dense=2,**curve):
 # Crop to the frame's proportions around a point given as fractions of the photograph.
 im=Image.open(out/(name+'.webp')).convert('RGB')
 cw=min(im.width,im.height*w/h)/zoom;ch=cw*h/w
 left=min(max(at[0]*im.width-cw/2,0),im.width-cw);top=min(max(at[1]*im.height-ch/2,0),im.height-ch)
 im=im.resize((round(w*dense),round(h*dense)),Image.LANCZOS,box=(left,top,left+cw,top+ch))
 if stops:im=tone(im,stops,**curve)
 if lift!=1:im=Image.fromarray((255*(np.asarray(im,float)/255)**(1/lift)).astype('uint8'))
 art=f'<image x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" preserveAspectRatio="none" xlink:href="{embed(im,quality=90,subsampling=0)}"/>'
 return clipped(box(x,y,w,h,B,rx),art) if rx else art
def grain(amount=.3,seed=7,dust=0):
 # Film grain over print and photograph alike, as one tile of light and dark specks.
 rng=np.random.default_rng(seed);n=rng.normal(size=(320,320))
 tile=Image.fromarray(np.dstack([np.where(n>0,255,0),np.clip(np.abs(n)*amount*128,0,255)]).astype('uint8'),'LA')
 art=f'<defs><pattern id="grain" width="200" height="200" patternUnits="userSpaceOnUse"><image width="200" height="200" xlink:href="{embed(tile,"png")}"/></pattern></defs>'+box(0,0,700,990,'url(#grain)')
 for _ in range(dust):
  x,y,r=rng.uniform(0,700),rng.uniform(0,990),rng.uniform(.3,1.1)
  art+=f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(r*rng.uniform(1,2.4))}" ry="{num(r)}" transform="rotate({int(rng.uniform(0,180))} {num(x)} {num(y)})" fill="#fff" opacity="{num(rng.uniform(.25,.8))}"/>'
 return art
@lru_cache(None)
def shape(t,w,d,lean,hand,feat):
 loc={'wght':w,'wdth':d,'slnt':lean,'HAND':hand}
 opts={'kern':1,'calt':1,'HSET':int(hand>0),**dict(feat)}
 src=tt.getGlyphSet(location=loc)
 whole=BoundsPen(src);parts=[];x=0
 for g in hb.shape(t,loc,opts):
  assert g.name!=0, t
  pen=SVGPathPen(src,ntos=num);own=BoundsPen(src);place=(1,0,0,-1,x+g.dx,-g.dy)
  for to in (pen,own,whole):src[tt.getGlyphName(g.name)].draw(TransformPen(to,place))
  parts.append((t.encode()[g.cluster:].decode()[0],pen.getCommands(),own.bounds));x+=g.adv
 return parts,whole.bounds
def fit(t,width,w=930,d=100,lean=0,hand=0,*,height=10000,size=0,**feat):
 # Uniform scaling only, fitted to ink after all variations and kerning. A size is a cap height.
 parts,(l,b,r,u)=shape(t,w,d,lean,hand,tuple(feat.items()))
 k=size/cap if size else min(width/(r-l),height/(u-b))
 return k,k*(r-l),k*(u-b)
def line(t,x,y,width,ink,w=930,d=100,lean=0,hand=0,*,height=10000,size=0,anchor='c',align='c',outline=0,paper='none',**feat):
 # With a size, y is the baseline. Otherwise the ink is anchored by its top, centre or bottom.
 runs.append(dict(t=t,wt=w,wdth=d,slnt=lean,HAND=hand,**feat))
 parts,(l,b,r,u)=shape(t,w,d,lean,hand,tuple(feat.items()))
 k=fit(t,width,w,d,lean,hand,height=height,size=size,**feat)[0]
 dx=x-k*{'l':l,'r':r,'c':(l+r)/2}[align]
 dy=y if size else y-k*{'t':b,'b':u,'c':(u+b)/2}[anchor]
 commands=''.join(c for _,c,_ in parts)
 attrs=f'fill="{paper}" stroke="{ink}" stroke-width="{num(outline/k)}"' if outline else f'fill="{ink}"'
 return f'<path {attrs} transform="translate({num(dx)} {num(dy)}) scale({k:.8f})" d="{commands}"/>'
def stack(rows,x,y,width,gap,ink,w=1000):
 # Every row is set to the full measure, so the width axis decides how tall it stands.
 art=''
 for t,d in rows:art+=line(t,x,y,width,ink,w,d,anchor='t');y+=fit(t,width,w,d)[2]+gap
 return art,y-gap
def measure(rows,height,gap,w=1000):
 # The measure at which a stack of full-width rows is exactly this tall.
 return (height-gap*(len(rows)-1))/sum(fit(t,1,w,d)[2] for t,d in rows)
def poster(key,label,bg,art):
 svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 700 990" width="297mm" height="420mm" preserveAspectRatio="xMidYMid slice">'
 svg+=f'<title>{escape(label)}</title><desc>Waltz Works Display, {edition}. A3 series.</desc><metadata>Display TTF SHA256 {font_id}</metadata>'
 svg+=box(0,0,700,990,bg)+art+'</svg>'
 posters[key]=svg
 meta[key]=runs.copy();runs.clear()

# A red sheet stands in the slag field. Short words take the wide cut and long words the narrow
# one, so every row fills the same measure. Walzwerk is German for rolling mill.
rows=[('WE',125),('ROLLED',80),('STEEL',92),('ALL',125),('NIGHT',88),('AND',125),('CALLED',80),('IT A',125),('WALTZ',86)]
top,foot,pad,gap=112,918,15,9
wide=measure(rows,foot-top-2*pad,gap)
art=photo('field',at=(.5,.5))+box(350-wide/2-pad,top,wide+2*pad,foot-top,'#f23a1d')
art+=stack(rows,350,top+pad,wide,gap,B)[0]+grain(.2,3,dust=40)
poster('waltz','We rolled steel all night and called it a waltz','#b9a58c',art)

# The watch looks out between the two words. Both are set to the full measure.
neon='#d8ff38';m=34;wide=700-2*m
art=photo('watch',at=(.5,.5),lift=1.3)
art+=line('NIGHT',350,m,wide,neon,1000,80,anchor='t')+line('SHIFT',350,990-m,wide,neon,1000,80,anchor='b')
y=m+fit('NIGHT',wide,1000,80)[2]+24
for i,t in enumerate(('THIRD SHIFT, TEN TO SIX.','1. KEEP ONE EYE ON THE GAUGE.','2. KEEP THE OTHER ON WHOEVER IS BEHIND YOU.')):
 art+=line(t,m,y+13*i,0,neon,800,100,size=8.4,align='l')
art+=line('WALTZ WORKS',700-m,y,0,neon,800,100,size=8.4,align='r')
poster('shift','Night shift','#0b0c06',art+grain(.2,4,dust=30))

# Five strips from a film that was never shot. Every word starts on the same edge, at the
# same size, and stands as far from the left of its strip as from the top and the foot.
red=('#0a0005','#5c0014','#e0101c','#ff8a66');m,g,pad=14,10,20
h=(990-2*m-4*g)/5;size=h-2*pad
art=''
for i,(word,name,at,zoom) in enumerate((('A','window',(.42,.34),1),('SPARK','pair',(.5,.42),1),('IN','mask',(.5,.52),1),('THE','window',(.6,.5),1.5),('DARK','pair',(.5,.7),1.3))):
 y=m+i*(h+g)
 art+=photo(name,m,y,700-2*m,h,at=at,zoom=zoom,stops=red,lo=.02,hi=.8,gamma=.9)
 art+=line(word,m+pad,y+pad+size,0,Y,1000,80,size=size,align='l')
poster('weld','A spark in the dark',W,art+grain(.14,11))

# One photograph and two rows of type, all on one measure.
m=34;wide=700-2*m;gap=16;rows=[('BALLS OF',80),('STEEL',80)]
tall=sum(fit(t,wide,1000,d)[2] for t,d in rows)+gap
art=photo('bearing',m,m,wide,990-2*m-gap-tall,at=(.5,.45))
art+=stack(rows,350,990-m-tall,wide,gap,B)[0]
poster('balls','Balls of steel',Y,art)

# The quote breaks for a look from the hardening shop. Type, photograph and tags share a measure.
blue='#1026ef';m=36;wide=700-2*m;gap=22;strip=200
a=fit('I LOST MY',wide,1000,80)[2];b=fit('TEMPER',wide,1000,80)[2]
y=m+(990-2*m-58-a-b-strip-2*gap)/2
art=line('I LOST MY',350,y,wide,O,1000,80,anchor='t')
art+=photo('glare',m,y+a+gap,wide,strip,at=(.5,.45),rx=26)
art+=line('TEMPER',350,y+a+strip+2*gap,wide,O,1000,80,anchor='t')
tag=fit('AT THE HARDENING SHOP',0,800,100,size=13)[1]
art+=line('#OVERHEARD',m,990-m-11,0,O,800,100,size=13,align='l')
art+=box(700-m-tag-44,990-m-36,tag+44,36,O,18)+line('AT THE HARDENING SHOP',700-m-22,990-m-11,0,blue,800,100,size=13,align='r')
poster('temper','I lost my temper at the hardening shop',blue,art)

# The pour, and a few quiet words set small in the dark above it.
art=photo('after',at=(.5,.5),stops=('#000000','#1c1b1a','#8d8a84','#f4f1ea'),hi=.92,gamma=1.15)
for i,t in enumerate(('NOTHING','GOOD WAS','EVER MADE','AT ROOM','TEMPERATURE.')):
 art+=line(t,350,300+41*i,0,O,1000,84,size=34)
art+=line('“MELT SHOP”',350,948,0,O,900,100,size=8)
poster('room','Nothing good was ever made at room temperature',B,art+grain(.22,5,dust=60))

# A gig poster for the house band. The bill hangs from hairlines on the headline's measure.
pink='#ff0091';m=34;wide=700-2*m;bill=(('LIVE AT THE ROLLING MILL','','THREE SETS DAILY'),('06:00','EARLY SHIFT','DOORS AT DAWN'),('14:00','LATE SHIFT','BRING A SANDWICH'),('22:00','NIGHT SHIFT','NO ENCORES'))
art=photo('band',at=(.5,0))+stack([('HEAVY',125),('METAL',125)],350,m,wide,14,pink)[0]
for i,row in enumerate(bill):
 y=990-m-28*(len(bill)-1-i);art+=rule(m,y-20,700-m,y-20,pink)
 for t,x,align in zip(row,(m,m+wide/4,700-m),'llr'):
  if t:art+=line(t,x,y,0,pink,900,100,size=11.5,align=align)
poster('metal','Heavy metal',B,art+grain(.2,13,dust=36))

# The site's own mark on the maker, squared up with hairlines.
art=photo('figure',at=(.5,.5),stops=('#050505','#2b2b2b','#9a9a9a','#f2f2f2'))
long=float((root/'logo.svg').read_text().split('viewBox="0 0 ')[1].split()[0])/1000;sign=fit('®',0,820,100,size=1)[1]
l,r,base=96,604,612;size=(r-l)/(long+.16+sign)
art+=''.join(rule(x,0,x,990,W) for x in (l,r))+''.join(rule(0,y,700,y,W) for y in (base-size,base))
art+=logo(l,base,size,W)+line('®',r,base,0,W,820,100,size=size,align='r')
for i,t in enumerate(('VARIABLE','DISPLAY','TYPEFACE','','WALTZ.WORKS')):
 if t:art+=line(t,r+8,48+13*i,0,W,800,100,size=8.4,align='l')
poster('mark','Waltz Works',B,art+grain(.22,9,dust=30))

def render(key):
 target=out/(key+'.svg');target.write_text(posters[key])
 with TemporaryDirectory() as tmp:
  png=Path(tmp)/'sheet.png'
  subprocess.run(['inkscape',str(target),'--export-width=1160','--export-filename='+str(png)],check=True,stderr=subprocess.PIPE)
  subprocess.run(['convert',str(png),'-resize','580x820','-quality','91',str(thumbs/(key+'.webp'))],check=True)
 print(key,edition,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(render,posters.keys()))
 assert sha256(font.read_bytes()).hexdigest()==font_id
 (out/'runs.js').write_text('window.wwRuns='+json.dumps(meta,separators=(',',':'))+';')
 release.record(out/'runs.js',*(out/(key+'.svg') for key in posters),*(thumbs/(key+'.webp') for key in posters))
