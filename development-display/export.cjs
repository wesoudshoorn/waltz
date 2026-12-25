// Extract actual quadratic corners after the original engine's cutter and joins.
const vm=require('vm'),fs=require('fs'),path=require('path');
const dist=path.resolve(__dirname,'../dist');
// K master export uses the original beam, then build.py inserts the released K.
const ctx={WWMasterExport:true,ClipperLib:require(path.join(dist,'clipper.js'))};ctx.window=ctx;
for(let f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/display-forms.js'])vm.runInNewContext(fs.readFileSync(path.join(dist,f),'utf8'),ctx);
const G=ctx.WaltzGeometry,D=ctx.WWDisplay;
let glyphs=vm.runInNewContext("[...new Set([...chars,...accentChars,...punctuationInventory,'[',']','O/S'])]",ctx);
function corners(g){
 if(/[CHV]/.test(g.path))return G.samplePathContours(g.path,6).map(r=>r.map(([x,y])=>[x,y,x,y,x,y]));
 return g.path.trim().split(/\s*Z\s*/).filter(Boolean).map(s=>s.split(/[ML]/).filter(Boolean).map(q=>{
  let v=q.trim().split(/[ Q]+/g).map(Number);
  if(v.length===2)v=[...v,...v,...v];
  if(v.length!==6||v.some(n=>!Number.isFinite(n)))throw Error('Invalid corner '+q);
  return v;
 }));
}
module.exports={corners,display:D,geometry:G};
if(require.main===module){
const [w,d,target,r='50',lift='0']=process.argv.slice(2),data={};
const native=process.argv.includes('--curves');
for(let c of glyphs){
 // Nested forms such as ⑧ and ₿ still use the original component masks.
 const opts={bowlBlend:(Number(r)-50)/50,barLift:+lift};
 if(native&&['B','8','⑳'].includes(c))opts.nativeCurves=true;
 let k=ctx.WWProportions.root(c);
 if(+lift&&!'AEFH'.includes(k))continue;
 const count=c==='Ł'?0:D.forms[k]||0;
 for(let cut of 'HUTAKROLNP28'.includes(k)&&c!=='O/S'?['poster','beam']:['poster'])for(let v=0;v<=count;v++){
  let g=D.glyph(c,+w,+d,cut,v,opts);if(!g.path)throw Error(c);
  data[[c,cut,v].join('|')]=g.curves?{w:g.w,curves:g.curves}:{w:g.w,p:corners(g)};
 }
}
fs.writeFileSync(target,JSON.stringify(data));
}
