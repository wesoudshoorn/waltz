"""Proof the display variable build with FontTools and system HarfBuzz.

Run with python development-display/proof.py after build.py.
"""
import ctypes as c
from ctypes.util import find_library
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen

path = Path(__file__).resolve().parent.parent / "dist" / "WaltzWorks-Display.ttf"
tt = TTFont(path)
woff = TTFont(path.with_suffix(".woff"))
order = tt.getGlyphOrder()
assert order == woff.getGlyphOrder()
assert tt.getBestCmap() == woff.getBestCmap()
for table in ("GSUB", "GPOS", "GDEF", "gvar", "fvar", "glyf", "hmtx"):
    assert tt.getTableData(table) == woff.getTableData(table), table

hb = c.CDLL(find_library("harfbuzz"))
P, I, U, S = c.c_void_p, c.c_int, c.c_uint, c.c_char_p

class Info(c.Structure):
    _fields_ = [(k, U) for k in ("glyph", "mask", "cluster", "var1", "var2")]

class Position(c.Structure):
    _fields_ = [(k, I) for k in ("advance", "vertical", "x", "y", "var")]

class Variation(c.Structure):
    _fields_ = [("tag", U), ("value", c.c_float)]

class Feature(c.Structure):
    _fields_ = [(k, U) for k in ("tag", "value", "start", "end")]

def fn(name, result, *args):
    f = getattr(hb, "hb_" + name)
    f.restype = result
    f.argtypes = args
    return f

blob = fn("blob_create_from_file_or_fail", P, S)(str(path).encode())
assert blob
face = fn("face_create", P, P, U)(blob, 0)
font = fn("font_create", P, P)(face)
fn("ot_font_set_funcs", None, P)(font)

def shape(text, positions=False, **params):
    buf = fn("buffer_create", P)()
    try:
        fn("buffer_add_utf8", None, P, S, I, U, I)(buf, text.encode(), -1, 0, -1)
        fn("buffer_guess_segment_properties", None, P)(buf)
        feats = (Feature * len(params))(*[
            Feature(int.from_bytes(tag.encode(), "big"), v, 0, 2**32-1)
            for tag, v in params.items()
        ])
        fn("shape", None, P, P, P, U)(font, buf, feats, len(feats))
        n = U()
        info = fn("buffer_get_glyph_infos", c.POINTER(Info), P, P)(buf, c.byref(n))
        names = [order[info[i].glyph] for i in range(n.value)]
        if not positions:
            return names
        pos = fn("buffer_get_glyph_positions", c.POINTER(Position), P, P)(buf, c.byref(n))
        if positions=='offsets':
            return names,[pos[i].advance for i in range(n.value)],[pos[i].y for i in range(n.value)]
        return names, [pos[i].advance for i in range(n.value)]
    finally:
        fn("buffer_destroy", None, P)(buf)

def check_k():
    """Check the released HarfBuzz substitutions and optical pair adjustments."""
    assert tt["name"].getDebugName(5) == "Version 0.880"
    assert tt["name"].getDebugName(1) == "Waltz Works Display"
    cases = 0
    set_axes = fn("font_set_variations", None, P, c.POINTER(Variation), U)
    for w in [100,200,250,300,350,400,500,520,600,700,750,800,850,900,950,980,1000]:
        for d in [80,83,90,100,110,125]:
            axes = {"wght":w, "wdth":d}
            values = (Variation*2)(*[Variation(int.from_bytes(k.encode(),"big"),v) for k,v in axes.items()])
            set_axes(font, values, 2)
            gs = tt.getGlyphSet(location=axes)
            for flat in (0,1):
                for beam in (0,1):
                    feature = dict(ss11=beam, ss13=flat)
                    suffix = ".flat" if flat else ".beam" if beam else ""
                    assert shape("KkĶķ", **feature) == ["K"+suffix]*2 + ["uni0136"+suffix]*2
                    names, adv = shape("KILN",positions=True,**feature)
                    _, raw = shape("KILN",positions=True,kern=0,**feature)
                    delta = [a-b for a,b in zip(adv,raw)]
                    assert delta[1:] == ([-12,0,0] if beam else [12,-30,0]), (w,d,feature,delta)
                    if beam and not flat:
                        assert delta[0]==0
                    else:
                        pen = BoundsPen(gs)
                        gs[names[0]].draw(pen)
                        gap = adv[0] + 57 - pen.bounds[2]
                        assert 79 <= gap <= 89, (w,d,feature,gap)
                        if (w,d)==(900,80): assert delta[0]==-46
                    names, advances = shape("KILNĶK", positions=True, ss12=1, **feature)
                    assert names[0]=="K"+suffix+".mono" and len(set(advances))==1
                    cases+=1
    set_axes(font,None,0)
    print("Passed",cases,"K substitutions, KILN spacing and fixed-pitch checks")

