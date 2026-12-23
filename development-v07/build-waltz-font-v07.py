from pathlib import Path
import json, re, math, copy, os, unicodedata
import numpy as np
from scipy.optimize import linear_sum_assignment
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.varLib import build as buildVF
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup
from fontTools.ttLib.tables import otTables as ot
from collections import Counter, defaultdict

ROOT=Path(__file__).parent
OLD=ROOT.parent/'dist/specimen/assets/HutaKrolewska-V5.1-VF.ttf'
DATA=json.loads((ROOT/'font-geometry-v07.json').read_text())
WEIGHTS=list(DATA['masters']); LOCATIONS=DATA['locations']; AXES=DATA['axes']; DEFAULT='400'; UPM=1400; SCALE=10
FAMILY='Waltz Work 07'
def locdist(a,b):
    return math.sqrt(sum(((LOCATIONS[a][axis['name']]-LOCATIONS[b][axis['name']])/(axis['max']-axis['min']))**2 for axis in AXES))
STYLES={100:'Hairline',200:'Extra Light',300:'Light',400:'Regular',500:'Medium',600:'Semi Bold',700:'Bold',800:'Extra Bold',900:'Black',1000:'Ultra'}
old=TTFont(OLD)
original_map=old.getBestCmap()

class PolyPen(BasePen):
    def __init__(self):
        super().__init__(None); self.ps=[]; self.out=[]
    def _moveTo(self,p): self.ps=[p]
    def _lineTo(self,p): self.ps.append(p)
    def _qCurveToOne(self,p1,p2):
        p0=np.array(self.ps[-1]);p1=np.array(p1);p2=np.array(p2)
        n=max(3,min(32,math.ceil((np.linalg.norm(p1-p0)+np.linalg.norm(p2-p1))/1.3)))
        for t in np.linspace(0,1,n+1)[1:]: self.ps.append(tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2))
    def _curveToOne(self,p1,p2,p3):
        p0=np.array(self.ps[-1]);p1=np.array(p1);p2=np.array(p2);p3=np.array(p3)
        n=max(6,min(44,math.ceil(sum(np.linalg.norm(b-a) for a,b in zip([p0,p1,p2],[p1,p2,p3]))/1.3)))
        for t in np.linspace(0,1,n+1)[1:]: self.ps.append(tuple((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3))
    def _closePath(self):
        if len(self.ps)>2: self.out.append(np.array(self.ps,dtype=float))
        self.ps=[]
    def _endPath(self): self._closePath()
def area(p): return .5*np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
def contains(p,q):
    a=p;b=np.roll(p,-1,axis=0)
    den=b[:,1]-a[:,1]
    crossing=(a[:,1]>q[1])!=(b[:,1]>q[1])
    xcross=np.divide((b[:,0]-a[:,0])*(q[1]-a[:,1]), den,out=np.zeros_like(den),where=np.abs(den)>1e-12)+a[:,0]
    return bool(np.sum(crossing&(q[0]<xcross))%2)
def parse(d):
    pen=PolyPen();parse_path(d,pen)
    out=[]
    for p in pen.out:
        if np.linalg.norm(p[0]-p[-1])<1e-8:p=p[:-1]
        if len(p)>2 and abs(area(p))>.015:out.append(p)
    # Determine nesting using first contour point; all outer contours clockwise after y flip.
    res=[]
    for p in out:
        depth=sum(contains(q,p[0]) for q in out if q is not p and abs(area(q))>abs(area(p))+.001)
        sign=1 if depth%2==0 else -1
        if np.sign(area(p))!=sign:p=p[::-1].copy()
        res.append((sign,p))
    return res
def length(p): return np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1).sum()
def attr(p,w):
    mn=p.min(0); mx=p.max(0); c=(mn+mx)*.5
    return np.array([c[0]/max(w,1),c[1]/100,(mx[0]-mn[0])/max(w,1),(mx[1]-mn[1])/100,math.sqrt(abs(area(p)))/100])
def sample(p,n):
    p=np.vstack([p,p[0]])
    steps=np.linalg.norm(np.diff(p,axis=0),axis=1); ds=np.r_[0,np.cumsum(steps)]
    # remove duplicate knots
    keep=np.r_[True,np.diff(ds)>1e-9]; ds=ds[keep];p=p[keep]
    x=np.linspace(0,ds[-1],n,endpoint=False)
    return np.column_stack([np.interp(x,ds,p[:,j]) for j in range(2)])
