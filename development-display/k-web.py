"""Embed the release's angled and flat K in the browser drawing engine.
Run after build.py. Preserve exact TrueType variation regions and off-curve
points. Packing each axis delta as a number when constant saves the repeated
values for the cedilla. No font parser or network request needed at runtime.
"""
import json
from pathlib import Path
from fontTools.ttLib import TTFont

root=Path(__file__).resolve().parents[1]/'dist'
file=root/'specimen/display-forms.js'
font=TTFont(root/'WaltzWorks-Display.ttf')
glyf=font['glyf']
axes=('wght','wdth')

def pack(sequence):
    return sequence[0] if min(sequence)==max(sequence) else sequence

def contour(name):
    g=glyf[name]
    assert g.numberOfContours==1
    flags=''.join(str(f&1) for f in g.flags)
    assert flags[0]=='1'
    # The page draws up to the last point and closes with a line. An outline that
    # ends on a curve point gets its first point again at the end; same shape.
    close=flags[-1]=='0'
    def ring(values):return (*values,values[0]) if close else tuple(values)
    data=[]
    for tv in font['gvar'].variations[name]:
        if set(tv.axes)-set(axes):continue
        regions=[[round(u*16384) for u in tv.axes[a]] if a in tv.axes else None for a in axes]
        dx,dy=zip(*tv.coordinates[:-4])
        data.append([*regions,pack(ring(dx)),pack(ring(dy)),tv.coordinates[-3][0]-tv.coordinates[-4][0]])
    return [flags+'1'*close,*map(ring,zip(*g.coordinates)),font['hmtx'][name][0],data]

def sample(suffix):
    stem=contour('K'+suffix)
    corners=[i for i,f in enumerate(stem[0]) if f=='0' and stem[0][i-1]==stem[0][i+1]=='1']
    assert len(corners)==11
    accent='uni0136'+suffix
    mark,body=glyf[accent].components
    assert mark.x==mark.y==body.x==body.y==0
    assert glyf[body.glyphName].coordinates==glyf['K'+suffix].coordinates
    for tv in font['gvar'].variations[accent]:
        if set(tv.axes)<=set(axes):assert tv.coordinates[:2]==[(0,0),(0,0)]
    return [stem,contour(mark.glyphName),corners]

src=file.read_text()
start='  const kData='
i=src.index(start)+len(start)
j=src.index(';',i)
encoded=json.dumps([sample(''),sample('.flat')],separators=(',',':'))
file.write_text(src[:i]+encoded+src[j:])
print('K master data:',len(encoded),'bytes')
import release;release.record(file)
