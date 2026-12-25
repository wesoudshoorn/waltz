"""Rebuild Waltz Work Display from the live variable glyph source.

Python with numpy, scipy, fontTools, Node and cc are required.
fontTools must be 4.61.1 or older: 4.62.0 moved get_deltas_and_supports from
VariableScalar onto a new VariableScalarBuilder, and the rounding patch below
fails on it. See requirements.txt beside this file.
Run python development-display/build.py. Intermediates stay in a temporary directory.
"""
import argparse
import sys, copy, json, os, subprocess, tempfile, ctypes, itertools, unicodedata
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from spacing import compile_pairs, tail
from scipy.optimize import linear_sum_assignment
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, GlyphComponent, UNSCALED_COMPONENT_OFFSET
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--curves',type=Path,metavar='DIR',
                    help='Build the native bowl proof in DIR without changing the release')
proof=parser.parse_args().curves
base=Path(__file__).resolve().parent
dist=base.parent/'dist'
tmp=tempfile.TemporaryDirectory()
work=Path(os.getenv('WW_WORK',tmp.name))
if proof:
 proof.mkdir(parents=True,exist_ok=True)
 work=work/'curves'
work.mkdir(parents=True,exist_ok=True)
tags=dict(zip('AYMWVNPHILTE', [f'cv{i:02}' for i in range(1,13)]))
wts=[400,100,200,600,800,900,950,1000]
# Default first. Each cut retains its own bowl construction at RNDS=50.
grid=list(itertools.product(wts,[100,80,125]))
# The crossbar strokes are straight and independent of the bowl masters.
loc=[(w,d,r,lift) for r,lift in [(50,0),(0,0),(60,0),(50,100)] for w,d in grid]
source=TTFont(dist/'WaltzWork-0.71-VF.ttf')
target=proof/'WaltzWork-Curves.ttf' if proof else dist/'WaltzWork-Display.ttf'
subprocess.run(['cc','-fPIC','-shared','-O3',str(base/'align.c'),'-o',str(work/'align.so'),'-lm'],check=True)
align=ctypes.CDLL(str(work/'align.so'))
# align.c explains: the font must not depend on the machine that builds it.
assert align.exact(),'align.c: doubles are not rounded the IEEE 754 way here, so the build would not be reproducible'
warp=align.warp
# The version is written here and nowhere else. The site, the download name and the
# ?v= tag on every font address read it back from the built font (release.py).
revision='0.880'
# The build date, fixed so the same source gives the same file byte for byte on any
# machine, with no setting to remember. Move it along with the version.
import calendar
os.environ.setdefault('SOURCE_DATE_EPOCH',str(calendar.timegm((2026,12,24,0,0,0))))
warp.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_double]
warp.restype=None
def extract(a):
 w,d,r,lift=a;path=work/(f'bar-{w}-{d}.json' if lift else f'{w}-{d}-{r}.json')
 if not path.exists() or not os.getenv('WW_CACHE'):
  subprocess.run(['node',str(base/'export.cjs'),str(w),str(d),str(path),str(r),str(lift)]+(['--curves'] if proof else []),check=True)
 return json.loads(path.read_text())
with ThreadPoolExecutor(max_workers=5) as pool:
 data=list(pool.map(extract,loc))
 for j in range(len(grid)):data[j+3*len(grid)]={**data[j],**data[j+3*len(grid)]}
print('Locations ready',len(loc),'glyphs',len(data[0]),flush=True)
def ringinfo(r):
 p=r[:,2:4];area=((p[:,0]-np.roll(p[:,0],-1))*(p[:,1]+np.roll(p[:,1],-1))).sum()/2
 lo=p.min(axis=0);hi=p.max(axis=0)
 return [np.sign(area)*3,*(lo+hi)/200,*((hi-lo)/100),abs(area)**.5/100]