def check_shaping():
    cm = tt.getBestCmap()
    cases = 0
    for cut in range(2):
        assert ".notdef" not in shape("Zażółć gęślą jaźń. HUTA KRÓLEWSKA", ss11=cut)
        assert shape("[20-37]", ss11=cut) == [
            "boxL", "two.box", "zero.box", "boxSep", "three.box", "seven.box", "boxR"
        ]
        assert shape("O/S", dlig=1, ss11=cut) == ["OSFraction"]
        for i, (letters, count) in enumerate(zip(
            ["AĄ", "Y", "M", "W", "V", "NŃ", "P", "H", "I", "L", "T", "EĘ"],
            [2, 2, 3, 3, 2, 2, 1, 1, 1, 2, 1, 1]
        )):
            for char in letters:
                for v in range(count+1):
                    params = {"ss11": cut, f"cv{i+1:02}": v}
                    names = shape(char+char.lower(), **params)
                    exp = cm[ord(char)]
                    if cut and exp+".beam" in order:
                        exp += ".beam"
                    if v:
                        exp += f".v{v}"
                    assert names == [exp, exp], (params, exp, names)
                    cases += 1
    print("Passed", cases, "paired character-variant cases, contextual dates and Polish proof")

def check_mono():
    for r in tt['GSUB'].table.FeatureList.FeatureRecord:
        if r.FeatureTag in ('ss11','ss12','ss13'):
            assert tt['name'].getDebugName(r.Feature.FeatureParams.UINameID)
        if r.FeatureTag.startswith('cv'):
            params = r.Feature.FeatureParams
            assert params.FeatUILabelNameID >= 256 and tt['name'].getDebugName(params.FeatUILabelNameID)
            assert params.FirstParamUILabelNameID >= 256
            for j in range(params.NumNamedParameters):
                assert tt['name'].getDebugName(params.FirstParamUILabelNameID + j)
    text = 'FORGED FROM STEEL. ' + ''.join(chr(k) for k in sorted(tt.getBestCmap()))
    checks = 0
    for w,d in [(100,80), (200,100), (340,115), (455,81), (740,108), (810,105),
                (850,100), (925,111), (999,81), (1000,80), (1000,125)]:
        vals = (Variation*2)(Variation(int.from_bytes(b'wght','big'),w), Variation(int.from_bytes(b'wdth','big'),d))
        fn("font_set_variations", None, P, P, U)(font, vals, 2)
        for cut in range(2):
            for v in range(4):
                options = {f'cv{j:02}':min(v,m) for j,m in enumerate([2,2,3,3,2,2,1,1,1,2,1,1],1)}
                names, adv = shape(text, positions=True, ss11=cut, ss12=1, calt=0, kern=0, dlig=0, **options)
                assert len(names)==len(text) and all(x.endswith('.mono') for x in names), (w,d,cut,v,[x for x in names if not x.endswith('.mono')])
                assert len(set(adv))==1 and adv[0]>0, (w,d,cut,v,[(n,a) for n,a in zip(names,adv) if a!=adv[0]][:5])
                checks += len(adv)
        assert len(set(shape('FORGED FROM STEEL',positions=True)[1]))>1
    print('Passed', checks, 'fixed-advance checks, including space, letters, symbols, alternate forms and both cuts')

