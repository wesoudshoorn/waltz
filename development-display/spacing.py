"""Measure actual paired outlines, then compile art-directed optical targets.

Grid cells are signed font units, in increasing weight, width, then roundness.
Both the GPOS feature and the procedural renderer use exactly this same grid.
"""
from pathlib import Path
from itertools import product
import json,unicodedata
from functools import lru_cache
from collections import defaultdict
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
here=Path(__file__).resolve().parent
dist=here.parent/'dist'
grid=([100,400,800,900,1000],[80,100,125],[0,50,60])
locations=list(product(*grid))
# Extra tail clearance is an intrinsic metric. It survives disabled kerning.
def tail(w):
 return int(round(np.interp(w,grid[0],[12,40,60,76,92])))
class Outline(BasePen):
 def __init__(self,gs):
  super().__init__(gs);self.lines=[]
 def _moveTo(self,p): self.start=self.last=p
 def _lineTo(self,p):
  if p[1]!=self.last[1]:self.lines.append((*self.last,*p))
  self.last=p
 def _qCurveToOne(self,control,end):
  a,b=self.last;x,y=control;u,v=end
  for t in (.25,.5,.75,1):
   s=1-t;self._lineTo((a*s*s+2*x*s*t+u*t*t,b*s*s+2*y*s*t+v*t*t))
 def _closePath(self):self._lineTo(self.start)
def profile(gs,name):
 pen=Outline(gs);gs[name].draw(pen)
 x,y,a,b=np.array(pen.lines).T
 lo=np.ceil(np.minimum(y,b)).astype(int);hi=np.ceil(np.maximum(y,b)).astype(int)
 size=hi-lo;idx=np.repeat(np.arange(len(size)),size)
 h=np.arange(len(idx))-(np.cumsum(size)-size)[idx]+lo[idx]
 pts=x[idx]+(h-y[idx])*(a-x)[idx]/(b-y)[idx]
 left=np.full(2300,5000.);right=left.copy()
 np.minimum.at(left,h+500,pts)
 np.minimum.at(right,h+500,gs[name].width-pts)
 return left,right
def group(c,cut='poster',v=0):
 base=unicodedata.normalize('NFD',c)[0]
 # The beam cut gives its returns to the plain L alone (proportions.js). Ĺ, Ļ
 # and Ľ keep the plain foot there, so they kern as the plain L does.
 if base=='L' and (v==2 or not v and cut=='beam' and c=='L'):return 'l'
 if base=='T':return 'x' if v else 't' if cut=='beam' else 'T'
 if base=='I' and v:return 'i'
 if base=='O' and cut=='beam':return 'o'
 if base in 'AVWY' and v:return base.lower()
 return base