def corner_match(ms,variable):
 r=ms[0]; vv=[]
 for b in ms:
  out=np.empty(2*(len(r)+len(b))+1,dtype=np.int32)
  warp(r.ctypes.data,len(r),b.ctypes.data,len(b),out.ctypes.data,.85 if variable else .055)
  groups=[[] for _ in r]
  for i,j in out[1:1+2*out[0]].reshape(-1,2)[::-1]:groups[i].append(j)
  vv.append(groups)
 lens=[max(map(len,gr)) for gr in zip(*vv)]
 allrows=[]
 for b,g in zip(ms,vv):
  # A rounded inner corner can be a single quadratic in the square
  # master and a dozen short arcs in the round master. Subdivide the
  # original quadratic exactly over the full matching run. Collapsing it
  # into the last slot instead would create a step inside the counter.
  slots=[]
  for i,js in enumerate(g):
   slots.extend([js[0]]*(lens[i]-len(js)))
   slots.extend(js)
  n=len(slots)
  # Line endpoints of a nearly square counter must stay paired with
  # the same tangency at every radius, including the wrap-around edge.
  # Snap long straight runs to their matching reference edge.
  if variable and len(r)>len(b)+5:
   refPts=np.array([pt[2:4] for pt,count in zip(r,lens) for _ in range(count)])
   refDist=np.linalg.norm(np.roll(refPts,-1,axis=0)-refPts,axis=1)
   for i,k in enumerate(slots):
    j=slots[(i+1)%n]
    if j==k or np.linalg.norm(b[j,2:4]-b[k,2:4])<6:continue
    win=range(i-3,i+4)
    peak=max(win,key=lambda z:refDist[z%n])
    if refDist[peak%n]<4:continue
    if peak>i and all(slots[z%n]==j for z in range(i+1,peak+2)):
     for z in range(i+1,peak+1):slots[z%n]=k
    if peak<i and all(slots[z%n]==k for z in range(peak,i+1)):
     for z in range(peak+1,i+1):slots[z%n]=j
  rows=[None]*n
  for i,k in enumerate(slots):
   if slots[i-1]==k:continue
   m=1
   while m<n and slots[(i+m)%n]==k:m+=1
   if not variable and m>1:
    for j in range(m-1):rows[(i+j)%n]=np.tile(b[k,:2],3)
    rows[(i+m-1)%n]=b[k]
    continue
   if m==1:
    rows[i]=b[k]
    continue
   a,c,z=b[k].reshape(3,2)
   def at(t):return (1-t)**2*a+2*t*(1-t)*c+t*t*z
   pre=a
   for j in range(m):
    t=j/m
    control=pre+((1-t)*(c-a)+t*(z-c))/m
    post=at((j+1)/m)
    rows[(i+j)%n]=np.concatenate((pre,control,post))
    pre=post
  allrows.append(rows)
 q=np.array(allrows)
 # Straight turns and tiny setbacks can use a single on-curve vertex.
 curved=np.max(np.abs(q[:,:,:2]-q[:,:,2:4]),axis=(0,2))>.19
 mask=np.repeat(curved,3);mask[1::3]=True
 flags=np.ones(len(mask),dtype=np.uint8);flags[1::3]=~curved
 return q.reshape(len(q),-1,2)[:,mask,:],bytes(flags[mask])
def native_paths(key,entries):
 # An on-curve start and optional off-curve control per segment. The next
 # start is the endpoint, including across the closing edge.
 rows=[]
 for entry in entries:
  row=[]; flags=bytearray(); ends=[]
  for ring in entry['curves']:
   for i,seg in enumerate(ring):
    if len(seg) not in (2,3) or not np.allclose(seg[-1],ring[(i+1)%len(ring)][0],rtol=0,atol=1e-8):
     raise ValueError(f'{key}: disconnected curve at {i}')
    row.extend(seg[:-1])
    flags.extend([1,0] if len(seg)==3 else [1])
   ends.append(len(row)-1)
  if rows and (flags,ends)!=schedule:raise ValueError(f'{key}: incompatible curve schedule')
  schedule=bytes(flags),ends
  rows.append(row)
 pos=np.asarray(rows)*[10,-10]+[57,1000]
 if not np.isfinite(pos).all():raise ValueError(f'{key}: non-finite curve')
 # Suppress floating noise at exact half-grid positions before ties-to-even.
 pos=np.rint(np.round(pos,9)).astype(int)
 flags,ends=schedule
 start=0
 for end in ends:
  for i in range(start,end+1):
   if flags[i]:continue
   # A nonzero handle between identical rounded endpoints retraces itself.
   a=pos[:,i-1]; b=pos[:,start if i==end else i+1]
   collapsed=np.all(a==b,axis=1)
   pos[collapsed,i]=a[collapsed]
  start=end+1
 return pos,flags,ends,[round(e['w']*10+114) for e in entries]

