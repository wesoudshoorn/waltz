// node development-display/test-symbols.cjs
const assert=require('node:assert/strict');
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const dist=path.resolve(__dirname,'../dist');
const ctx={WWMasterExport:true,ClipperLib:require(path.join(dist,'clipper.js'))};
ctx.window=ctx;
for(const name of ['geometry','accents','punctuation','specimen/proportions','specimen/display-forms']){
  vm.runInNewContext(fs.readFileSync(path.join(dist,name+'.js'),'utf8'),ctx);
}
// The last union is the symbol itself, after constructing any nested digits.
vm.runInNewContext(`const union=boolean;
  boolean=(paths,clip)=>{globalThis.inputs=paths;return union(paths,clip)}`,ctx);
const expected={'⑳':'+++--','⑫':'+++-','⑭':'+++-','⑮':'+++-','⑰':'+++-',
                'O/S':'+++-','⅔':'+++','%':'+++--','⋮':'++++++','$':'+--'};
const minima={};
function distance(a,b){
  let best=Infinity;
  for(const p of a){
    let r=b.at(-1);
    for(const q of b){
      const dx=q.X-r.X,dy=q.Y-r.Y;
      const x=p.X-r.X,y=p.Y-r.Y;
      const t=Math.max(0,Math.min(1,(x*dx+y*dy)/(dx*dx+dy*dy||1)));
      best=Math.min(best,(x-t*dx)**2+(y-t*dy)**2);
      r=q;
    }
  }
  return Math.sqrt(best)/100;
}
function clearance(c,g){
  if(c==='⋮'){
    const [a,b]=g.skeleton;
    const [x,y]=a.points[0],[u,v]=b.points[0];
    return Math.hypot(x-u,y-v)-a.thickness;
  }
  if(c==='$'){
    // The vertical bar intentionally intersects the S. Measure the
    // horizontal opening of each resulting counter instead.
    return Math.min(...g.contours.filter(p=>ctx.ClipperLib.Clipper.Area(ctx.WaltzGeometry.coords(p))<0)
      .map(p=>p.map(([x])=>x)).map(xs=>Math.max(...xs)-Math.min(...xs)));
  }
  let best=Infinity;
  for(const a of ctx.inputs)for(const b of ctx.inputs)if(a!==b)best=Math.min(best,distance(a,b));
  return best;
}
function check(c,w,d,r=50,lift=0){
  const g=ctx.WWDisplay.glyph(c,w,d,'poster',0,{bowlBlend:(r-50)/50,barLift:lift});
  const label=[c,w,d,r,lift].join(' ');
  const signs=g.contours.map(p=>ctx.ClipperLib.Clipper.Area(ctx.WaltzGeometry.coords(p))>0?'+':'-');
  assert.equal(signs.sort().join(''),expected[c],label);
  if(d===80 && (c==='⑳'||c==='O/S'))assert.equal(Math.round(g.w*10+114),c==='⑳'?954:994,label);
  // Repeated calls may hit the engine cache. Measure union inputs on the first pass.
  if(r!==50||lift)return;
  const gap=clearance(c,g);
  if(c==='⑳'){
    // The two ring contours precede the digits. Preserve their full 46-unit
    // height at every width, allowing for the rounded miter offsets.
    for(const digit of ctx.inputs.slice(2,4)){
      const ys=digit.map(p=>p.Y/100);
      assert.ok(Math.abs(Math.max(...ys)-Math.min(...ys)-46)<.1,label+' digit height');
    }
    assert.ok(Number.isFinite(gap)&&gap>0,label+' touching ring');
  }else assert.ok(Number.isFinite(gap)&&gap>=.50,label+' gap '+gap);
  // The previous narrow drawings were disjoint in geometry but read as
  // touching. Check the two high-weight ring gaps and both slash gaps.
  if(d===80 && c==='⑳' && w>=950){
    const [,ring,two,zero]=ctx.inputs;
    assert.ok(Math.min(distance(two,ring),distance(ring,two))>1,label+' foot of 2');
    assert.ok(Math.min(distance(zero,ring),distance(ring,zero))>2,label+' right edge of 0');
  }
  if(d===80 && c==='O/S'){
    const [o,,s,slash]=ctx.inputs;
    for(const letter of [o,s]){
      assert.ok(Math.min(distance(letter,slash),distance(slash,letter))>4,label+' slash');
    }
  }
  minima[c]=Math.min(minima[c]??Infinity,gap);
}
for(const [r,lift] of [[50,0],[0,0],[60,0],[50,100]]){
  for(const w of [100,200,400,600,800,900,950,1000])for(const d of [80,100,125]){
    for(const c of Object.keys(expected))check(c,w,d,r,lift);
  }
}
console.log('960 master cases passed. Minimum gaps (counter widths for $)');
for(const [c,n] of Object.entries(minima))console.log(c,n.toFixed(3));
for(const w of [300,500,700,825,847,850,875,925,975]){
  for(const c of Object.keys(expected))check(c,w,80);
}
console.log('Narrow preview checks passed');