def check_bounds():
    cases = 0
    for w, d in [(100,80), (340,115), (455,81), (740,108), (810,105), (925,111), (999,81), (1000,125)]:
        gs = tt.getGlyphSet(location={"wght": w, "wdth": d})
        for k in gs.keys():
            if k in ("space", "space.mono"):
                continue
            pen = BoundsPen(gs)
            gs[k].draw(pen)
            x, y, a, b = pen.bounds
            assert x < a and y < b and gs[k].width > 0, (k, pen.bounds)
            assert -tt["OS/2"].usWinDescent <= y < b <= tt["OS/2"].usWinAscent, k
            if k.endswith(".mono"):
                assert x >= -1 and a <= gs[k].width+1, (k, w,d, pen.bounds,gs[k].width)
            cases += 1
    print("Passed", cases, "bounds and advance checks")

def check_roundness():
    """Interpolate the release itself at and between the three radius masters."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from io import BytesIO
    from zipfile import ZipFile
    from release import archive
    archive=archive()
    with ZipFile(path.with_name(archive+".zip")) as bundle:
        raw=bundle.read(archive+".ttf")
    assert raw == path.read_bytes()
    ttf=TTFont(BytesIO(raw))
    for f in [ttf,woff]:
        assert [(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in f['fvar'].axes] == [
            ('wght',100,400,1000),('wdth',80,100,125),('RNDS',0,50,60),('HAND',0,0,100),('XBAR',-100,0,100),('slnt',-6,0,6)]
        assert f['name'].getDebugName(f['fvar'].axes[2].axisNameID)=='Roundness'
        assert all(i.coordinates['RNDS']==50 for i in f['fvar'].instances)
    checks=0
    for w,d in [(100,80),(200,100),(395,125),(770,92),(875,100),(1000,80),(1000,125)]:
        for cut in ['','.beam']:
            for mono in ['', '.mono']:
                forms = []
                advances = []
                for r in [0,12,25,37,50,53,55,58,60]:
                    axes={'wght':w,'wdth':d,'RNDS':r}
                    pos=(Variation*3)(*[Variation(int.from_bytes(k.encode(),'big'),v) for k,v in axes.items()])
                    fn('font_set_variations',None,P,c.POINTER(Variation),U)(font,pos,3)
                    ns,widths=shape('WOOOP UQ0ÓD',positions=True,ss11=int(bool(cut)),ss12=int(bool(mono)))
                    assert ns[1:4]==['O'+cut+mono]*3
                    advances.append(widths)
                    gs=ttf.getGlyphSet(location=axes)
                    outlines=[]
                    for name in [ns[i] for i in (1,6,7,8,9,10)]:
                        p=SVGPathPen(gs)
                        gs[name].draw(p)
                        outlines.append(p.getCommands())
                        checks+=1
                    forms.append(outlines)
                assert all(len(set(sequence))==len(forms) for sequence in zip(*forms)),(cut,mono,w,d)
                assert all(adv==advances[0] for adv in advances),(w,d,advances)
    fn('font_set_variations',None,P,c.POINTER(Variation),U)(font,None,0)
    assert shape('I',cv09=1)==['I.v1']
    ui=TTFont(path.with_name('WaltzWorks-UI.woff'))
    lookup=next(r.Feature.LookupListIndex[0] for r in ui['GSUB'].table.FeatureList.FeatureRecord if r.FeatureTag=='cv09')
    plain=ui.getBestCmap()[ord('I')]
    barred=ui['GSUB'].table.LookupList.Lookup[lookup].SubTable[0].alternates[plain][0]
    assert ui['hmtx'][barred][0]>ui['hmtx'][plain][0]*3
    print('Passed',checks,'variable roundness outline checks, fixed advances and flanged I in both fonts')

def check_g_and_l():
    """Measure the released outlines, including interpolated axis positions."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    def points(gs, name):
        pen = DecomposingRecordingPen(gs)
        gs[name].draw(pen)
        return [args[-1] for op,args in pen.value if op in ('moveTo','lineTo','qCurveTo')]
    cases = 0
    for w in range(100,1001,10):
        for d in (80,85,90,97,100,103,110,120,125):
            gs = tt.getGlyphSet(location={"wght":w,"wdth":d})
            g = points(gs,'G')
            # Intersect the two flat edges of the bar just inside its left end.
            x = gs['G'].width/2+22
            edges = [y for (a,y),(b,z) in zip(g,g[1:]) if min(a,b)<x<max(a,b) and abs(y-z)<1 and 325<y<595]
            assert len(edges)==2 and abs(sum(edges)/2-460)<=1,(w,d,'G',edges)
            l = points(gs,'L.beam')
            # Absolute overhang on either side of the stem in the head of L.
            stem = sorted(a for (a,y),(b,z) in zip(l,l[1:]+l[:1]) if min(y,z)<500<max(y,z))
            assert len(stem)==2,(w,d,'L',stem)
            left,right = stem[0]-min(a for a,y in l if y>700),max(a for a,y in l if y>700)-stem[1]
            assert min(left,right)>40 and abs(left-right)<2,(w,d,'L',left,right)
            cases+=1
    print("Passed",cases,"Beam L return and G bar positions")

