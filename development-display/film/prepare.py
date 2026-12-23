from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from pathlib import Path
from json import dumps,loads
from shutil import copyfile
from xml.etree import ElementTree as ET
import re
from zipfile import ZipFile

base=Path(__file__).resolve().parents[2]/'dist'
for revision in ('0.81','0.82','0.83','0.84','0.85','0.86'):
 stem='WaltzWork-Display-'+revision
 with ZipFile(base/(stem+'.zip')) as archive:
  Path(stem+'.ttf').write_bytes(archive.read(stem+'.ttf'))
for k in ('0.80','0.81a'):
 fn=Path.cwd()/('WaltzWork-Display-%s.ttf'%k)
 copyfile(Path(__file__).resolve().parent/'history-fonts'/fn.name,fn)
all_paths=[base/'specimen/assets/HutaKrolewska-V5.1-VF.ttf',*[base/f'WaltzWork-{s}-VF.ttf' for s in ('0.6','0.7','0.71')],*[Path.cwd()/('WaltzWork-Display-%s.ttf'%k) for k in ('0.80','0.81a','0.81','0.82','0.83','0.84','0.85','0.86')]]
manifest=[]
for p in all_paths:
 font=TTFont(p);n=font['name'].getDebugName
 axes={a.axisTag:list(map(int,[a.minValue,a.defaultValue,a.maxValue])) for a in font['fvar'].axes}
 chars=font.getBestCmap()
 loc={k:(550 if k=='wght' else ran[1]) for k,ran in axes.items()}
 gset=font.getGlyphSet(location=loc)
 version=n(5).split()[1]
 rec={'id':('HUTA 5.1' if version=='0.510' else 'WW '+version[:-1]+(' A' if '0.81a' in p.name else ' B' if version=='0.810' else '')),'version':version,'family':n(1),'glyphs':len(font.getGlyphOrder()),'path':str(p),'upm':font['head'].unitsPerEm,'cap':font['OS/2'].sCapHeight,'axes':axes,'location':loc,'bounds':{}}
 for c in 'HUTAKRÓL.NP28WOIGSM1234567890':
  if ord(c) not in chars:continue
  glyph=gset[chars[ord(c)]];pen=BoundsPen(gset);glyph.draw(pen)
  rec['bounds'][c]=[round(x,2) for x in pen.bounds]+[round(glyph.width,2)]
 manifest.append(rec);print(rec['id'],rec['glyphs'],loc,rec['bounds']['A'],rec['bounds']['K'])
Path('manifest.json').write_text(dumps(manifest,ensure_ascii=False,indent=1))
txt=(base/'specimen/registrations.js').read_text()
regs=loads(txt.split('window.WWPhotos = ')[-1].split(';\n')[0])
for reg in regs:
 reg['xywh']=[[c,l,t,r-l,b-t] for c,l,t,r,b in reg['items']]
 f=base/'specimen/layers'/(reg['id']+'.svg')
 reg['svg']=str(f);reg['photo']=str(base/'specimen'/reg['src'])
 reg['paths']=[]
 for el in ET.parse(f).getroot():
  vals=[float(x) for x in re.findall(r'-?[0-9]+[.]?[0-9]*',el.attrib['transform'])]
  reg['paths'].append({'x':vals[0],'y':vals[1],'scale':vals[2],'d':el.attrib['d']})
 assert len(reg['paths'])==len(reg['items'])
Path('registrations.json').write_text(dumps(regs,ensure_ascii=False,indent=1))
