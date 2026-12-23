from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from pathlib import Path
from itertools import product
import json
p=Path(__file__).parent; path=p/'WaltzWork-0.7-VF.ttf';f=TTFont(path);cmap=f.getBestCmap();axis=f['fvar'].axes
seen=set();chars=[]
for cp,g in sorted(cmap.items()):
 if g not in seen and cp>32 and cp!=160:seen.add(g);chars.append(chr(cp))
base=[a.defaultValue for a in axis]; mins=[a.minValue for a in axis];maxs=[a.maxValue for a in axis]
locations=[]
for w in range(100,1001,100):locations.append([w]+base[1:])
for i in range(1,4):
 for v in (mins[i],maxs[i]):
  point=base[:];point[i]=v;locations.append(point)
for corners in product([0,1],repeat=4):locations.append([maxs[i] if c else mins[i] for i,c in enumerate(corners)])
locations += [[250,93,1,-45],[775,128,7,45],[500,118,5,20]]
label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
fonts=[]; issues=[]
for loc in locations:
 t=ImageFont.truetype(str(path),size=60);t.set_variation_by_axes(loc);fonts.append(t)
 for c in chars:
  if not t.getmask(c).getbbox():issues.append({'loc':loc,'char':c,'issue':'empty mask'})
# all unique encoded outlines on actual font (sample key extrema and axis variants)
for page in range((len(chars)+23)//24):
 batch=chars[page*24:page*24+24];W=1700;H=80+len(locations)*76;cell=(W-205)//len(batch);im=Image.new('RGB',(W,H),'#f8f7f2');d=ImageDraw.Draw(im)
 d.text((15,10),f'WALTZ WORK 07 — MASTER + EXTREME GLYPH AUDIT {page+1}',font=label,fill='#202020')
 for i,c in enumerate(batch):d.text((205+i*cell+cell/2,45),f'{ord(c):04X}',font=label,fill='#555555',anchor='mm')
 for j,(loc,t) in enumerate(zip(locations,fonts)):
  y=65+j*76;d.text((10,y+40),' / '.join(str(round(x,1))for x in loc),font=label,fill='#b44223');d.line((10,y+74,W-10,y+74),fill='#d2d2d2')
  for i,c in enumerate(batch):
   x=205+i*cell+cell/2;b=t.getbbox(c,anchor='ms');alt=t
   if b[2]-b[0]>cell-4:
    alt=ImageFont.truetype(str(path),size=max(12,int(60*(cell-4)/(b[2]-b[0]))));alt.set_variation_by_axes(loc)
   d.text((x,y+62),c,font=alt,fill='#171717',anchor='ms')
 im.save(p/f'audit-v07-{page+1:02}.png')
# Compact word mark visual proof for all locations; Polish string tests alternates & native coverage.
W=1700;H=60+len(locations)*130;im=Image.new('RGB',(W,H),'#f8f7f2');d=ImageDraw.Draw(im)
d.text((15,10),'WALTZ WORK 07 — AXIS COMBINATIONS / WEIGHT WIDTH CUTTER ECCENTRICITY',font=label,fill='#202020')
for j,(loc,t) in enumerate(zip(locations,fonts)):
 y=40+j*130;d.text((12,y+35),' / '.join(str(round(x,1))for x in loc),font=label,fill='#b44223')
 for i,line in enumerate(['WALTZ WORK / ZAŻÓŁĆ GĘŚLĄ JAŹŃ','AYMWV NP [20-37] O/S']):d.text((205,y+55*i),line,font=t,fill='#191919',features=['calt','kern','dlig'])
 d.line((10,y+128,W-10,y+128),fill='#d2d2d2')
im.save(p/'audit-v07-words.png')
report={'axes':[[a.axisTag,a.minValue,a.defaultValue,a.maxValue]for a in axis],'glyphs':len(f.getGlyphOrder()),'cmap':len(cmap),'dynamicGlyphs':sum(bool(v)for v in f['gvar'].variations.values()),'maskChecks':len(locations)*len(chars),'emptyMasks':issues,'testedLocations':locations,'gsub':[r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord],'gpos':[r.FeatureTag for r in f['GPOS'].table.FeatureList.FeatureRecord],'polish':all(ord(c) in cmap for c in 'ĄĆĘŁŃÓŚŹŻąćęłńóśźż')}
(p/'font-validation-v07.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print('mask checks',report['maskChecks'],'issues',len(issues),flush=True)
# Check each individual axis is nontrivial on actual font coordinates.
action={}
for i,a in enumerate(axis):
 x=base[:];x[i]=mins[i];y=base[:];y[i]=maxs[i];t=ImageFont.truetype(str(path),size=120);t.set_variation_by_axes(x);m=t.getmask('WALTZ WORK');t.set_variation_by_axes(y);n=t.getmask('WALTZ WORK');action[a.axisTag]={'visiblyChanges':bytes(m)!=bytes(n),'lowMaskSize':m.size,'highMaskSize':n.size}
report['axisEffects']=action
for tag,char,altcount in [('cv01','A',2),('cv02','Y',2),('cv03','M',2),('cv04','W',3),('cv05','V',2),('cv06','N',1),('cv07','P',1)]:
 t=fonts[3];before=t.getmask(char);after=t.getmask(char,features=[tag+'=1']);assert bytes(before)!=bytes(after),(tag,char)
report['independentVariantsProbed']=True
# Full TT instantiation at two dense cross-axis locations, no remaining fvar.
for i,loc in enumerate([locations[-2],locations[-1],locations[16],locations[31]]):
 inst=instantiateVariableFont(f,{a.axisTag:v for a,v in zip(axis,loc)},inplace=False);out=p/'font-masters-v07'/f'QA-{i}.ttf';inst.save(out);t=TTFont(out);assert t.getBestCmap()==cmap and 'fvar' not in t
report['checkedStaticInstantiations']=4
(p/'font-validation-v07.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print('DONE',action,flush=True)
