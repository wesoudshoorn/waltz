# worst and typical distance per plain letter over 18 masters, for several settings
import sys,json,re,os,subprocess,importlib.util,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.argv=['','.','2'];sp=importlib.util.spec_from_file_location('c','check_master.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
L='O D S C G U J P R B 8 6 9 3 2 5 Q'.split()
def job(a):
 q,notch,w,d,r=a;D=json.loads(subprocess.run(['node','curves.cjs',str(w),str(d),str(r),'0',str(q)],env={**os.environ,'NOTCH':str(notch)},capture_output=True,check=True).stdout);out=[]
 for l in L:
  g=D[l+'|poster|0'];b=0
  for s,c in zip(filter(None,re.split(r'\s*Z\s*',g['path'].strip())),g['c']):
   P=[C.trace(*z) for z in C.drawn(s)];X=[C.trace(*C.rebuilt(c))];b=max(b,C.oneway(P,X)[0],C.oneway(X,P)[0])
  out.append(b)
 return (q,notch),out
if __name__=='__main__':
 M=[(w,d,r) for w in (100,400,800,1000) for d in (80,125) for r in (0,50)]+[(600,100,60),(950,100,50)]
 jobs=[(q,n,*m) for q,n in [(2,.5),(3,.5),(3,.25),(3,.1)] for m in M];res={}
 with ProcessPoolExecutor(8) as p:
  for k,o in p.map(job,jobs):res.setdefault(k,[]).append(o)
 print('quads,notch   '+' '.join(f'{l:>4}' for l in L))
 for k,v in res.items():print(k,'worst ',' '.join(f'{x:4.1f}' for x in np.max(v,0)));print(k,'median',' '.join(f'{x:4.1f}' for x in np.median(v,0)))
