// Check the actual ⑳ outlines at the narrow end of the width axis.
const assert = require('node:assert/strict');
const {display,geometry} = require('./export.cjs');
const masters = new Map([[100,1],[200,1],[400,1],[600,.96],[800,.915],[900,.88],[950,.875],[1000,.85]]);
function separation(a,b) {
  // For two disjoint polygons the closest pair includes a vertex.
  let min=Infinity;
  for (const [vertices,edges] of [[a,b],[b,a]]) {
    for (const [x,y] of vertices) {
      let [u,v]=edges.at(-1);
      for (const [h,k] of edges) {
        const dx=h-u,dy=k-v;
        const t=geometry.clamp(((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy));
        min=Math.min(min,(x-u-t*dx)**2+(y-v-t*dy)**2);
        u=h;v=k;
      }
    }
  }
  return Math.sqrt(min);
}
let smallest=Infinity;
for (let w=100;w<=1000;w+=10) for (const d of [80,81,85,90,95,100,125]) {
  const g=display.glyph('⑳',w,d,'poster',0,{nativeCurves:true});
  const id=w+'/'+d;
  assert.ok(Math.abs(g.w-105*d/100)<1e-9,id);
  assert.equal(g.contours.length,5,id);
  const bounds=p=>geometry.getBounds([p]);
  const ring=g.contours.filter(p=>bounds(p).yMin<20);
  assert.equal(ring.length,2,id);
  const inner=ring.reduce((a,b)=>bounds(a).yMin>bounds(b).yMin?a:b);
  const pair=g.contours.filter(p=>!ring.includes(p));
  const gap=Math.min(...pair.map(p=>separation(p,inner)));
  assert.ok(gap>=.5,id+' clearance '+gap);
  smallest=Math.min(smallest,gap);
  if (d===80 && masters.has(w)) {
    const {xMin,xMax,yMin,yMax}=geometry.getBounds(pair);
    assert.ok(Math.abs((xMin+xMax)/2-42-(w>=400?1.8:0))<.03,id);
    assert.ok(Math.abs(yMax-yMin-46*masters.get(w))<.04,id);
  }
  if (d>=100 || w<=200) {
    const old=display.glyph('⑳',w,d);
    if (w<=800 || w>=900) assert.equal(g.path,old.path,id);
  }
}
console.log('⑳ minimum clearance across 637 positions:',smallest);
