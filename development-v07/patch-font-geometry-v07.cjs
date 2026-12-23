const fs=require('fs'),vm=require('vm'),path=require('path');
const context=vm.createContext({ClipperLib:require('./clipper.js'),console});
for(const filename of ['geometry.js','accents.js','punctuation.js']) if(fs.existsSync(path.join(__dirname,filename))) vm.runInContext(fs.readFileSync(path.join(__dirname,filename),'utf8'),context,{filename});
const filepath=path.join(__dirname,'font-geometry-v07.json');
context.data=JSON.parse(fs.readFileSync(filepath));context.targets=process.argv[2]||'VS5';
const result=vm.runInContext(`(()=>{
 let count=0; for(let [id,loc] of Object.entries(data.locations)) {
  let weight=loc.Weight,b=WaltzGeometry.settings(weight,{drift:0,wear:0});
  let overrides={drift:0,wear:0,width:b.width*loc.Width/100,cutterRadius:loc['Cutter Radius'],eccentricity:loc.Eccentricity};
  let opts=WaltzGeometry.settings(weight,overrides);
  for(let g of data.inventory){if(![...targets].includes(g.c.normalize('NFD')[0])&&!(targets.includes('S')&&g.c==='ẞ'))continue;
   let d=null;if(typeof accentedGlyph==='function')d=accentedGlyph(g.c,opts,g.alt,1);if(!d&&typeof punctuationGlyph==='function')d=punctuationGlyph(g.c,opts,g.alt,1);if(!d)d=WaltzGeometry.render(g.c,weight,overrides,g.alt);
   if(d.path){data.masters[id][g.c+'|'+g.alt]={w:d.w,path:d.path,profile:d.profile||[]};count++;}
  }
 }
 // Keep pair metrics synchronized with changed default shapes.
 let m=data.masters[400],opts=WaltzGeometry.settings(400,{drift:0,wear:0});let eligible=data.inventory.filter(g=>g.c.length===1&&/\\p{L}/u.test(g.c));data.kern=[];
 for(let a of eligible)for(let b of eligible){let p=m[a.c+'|'+a.alt],q=m[b.c+'|'+b.alt];if(p&&q){let k=WaltzGeometry.pair(p,q,opts);if(k>0.6)data.kern.push({a:a.c+'|'+a.alt,b:b.c+'|'+b.alt,k});}}
 console.log('Patched',count,'master glyphs',targets);return data;
})()`,context,{timeout:120000});
fs.writeFileSync(filepath,JSON.stringify(result));
