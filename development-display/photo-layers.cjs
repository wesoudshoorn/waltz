// Build the lightweight homepage overlays using the same photo registrations,
// beam paths and cap-height fit as the detailed comparison in specimen/proof.js.
// Run with node development-display/photo-layers.cjs. No photo pixels are copied.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const dist=path.resolve(__dirname,'../dist');
const source=file=>fs.readFileSync(path.join(dist,file),'utf8');
const target=path.join(dist,'specimen/layers');
const ctx={ClipperLib:require(path.join(dist,'clipper.js'))};
ctx.window=ctx;
for(const file of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/registrations.js']){
  vm.runInNewContext(source(file),ctx,{filename:file});
}

// Run only the pure geometry part of the comparison script. A change to the
// comparison's function boundaries should fail the build, not shift an overlay.
const proof=source('specimen/proof.js');
const begin=proof.indexOf('const filters=');
const end=proof.indexOf('function guide(');
assert(begin>0&&end>begin,'Check the filters and registration functions in proof.js');
const {geometry,filters}=vm.runInNewContext(`(()=>{
  const P=WWProportions, photos=WWPhotos;
  ${proof.slice(begin,end)}
  return {geometry,filters};
})()`,ctx);
fs.mkdirSync(target,{recursive:true});
let total=0;
const layers=ctx.WWPhotos.map(p=>{
  const {id,title,w,h,weight,note,items}=p;
  const src='specimen/'+p.src;
  const overlay='specimen/layers/'+id+'.svg';
  assert(fs.existsSync(path.join(dist,src)));
  const cap=items.map(m=>m[4]-m[2]).sort((a,b)=>a-b)[Math.floor(items.length/2)];
  const paths=[];
  let x0=w,x1=0,y0=h,y1=0;
  for(const item of items){
    const [char,l,t,r,b]=item;
    const {g,k,d}=geometry(p,item,'beam',weight);
    const {xMin,xMax,yMin,yMax}=g.bounds;
    assert(g.path.length>0 && !/NaN|undefined|Infinity/.test(d));
    // Width is never fitted. Each outline gets a single, uniform scale and
    // moves horizontally only to centre its ink over the measured mark.
    const m=d.match(/translate\(([-.\d]+) ([-.\d]+)\) scale\(([-.\d]+)\)/);
    assert(m && +m[3]===k && +m[2]===t);
    const x=+m[1];
    assert(Math.abs(2*x+k*(xMin+xMax)-l-r)<1e-6);
    assert(Math.abs(t+100*k-b)<1e-6);
    x0=Math.min(x0,l,x+k*xMin);
    x1=Math.max(x1,r,x+k*xMax);
    y0=Math.min(y0,t,t+k*yMin);
    y1=Math.max(y1,b,t+k*yMax);
    paths.push(d);
    total++;
  }
  // Keep original image coordinates. The first upright of H on NP 28 is
  // outside the frame in the actual photograph, so the crop begins at zero.
  const left=Math.max(0,Math.floor(x0-cap*.55));
  const right=Math.min(w,Math.ceil(x1+cap*.55));
  const height=Math.ceil(Math.max(2.47*cap,y1-y0+cap*.89));
  const top=Math.max(0,Math.min(h-height,Math.round((y0+y1-height)/2)));
  const viewBox=[left,top,right-left,height];
  assert(top<=y0&&top+height>=y1&&top>=0&&top+height<=h);
  assert(x1<=right&&(x0>=left||(id==='np28'&&left===0)));
  const stroke=Math.round(cap*.018*1000)/1000;
  const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+viewBox.join(' ')+'" fill="none" stroke="#ff602a" stroke-width="'+stroke+'" stroke-linejoin="round">'+paths.join('')+'</svg>\n';
  fs.writeFileSync(path.join(dist,overlay),svg);
  return {id,title,src,w,h,weight,note,filter:filters[id]||'none',viewBox,cap,overlay};
});
fs.writeFileSync(path.join(target,'index.json'),JSON.stringify(layers,null,2)+'\n');
console.log('Verified '+total+' marks in '+layers.length+' registered views.');