old=dict(AV=-72,VA=-72,AY=-75,YA=-70,AW=-34,WA=-40,AT=-74,TA=-74,LT=-75,LV=-70,LY=-67,LW=-22,TZ=-22,TO=-36,OT=-32,AL=-20,LO=-10,PA=-40,FA=-48,AO=-19,OA=-19,OV=-28,VO=-28,YO=-32,OY=-32,WO=-13,OR=-12,RK=-12,LA=-18,OK=-11,KO=-15,AA=-10,TT=-18,FT=-11,TU=-12,UT=-10)
def optical(f,w,d,r):
 gs=f.getGlyphSet(location={'wght':w,'wdth':d,'RNDS':r})
 alias={'l':'L.beam','t':'T.beam','x':'T.v1','o':'O.beam','i':'I.v1','a':'A.v1','v':'V.v1','y':'Y.v1','Ł':'Lslash','.':'period',',':'comma'}
 @lru_cache(None)
 def edge(k):return profile(gs,alias.get(k,k))
 def gap(a,b):return float((edge(a)[1]+edge(b)[0]).min())
 # Wide and Extra share their GPOS classes. For the diagonal pairs
 # use the closest member of each class, including the narrower Beam R.
 @lru_cache(None)
 def diagonal_edge(k,right):
  names={'v':['V.v1','V.v2'],'y':['Y.v1','Y.v2'],'R':['R','R.beam'],'a':['A.v1','A.v2'],'w':['W.v1','W.v2','W.v3']}.get(k,[k])
  return np.minimum.reduce([edge(name)[right] for name in names])
 # Flat sides sit 114 units apart. A corner may approach more closely than
 # a long parallel edge. The optical fractions below come from word proofs.
 def tighten(a,b,fraction,limit,floor=81):
  g=gap(a,b)
  return -round(max(0,min(g-floor,g*fraction,limit)))
 classes='ABCDEFGHIJKLMNOPQRSTUVWXYZŁ.,ltxoiavy'
 table={}
 light=np.interp(w,[100,400,800,1000],[1.07,1,.90,.67])
 for a,b in product(classes,repeat=2):
  pair=(a+b).replace('x','T').upper()
  v=old.get(pair,0)
  if pair in ['LT','ŁT']:
   # Fit the L foot under T. Use the narrower opening at either end,
   # so a head serif or the downturned end of a wide T can override it.
   room=gap(a,b)
   target=round(np.interp(w,[100,400,800,1000],[178,162,148,143]))
   if b=='x':target+=30
   if a=='Ł':target+=42
   v=-max(0,min(round(room-target),round(room*.69),198 if a=='Ł' else round(395*d/100)))
  elif pair in ['T.','T,']:
   v=tighten(a,b,.54,238 if b=='.' else 204,130)
  elif pair in ['ST','TS']:
   v=tighten(a,b,.36 if pair=='ST' else .30,76 if pair=='ST' else 60,80 if pair=='ST' else 86)
  elif pair in ['AT','TA']:
   v=tighten(a,b,.54 if pair=='AT' else .50,204*d/100,105)
  elif pair in ['PA','FA']:
   v=tighten(a,b,.44 if pair=='PA' else .38,152*d/100,102)
  elif pair in ['FJ','PJ','TJ','VJ','YJ']:
   # J has a deep opening at the left. Keep the hook clear of the
   # diagonal or middle arm, especially at the narrowest heavy end.
   v=tighten(a,b,.48,245*d/100,158)
  elif pair in ['ŁV','ŁY']:v=tighten(a,b,.38,158*d/100,160)
  elif pair in ['LV','LY']:v=tighten(a,b,.48,220*d/100,110)
  elif pair in ('RY','VY','YV'):
   # R leaves space above its leg, whereas V and Y already meet at the tips.
   space=float((diagonal_edge(a,1)+diagonal_edge(b,0)).min())
   frac,limit,minimum=(.36,80*d/100,113) if pair=='RY' else (.24,30,82)
   v=-round(max(0,min(space-minimum,space*frac,limit)))
  # B and D close on V and Y as O does; the bowl is the same curve.
  elif pair in ['OV','VO','BV','DV','BY','DY','OY','YO']:v=tighten(a,b,.32,74,84)
  # A bowl under the arm of T, or a round letter under the arms of F.
  elif pair in ['OT','TO','BT','DT','PT','RT','FO','FC','FG']:v=tighten(a,b,.33,75,83)
  elif pair=='FS':v=tighten(a,b,.30,60,86)
  # Parallel diagonals. At .32 they stood twice as far apart as two stems.
  elif pair in ['AV','VA','AY','YA']:v=tighten(a,b,.48,190*d/100,108)
  # The plain W stands almost upright beside A: the two meet at the foot.
  elif pair in ['AW','WA']:v=tighten(a,b,.48,190*d/100,84)
  elif pair in ['KV','KY']:
   # The arm of K meets V and Y at the tips; the room is under the leg.
   # The flat K ends further out and shares the class, so measure both.
   space=float((np.minimum(edge('K')[1],edge('K.flat')[1])+diagonal_edge(b,0)).min())
   v=-round(max(0,min(space-88,space*.26,48*d/100)))
  elif pair in ['EA','AA']:v=-round((31 if pair=='EA' else 27)*light)
  elif pair=='AS':v=tighten(a,b,.21,40,82)
  elif pair in ['TH','TE','TL','TR','TN','TD','TP','TB','TF']:
   v=-round((26 if pair=='TH' else 20)*light)
  elif pair=='ET':v=-14
  elif pair=='AL' and b=='l':v=-52
  elif (a,b)==('K','I'):v=round(84-gap(a,b))
  elif (a,b)==('L','N'):v=-30
  elif pair=='IL':v=12 if a=='I' and b=='L' else -12
  elif pair=='LI':v=-10 if b=='i' else 0
  elif pair=='II':v=10 if a+b=='II' else 0
  elif pair in ('TI','IT','VI','IV','YI','IY'):
   # The plain I already has balanced room against parallel stems.
   # Only reclaim the space beneath open arms or diagonal terminals.
   v=tighten(a,b,.225,26,91 if pair in ('TI','IT') else 84)
  elif pair in ('AI','IA','XI','IX','FI'):
   v=tighten(a,b,.185,22,88)
  elif 'i' in (a,b):
   # Barred I has a much larger pocket at mid-height. Round sides fit
   # inside both bars. Leave enough clearance at full Hand setting.
   other=b if a=='i' else a
   if (a=='i' and other in 'CGJOoQS') or (b=='i' and other in 'BCDGOPSo'):
    v=tighten(a,b,.30,36*d/100,90)
   elif other in 'HJKMNPRUWDEFB':
    v=tighten(a,b,.17,21,90)
  elif pair in ['LS','LO','LQ']:v=tighten(a,b,.22,44,83)
  # U is straighter than O above its corner, so it takes less.
  elif pair=='LU':v=tighten(a,b,.18,36,86)
  elif pair=='TZ':v=-25
  elif pair[0]=='Q' and pair[1] in 'CGJOQSTUVXY':
   # Reclaim the sidebearing where the next outline recedes at the foot.
   v=-max(0,min(tail(w),round(gap(a,b)-85)))
  if v:table[a+b]=v
 # The alternate W forms open their outside legs, so beside A they are the
 # parallel diagonals of AV, measured on the closest of the three. Every
 # other pair keeps the value of the plain W.
 for k,v in list(table.items()):
  if 'W' in k:
   for alt in {k.replace('W','w'),k.replace('W','w',1),k[0]+k[1:].replace('W','w')}-{k}:table[alt]=v
 for a,b in product('Aa','w'):
  for left,right in ((a,b),(b,a)):
   space=float((diagonal_edge(left,1)+diagonal_edge(right,0)).min())
   table[left+right]=-round(max(0,min(space-108,space*.48,190*d/100)))
 return table
