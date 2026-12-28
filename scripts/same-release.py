"""Is what the site hands out the very thing this checkout builds?

python scripts/same-release.py COMMITTED_DIST [--allow glyph,glyph]

Run after build.py and the other generators, with a copy of dist/ taken before
them. Every file listed in development-display/generated.json, the TTF and the
font inside the download ZIP are compared with what was just built.

The TTF and the text files must match byte for byte. A poster must be the same
drawing; its thumbnail is a rendering and is not compared. A WOFF, WOFF2 or ZIP is a
wrapper: zlib and Brotli may pack the same font differently from one machine
or year to the next, so the font inside is unpacked and every table compared
byte for byte, build date included.

--allow names glyphs still known to differ (build.sha256). While that list is
not empty no font file can match exactly, so fonts are only reported, and the
"Same glyphs as the release" step holds the line. With the list empty, any
difference fails.
"""
import json,re,sys
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'development-display'))
import release
old=Path(sys.argv[1]);allowed='--allow' in sys.argv and bool(sys.argv[sys.argv.index('--allow')+1].strip())
def inside(data):
    f=TTFont(BytesIO(data));return {t:f.getTableData(t) for t in f.keys() if t!='GlyphOrder'}
# A poster carries the checksum of its font and may embed a photograph as a JPEG,
# which ImageMagick encodes differently from version to version. The drawing is the rest.
drawing=lambda svg:re.sub(r'base64,[A-Za-z0-9+/=]+','base64,',re.sub(r'SHA256 [0-9a-f]+','SHA256',svg))
bad=0
def say(name,a,b,font):
    global bad
    if a==b:return print('exact      ',name)
    if font:
        x,y=inside(a),inside(b);tables=sorted(t for t in set(x)|set(y) if x.get(t)!=y.get(t))
        if not tables:return print('same font  ',name,'(packed differently)')
        if allowed:return print('differs    ',name,'in',' '.join(tables),'(expected until the exception list is empty)')
        print('DIFFERS    ',name,'in',' '.join(tables))
    else:print('DIFFERS    ',name)
    bad+=1
names=['dist/WaltzWorks-Display.ttf',*json.loads(release.generated.read_text())]
for rel in names:
    a,b=old/Path(rel).relative_to('dist'),root/rel
    if not a.is_file():print('DIFFERS    ',rel,'is not in the committed site');bad+=1;continue
    if b.suffix=='.webp':print('picture    ',rel,'(same bytes)' if a.read_bytes()==b.read_bytes() else '(a rendering: not compared)');continue
    if b.suffix=='.svg':
        x,y=drawing(a.read_text()),drawing(b.read_text())
        if x==y:print('same drawing',rel)
        elif allowed:print('differs    ',rel,'(expected until the exception list is empty)')
        else:print('DIFFERS    ',rel);bad+=1
        continue
    say(rel,a.read_bytes(),b.read_bytes(),b.suffix in ('.ttf','.woff','.woff2'))
pack=release.archive()
with ZipFile(old/(pack+'.zip')) as z:say(pack+'.zip → '+pack+'.ttf',z.read(pack+'.ttf'),release.font.read_bytes(),True)
sys.exit(1 if bad else 0)