def normal(p):
    return (p-p.mean(0))/np.maximum(np.ptp(p,axis=0),1.0)
def match_phase(p,ref):
    p0=normal(p);r0=normal(ref);n=len(p)
    # FFT circular correlation sums over x/y
    corr=np.fft.ifft(np.sum(np.fft.fft(r0,axis=0)*np.conj(np.fft.fft(p0,axis=0)),axis=1)).real
    shift=int(np.argmax(corr))
    return np.roll(p,shift,axis=0)

issues=[]; fallback=[]
TARGET=os.getenv('WALTZ_PATCH','')
if TARGET and (ROOT/'font-build-report.json').exists():
    prior=json.loads((ROOT/'font-build-report.json').read_text());issues=[i for i in prior.get('topologyChanges',[]) if unicodedata.normalize('NFD',i['glyph'])[0] not in TARGET];fallback=prior.get('fallbacks',[])
def glyph_masters(key):
    paths={};widths={}
    for weight in WEIGHTS:
        g=DATA['masters'][str(weight)].get(key)
        if g and g.get('path'): 
            try: paths[weight]=parse(g['path']);widths[weight]=g['w']
            except Exception as e: issues.append({'glyph':key,'weight':weight,'parse':str(e)})
    if not paths:return None
    if len(paths)!=len(WEIGHTS):
        fallback.append({'glyph':key,'reason':'missing master(s)','weights':sorted(set(WEIGHTS)-set(paths))})
        for weight in WEIGHTS:
            if weight not in paths:
                near=min(paths,key=lambda x:locdist(x,weight)); paths[weight]=paths[near];widths[weight]=widths[near]
    # Track topology and match contours by center and dimensions, separately for holes.
    assignments={w:[] for w in WEIGHTS}
    for sign in [1,-1]:
        cs={w:[p for sg,p in paths[w] if sg==sign] for w in WEIGHTS}
        if max(len(x) for x in cs.values())==0:continue
        basis=max(WEIGHTS,key=lambda w:(len(cs[w]),-locdist(w,DEFAULT)))
        refs=sorted(cs[basis], key=lambda p:(round(float(p[:,1].mean()),3),round(float(p[:,0].mean()),3)))
        if any(len(cs[w])!=len(refs) for w in WEIGHTS):
            issues.append({'glyph':key,'contourType':'outer' if sign==1 else 'hole','counts':{w:len(cs[w]) for w in WEIGHTS}})
        aligned={w:[None]*len(refs) for w in WEIGHTS}
        for w in WEIGHTS:
            if not cs[w]:continue
            x=np.array([attr(p,widths[basis]) for p in refs]); y=np.array([attr(p,widths[w]) for p in cs[w]])
            cost=np.linalg.norm((x[:,None,:]-y[None,:,:])*np.array([4,4,1,1,1]),axis=2)
            ii,jj=linear_sum_assignment(cost)
            for i,j in zip(ii,jj):aligned[w][i]=cs[w][j]
        for i,ref in enumerate(refs):
            perimeters=[length(aligned[w][i]) for w in WEIGHTS if aligned[w][i] is not None]
            n=max(12,min(300,int(math.ceil(max(perimeters)/1.35))))
            n=4*math.ceil(n/4)
            basep=aligned.get(DEFAULT,[None]*len(refs))[i]
            reference=sample(basep if basep is not None else ref,n)
            for w in WEIGHTS:
                p=aligned[w][i]
                if p is None:
                    near=min((j for j in WEIGHTS if aligned[j][i] is not None),key=lambda j:locdist(j,w))
                    # Closing a disappearing counter at its previous centroid; no invented visible shape.
                    cen=np.mean(aligned[near][i],axis=0);cen[0]*=widths[w]/max(widths[near],.1)
                    pp=np.repeat(cen[None],n,axis=0)
                else:pp=match_phase(sample(p,n),reference)
                assignments[w].append(pp)
    return assignments,widths

# Retain original glyph identities for historical features and standard aliases.
gmap={};cmap={32:'space',160:'space'};order=['.notdef','space']; generated={}
def name_for(c,alt,main):
    oldname=original_map.get(ord(c)) if len(c)==1 else None
    if not main and len(c)==1 and c in 'AYMWVNP':return f'{c}.{alt}'
    if oldname and main:return oldname
    if c=='O/S':return 'OSFraction'
    if len(c)==1:return UV2AGL.get(ord(c),f'uni{ord(c):04X}')
    return 'seq_'+'_'.join(f'{ord(k):04X}' for k in c)
