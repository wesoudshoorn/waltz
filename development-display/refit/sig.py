import json,sys,collections
# sig.py CURVES QUADS KEY...: the order of named edges at every master, grouped
CUR,Q=sys.argv[1:3]
for k in sys.argv[3:]:
 c=collections.defaultdict(list)
 for r in (50,0,60):
  for w in [100,200,400,600,800,900,950,1000]:
   for d in (80,100,125):
    for q in json.load(open(f'{CUR}/{Q}-{w}-{d}-{r}-0.json'))[k]['c']:
     s=[','.join(e[1])+('*' if e[3] else '') for e in q];j=min(range(len(s)),key=lambda j:s[j:]+s[:j]);c[' '.join(s[j:]+s[:j])].append((w,d,r))
 print('==',k)
 for s,v in sorted(c.items(),key=lambda x:-len(x[1]))[:14]:print('  ',len(v),v[:4],s)
