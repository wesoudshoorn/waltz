from reel import *
history={}
for letter in 'AKW4':
 rows=[]
 for v in range(12):
  path,span,offset,*_=L(letter,550,100,v)
  commands=[]
  for cmd,uv in path:
   commands.append('MLCZ'[cmd]+ ' '.join(str(round(n-(500 if i%2 else offset+span*.5),1)) for i,n in enumerate(uv)))
  rows.append(''.join(commands))
 history[letter]=rows
Path('cuts.js').write_text('// Waltz Work. Unscaled, centred on the ink bounds at weight 550 and 1000-unit cap height.\nwindow.drawings='+json.dumps(dict(ids=[r['id'] for r in man],paths=history),separators=(',',':'))+';\n')