def build_paths(key,drawings=data):
 entries=[d[key] for d in drawings]
 if proof and key in ('B|poster|0','8|poster|0','8|beam|0'):
  return native_paths(key,entries)
 def shape(e):return [np.ascontiguousarray(p,dtype='f8') for p in e['p'] if len(p)>=3]
 paths=list(map(shape,entries))
 perms=[np.array([ringinfo(r) for r in p]) for p in paths]
 def topology(m):return tuple(sorted(perms[m][:,0]))
 # Prevent colliding internal details in extreme currency/circled punctuation.
 # Use the closest compatible source master when topology would change.
 available=[i for i in range(len(loc)) if topology(i)==topology(0)]
 for m,(w,d,r,lift) in enumerate(loc):
  if topology(m)==topology(0):continue
  if proof and key=='⑳|poster|0':
   raise ValueError(f'{key}: topology changed at {loc[m]}')
  j=min(available,key=lambda i:((loc[i][0]-w)/6)**2+(d-loc[i][1])**2+(r-loc[i][2])**2)
  paths[m]=paths[j];perms[m]=perms[j];entries[m]=entries[j]
  substitutions[key].append([loc[m],loc[j]])
 if len(paths[0])>1:
  for i in range(1,len(paths)):
   _,indices=linear_sum_assignment(np.linalg.norm(perms[0][:,None,:]-perms[i][None,:,:],axis=2))
   paths[i]=[paths[i][j] for j in indices]
 pts=[];flags=b'';ends=[]
 for ms in zip(*paths):
  # Unchanged contours keep the previous release’s exact point layout.
  pairs=len(grid)
  varies=any(not np.array_equal(master,ms[i%pairs]) for i,master in enumerate(ms) if i>=pairs)
  arr,s=corner_match(ms if varies else ms[:pairs],varies)
  if not varies:arr=np.tile(arr,(4,1,1))
  pts.append(arr);flags+=s;ends.append(len(flags)-1)
 pos=np.concatenate(pts,axis=1)
 pos[:,:,0]=pos[:,:,0]*10+57
 pos[:,:,1]=1000-pos[:,:,1]*10
 widths=[round(g['w']*10+114) for g in entries]
 return np.rint(pos).astype(int),flags,ends,widths
def glyf(xys,flags,ends):
 g=Glyph();g.numberOfContours=len(ends);g.endPtsOfContours=ends
 g.coordinates=GlyphCoordinates(xys);g.flags=bytearray(flags)
 g.program=Program();g.program.fromBytecode(b'');return g
def root(c):return unicodedata.normalize('NFD',c)[0]
def keyname(c,cut,v):
 return (oldmap[ord(c)] if len(c)==1 else 'OSFraction')+('.beam' if cut=='beam' else '')+('.v'+v if v!='0' else '')
oldmap=source.getBestCmap()
glyphs={}; specs={}; substitutions=defaultdict(list)
for key in data[0]:
 c,cut,v=key.rsplit('|',2)
 gname=keyname(c,cut,v); specs[gname]=(c,cut,int(v))
 glyphs[gname]=build_paths(key)