for entry in DATA['inventory']:
    c=entry['c'];key=f"{c}|{entry['alt']}";gname=name_for(c,entry['alt'],entry['isDefault'])
    if gname in order: continue
    affected=not TARGET or unicodedata.normalize("NFD",c)[0] in TARGET
    m=glyph_masters(key) if affected else None
    if affected and m is None:continue
    order.append(gname);gmap[key]=gname
    if m is not None:generated[gname]=m
    if entry['isDefault'] and len(c)==1:
        cmap[ord(c)]=gname
        if c.isupper() and len(c.lower())==1:cmap[ord(c.lower())]=gname
# Original box pieces use already-compatible legacy TT contours; retain exact shapes, clamp outside 200–800.
legacy=[g for g in old.getGlyphOrder() if g not in order and (g.startswith('box') or g.endswith('.box'))]
for g in legacy:order.append(g)
for n in ['bracketleft','bracketright']:
    if n not in order: order.append(n);legacy.append(n)
for c in ['[',']']:cmap[ord(c)]=original_map[ord(c)]
def tt_from_polys(polys,woff=75):
    pen=TTGlyphPen(None,outputImpliedClosingLine=True)
    for p in polys:
        if not len(p): continue
        pts=np.rint(np.column_stack([p[:,0]*SCALE+woff,(100-p[:,1])*SCALE])).astype(int)
        pen.moveTo(tuple(pts[0]))
        for x in pts[1:]:pen.lineTo(tuple(x))
        pen.closePath()
    return pen.glyph()
def glyph_notdef():
    # Geometric empty-frame .notdef, not a substitute for any supported character.
    p=TTGlyphPen(None)
    for pts in [[(75,0),(75,1000),(675,1000),(675,0)],[(150,100),(600,100),(600,900),(150,900)]]:
        p.moveTo(pts[0]);[p.lineTo(x) for x in pts[1:]];p.closePath()
    return p.glyph()
def metrics_for(glyph,advance):
    if not glyph.numberOfContours:return (round(advance),0)
    return (round(advance),min(int(x) for x,y in glyph.coordinates))
# Generate actual regular pair optically, conservative enough for all weights.
pairs={}
for x in DATA['kern']:
    a,b=gmap.get(x['a']),gmap.get(x['b'])
    if not a or not b:continue
    v=round(-min(24,x['k']*.86)*SCALE)
    if v<-5:pairs[a,b]=v
# Make wordmark spacing intentionally balanced; letters already have sidebearings.
pairs.update({('W','A'):-85,('A','L'):-65,('L','T'):-145,('T','Z'):-45,('W','O'):-15,('O','R'):-12,('R','K'):-20})
# Kerning must not overrun letter bounds or create exact touching at extreme masters.
fea='languagesystem DFLT dflt; languagesystem latn dflt; languagesystem latn PLK; feature kern {\n'
fea+='\n'.join(f'pos {a} {b} {v};' for (a,b),v in sorted(pairs.items()) if a in order and b in order)+'\n} kern;'
# Reuse V5.1 historical contextual substitution and stylistic sets, with all original feature targets.
missing_gsub=set(old.getGlyphOrder())-set(order)
retained_legacy_misc=[]
for name in missing_gsub:
    if name.startswith(('A.', 'M.', 'N.', 'P.', 'V.', 'W.', 'Y.')):
        order.append(name);legacy.append(name);retained_legacy_misc.append(name)
masterdir=ROOT/'font-masters-v07';masterdir.mkdir(exist_ok=True)
doc=DesignSpaceDocument()
for a in AXES:
    axis=AxisDescriptor();axis.name=a['name'];axis.tag=a['tag'];axis.minimum=a['min'];axis.maximum=a['max'];axis.default=a['default'];doc.addAxis(axis)
