from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from pathlib import Path
import sys,json
font=TTFont(Path(__file__).parent/'dist/WaltzWork-0.71-VF.ttf')
cmap=font.getBestCmap()
for t,wt in json.load(sys.stdin):
 gs=font.getGlyphSet(location={'wght':wt})
 x=0;body='';xmin=ymin=1e6;xmax=ymax=-1e6
 for c in t:
  g=gs[cmap[ord(c)]]
  pen=SVGPathPen(gs,ntos=lambda a:str(round(a)));g.draw(pen)
  bp=BoundsPen(gs);g.draw(bp)
  if bp.bounds:
   l,b,r,u=bp.bounds;xmin=min(xmin,l+x);xmax=max(xmax,r+x);ymin=min(ymin,b);ymax=max(ymax,u)
   body+=f'<path transform="translate({round(x)} 0)" d="{pen.getCommands()}"/>'
  x+=g.width
 print(json.dumps([xmin,ymin,xmax,ymax,body]))