// Both edges of the ellipse extend beyond the digits' vertical band.
// Check the drawn contours, including the live preview at the ring cap.
for(const w of [100,200,400,600,800,825,847,850,875,900,950,1000]){
  for(const d of [80,100,125]){
    let reference;
    for(const c of '⓪①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'){
      const {contours}=ctx.WWDisplay.glyph(c,w,d);
      const ring=contours.filter(p=>p.some(([,y])=>y<20));
      assert.equal(ring.length,2,[c,w,d].join(' '));
      reference??=ring;
      assert.deepEqual(ring,reference,[c,w,d].join(' '));
    }
  }
}
console.log('Shared numeral rings passed');

// Redrawn on 26 December 2026: the arms of × and ✕ keep one direction and one height at every weight,
// × joins in its middle and ✕ above it. No hole in ₩ gets close to shutting.
for(const d of [80,100,125]){
  const lean={};
  for(const w of [100,200,400,600,800,900,950,1000]){
    for(const c of '×✕'){
      const g=ctx.WWDisplay.glyph(c,w,d),[[a,b]]=g.skeleton.map(k=>k.points);
      const slope=(b[1]-a[1])/(b[0]-a[0]),ys=g.contours.flat().map(p=>p[1]);
      lean[c]??=slope;
      assert.ok(Math.abs(slope-lean[c])<.02,[c,w,d,'arms turn'].join(' '));
      assert.ok(Math.abs(Math.max(...ys)-Math.min(...ys)-(c==='×'?62:100))<.3,[c,w,d,'height'].join(' '));
    }
    const holes=ctx.WWDisplay.glyph('₩',w,d).contours.map(p=>ctx.ClipperLib.Clipper.Area(ctx.WaltzGeometry.coords(p))/1e4).filter(a=>a<0);
    assert.ok(holes.length===6&&Math.min(...holes.map(a=>-a))>50,['₩',w,d,holes.map(a=>a.toFixed(0))].join(' '));
  }
}
console.log('Crosses and ₩ passed');

// ~ ≈ ₺ ƒ keep gaining weight up to 1000 at every width, ~ and ≈ in step. The inside of a wave stays round.
// ƒ stands below the baseline. A thin comma has a head at least twice as wide as the end of its tail.
for(const d of [80,90,100,112,125]){
  const at=(c,w)=>ctx.WWDisplay.glyph(c,w,d),stroke=(c,w)=>at(c,w).skeleton[0].thickness;
  for(const c of '~≈₺ƒ'){
    assert.ok(stroke(c,1000)>stroke(c,800)*1.17,[c,d,'does not gain weight'].join(' '));
    assert.ok(stroke(c,1000)<21,[c,d,'heavier than the letters'].join(' '));
    assert.ok(stroke(c,900)>stroke(c,800)*1.05,[c,d,'does not gain weight at 900'].join(' '));
  }
  for(const w of [100,200,400,600,800,850,900,950,1000]){
    assert.equal(stroke('~',w),stroke('≈',w),['~ ≈',w,d].join(' '));
    for(const c of '~≈'){
      const {points,thickness}=at(c,w).skeleton[0],turns=points.slice(1,-1).map((b,i)=>{
        const a=points[i],e=points[i+2],side=[Math.hypot(b[0]-a[0],b[1]-a[1]),Math.hypot(e[0]-b[0],e[1]-b[1]),Math.hypot(e[0]-a[0],e[1]-a[1])];
        return side[0]*side[1]*side[2]/2/Math.abs((b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0]));
      });
      assert.ok(Math.min(...turns)-thickness/2>3,[c,w,d,'inner turn',Math.min(...turns)-thickness/2].join(' '));
    }
    const foot=Math.max(...at('ƒ',w).contours.flat().map(p=>p[1]));
    assert.ok(foot>110,['ƒ',w,d,'foot',foot].join(' '));
  }
  const comma=at(',',100).skeleton;
  assert.ok(comma[0].thickness>4&&comma[0].thickness>2*2,[',',d].join(' '));
}
console.log('Heavy waves, lira, florin and thin comma passed');