def measure(f):
 tables=[optical(f,*loc) for loc in locations]
 values={}
 for k in sorted(set().union(*tables)):
  row=[t.get(k,0) for t in tables]
  values[k]=row if len(set(row))>1 else row[0]
 payload={'axes':grid,'pairs':values,'previous':old,'tail':[tail(w) for w in grid[0]]}
 (dist/'spacing-data.js').write_text('// Generated by development-display/spacing.py. Values in 1400 units per em.\nwindow.WWSpacingData='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n')
 return values
def flat_foot(f,kern):
 """Q takes back its tail's sidebearing where the next letter recedes at the
 foot. The flat X shares the class of X and does not recede, so return what
 the angled X allowed beyond its own room."""
 back=[]
 for i,(w,d,r) in enumerate(locations):
  gs=f.getGlyphSet(location={'wght':w,'wdth':d,'RNDS':r})
  room=float((profile(gs,'Q')[1]+profile(gs,'X.flat')[0]).min())
  taken=-(kern[i] if isinstance(kern,list) else kern)
  back.append(max(0,taken-max(0,min(tail(w),round(room-85)))))
 return back
def compile_pairs(f,specs):
 pairs=measure(f)
 groups=defaultdict(list)
 for name,(c,cut,v) in specs.items():
  if len(c)==1:groups[group(c,cut,v)].append(name)
 keys=sorted(set(''.join(pairs)))
 tags={c:'@edge'+str(i) for i,c in enumerate(keys)}
 out=[f'{tags[c]} = ['+' '.join(groups[c])+'];' for c in keys]
 out.append('feature kern {')
 for pair,val in pairs.items():
  if pair in ('KI','LN'):continue
  a,b=pair
  if isinstance(val,list):
   val='('+' '.join(f'wght={w},wdth={d},RNDS={r}:{v}' for (w,d,r),v in zip(locations,val))+')'
  out.append(f'pos {tags[a]} {tags[b]} {val};')
 # Narrower optical gap for tips adjacent to stems. Leave the parallel I/L alone.
 widths=[f'wght={w},wdth={d},RNDS={r}:{v}' for (w,d,r),v in zip(locations,pairs['KI'])]
 out.append('lookup KSpacing {')
 out.append('pos [K K.flat uni0136 uni0136.flat] '+tags['I']+' ('+' '.join(widths)+');')
 out.append('pos '+tags['L']+' '+tags['N']+f' {pairs["LN"]};')
 out.append('} KSpacing;')
 if 'X.flat' in f.getGlyphOrder() and 'QX' in pairs:
  back=[f'wght={w},wdth={d},RNDS={r}:{v}' for (w,d,r),v in zip(locations,flat_foot(f,pairs['QX']))]
  out.append('lookup FlatFoot {')
  out.append('pos '+tags['Q']+' X.flat ('+' '.join(back)+');')
  out.append('} FlatFoot;')
 out.append('} kern;')
 return out
