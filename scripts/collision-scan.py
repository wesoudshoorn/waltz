"""Does any kerned pair touch or overlap, at any of the 96 masters?

python scripts/collision-scan.py [FONT.ttf] [--floor N] [--all]

Kerning is drawn at 45 positions (5 weights, 3 widths, 3 roundnesses) and the
outlines at 96 (8 weights, 3 widths, then roundness 0, 50, 60 and the raised
crossbar). Between its own positions a kern is interpolated, so a pair can be
right at 800 and 900 and collide at 950, where only the outline has a master.
This sets every kerned pair at every outline master and measures the gap the
way spacing.py does: the narrowest horizontal distance between the two
outlines, on any scanline both letters reach.

Prints how many pairs come closer than a few distances, then the closest. A
pair kerning pushed below the floor fails the run (exit 1); the floor is 0
font units unless --floor says otherwise. A pair that was already that close
before kerning is listed and does not fail: that is spacing, not kerning.
Hand setting and slant stay at 0. Slant shears both letters alike, so the gap
on a scanline does not change; hand setting moves letters and is not covered.
"""
import sys,itertools
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.varStore import VarStoreInstancer
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'development-display'))
from spacing import Outline
# spacing.profile, on a taller window: it stops at 1800 units and the stacked accents go higher.
low,rows=800,3400
def profile(gs,name):
    pen=Outline(gs);gs[name].draw(pen)
    x,y,a,b=np.array(pen.lines).T
    lo=np.ceil(np.minimum(y,b)).astype(int);hi=np.ceil(np.maximum(y,b)).astype(int)
    size=hi-lo;idx=np.repeat(np.arange(len(size)),size)
    h=np.arange(len(idx))-(np.cumsum(size)-size)[idx]+lo[idx]
    pts=x[idx]+(h-y[idx])*(a-x)[idx]/(b-y)[idx]
    assert h.min()>=-low and h.max()<rows-low,(name,h.min(),h.max())
    left=np.full(rows,5000.);right=left.copy()
    np.minimum.at(left,h+low,pts);np.minimum.at(right,h+low,gs[name].width-pts)
    return left,right
args=[a for a in sys.argv[1:] if not a.startswith('--')]
floor=float(sys.argv[sys.argv.index('--floor')+1]) if '--floor' in sys.argv else 0
if '--floor' in sys.argv:args.remove(sys.argv[sys.argv.index('--floor')+1])
path=str(args[0] if args else root/'dist/WaltzWorks-Display.ttf')
# The outline masters, as build.py lists them.
weights=[100,200,400,600,800,900,950,1000];widths=[80,100,125]
masters=[dict(wght=w,wdth=d,RNDS=r,XBAR=lift,HAND=0,slnt=0) for r,lift in [(50,0),(0,0),(60,0),(50,100)] for w in weights for d in widths]
def real(st):return st.ExtSubTable if hasattr(st,'ExtSubTable') else st
def kerning(font):
    """Every glyph pair with a kern anywhere: (left, right) -> [default, variation index or None]."""
    order=font.getGlyphOrder();gpos=font['GPOS'].table;out={}
    def value(v):
        if v is None:return None
        dev=getattr(v,'XAdvDevice',None);idx=(dev.StartSize<<16)+dev.EndSize if dev is not None and dev.DeltaFormat==0x8000 else None
        x=getattr(v,'XAdvance',0) or 0
        return (x,idx) if x or idx is not None else None
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag!='kern':continue
        for i in fr.Feature.LookupListIndex:
            seen=set()  # in one lookup the first subtable that covers a pair decides it
            for st in map(real,gpos.LookupList.Lookup[i].SubTable):
                if st.LookupType!=2:continue
                new={}
                if st.Format==1:
                    for g,ps in zip(st.Coverage.glyphs,st.PairSet):
                        for r in ps.PairValueRecord:new[g,r.SecondGlyph]=value(r.Value1)
                else:
                    c1,c2=st.ClassDef1.classDefs,st.ClassDef2.classDefs;right=defaultdict(list)
                    for g in order:right[c2.get(g,0)].append(g)
                    for g in st.Coverage.glyphs:
                        for k,rec in enumerate(st.Class1Record[c1.get(g,0)].Class2Record):
                            v=value(rec.Value1)
                            if v:
                                for h in right[k]:new[g,h]=v
                for pair,v in new.items():
                    if pair not in seen and v:out.setdefault(pair,[]).append(v)
                seen|=set(new)
    return out
