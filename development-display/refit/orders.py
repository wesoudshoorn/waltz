"""python orders.py CURVES QUADS: every edge the drawing cannot name, or names twice in one contour, over all masters."""
import json,sys,collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
def job(p):
 out=[]
 for k,g in json.loads(p.read_text()).items():
  for i,c in enumerate(g['c'] or []):
   n=[','.join(e[1]) for e in c]
   for x,m in collections.Counter(n).items():
    if x=='?' or m>1:out.append((k,i,x,m,p.stem[2:]))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(8) as pool:rows=[x for r in pool.map(job,sorted(Path(sys.argv[1]).glob(sys.argv[2]+'-*-0.json'))) for x in r]
 by=collections.defaultdict(list)
 for k,i,x,m,p in rows:by[k].append((x,m,p))
 print('glyphs with a nameless or doubled edge:',len(by))
 for k,v in sorted(by.items(),key=lambda x:-len(x[1])):print(' ',k,len({p for _,_,p in v}),'masters',dict(collections.Counter(x for x,_,_ in v)),v[0][2])
