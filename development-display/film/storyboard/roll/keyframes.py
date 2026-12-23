#!/usr/bin/python3
"""Crisp editorial frames from the same geometry and timing as the shot."""
from roll import *
for tag,f in [('a',31),('b',128),('c',200)]:
    v=make(scene,f/30)
    p=Image.frombuffer('RGB',(1080,1080),v.get_data(),'raw','BGRX',0,1)
    p.save(f'roll-{tag}.webp',lossless=True,method=6)