legacy_instances={}
for weight in WEIGHTS:
    shapes={'.notdef':glyph_notdef(),'space':TTGlyphPen(None).glyph()}
    metrics={'.notdef':(750,75),'space':(440,0)}
    for gname,(ms,ws) in generated.items():
        shape=tt_from_polys(ms[weight]);shapes[gname]=shape;metrics[gname]=metrics_for(shape,ws[weight]*10+150)
    w=LOCATIONS[weight]['Weight']; wc=max(200,min(800,w))
    path=masterdir/f'WaltzWork-{weight}.ttf'
    if TARGET:
        f=TTFont(path);assert f.getGlyphOrder()==order
        for n in generated:f['glyf'][n]=shapes[n];f['hmtx'][n]=metrics[n]
        f.save(path)
    else:
        if wc not in legacy_instances:legacy_instances[wc]=instantiateVariableFont(old,{'wght':wc},inplace=False)
        inst=legacy_instances[wc]
        for name in legacy:
            shapes[name]=copy.deepcopy(inst['glyf'][name]);metrics[name]=inst['hmtx'][name]
        # fontBuilder inserts required head/OS2/name/post and computes real bounds.
        fb=FontBuilder(UPM,isTTF=True)
        fb.setupGlyphOrder(order);fb.setupCharacterMap(cmap);fb.setupGlyf(shapes);fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=1550,descent=-380)
        fb.setupNameTable({'familyName':FAMILY,'styleName':STYLES[w],'uniqueFontIdentifier':f'WaltzWork-Dev7-{STYLES[w]}','fullName':FAMILY+' '+STYLES[w],'psName':'WaltzWork07-'+STYLES[w].replace(' ',''),'version':'Version 0.700'})
        fb.setupOS2(sTypoAscender=1550,sTypoDescender=-380,usWinAscent=1700,usWinDescent=420,sxHeight=1000,sCapHeight=1000,usWeightClass=min(1000,w))
        fb.setupPost(keepGlyphNames=True)
        path=masterdir/f'WaltzWork-{weight}.ttf'
        fb.font.save(path)
    source=SourceDescriptor();source.path=str(path);source.name=str(weight);source.familyName=FAMILY;source.styleName=STYLES[w];source.location=LOCATIONS[weight]
    if weight==DEFAULT:source.copyInfo=source.copyLib=source.copyFeatures=True
    doc.addSource(source)
    if weight.isdigit():
        ins=InstanceDescriptor();ins.familyName=FAMILY;ins.styleName=STYLES[w];ins.name=FAMILY+' '+STYLES[w];ins.location=LOCATIONS[weight];doc.addInstance(ins)
    print('master',weight,len(shapes),flush=True)
doc.write(masterdir/'WaltzWork.designspace')
vf,model,masters=buildVF(doc, optimize=not bool(os.getenv("WALTZ_FAST")))
# OpenType tables are added after interpolation to preserve exact historical substitutions.
vf['GSUB']=copy.deepcopy(old['GSUB'])
for fr in vf['GSUB'].table.FeatureList.FeatureRecord:
    params=fr.Feature.FeatureParams
    if params is not None and hasattr(params,'UINameID'):
        label=old['name'].getDebugName(params.UINameID) or fr.FeatureTag
        params.UINameID=vf['name'].addName(label)

addOpenTypeFeaturesFromString(vf,fea,tables={'GPOS'})
# Optional historical O/S fraction discretionary ligature.
if 'OSFraction' in order:
    table=vf['GSUB'].table
    lookup=buildLookup([buildLigatureSubstSubtable({('O','slash','S'):'OSFraction'})])
    idx=len(table.LookupList.Lookup);table.LookupList.Lookup.append(lookup);table.LookupList.LookupCount+=1
    rec=ot.FeatureRecord();rec.FeatureTag='dlig';rec.Feature=ot.Feature();rec.Feature.FeatureParams=None;rec.Feature.LookupCount=1;rec.Feature.LookupListIndex=[idx]
    records=table.FeatureList.FeatureRecord; oldindex=len(records);records.append(rec);table.FeatureList.FeatureCount=len(records)
    for sr in table.ScriptList.ScriptRecord:
        langs=[sr.Script.DefaultLangSys]+[l.LangSys for l in sr.Script.LangSysRecord]
        for l in langs:
            if l is not None:l.FeatureIndex.append(oldindex);l.FeatureCount=len(l.FeatureIndex)
    indices=sorted(range(len(records)),key=lambda i:records[i].FeatureTag)
    table.FeatureList.FeatureRecord=[records[i] for i in indices];remap={i:j for j,i in enumerate(indices)}
    for sr in table.ScriptList.ScriptRecord:
        for l in [sr.Script.DefaultLangSys]+[x.LangSys for x in sr.Script.LangSysRecord]:
            if l is not None:
                l.FeatureIndex=sorted(remap[i] for i in l.FeatureIndex)
                if l.ReqFeatureIndex!=65535:l.ReqFeatureIndex=remap[l.ReqFeatureIndex]

