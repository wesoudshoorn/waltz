"""Static WOFF2 packaging and lossless outline / feature checks with FontTools + Brotli."""
from pathlib import Path
from fontTools.ttLib import TTFont
import tempfile,os
d=Path(__file__).resolve().parent.parent/'dist'
for source in ['WaltzWork-Display.ttf','WaltzWork-UI.woff']:
 f=TTFont(d/source,recalcTimestamp=False)
 target=(d/source).with_suffix('.woff2')
 f.flavor='woff2'
 with tempfile.TemporaryDirectory() as td:
  out=Path(td)/target.name
  f.save(out)
  a=TTFont(d/source);b=TTFont(out)
  assert a.getGlyphOrder()==b.getGlyphOrder()
  assert a.getBestCmap()==b.getBestCmap()
  for t in ['gvar','fvar','GSUB','GPOS','GDEF','hmtx','HVAR']:
   if t in a:assert a.getTableData(t)==b.getTableData(t),t
  for gn in a.getGlyphOrder():
   ga,gb=a['glyf'][gn],b['glyf'][gn]
   if not ga.numberOfContours:continue
   assert ga.getCoordinates(a['glyf'])==gb.getCoordinates(b['glyf']),gn
  target.write_bytes(out.read_bytes())
  print(target.name,len(out.read_bytes()),len(a.getGlyphOrder()),'matched glyphs')
# The site's own pages set the display face in basic Latin. Give them a cut with those
# characters only: all six axes and every feature stay, so nothing a page asks for is
# missing. The other characters still come from the full webfont (see system.css).
# A cut may not move a point: every glyph it keeps is compared with the release.
from fontTools import subset
latin=list(range(0x20,0x7f))+[0xA0,0xB7,0xD7,0x2013,0x2014,0x2018,0x2019,0x201C,0x201D,0x2026]
a=TTFont(d/'WaltzWork-Display.ttf',recalcTimestamp=False)
b=TTFont(d/'WaltzWork-Display.ttf',recalcTimestamp=False)
options=subset.Options()
options.layout_features=['*'];options.name_IDs=['*'];options.glyph_names=True;options.notdef_outline=True
cut=subset.Subsetter(options=options);cut.populate(unicodes=latin);cut.subset(b)
b.flavor='woff2'
target=d/'WaltzWork-Display-Latin.woff2'
with tempfile.TemporaryDirectory() as td:
 out=Path(td)/target.name
 b.save(out)
 b=TTFont(out)
 kept=b.getGlyphOrder()
 assert sorted(b.getBestCmap())==sorted(u for u in latin if u in a.getBestCmap())
 assert all(a.getBestCmap()[u]==name for u,name in b.getBestCmap().items())
 assert [x.axisTag for x in a['fvar'].axes]==[x.axisTag for x in b['fvar'].axes]
 assert {r.FeatureTag for r in a['GSUB'].table.FeatureList.FeatureRecord}=={r.FeatureTag for r in b['GSUB'].table.FeatureList.FeatureRecord}
 for gn in kept:
  ga,gb=a['glyf'][gn],b['glyf'][gn]
  assert a['hmtx'][gn]==b['hmtx'][gn],gn
  assert ga.getCoordinates(a['glyf'])[0]==gb.getCoordinates(b['glyf'])[0],gn
  va,vb=a['gvar'].variations.get(gn,[]),b['gvar'].variations.get(gn,[])
  assert [(v.axes,v.coordinates) for v in va]==[(v.axes,v.coordinates) for v in vb],gn
 # The first unicode-range in system.css must name exactly these characters.
 import re
 stated=re.search(r'WaltzWork-Display-Latin\.woff2[^}]*unicode-range:([^;}]+)',(d/'system.css').read_text()).group(1)
 named=set()
 for part in stated.replace('U+','').split(','):
  lo,_,hi=part.strip().partition('-');named.update(range(int(lo,16),int(hi or lo,16)+1))
 assert named==set(b.getBestCmap()),'system.css names a different set of characters than the cut holds'
 target.write_bytes(out.read_bytes())
 print(target.name,len(out.read_bytes()),len(kept),'glyphs matched to the release,',len(b.getBestCmap()),'characters')
# Store the installable font and its licence in a deterministic archive for mobile browsers.
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
src=d/'WaltzWork-Display.ttf'
import release,time
file=release.archive()
z=d/(file+'.zip')
# The licence travels with the font: OFL 1.1 asks that copies carry it.
licence=d.parent/'OFL.txt'
stamp=time.gmtime(TTFont(src)['head'].modified-2082844800)[:6]  # the font's own build date
with ZipFile(z,'w') as package:
 for name,data in [(file+'.ttf',src.read_bytes()),('OFL.txt',licence.read_bytes())]:
  package.writestr(ZipInfo(name,stamp),data,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(z) as package:
 assert package.namelist()==[file+'.ttf','OFL.txt'] and package.testzip() is None
 assert package.read(file+'.ttf')==src.read_bytes() and package.read('OFL.txt')==licence.read_bytes()
print('Verified',z.name,z.stat().st_size)
# The ZIP is left out: its packing differs between machines, and published.sha256 holds the font inside it.
release.record(*(d/n for n in ['WaltzWork-Display.woff2','WaltzWork-Display-Latin.woff2','WaltzWork-UI.woff2']))
# Permanent copies for sites that link the webfonts from outside. published.sha256 guards them.
release.keep()
