"""Rebuild the Kerning page's outline samples after building the font."""
from spacing import TTFont,dist,grid,product,profile,json
font=TTFont(dist/'WaltzWorks-Display.ttf')
alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZĄĆĘŁŃÓŚŹŻ'
cmap=font.getBestCmap()
weights=sorted(set(grid[0]+[750]))  # include the opening setting of the workbench
data={'alphabet':alphabet,'weights':weights,'poster':{},'beam':{},'limits':{'poster':[],'beam':[]}}
for w,d in product(weights,grid[1]):
 edges={'poster':{},'beam':{}}
 gs=font.getGlyphSet(location={'wght':w,'wdth':d})
 for c in alphabet:
  name=cmap[ord(c)]
  for key in ('poster','beam'):
   if key=='beam':
    name+='.beam'
    if name not in gs:continue
   l,r=profile(gs,name)
   edges[key][c]=(l[500:1500],r[500:1500])
   def samples(a):return a[500:1500].reshape(40,25).min(axis=1).round().astype(int).tolist()
   data[key].setdefault(c,[]).append([round(gs[name].width),*samples(l),*samples(r)])
 # Evaluate the two edges on the same scanline. Separate band minima
 # can compare two points at different heights or miss a moving F arm.
 for key in edges:
  selected={**edges['poster'],**edges[key]}
  data['limits'][key].append([round(float((selected[a][1]+selected[b][0]).min()))
                              for a,b in product(alphabet,repeat=2)])
(dist/'pair-profiles.js').write_text('window.WWProfiles='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
import release;release.record(dist/'pair-profiles.js')