# Character variants (independent selectors), one feature per glyph.
from fontTools.otlLib.builder import buildAlternateSubstSubtable
variants=[('cv01','A',['A.0','A.2']),('cv02','Y',['Y.1','Y.2']),('cv03','M',['M.1','M.2']),('cv04','W',['W.1','W.2','W.3']),('cv05','V',['V.1','V.2']),('cv06','N',['N.1']),('cv07','P',['P.1'])]
table=vf['GSUB'].table
for tag,source,alts in variants:
    assert source in order and all(g in order for g in alts)
    lookup=buildLookup([buildAlternateSubstSubtable({source:alts})])
    idx=len(table.LookupList.Lookup);table.LookupList.Lookup.append(lookup);table.LookupList.LookupCount+=1
    rec=ot.FeatureRecord();rec.FeatureTag=tag;rec.Feature=ot.Feature();rec.Feature.LookupCount=1;rec.Feature.LookupListIndex=[idx]
    params=ot.FeatureParamsCharacterVariants();params.Format=0
    params.FeatUILabelNameID=vf['name'].addName(source+' alternatives')
    params.FeatUITooltipTextNameID=vf['name'].addName('Choose an independent '+source+' alternate')
    params.SampleTextNameID=vf['name'].addName(source)
    labels={'A':['Compact A','Extended A'],'Y':['Wide Y','Extended Y'],'M':['Wide M','Extended M'],'W':['Classic W','Wide W','Extended W'],'V':['Wide V','Extended V'],'N':['Projecting N'],'P':['Open P']}[source]
    label_ids=[vf['name'].addName(label) for label in labels]
    params.NumNamedParameters=len(label_ids);params.FirstParamUILabelNameID=label_ids[0];params.Character=[ord(source),ord(source.lower())];params.CharCount=2
    rec.Feature.FeatureParams=params
    records=table.FeatureList.FeatureRecord;oldindex=len(records);records.append(rec);table.FeatureList.FeatureCount=len(records)
    for sr in table.ScriptList.ScriptRecord:
        for l in [sr.Script.DefaultLangSys]+[ls.LangSys for ls in sr.Script.LangSysRecord]:
            if l is not None:l.FeatureIndex.append(oldindex);l.FeatureCount=len(l.FeatureIndex)
indices=sorted(range(len(records)),key=lambda i:records[i].FeatureTag)
table.FeatureList.FeatureRecord=[records[i] for i in indices];remap={i:j for j,i in enumerate(indices)}
for sr in table.ScriptList.ScriptRecord:
    for l in [sr.Script.DefaultLangSys]+[ls.LangSys for ls in sr.Script.LangSysRecord]:
        if l is not None:
            l.FeatureIndex=sorted(remap[i] for i in l.FeatureIndex)
            if l.ReqFeatureIndex!=65535:l.ReqFeatureIndex=remap[l.ReqFeatureIndex]

# Standard family name, all-caps display. No license assumption for user-authored font.
vf['name'].setName('Waltz Work 07 Variable development preview',3,3,1,0x409)
vf['name'].setName('WaltzWork07-Variable',6,3,1,0x409)
vf['name'].setName('Waltz Work 07',16,3,1,0x409)
vf['name'].setName('Regular',17,3,1,0x409)
vf['name'].setName('A display typeface based on the project’s historical Huta steel-lettering outlines. Development preview.',10,3,1,0x409)
vf['OS/2'].usWeightClass=400
out=ROOT/'WaltzWork-0.7-VF.ttf';vf.save(out)
report={'glyphCount':len(order),'codepoints':len(cmap),'axes':AXES,'masterLocations':LOCATIONS,'masters':WEIGHTS,'topologyChanges':issues,'fallbacks':fallback,'retainedBoxGlyphs':legacy,'pairCount':len(pairs),'polish':{c:ord(c) in cmap for c in 'ĄĆĘŁŃÓŚŹŻąćęłńóśźż'}}
(ROOT/'font-build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('DONE',out,report['glyphCount'],report['codepoints'],'topology changes',len(issues),flush=True)