from kinsert import paths
glyphs['K']=paths('B',loc)
glyphs['K.flat']=paths('D',loc)
specs['K.flat']=('K','poster',1)
orig,of,oe,ow=glyphs['uni0136']
assert len(oe)==2
n=oe[0]+1
for suffix in ['', '.flat']:
 xy,fl,ends,wd=glyphs['K'+suffix]
 mark=orig[:,:n,:].copy()
 assert mark[0,:,1].max()<=50
 mark[:,:,0]+=np.rint((np.array(wd)-np.array(ow))*.5).astype(int)[:,None]
 glyphs['uni0136'+suffix]=(np.concatenate((mark,xy),axis=1),of[:n]+bytes(fl),[n-1,n+ends[0]],wd)
specs['uni0136.flat']=('Ķ','poster',1)
print('Compatible outlines ready',len(glyphs),'exceptions',dict(substitutions),flush=True)
order=['.notdef','space',*glyphs]
boxes=[g for g in source.getGlyphOrder() if g.endswith('.box') or g.startswith('box')]
order.extend(boxes)
# ss12 is the last substitution. It sees the selected cut and variant, so
# all pre-existing feature tags remain independent of the pitch.
def fixed(a):
 w,d,lift=a;path=work/(f'monobar-{w}-{d}.json' if lift else f'mono{w}-{d}.json')
 if not path.exists() or not os.getenv('WW_CACHE'):
  subprocess.run(['node',str(base/'mono.cjs'),str(w),str(d),str(path),str(lift)],check=True)
 return json.loads(path.read_text())
with ThreadPoolExecutor(max_workers=5) as pool:
 # Only the wide M/W/A/V/Y/N/H/T/E variants are redrawn in a fixed cell.
 # They have no bowl changes. The other mono forms reference their variable base.
 unique_pairs=[(w,d,b) for b in (0,100) for w,d in grid]
 fixed_by_pair=dict(zip(unique_pairs,pool.map(fixed,unique_pairs)))
 for w,d in grid:
  record=fixed_by_pair[w,d,100]
  record['data']={**fixed_by_pair[w,d,0]['data'],**record['data']}
 fixed_data=[fixed_by_pair[w,d,b] for w,d,r,b in loc]
pitches=[m['pitch'] for m in fixed_data]
mono_drawings=[m['data'] for m in fixed_data]
redrawn={}
for key in mono_drawings[0]:
 name=keyname(*key.rsplit('|',2))
 redrawn[name]=build_paths(key,mono_drawings)
 for i,row in enumerate(redrawn[name][0]):
  row[:,0]+=int(round((pitches[i]-row[:,0].min()-row[:,0].max())/2))
mono_names=['space',*glyphs]
order.extend(n+'.mono' for n in mono_names)
# Keep original ink and centre each advance. For oversize marks such as
# circled numbers fit the entire symbol uniformly to preserve roundness.
def reference(name):
 return 'arrowleft' if name in ('arrowright','uni27B3') else name
def scale_for(name):
 pos=glyphs[reference(name)][0]
 ratios=[(p-44)/(row[:,0].max()-row[:,0].min()) for p,row in zip(pitches,pos)]
 return min(1,int(min(ratios)*16384)/16384)
scales={n:scale_for(n) for n in glyphs if n not in redrawn}
print('Mono fit',len(redrawn),'redrawn forms, reduced symbols:',[k for k,v in scales.items() if v!=1],flush=True)
def fixed_glyph(name,i):
 if name=='space':return Glyph(),0
 pitch=pitches[i]
 if name in redrawn:
  pos,flags,ends,_=redrawn[name]
  row=pos[i]
  return glyf(row.tolist(),flags,ends),int(row[:,0].min())
 component=GlyphComponent();component.glyphName=source_name=reference(name)
 component.flags=UNSCALED_COMPONENT_OFFSET
 scale=scales[name]
 sx=scale if source_name==name else -scale
 if scale!=1 or sx<0:component.transform=[[sx,0],[0,scale]]
 x=glyphs[source_name][0][i,:,0]
 component.x=round((pitch-(int(x.min())+int(x.max()))*sx)/2)
 component.y=round((1-scale)*500)
 g=Glyph();g.numberOfContours=-1;g.components=[component]
 lsb=round(component.x+(int(x.min()) if sx>0 else int(x.max()))*sx)
 return g,lsb

