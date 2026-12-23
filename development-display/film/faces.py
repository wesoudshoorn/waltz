"""HarfBuzz shaping for Waltz Work."""
import argparse
import ctypes as c
from ctypes.util import find_library
from pathlib import Path
from itertools import product
from typing import NamedTuple
from unicodedata import normalize
import io

hb=c.CDLL(find_library("harfbuzz"))
P,I,U,S=c.c_void_p,c.c_int,c.c_uint,c.c_char_p
def api(key,out,*types):
 f=getattr(hb,'hb_'+key);f.argtypes=types;f.restype=out;return f
class Info(c.Structure):
 _fields_=[(x,U) for x in ('id','mask','cluster','v1','v2')]
class Pos(c.Structure):
 _fields_=[(x,I) for x in ('adv','yadv','dx','dy','v1')]
class Var(c.Structure):
 _fields_=[('tag',U),('v',c.c_float)]
class Feat(c.Structure):
 _fields_=[(x,U) for x in ('tag','v','start','end')]
class Glyph(NamedTuple):
 name: str
 cluster: int
 adv: int
 dx: int
 dy: int

def tag(t):
 if len(t)!=4:raise ValueError(t)
 return int.from_bytes(t.encode('ascii'),'big')
def args_list(s):
 return {t:int(v) for t,v in [x.split('=') for x in s.replace(' ',',').split(',') if x]}
class Font:
 def __init__(self,p):
  src=Path(p).read_bytes()
  blob=api("blob_create",P,S,U,I,P,P)(src,len(src),0,None,None)
  face=api("face_create",P,P,U)(blob,0)
  self.hfont=api("font_create",P,P)(face)
  api('face_destroy',None,P)(face);api('blob_destroy',None,P)(blob)
  api('ot_font_set_funcs',None,P)(self.hfont)
  assert api('font_get_face',P,P)(self.hfont)
 def shape(self,s,loc={},features={},lang='pl'):
  vs=(Var*len(loc))(*[Var(tag(k),v) for k,v in loc.items()])
  api('font_set_variations',None,P,P,U)(self.hfont,vs,len(vs))
  b=api('buffer_create',P)()
  try:
   api('buffer_add_utf8',None,P,S,I,U,I)(b,s.encode(),-1,0,-1)
   api('buffer_set_language',None,P,P)(b,api('language_from_string',P,S,I)(lang.encode(),-1))
   api('buffer_guess_segment_properties',None,P)(b)
   fs=(Feat*len(features))(*[Feat(tag(k),v,0,2**32-1) for k,v in features.items()])
   api('shape',None,P,P,P,U)(self.hfont,b,fs,len(fs))
   n=U();info=api('buffer_get_glyph_infos',c.POINTER(Info),P,P)(b,c.byref(n));pos=api('buffer_get_glyph_positions',c.POINTER(Pos),P,P)(b,c.byref(n))
   return [Glyph(info[i].id,info[i].cluster,pos[i].adv,pos[i].dx,pos[i].dy) for i in range(n.value)]
  finally:api('buffer_destroy',None,P)(b)
