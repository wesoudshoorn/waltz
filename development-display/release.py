"""Which release this is, and which files were made from it.

The version is read from the font, never typed: build.py sets it once in the
head table. The webfont paths, ?v= tags, ZIP name and labels in the page
shell all derive from it, and shell.py writes the tag wherever one stands.

Two failures used to be silent, and problems() now reports both:
  - A font that changed without a new version. A release URL is cached for
    a year, so a visitor could get two versions of the font in one line.
    published.sha256 holds the checksum of every release ever put out; the
    font may not differ from the one published under its own version.
  - A generated file left over from an older font. Generators call record()
    on what they write, and generated.json keeps the font each file came from.

Standard library only, so the site check can import it.
"""
import hashlib,json,re,struct,sys
from pathlib import Path
from zipfile import BadZipFile,ZipFile
here=Path(__file__).resolve().parent
root=here.parent
dist=root/'dist'
font=dist/'WaltzWorks-Display.ttf'
published=here/'published.sha256'
generated=here/'generated.json'
def sha(data):
 return hashlib.sha256(data if isinstance(data,bytes) else Path(data).read_bytes()).hexdigest()
def version(path=font):
 data=Path(path).read_bytes()
 for i in range(struct.unpack('>H',data[4:6])[0]):
  tag,_,offset,_=struct.unpack('>4sIII',data[12+16*i:28+16*i])
  if tag==b'head':return f"{struct.unpack('>i',data[offset+4:offset+8])[0]/65536:.2f}"
 raise ValueError(f'{path} has no head table')
def tag():return version().replace('.','')
# The webfonts also stand at an address that names the release, for sites that link
# them from outside: dist/release/0.88/WaltzWorks-Display.woff2. Those copies stay forever.
webfonts=('WaltzWorks-Display.woff2','WaltzWorks-Display-Latin.woff2')
def pinned():
 """Stop unless the HarfBuzz on this machine is the version requirements.txt names."""
 import ctypes
 from ctypes.util import find_library
 want=re.search(r'^# harfbuzz==(\S+)',(here/'requirements.txt').read_text(),re.M).group(1)
 found=find_library('harfbuzz')
 if not found:sys.exit(f'HarfBuzz {want} is needed and none is installed.')
 hb=ctypes.CDLL(found);hb.hb_version_string.restype=ctypes.c_char_p;have=hb.hb_version_string().decode()
 if have!=want:sys.exit(f'This machine has HarfBuzz {have}; the posters and the beam headline are set with {want} (requirements.txt), and other versions round positions differently. The "Build the release files" job in CI runs this script with the right one.')
def keep():
 """Copy the current webfonts to their permanent address. Returns the copies."""
 folder=dist/'release'/version();folder.mkdir(parents=True,exist_ok=True)
 for name in webfonts:(folder/name).write_bytes((dist/name).read_bytes())
 return [folder/name for name in webfonts]
def archive():return f'WaltzWorks-Display-{version()}'
# Three digits after ?v= is the release tag. Other ?v= values (?v=scan, ?v=4) belong to the film and photographs.
tagged=re.compile(r'\?v=\d{3}\b')
webfolder=re.compile(r'release/\d\.\d\d/(?=WaltzWorks-Display(?:-Latin)?\.woff2)')
linked=re.compile(r'''(?:url\(|href="|src=")(?:\.\./)*WaltzWorks-(?:Display-Latin|Display|UI)\.(?:woff2|woff|ttf)(?!\w|\?v=\d{3}\b)''')
# The download by name. Releases up to 0.90 are WaltzWork-Display: the typeface was Waltz Work then. The archive page and the Download page link older releases on purpose;
# shell.py writes the Download page's own link to the current one.
named=re.compile(r'WaltzWorks?-Display-\d\.\d\d(?=\.(?:zip|ttf)\b)')
history=('specimen/archive.html','download.html')
# Sentences that name the release. Nothing can rewrite prose, so these are only checked:
# the README must name this release, and these pages may not still name the one before.
spoken=('README.md',)
stale=('dist/studio.html','dist/kerning.html','dist/pair-lab.js')
def texts():
 for path in sorted(dist.rglob('*')):
  if path.is_file() and (path.suffix in ('.html','.css','.js','.json','.svg') or path.name=='_redirects') and 'vendor' not in path.parts:yield path
def retag():
 """Write the current tag and download name wherever one stands. Returns the files changed."""
 changed=[];current=version();stamp=tag();download=archive()
 for path in texts():
  old=path.read_text(encoding='utf-8');new=tagged.sub('?v='+stamp,old)
  new=webfolder.sub(f'release/{current}/',new)
  if path.relative_to(dist).as_posix() not in history:new=named.sub(download,new)
  if new!=old:path.write_text(new,encoding='utf-8');changed.append(path)
 return changed
def record(*paths,by=None,note=None):
 """Note that these files were just made from the current font. Files outside this checkout are skipped."""
 made=json.loads(generated.read_text()) if generated.exists() else {}
 script=Path(sys.argv[0]).resolve()
 by=by or (script.relative_to(root).as_posix() if root in script.parents else script.name)
 for path in paths:
  path=Path(path).resolve()
  if root not in path.parents:continue
  made[path.relative_to(root).as_posix()]={'by':by,'font':sha(font),'sha256':sha(path),**({'note':note} if note else {})}
 generated.write_text(json.dumps(dict(sorted(made.items())),indent=1)+'\n')