# Reuse an unaccented letter plus a detachable mark whenever both have
# the same points across every master. Attached ogoneks and cedillas stay
# whole. A one-unit tolerance covers independent rounding to the font grid.
pieces={}
marks={}
def displacement(pts,ref):
 if pts.shape!=ref.shape:return None
 diff=pts-ref
 delta=np.rint((diff.min(axis=1)+diff.max(axis=1))/2).astype(int)
 if np.max(np.abs(diff-delta[:,None,:]))<=1:return delta
def compact_accents(drawings,suffix):
 for name,(pos,flags,ends,_) in drawings.items():
  c,cut,variant=specs[name]
  if len(c)!=1 or root(c)==c:continue
  base_name=keyname(root(c),cut,str(variant))
  if base_name not in drawings:continue
  body,bflags,bends,_=drawings[base_name]
  n=len(bflags)
  if len(ends)<=len(bends) or bends!=ends[:len(bends)] or flags[:n]!=bflags:continue
  delta=displacement(pos[:,:n],body)
  if delta is None:continue
  points=pos[:,n:]
  contours=[end-n for end in ends[len(bends):]]
  for mark,(ref,rf,re) in marks.items():
   if rf!=flags[n:] or re!=contours:continue
   shift=displacement(points,ref)
   if shift is not None:break
  else:
   mark='part%03d'%len(marks)
   marks[mark]=(points,flags[n:],contours)
   shift=np.zeros((len(loc),2),dtype=int)
  pieces[name+suffix]=[(base_name+suffix,delta),(mark,shift)]
compact_accents(glyphs,'')
compact_accents(redrawn,'.mono')
order.extend(marks)
print('Shared components:',len(pieces),'letter forms using',len(marks),'mark drawings',flush=True)
def compound(components,i):
 g=Glyph();g.numberOfContours=-1;g.components=[]
 for name,offsets in components:
  comp=GlyphComponent();comp.glyphName=name
  comp.x,comp.y=map(int,offsets[i]);comp.flags=UNSCALED_COMPONENT_OFFSET
  g.components.append(comp)
 return g

cmap={k:v for k,v in oldmap.items() if v in order}
assert not (set(oldmap)-set(cmap)), set(oldmap)-set(cmap)
styles={100:'Hairline',200:'Extra Light',300:'Light',400:'Regular',500:'Medium',600:'Semi Bold',700:'Bold',800:'Extra Bold',900:'Black',1000:'Ultra'}
doc=DesignSpaceDocument()
for tag,name,minv,defv,maxv in [('wght','Weight',100,400,1000),('wdth','Width',80,100,125),('RNDS','Roundness',0,50,60),('HAND','Hand setting',0,0,100),('XBAR','Crossbar height',-100,0,100),('slnt','Slant',-6,0,6)]:
 ax=AxisDescriptor();ax.name=name;ax.tag=tag;ax.minimum=minv;ax.default=defv;ax.maximum=maxv;doc.addAxis(ax)
