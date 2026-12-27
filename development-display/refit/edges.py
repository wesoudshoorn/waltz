"""python edges.py KEY w d r [match]: named edges of one drawing."""
import json,sys,subprocess,os
k,w,d,r=sys.argv[1:5];c=k.split('|')[0]
g=json.loads(subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'curves.cjs'),w,d,r,'0','3'],env={**os.environ,'GLYPHS':c},capture_output=True,check=True).stdout)[k]
for q in g['c']:
 print('contour',len(q))
 for e in q:print('  ',','.join(e[1]),e[2][0],e[2][-1],'J '+str(e[3]) if e[3] else '')
