"""python pairs.py OLD-spacing-data.js NEW-spacing-data.js: every kerning value that moved, in units of 1400 per em."""
import sys,json,collections
def load(p):s=open(p).read();return json.loads(s[s.index('{'):s.rindex('}')+1])
a,b=map(load,sys.argv[1:3]);A,B=a['pairs'],b['pairs'];n=len(a['axes'][0])*len(a['axes'][1])*len(a['axes'][2])
row=lambda v:v if isinstance(v,list) else [v]*n
places=[(w,d,r) for w in a['axes'][0] for d in a['axes'][1] for r in a['axes'][2]]
c=collections.Counter();moved=[]
for k in sorted(set(A)|set(B)):
 x,y=row(A.get(k,0)),row(B.get(k,0))
 for i,(p,q) in enumerate(zip(x,y)):
  c[abs(p-q)]+=1
  if p!=q:moved.append((abs(p-q),k,places[i],p,q))
print('pairs',len(A),len(B),'only in one:',sorted(set(A)^set(B)),'other data equal:',all(a[k]==b[k] for k in a if k!='pairs'))
print('values',sum(c.values()),'unchanged',c[0],'by size',dict(sorted(c.items())))
for m in sorted(moved,reverse=True)[:30]:print(*m)