def location(w,d=100,r=50,lift=0):return {'Weight':w,'Width':d,'Roundness':r,'Hand setting':0,'Crossbar height':lift,'Slant':0}
family='Waltz Work Curves' if proof else 'Waltz Work Display'
ps_family=family.replace(' ','')
original=TTFont(dist/'specimen/assets/HutaKrolewska-V5.1-VF.ttf')
boxsrc={}
for i,(w,d,rnd,lift) in enumerate(loc):
 wc=min(800,max(200,w))
 if wc not in boxsrc:
  boxsrc[wc]=instantiateVariableFont(original,{'wght':wc},inplace=False)
 box=boxsrc[wc]
 shapes={'.notdef':copy.deepcopy(source['glyf']['.notdef']),'space':Glyph()}
 metrics={'.notdef':(750,75),'space':(round(2.9*d+114),0)}
 for name,(pos,flags,ends,widths) in glyphs.items():
  g=glyf(pos[i].tolist(),flags,ends);shapes[name]=g
  metrics[name]=(widths[i]+(tail(w) if name=="Q" else 0),int(pos[i,:,0].min()))
 for n in boxes:
  shapes[n]=copy.deepcopy(box['glyf'][n]);metrics[n]=box['hmtx'][n]
 for name in mono_names:
  g,lsb=fixed_glyph(name,i)
  shapes[name+'.mono']=g;metrics[name+'.mono']=(pitches[i],lsb)
 for mark,(points,flags,ends) in marks.items():
  shapes[mark]=glyf(points[i].tolist(),flags,ends)
  metrics[mark]=(int(points[i,:,0].max())+57,int(points[i,:,0].min()))
 for name,components in pieces.items():
  shapes[name]=compound(components,i)
  metrics[name]=(metrics[name][0],min(metrics[k][1]+int(off[i,0]) for k,off in components))
 fb=FontBuilder(1400,isTTF=True)
 fb.setupGlyphOrder(order);fb.setupCharacterMap(cmap);fb.setupGlyf(shapes);fb.setupHorizontalMetrics(metrics)
 fb.setupHorizontalHeader(ascent=1490,descent=-420)
 style=styles.get(w,'Heavy')
 fb.setupNameTable({'familyName':family,'styleName':style,'uniqueFontIdentifier':ps_family+'-'+revision+'-'+style,'fullName':family+' '+style,'psName':ps_family+'-'+style.replace(' ',''),'version':'Version '+revision})
 fb.setupOS2(sTypoAscender=1490,sTypoDescender=-420,usWinAscent=1840,usWinDescent=460,sxHeight=1000,sCapHeight=1000,usWeightClass=w)
 fb.setupPost(keepGlyphNames=True)
 s=SourceDescriptor();s.name=f'master-{w}-{d}-{rnd}-{lift}';s.familyName=family;s.styleName=style;s.location=location(w,d,rnd,lift);s.font=fb.font
 if i==0:s.copyInfo=s.copyLib=s.copyFeatures=True
 doc.addSource(s)
for w,style in styles.items():
 s=InstanceDescriptor();s.familyName=family;s.styleName=style;s.name=family+' '+style;s.location=location(w)
 doc.addInstance(s)
print('Building variable outlines',flush=True)
vf,model,_=build(doc,optimize=False)
print('Built axes',flush=True)
# The horizontal bars travel on straight stems and diagonal rails.
# Mirror the rise to get the same travel below the native position.
from fontTools.ttLib.tables.TupleVariation import TupleVariation
def local_deltas(name):
 # A long weight support contributes fractional deltas at later masters.
 # Rounding each residual then moves the compiled outline off its grid.
 # Use tents ending at the adjacent weights. Each earlier contribution at
 # a grid point is now either exactly zero or the full integer delta.
 weights=sorted({p.get('wght',0) for p in model.locations})
 points=glyphs[name][0]
 regions={}
 for i,peak in zip(model.reverseMapping,model.locations):
  delta=points[i].copy()
  for subset,prior in regions.items():
   if subset<=peak.items():delta-=prior
  regions[frozenset(peak.items())]=delta
 # Keep varLib's original phantom points on their original supports so
 # advances still agree with HVAR, including between weight stops.
 variations={}
 for tv in vf['gvar'].variations[name]:
  if any(x or y for x,y in tv.coordinates[-4:]):
   variations[tuple(sorted(tv.axes.items()))]=[(0,0)]*points.shape[1]+list(tv.coordinates[-4:])
 for peak,delta in regions.items():
  if not peak or not delta.any():continue
  axes={}
  for tag,x in peak:
   if tag=='wght':
    j=weights.index(x)
    axes[tag]=(weights[max(0,j-1)],x,weights[min(j+1,len(weights)-1)])
   else:
    assert abs(x)==1
    axes[tag]=(min(0,x),x,max(0,x))
  key=tuple(sorted(axes.items()))
  phantoms=variations[key][-4:] if key in variations else [(0,0)]*4
  variations[key]=list(map(tuple,delta.tolist()))+phantoms
 vf['gvar'].variations[name]=[TupleVariation(dict(k),v) for k,v in variations.items()]
