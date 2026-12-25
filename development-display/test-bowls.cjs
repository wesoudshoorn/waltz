// No browser required. Check source correspondence before integer conversion.
const assert = require('node:assert/strict');
const {display, geometry} = require('./export.cjs');
const axes = [[100,200,400,600,800,900,950,1000], [80,100,125], [0,50,60]];
const signatures = new Map();
let count = 0;
function check(w,d,r,barLift) {
  for (const [c,cut] of [['B','poster'],['8','poster'],['8','beam']]) {
    const g = display.glyph(c,w,d,cut,0,{nativeCurves:true,bowlBlend:(r-50)/50,barLift});
    const label = [c,cut,w,d,r,barLift].join('/');
    const signature = g.curves.map(ring=>ring.map(s=>s.length));
    if (!signatures.has(c)) signatures.set(c,signature);
    assert.deepEqual(signature, signatures.get(c), label);
    assert.deepEqual(Array.from(signature, r=>r.filter(n=>n===3).length),
      c==='B' ? [15,8,8] : [26,12,12], label);
    assert.equal(g.curves.flat(2).length - g.curves.flat().length, c==='B'?75:114, label);
    for (const ring of g.curves) {
      for (const [i, segment] of ring.entries()) {
        const [x,y]=segment.at(-1), [a,b]=ring[(i+1)%ring.length][0];
        assert.ok(Math.hypot(x-a,y-b)<1e-8,label);
      }
    }
    const [outside,upper,lower] = g.contours;
    const area = r=>r.reduce((sum,[x,y],i)=>{
      const [a,b]=r[(i+1)%r.length];
      return sum+x*b-y*a;
    },0);
    assert.ok(area(outside)>0 && area(upper)<0 && area(lower)<0,label);
    assert.ok(geometry.getBounds([upper]).yMax < geometry.getBounds([lower]).yMin,label);
    count++;
  }
}
for (const axis of [-1,0,1,2]) {
  const [weights,widths,rounds]=axes.map((a,i)=>axis===i?a.slice(1).map((v,j)=>(v+a[j])/2):a);
  for (const w of weights) for (const d of widths) for (const r of rounds) {
    check(w,d,r,0);
    if (axis===-1 && r===50) check(w,d,r,100);
  }
}
assert.equal(count,288+477);
console.log('Native B and 8 schedules passed 288 masters and 477 adjacent-axis midpoints.');
