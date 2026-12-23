# Small UI subset for the first paint. The live type tester loads the full webfont.
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
d=Path(__file__).resolve().parent.parent/'dist'
font=d/'WaltzWork-Display.ttf'
f=TTFont(font if font.exists() else d/'WaltzWork-0.71-VF.ttf')
options=subset.Options()
options.layout_features=['kern','cv09']  # Real flanged I in the origins headline.
sub=subset.Subsetter(options=options)
sub.populate(text='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ĄĆĘŁŃÓŚŹŻÜÖÄÉÀÈÆØ–—.,~…?!%“”„’‘/()[]<>:+-&=× ·#→←')
sub.subset(f)
instantiateVariableFont(f,{a.axisTag:a.defaultValue for a in f['fvar'].axes if a.axisTag!='wght'},inplace=True)
f.flavor="woff"
f.save(d/'WaltzWork-UI.woff')