if proof:
 for name in ('B','eight','eight.beam',oldmap[ord('⑳')]):local_deltas(name)
for variations in vf['gvar'].variations.values():
 for tv in variations[:]:
  if 'XBAR' in tv.axes:
   variations.append(TupleVariation({**tv.axes,'XBAR':(-1,-1,0)},[(-x,-y) for x,y in tv.coordinates]))
features=['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem latn PLK;']
def feature(tag,rules):
 features.extend(['feature '+tag+' {',*rules,'} '+tag+';'])
# contextual inscriptions retain the original variable side frames and digit components
digits=[oldmap[ord(d)] for d in '0123456789']
features.append('@digits = ['+' '.join(digits)+'];')
features.append('@boxes = ['+' '.join(d+'.box' for d in digits)+'];')
features.append('@leading = [boxL boxSep @boxes];')
rules=[]
for a,b in itertools.product(range(5),range(-1,5)):
 if not a and b<=0:continue
 r='@digits '*a+('hyphen '+'@digits '*b if b>=0 else '')
 rules.append("sub bracketleft' "+r+"bracketright by boxL;")
features.append('lookup BeginFrame { '+' '.join(rules)+' } BeginFrame;')
features.append("lookup FrameNumbers { sub @leading @digits' by @boxes; } FrameNumbers;")
features.append("lookup FrameDivider { sub @leading hyphen' by boxSep; } FrameDivider;")
features.append("lookup FrameNumbersAfter { sub @leading @digits' by @boxes; } FrameNumbersAfter;")
features.append("lookup EndFrame { sub @boxes bracketright' by boxR; sub boxSep bracketright' by boxEmpty; } EndFrame;")
feature('calt',['lookup BeginFrame;','lookup FrameNumbers;','lookup FrameDivider;','lookup FrameNumbersAfter;','lookup EndFrame;'])
feature('dlig',['sub O slash S by OSFraction;'])
feature('ss11',['featureNames { name "Beam"; };']+
 [f'sub {name} by {name}.beam;' for name,(c,cut,v) in specs.items() if not v and name+'.beam' in specs])
labels=['Wide','Extra wide']
alternates={'A':labels,'Y':labels,'M':[*labels,'Classic'],'W':['Classic',*labels],'V':labels,'N':['Projecting','Extra wide'],'P':['Open bowl'],'H':['Extra wide'],'I':['Barred'],'L':['Plain','Returns'],'T':['Wide'],'E':['Extra wide']}
for letter,tag in tags.items():
 names=alternates[letter]
 params=['cvParameters {',f'FeatUILabelNameID {{ name "{letter} forms"; }};',*['ParamUILabelNameID { name "' + label + '"; };' for label in names],f'Character 0x{ord(letter):04X};','};']
 subs=[]
 for name,(c,cut,v) in specs.items():
  if v or root(c)!=letter:continue
  variants=[name+f'.v{i+1}' for i in range(len(names))]
  if all(n in specs for n in variants):subs.append(f'sub {name} from ['+' '.join(variants)+'];')
 feature(tag,params+subs)
feature('ss13',['featureNames { name "Flat-cut K"; };','sub K by K.flat;', 'sub K.beam by K.flat;', 'sub uni0136 by uni0136.flat;', 'sub uni0136.beam by uni0136.flat;'])
feature('ss12',['featureNames { name "Monospaced"; };']+
 [f'sub {n} by {n}.mono;' for n in mono_names])
