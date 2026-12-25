// Part of the referee, not of the frozen source. Loads the same frozen drawing
// programs as export.cjs and evaluates WWDisplay.glyph directly at any position:
// the intended geometry, with no interpolation at all. Reads one request per line.
const vm=require('vm'),fs=require('fs'),path=require('path');
const dist=path.join(__dirname,'dist');
const ctx={WWMasterExport:true,ClipperLib:require(path.join(dist,'clipper.js'))};ctx.window=ctx;
for(const f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/display-forms.js'])vm.runInNewContext(fs.readFileSync(path.join(dist,f),'utf8'),ctx);
const {corners}=require('./development-display/export.cjs');
const pitch=(w,d)=>{const t=ctx.WaltzGeometry.settings(w).weight;return Math.round(Math.max(9.35*d+72,49*t+80));};
require('readline').createInterface({input:process.stdin}).on('line',line=>{
 const {args,keys}=JSON.parse(line),[w,d,r,lift]=args.map(Number),data={};
 for(const key of keys){
  const parts=key.split('|'),v=parts.pop(),cut=parts.pop(),c=parts.join('|'); // '|' is itself a character
  const g=ctx.WWDisplay.glyph(c,w,d,cut,+v,{bowlBlend:(r-50)/50,barLift:lift});
  if(!g.path)throw Error(key);
  data[key]={w:g.w,p:corners(g)};
 }
 process.stdout.write(JSON.stringify({pitch:pitch(w,d),t:ctx.WaltzGeometry.settings(w).weight,data})+'\n');
});