font=None
def scan(job):
    """Gap without kerning and the kern, for every pair, at one master."""
    global font
    loc,names,ia,ib,values=job
    if font is None:font=TTFont(path)
    gs=font.getGlyphSet(location=loc)
    left=np.full((len(names),rows),5000.,dtype=np.float32);right=left.copy()
    for i,name in enumerate(names):
        try:left[i],right[i]=profile(gs,name)
        except ValueError:pass  # nothing drawn
    gap=np.empty(len(ia),dtype=np.float32)
    for s in range(0,len(ia),4000):gap[s:s+4000]=(right[ia[s:s+4000]]+left[ib[s:s+4000]]).min(axis=1)
    deltas=VarStoreInstancer(font['GDEF'].table.VarStore,font['fvar'].axes,font.normalizeLocation(loc))
    kern=np.array([sum(x+(round(deltas[idx]) if idx is not None else 0) for x,idx in v) for v in values],dtype=np.float32)
    return gap,kern
if __name__=='__main__':
    pairs=kerning(TTFont(path))
    names=sorted({g for p in pairs for g in p});at={n:i for i,n in enumerate(names)}
    keys=list(pairs);ia=np.array([at[a] for a,_ in keys]);ib=np.array([at[b] for _,b in keys]);values=[pairs[k] for k in keys]
    with ProcessPoolExecutor() as pool:results=list(pool.map(scan,[(m,names,ia,ib,values) for m in masters]))
    gap=np.stack([g for g,_ in results]);kern=np.stack([k for _,k in results])  # master x pair
    reach=gap<4000  # a scanline both letters reach
    set_=np.where(reach,gap+kern,np.inf);plain=np.where(reach,gap,np.inf)
    worst=set_.argmin(axis=0);cols=np.arange(len(keys))
    tight=set_[worst,cols];before=plain[worst,cols];k=kern[worst,cols]
    kerned=np.abs(kern).max(axis=0)>0
    print(f'{len(keys)} kerned glyph pairs set at {len(masters)} masters: {int(reach.sum()):,} settings measured.\n')
    print('closest gap anywhere      pairs    of which kerning tightened')
    for lo,hi,label in [(-np.inf,0,'overlap, under 0'),(0,20,'0 to 20'),(20,40,'20 to 40'),(40,81,'40 to 81'),(81,np.inf,'81 or more')]:
        sel=(tight>=lo)&(tight<hi);print(f'{label:22}{int(sel.sum()):>9}{int((sel&(k<0)).sum()):>12}')
    made=(tight<floor)&(before>=floor)  # kerning took it below the floor
    was=(tight<floor)&(before<floor)
    def show(sel,limit):
        rows=defaultdict(list)
        for j in np.flatnonzero(sel):
            m=masters[worst[j]];rows[round(float(tight[j]),1),float(k[j]),round(float(before[j]),1),m['wght'],m['wdth'],m['RNDS'],m['XBAR']].append(keys[j])
        print(f"{'gap':>7}{'kern':>7}{'unkerned':>10}   {'wght wdth RNDS XBAR':22}pair")
        for (g,kv,b,w,d,r,x),same in sorted(rows.items())[:limit]:
            a,c=same[0];print(f'{g:>7}{kv:>7.0f}{b:>10}   {w:<5}{d:<5}{r:<5}{x:<7}{a} + {c}'+(f'  (and {len(same)-1} like it)' if len(same)>1 else ''))
        if len(rows)>limit:print(f'… {len(rows)-limit} more rows (--all)')
    limit=10**9 if '--all' in sys.argv else 25
    print(f'\n{int(made.sum())} pairs are pushed below {floor:g} by their kern, at their worst master:')
    if made.any():show(made,limit)
    print(f'\n{int(was.sum())} pairs are below {floor:g} before any kerning (spacing or a deliberate overlap, not a kerning fault):')
    if was.any():show(was,limit)
    print('\nThe closest kerned pairs overall:');show(np.isfinite(tight)&(k<0),15 if limit==25 else limit)
    sys.exit(1 if made.any() else 0)