def check_posture():
    from fontTools.pens.svgPathPen import SVGPathPen
    def outlines(loc, names):
        gs=tt.getGlyphSet(location=loc)
        result=[]
        for name in names:
            pen=SVGPathPen(gs)
            gs[name].draw(pen)
            result.append(pen.getCommands())
        return result
    def set_axes(loc):
        values=(Variation*len(loc))(*[Variation(int.from_bytes(k.encode(),'big'),v) for k,v in loc.items()])
        fn("font_set_variations",None,P,c.POINTER(Variation),U)(font,values,len(loc))
    n=0
    for w,d,r in [(100,80,0),(240,125,60),(400,100,50),(755,93,33),(875,118,55),(1000,80,60)]:
        loc={'wght':w,'wdth':d,'RNDS':r}
        for beam in [0,1]:
            for mono in [0,1]:
                opts=dict(ss11=beam,ss12=mono,kern=1-mono,calt=1-mono)
                text='WOOOP AHEF ĄĘ [20-37]'
                set_axes(loc)
                names,adv,dy=shape(text,positions='offsets',**opts)
                assert not any(dy)
                for h in (10,50,100):
                    set_axes(dict(loc,HAND=h,XBAR=-80,slnt=-6))
                    ns,steps,ys=shape(text,positions='offsets',HSET=1,**opts)
                    assert names==ns and adv==steps
                    assert len(set(ys[1:4]))==3 and abs(ys[1]+.50*h)<1 and abs(ys[2]-.36*h)<1
                    if not mono:assert not any(ys[-7:])
                    n+=1
                forms=[outlines({**loc,'XBAR':v},names[6:10]+names[11:13]+[names[1]]) for v in (-100,0,100)]
                assert [len(set(x)) for x in zip(*forms)]==[3,3,3,3,3,3,1]
                assert len({tuple(outlines({**loc,'slnt':v},names[:1])) for v in [-6,0,6]})==3
                assert outlines({**loc,'HAND':100},names[:1])!=outlines(loc,names[:1])
    set_axes({})
    print('Passed',n,'hand placements, advances, slant and selective crossbar tests')