# Keep the published kerning grid fixed when comparing outline changes.
features.extend(compile_pairs(vf,specs,release_pairs=bool(proof)))
# Apply one small seating offset per glyph. Longest sequence wins. Do
# this after GSUB so that the same rhythm survives every cut and alternate.
seat=[23,-50,36,-13,54,-30,7,-56,28]
letters=[n for n,(c,cut,v) in specs.items() if len(c)==1 and c.isalnum()]
features.append('@seat = ['+' '.join(letters+[n+'.mono' for n in letters])+'];')
for i,y in enumerate(seat):
 features.append(f'lookup Seat{i} {{ pos @seat <0 (HAND=0:0 HAND=100:{y}) 0 0>; }} Seat{i};')
features.append('lookup SetByHand {')
for size in range(len(seat),0,-1):
 features.append('pos '+' '.join(f"@seat' lookup Seat{i}" for i in range(size))+';')
features.append('} SetByHand;')
feature('rclt',['lookup SetByHand;'])
feature('HSET',['lookup SetByHand;'])
fea='\n'.join(features)
(work/'features.fea').write_text(fea)
# Round each variation delta while computing dependent deltas. Otherwise
# rounding after interpolation accumulates two-unit errors for Beam OV.
from fontTools.feaLib.variableScalar import VariableScalar
from unittest.mock import patch
def rounded_deltas(scalar,model_cache=None,avar=None):
 return scalar.model(model_cache,avar).getDeltasAndSupports(list(scalar.values.values()),round=round)
with patch.object(VariableScalar,'get_deltas_and_supports',rounded_deltas):
 addOpenTypeFeaturesFromString(vf,fea,tables={'GSUB','GPOS','GDEF','name'})
for table in ('name',):
 for idx,label in [(3,ps_family+'-'+revision),(6,ps_family+'-Regular'),(16,family),(17,'Regular'),(10,'Display capitals drawn from steelwork markings. Variable weight, width, roundness, hand setting, crossbar height and slant.')]:
  vf[table].setName(label,idx,3,1,0x409)
# The licence travels in the binary, not only in the repository. Written to the
# Mac record as well as the Windows one so every reader sees it. fsType 0 is
# installable embedding, which is what the OFL expects.
for idx,label in [(0,'Copyright (c) 2026 Wes Oudshoorn (https://github.com/wesoudshoorn), with Reserved Font Name "Waltz Work".'),(13,'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'),(14,'https://openfontlicense.org')]:
 for pid,eid,lid in [(3,1,0x409),(1,0,0)]:
  vf['name'].setName(label,idx,pid,eid,lid)
vf['OS/2'].usWeightClass=400;vf['head'].fontRevision=float(revision);vf['OS/2'].fsType=0
vf.save(work/'Unshared.ttf')
# The corrected ring matches other circled digits. Keep ⑳ simple in this
# proof so its new match doesn't insert a helper and renumber later glyphs.
keep_simple=[oldmap[ord('⑳')]] if proof else []
subprocess.run([sys.executable,str(base/'share-contours.py'),str(work/'Unshared.ttf'),str(work/'Display.ttf'),*keep_simple],check=True)
subprocess.run([sys.executable,str(base/'posture.py'),str(work/'Display.ttf'),str(work/'Posture.ttf')],check=True)
vf=TTFont(work/'Posture.ttf',recalcTimestamp=False)
print('Written TTF',flush=True)
vf.flavor='woff';vf.save(work/'Display.woff')
for ext in ['ttf','woff']:
 out=target.with_suffix('.'+ext);src=work/('Posture.ttf' if ext=='ttf' else 'Display.woff')
 f=TTFont(src)
 assert [a.axisTag for a in f['fvar'].axes]==['wght','wdth','RNDS','HAND','XBAR','slnt']
 assert len(f.getBestCmap())==len(oldmap)
 assert all(t in {r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord} for t in [*tags.values(),'ss11','ss12','ss13','calt'])
 out.write_bytes(src.read_bytes())
 print(out.name,out.stat().st_size)
if proof:
 vf.flavor='woff2'
 vf.save(target.with_suffix('.woff2'))
 print('Curve proof',target,target.with_suffix('.woff2').stat().st_size,'bytes WOFF2')
else:
 import release;release.record(target.with_suffix('.woff'))
