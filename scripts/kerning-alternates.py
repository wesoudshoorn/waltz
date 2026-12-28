"""Does kerning survive when an alternate letter is switched on?

python scripts/kerning-alternates.py [FONT.ttf]

For every alternate reached through a cvNN or ssNN feature, compare its
kerning with its base letter's, against every partner on both sides, at the
default master. A pair the base letter has and the alternate lacks is the
usual accident: a new pair was added for A and nobody added it for A.alt.
Prints a total per feature, then the alternates that lose pairs. "Changed"
is a pair both have with different values. This is a report to read, not a
pass or fail: an alternate with a different shape may rightly kern differently.
"""
import sys
from collections import defaultdict
from pathlib import Path
from fontTools.ttLib import TTFont
args=[a for a in sys.argv[1:] if not a.startswith('--')]
font=TTFont(args[0] if args else Path(__file__).resolve().parents[1]/'dist/WaltzWorks-Display.ttf')
order=font.getGlyphOrder();gsub=font['GSUB'].table;gpos=font['GPOS'].table
def real(st):return st.ExtSubTable if hasattr(st,'ExtSubTable') else st
alts=defaultdict(set)  # (base, alt) -> features
for fr in gsub.FeatureList.FeatureRecord:
    if not (fr.FeatureTag.startswith('cv') or fr.FeatureTag.startswith('ss')):continue
    for i in fr.Feature.LookupListIndex:
        for st in map(real,gsub.LookupList.Lookup[i].SubTable):
            if st.LookupType==1:
                for a,b in st.mapping.items():alts[a,b].add(fr.FeatureTag)
            elif st.LookupType==3:
                for a,bs in st.alternates.items():
                    for b in bs:alts[a,b].add(fr.FeatureTag)
kern={}
for fr in gpos.FeatureList.FeatureRecord:
    if fr.FeatureTag!='kern':continue
    for i in fr.Feature.LookupListIndex:
        seen=set()  # in one lookup the first subtable that covers a pair decides it
        for st in map(real,gpos.LookupList.Lookup[i].SubTable):
            if st.LookupType!=2:continue
            new={}
            if st.Format==1:
                for g,ps in zip(st.Coverage.glyphs,st.PairSet):
                    for r in ps.PairValueRecord:new[g,r.SecondGlyph]=(r.Value1.XAdvance or 0) if r.Value1 else 0
            else:
                c1,c2=st.ClassDef1.classDefs,st.ClassDef2.classDefs
                right=defaultdict(list)
                for g in order:right[c2.get(g,0)].append(g)
                for g in st.Coverage.glyphs:
                    for k,rec in enumerate(st.Class1Record[c1.get(g,0)].Class2Record):
                        v=(rec.Value1.XAdvance or 0) if rec.Value1 else 0
                        if v:
                            for h in right[k]:new[g,h]=v
            for pair,v in new.items():
                if pair not in seen:kern[pair]=kern.get(pair,0)+v
            seen|=set(new)
kern={p:v for p,v in kern.items() if v}
left=defaultdict(dict);rightside=defaultdict(dict)
for (a,b),v in kern.items():left[a][b]=v;rightside[b][a]=v
print(len(kern),'kerned pairs at the default master,',len(alts),'alternates in',len({t for f in alts.values() for t in f}),'features\n')
rows=[];by=defaultdict(lambda:[0,0,0,0])
fixed={'ss12'}  # The monospaced set: no kerning by design, so it is counted and not listed.
for (base,alt),tags in sorted(alts.items(),key=lambda x:(sorted(x[1]),x[0])):
    lost=[];kept=changed=0
    for side in (left,rightside):
        b,a=side.get(base,{}),side.get(alt,{})
        for p,v in b.items():
            if p not in a:lost.append((abs(v),v,p,side is left))
            elif a[p]==v:kept+=1
            else:changed+=1
    lost.sort(reverse=True);tag='+'.join(sorted(tags))
    t=by[tag];t[0]+=1;t[1]+=kept;t[2]+=len(lost);t[3]+=changed
    if lost and not tags&fixed:rows.append((alt,base,tag,len(lost),', '.join((f'{base}+{p}' if first else f'{p}+{base}')+f' {v:+d}' for _,v,p,first in lost[:3])))
print(f"{'feature':10}{'alternates':>11}{'pairs kept':>12}{'lost':>8}{'changed':>9}")
for tag,(n,kept,lost,changed) in sorted(by.items()):print(f"{tag:10}{n:>11}{kept:>12}{lost:>8}{changed:>9}")
print(f"\nOutside the monospaced set, {sum(r[3] for r in rows)} pairs kern for a base letter and not for its alternate, in {len(rows)} alternates.")
if '--all' in sys.argv or len(rows)<=40:
    for alt,base,tag,n,worst in rows:print(f"{alt:22}{tag:8}{n:>5} lost   largest: {worst}")
else:
    print('The 40 with most lost (--all for every one):')
    for alt,base,tag,n,worst in sorted(rows,key=lambda r:-r[3])[:40]:print(f"{alt:22}{tag:8}{n:>5} lost   largest: {worst}")
