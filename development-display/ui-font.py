# Small UI subset for the first paint. The live type tester loads the full webfont.
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
d=Path(__file__).resolve().parent.parent/'dist'
font=d/'WaltzWorks-Display.ttf'
f=TTFont(font if font.exists() else d/'WaltzWork-0.71-VF.ttf',recalcTimestamp=False)
options=subset.Options()
options.layout_features=['kern','cv09']  # Real flanged I in the origins headline.
licence=[n for n in f['name'].names if n.nameID in (0,13,14)]  # Subsetting drops these; the cut must still carry them.
sub=subset.Subsetter(options=options)
sub.populate(text='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ĄĆĘŁŃÓŚŹŻÜÖÄÉÀÈÆØ–—.,~…?!%“”„’‘/()[]<>:+-&=× ·#→←')
sub.subset(f)
for n in licence:f['name'].setName(n.toUnicode(),n.nameID,n.platformID,n.platEncID,n.langID)
instantiateVariableFont(f,{a.axisTag:a.defaultValue for a in f['fvar'].axes if a.axisTag!='wght'},inplace=True)
f.flavor="woff"
f.save(d/'WaltzWorks-UI.woff')
import release;release.record(d/'WaltzWorks-UI.woff')
