"""A3 poster press. HarfBuzz positioning + archived variable outlines. Run node posters.cjs.

Requires Python with fontTools, libharfbuzz, ImageMagick and Inkscape.
The seven original photographs in specimen/posters/ remain untouched.

Only four posters are made here: balls, temper, weld and shift. The other eight
SVGs in specimen/posters/ (after, beam, coil, nerve, pressure, roll, scrap,
stress) are prints from a 0.87 build. Their recipes are no longer in this file
or anywhere in the repository, so they cannot be regenerated and do not follow
the font. They are archive artwork. Do not look for their source.
"""
import base64, json, math, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from html import escape
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent/'film'))
import release;release.pinned()
from faces import Font
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.teePen import TeePen

root=Path(__file__).resolve().parents[1]/'dist'
out=root/'specimen/posters'
thumbs=root/'specimen/thumbs'
font=root/'WaltzWork-Display.ttf'
tt=TTFont(font)
hb=Font(font)
edition=tt['name'].getDebugName(5)
font_id=sha256(font.read_bytes()).hexdigest()
assert tt.getGlyphName(hb.shape('M',{}, {'cv03':3})[0].name)=='M.v3'
slant=next(a for a in tt['fvar'].axes if a.axisTag=='slnt')
assert slant.minValue<=-6 and slant.maxValue>=6
runs=[]
posters={}
meta={}
B='#111012'; Y='#fff600'; O='#ff531b'; W='#fff7df'; P='#ff0091'
def num(x):return ('%.3f'%x).rstrip('0').rstrip('.')
def box(x,y,w,h,fill):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
def disc(x,y,r,fill,stroke='none',sw=1):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,c):return f'<path d="{d}" fill="{c}"/>'
def rot(a,x,y,art):return f'<g transform="rotate({a} {x} {y})">{art}</g>'
def mark(x,y,size,ink):
 content=(root/'mill.svg').read_text().split('>',1)[1].rsplit('</svg>',1)[0].replace('#ff602a',ink)
 return f'<g fill-rule="evenodd" fill="{ink}" transform="translate({x} {y}) scale({size/144}) translate(-80 -80)">{content}</g>'
def photo(name):
 jpg=subprocess.check_output(['convert',str(out/(name+'.webp')),'-sampling-factor','4:4:4','-quality','94','jpeg:-'])
 return '<image x="0" y="0" width="700" height="990" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,'+base64.b64encode(jpg).decode()+'"/>'
@lru_cache(None)
def shape(t,w,d,lean,hand,feat):
 loc={'wght':w,'wdth':d,'slnt':lean,'HAND':hand}
 opts={'kern':1,'calt':1,'HSET':int(hand>0),**dict(feat)}
 src=tt.getGlyphSet(location=loc)
 pen=SVGPathPen(src,ntos=num)
 bounds=BoundsPen(src);x=0
 for g in hb.shape(t,loc,opts):
  assert g.name!=0, t
  glyph=src[tt.getGlyphName(g.name)]
  glyph.draw(TransformPen(TeePen(pen,bounds),(1,0,0,-1,x+g.dx,-g.dy)))
  x+=g.adv
 return pen.getCommands(),bounds.bounds
def line(t,x,y,width,ink,w=930,d=100,lean=0,hand=0,*,height=10000,anchor='c',align='c',outline=0,paper='none',**feat):
 # Uniform scaling only, fitted to ink after all variations and kerning.
 runs.append(dict(t=t,wt=w,wdth=d,slnt=lean,HAND=hand,**feat))
 commands,(l,b,r,u)=shape(t,w,d,lean,hand,tuple(feat.items()))
 k=min(width/(r-l),height/(u-b))
 dx=x-k*{'l':l,'r':r,'c':(l+r)/2}[align]
 dy=y-k*{'t':b,'b':u,'c':(u+b)/2}[anchor]
 attrs=f'fill="{paper}" stroke="{ink}" stroke-width="{num(outline/k)}"' if outline else f'fill="{ink}"'
 return f'<path {attrs} transform="translate({num(dx)} {num(dy)}) scale({k:.8f})" d="{commands}"/>'
def poster(key,label,bg,art):
 svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 700 990" width="297mm" height="420mm" preserveAspectRatio="xMidYMid slice">'
 svg+=f'<title>{escape(label)}</title><desc>Waltz Work Display, {edition}. A3 series.</desc><metadata>Display TTF SHA256 {font_id}</metadata>'
 svg+=box(0,0,700,990,bg)+art+'</svg>'
 posters[key]=svg
 meta[key]=runs.copy();runs.clear()
def ribbon(t,y,h,bg,c,angle=0):
 return rot(angle,350,y,box(-85,y-h/2,870,h,bg)+line(t,350,y,605,c,790,100,height=h*.68))
def burst(x,y,size,n,c):
 return ''.join(rot(360*i/n,x,y,path(f'M{x-4} {y}L{x} {y-size}L{x+4} {y}Z',c)) for i in range(n))

# Chrome bearings. An inclined spacer seats the small word between the steel spheres.
art=photo('balls')+line('BALLS',350,55,623,B,975,86,anchor='t')
art+=rot(-12,350,493,disc(350,493,73,B)+disc(350,493,65,'none',Y,2)+line('OF',350,493,88,Y,800,90))
art+=line('STEEL',350,936,623,B,975,86,anchor='b')
poster('balls','Balls of steel',Y,art)

# The cyanotype portrait passes through the orange type where the goggles begin.
art=photo('worker')
art+=line('I LOST MY',350,32,628,O,980,80,hand=85,anchor='t')
# The clip follows the top rim of the original photo at 700 px display width.
art+='<defs><clipPath id="goggles"><path d="M0,0H700V450H570V360L540 345L534 323L515 321C526 250 429 208 376 224Q356 229 349 249L259 258C200 229 104 287 115 352L85 450H0Z"/></clipPath></defs>'
headline=('TEMPER',350,174,629,O,966,82,0,85)
art+='<g clip-path="url(#goggles)">'+line(*headline,anchor='t')+'</g>'+line(*headline,anchor='t',outline=2.9)
art+=ribbon('AT THE HARDENING SHOP',870,71,O,B,-6)
poster('temper','I lost my temper at the hardening shop','#1026ef',art)

# The viewfinder holds the entire first word. Restore the original two-line composition.
art=photo('weld')+line('SPARKS',350,354,260,Y,900,97,height=65)
art+=line('FLY',350,829,576,Y,1000,100,height=235)
poster('weld','Sparks fly','#e10000',art)

# Repeated shifts. The changeover appears in a single pass of fluorescent green.
night='#131033';neon='#d8ff38';ice='#a8aeff'
art=''
for i in range(10):
 w=[155,250,360,490,605,720,805,880,945,1000][i]
 art+=line('NIGHT SHIFT',350,108+86*i,596,neon if i==6 else ice,w,116,(-.6*i))
poster('shift','Night shift',night,art)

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
