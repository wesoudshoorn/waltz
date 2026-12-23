#!/usr/bin/env python3
"""Export an installable, fixed-location instance of the four-axis Waltz Work VF."""
from pathlib import Path
import argparse
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--weight',type=float,default=400);p.add_argument('--width',type=float,default=100);p.add_argument('--cutter-radius',type=float,default=3);p.add_argument('--eccentricity',type=float,default=0);p.add_argument('--output',type=Path);p.add_argument('--name',default='Waltz Work 07 Custom');a=p.parse_args()
font=TTFont(Path(__file__).parent/'WaltzWork-0.7-VF.ttf');requested={'wght':a.weight,'wdth':a.width,'CUTR':a.cutter_radius,'ECCN':a.eccentricity}
for ax in font['fvar'].axes:
    if not ax.minValue<=requested[ax.axisTag]<=ax.maxValue:p.error(f'{ax.axisTag} must be in {ax.minValue}..{ax.maxValue}')
font=instantiateVariableFont(font,requested,inplace=True,updateFontNames=False)
location='-'.join(f'{k}{v:g}' for k,v in requested.items()); ps=''.join(filter(str.isalnum,a.name))+'-'+location;ps=ps[:63]
for nid,value in {1:a.name,2:'Regular',3:a.name+' '+location,4:a.name+' '+location,6:ps,16:a.name,17:'Regular'}.items():
    for platform,encoding,language in [(3,1,0x409),(1,0,0)]:font['name'].setName(value,nid,platform,encoding,language)
font['OS/2'].usWeightClass=round(a.weight)
out=a.output or Path(ps+'.ttf');font.save(out);print(out)