def problems():
 errors=[];current=version();now=sha(font)
 sums=dict(reversed(line.split()) for line in published.read_text().splitlines() if line.strip() and not line.startswith('#'))
 before=max((v for v in (re.search(r'\d\.\d\d',name).group() for name in sums) if v<current),default=None)
 for path in texts():
  text=path.read_text(encoding='utf-8');rel=path.relative_to(dist)
  wrong=sorted({t for t in tagged.findall(text) if t!='?v='+tag()})
  if wrong:errors.append(f'{rel} asks for {", ".join(wrong)} but the font is {current}. Run development-display/shell.py.')
  if linked.search(text):errors.append(f'{rel} links an unversioned font')
  if set(webfolder.findall(text))-{f'release/{current}/'}:errors.append(f'{rel} links a different webfont release. Run development-display/shell.py.')
  old=sorted(set(named.findall(text))-{archive()})
  if old and rel.as_posix() not in history:errors.append(f'{rel} offers {", ".join(old)} but the font is {current}. Run development-display/shell.py.')
 for rel in stale:
  if before and re.search(r'(?<![\d.])'+re.escape(before)+r'(?!\d)',(root/rel).read_text(encoding='utf-8')):errors.append(f'{rel} still says {before} in a sentence or a file name. The font is {current}.')
 for rel in spoken:
  if current not in (root/rel).read_text(encoding='utf-8'):errors.append(f'{rel} names a release, and it is not {current}. Read it through and bring it up to date.')
 redirect=f'/WaltzWorks-Display.zip /{archive()}.zip 302'
 if not (dist/'_redirects').exists() or redirect not in (dist/'_redirects').read_text().splitlines():
  errors.append(f'The latest ZIP redirect should be {redirect}')
 for name,was in sums.items():
  if name.endswith('.ttf'):
   pack=(dist/name).with_suffix('.zip')
   if pack.name not in sums:errors.append(f'{pack.name} has no published checksum.')
   try:
    with ZipFile(pack) as z:
     if sha(z.read(name))!=was:errors.append(f'{pack.name} is not the {name} that was published.')
   except (BadZipFile,KeyError,OSError) as e:errors.append(f'Cannot read {name} from {pack.name}: {e}')
   continue
  if not (name.startswith('release/') or name.endswith('.zip')):continue
  if not (dist/name).is_file():errors.append(f'{name} is gone. Other sites link that address; it stays forever.')
  elif sha(dist/name)!=was:errors.append(f'{name} is not the file that was published. A release never changes once it is out.')
 for name in webfonts:
  if f'release/{current}/{name}' not in sums:errors.append(f'release/{current}/{name} is not listed in published.sha256. Run web-release.py, then release.py publish.')
  elif sha(dist/name)!=sums[f'release/{current}/{name}']:errors.append(f'{name} differs from the published {current} webfont.')
 if sums.get(archive()+'.ttf')!=now:
  errors.append(f'WaltzWorks-Display.ttf says it is {current}, but {"that release was published as a different file" if archive()+".ttf" in sums else "no such release is listed in published.sha256"}. A changed font needs a new version: set it in build.py, rebuild, and add the new line.')
 for rel,note in (json.loads(generated.read_text()) if generated.exists() else {}).items():
  path=root/rel
  if not path.is_file():errors.append(f'{rel} is listed in generated.json but missing')
  elif note['font']!=now:errors.append(f'{rel} was made from an older font. Run {note["by"]}.')
  elif note['sha256']!=sha(path):errors.append(f'{rel} changed since {note["by"]} last wrote it. Run it again.')
 return errors
if __name__=='__main__':
 if sys.argv[1:2]==['publish']:
  # Once per release, when the font is final: from here on this version may never change.
  if archive()+'.ttf' in published.read_text():sys.exit(f'{version()} is already published. A changed font needs a new version.')
  pack=dist/(archive()+'.zip')
  with ZipFile(pack) as z:
   if z.read(archive()+'.ttf')!=font.read_bytes() or z.read('OFL.txt')!=(root/'OFL.txt').read_bytes():
    sys.exit('The ZIP does not contain the current font and licence. Run web-release.py first.')
  line='\n'.join([f'{sha(font)}  {archive()}.ttf',f'{sha(pack)}  {pack.name}',*(f'{sha(copy)}  {copy.relative_to(dist).as_posix()}' for copy in keep())])
  published.write_text(published.read_text().rstrip('\n')+'\n'+line+'\n');print(line)
 elif sys.argv[1:2]==['record']:
  # Only for a file that was checked by hand because its generator cannot run here.
  old=json.loads(generated.read_text()) if generated.exists() else {}
  for path in sys.argv[2:]:
   rel=Path(path).resolve().relative_to(root).as_posix()
   record(path,by=old.get(rel,{}).get('by','hand'),note='Recorded by hand, not by running the generator.')
 else:
  found=problems()
  if found:sys.exit('\n'.join(found))
  print('Release',version(),'tag',tag(),'· tags agree, published releases unchanged, generated files current.')
