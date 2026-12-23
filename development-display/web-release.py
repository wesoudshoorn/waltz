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
# Store the installable font alone in a deterministic archive for mobile browsers.
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
src=d/'WaltzWork-Display.ttf'
file='WaltzWork-Display-0.88'
z=d/(file+'.zip')
with ZipFile(z,'w') as package:
 member=ZipInfo(file+'.ttf',(2026,12,21,0,0,0));member.external_attr=0o100644 << 16
 package.writestr(member,src.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(z) as package:
 assert package.namelist()==[file+'.ttf'] and package.testzip() is None
 assert package.read(file+'.ttf')==src.read_bytes()
print('Verified',z.name,z.stat().st_size)