def check_087():
    """The two new optical widths may change the alternates only."""
    from io import BytesIO
    from zipfile import ZipFile
    from fontTools.pens.recordingPen import DecomposingRecordingPen

    with ZipFile(path.with_name('WaltzWork-Display-0.86.zip')) as z:
        previous=TTFont(BytesIO(z.read('WaltzWork-Display-0.86.ttf')))
    assert tt.getBestCmap()==previous.getBestCmap()
    labels={}
    for r in tt['GSUB'].table.FeatureList.FeatureRecord:
        if not r.FeatureTag.startswith('cv'): continue
        info=r.Feature.FeatureParams
        labels[r.FeatureTag]=[tt['name'].getDebugName(info.FirstParamUILabelNameID+i)
                              for i in range(info.NumNamedParameters)]
    assert labels['cv03']==['Wide','Extra wide','Classic']
    assert labels['cv04']==['Classic','Wide','Extra wide']
    assert labels['cv11']==['Wide']

    def coords(gs,name):
        pen=DecomposingRecordingPen(gs)
        gs[name].draw(pen)
        return [(x,y) for _,pts in pen.value for x,y in pts]

    # Neutral glyphs and pre-existing M/W choices must have the same
    # outlines and advances, including between masters.
    checks=0
    for w in (100,275,400,535,700,850,900,975,1000):
        for wd in (80,100,125):
            loc=dict(wght=w,wdth=wd)
            gs=tt.getGlyphSet(location=loc)
            old=previous.getGlyphSet(location=loc)
            left,right=(tt.getGlyphSet(location=dict(loc,slnt=s)) for s in (6,-6))
            for name in ['I','T','T.beam','M','M.v1','M.v2','W','W.v1','W.v2','W.v3']:
                assert gs[name].width==old[name].width
                assert coords(gs,name)==coords(old,name),(loc,name)
                checks+=1
            for name in ['I.v1','T.v1','T.beam.v1']:
                assert gs[name].width<old[name].width
            for name in ['I.v1','T.v1','M.v3','W.v1','Lslash']:
                base=coords(gs,name)
                assert left[name].width==gs[name].width==right[name].width
                for (x,y),(a,b),(m,n) in zip(base,coords(left,name),coords(right,name),strict=True):
                    assert b==y==n and abs(a+m-2*x)<.001,(name,loc)
                checks+=1
            for suffix in ('','.mono'):
                assert abs(gs['M.v3'+suffix].width-gs['W.v1'+suffix].width)<1
                assert len({str(coords(gs,'M'+form+suffix)) for form in ('','.v1','.v2','.v3')})==4
                checks+=2
    print('Passed',checks,'checks of slant symmetry, alternate widths and unchanged 0.86 forms')

def check_088():
    """Protect U's aperture, hold its stroke and preserve the registered Beam."""
    from spacing import Outline
    from io import BytesIO
    from zipfile import ZipFile
    from release import archive
    archive=archive()
    with ZipFile(path.with_name('WaltzWork-Display-0.87.zip')) as z:
        previous=TTFont(BytesIO(z.read('WaltzWork-Display-0.87.ttf')))
    assert tt.getBestCmap()==previous.getBestCmap()
    def section(gs,name):
        pen=Outline(gs)
        gs[name].draw(pen)
        pts=sorted(x+(a-x)*(680-y)/(b-y) for x,y,a,b in pen.lines if min(y,b)<=680<max(y,b))
        assert len(pts)==4,(name,pts)
        return pts[1]-pts[0],pts[2]-pts[1],pts[3]-pts[2]
    checked=0
    for w in (100,290,400,600,750,800,850,900,950,975,1000):
        for d in (80,85,100,110,125):
            for r in (0,30,50,60):
                loc=dict(wght=w,wdth=d,RNDS=r)
                gs=tt.getGlyphSet(location=loc)
                old=previous.getGlyphSet(location=loc)
                for name in ['U','U.beam']:
                    left,aperture,right=section(gs,name)
                    old_left,old_aperture,old_right=section(old,name)
                    assert max(abs(left-old_left),abs(right-old_right))<1.5,(loc,name,left,right)
                    assert aperture>=158 and aperture>=old_aperture-1.5,(loc,name,aperture)
                    if w<=400 or name=='U.beam' and d>=100:
                        assert gs[name].width==old[name].width,(loc,name)
                    if w==1000 and name=='U' and d in (80,100):
                        assert abs(aperture-({80:180,100:250}[d]))<1.5,(loc,name,aperture)
                    checked+=1
    print('Passed',checked,'counter, stem and Beam checks for U')


if __name__ == "__main__":
    check_088()
    check_087()
    check_k()
    check_posture()
    check_roundness()
    check_g_and_l()
    check_shaping()
    check_bounds()
    check_mono()
