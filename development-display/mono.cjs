// Only the broad alternates need different drawings. Construct those from
// exactly the same centrelines, at the width allowed by a fixed cell.
const vm=require('vm'),fs=require('fs'),path=require('path');
const dist=path.resolve(__dirname,'../dist');
const ctx={ClipperLib:require(path.join(dist,'clipper.js'))};ctx.window=ctx;
for(let f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/display-forms.js'])vm.runInNewContext(fs.readFileSync(path.join(dist,f),'utf8'),ctx);
const G=ctx.WaltzGeometry,D=ctx.WWDisplay;
const [weight,width,output,lift='0']=process.argv.slice(2);
const w=+weight,d=+width,t=G.settings(w).weight;
const data={};
const drawWidths={A:[0,105,128],Y:[0,103,126],M:[0,126,150,97],W:[0,97,126,150],V:[0,105,128],N:[0,0,67*1.65],H:[0,64*1.67],T:[0,74*1.36],E:[0,61*1.56]};
const pitch=Math.round(Math.max(9.35*d+72,49*t+80));
const candidates=vm.runInNewContext('[...new Set([...chars,...accentChars])]',ctx);
const {corners}=require('./export.cjs');
for (const c of candidates){
 const k=ctx.WWProportions.root(c),sizes=drawWidths[k];
 if(!sizes||(+lift&&!'AEFH'.includes(k)))continue;
 for (const cut of 'HUTAKROLNP28'.includes(k)?['poster','beam']:['poster']){
  for(let v=1;v<sizes.length;v++){
   if(!sizes[v])continue;
   // The width floor protects the central opening in the heaviest M and W.
   // Their extra diagonals need a little less ink when compressed.
   const strokes=k==='M'?v%3:k==='W'?v-1:0;
   const maxStroke=strokes===2?6.35:strokes===1?5.5:4.9;
   const available=(pitch-78)/10;
   const goal=Math.min(available,Math.max(maxStroke===4.9?0:4.9*t,(v===(k==='M'?2:sizes.length-1)?.93:.86)*d));
   let strokeWeight=w;
   if(strokes&&t*maxStroke>goal){
    let lo=100,hi=w;
    for(let i=0;i<20;i++){
     const mid=(lo+hi)/2;
     if(G.settings(mid).weight*maxStroke>goal)hi=mid;else lo=mid;
    }
    strokeWeight=lo;
   }
   const g=D.glyph(c,strokeWeight,goal*100/sizes[v],cut,v,{barLift:+lift});
   if(!g.path)throw Error(c);
   data[[c,cut,v].join('|')]={w:g.w,p:corners(g)};
  }
 }
}
// ₩ and ✕ are broader than the cell. Shrunk to fit, they would stand lower than the digits.
if(!+lift){
 const cell=(pitch-60)/10,own=D.glyph('₩',w,d).w,gain=Math.max(0,t-10)*1.65;
 data['₩|poster|0']=(g=>({w:g.w,p:corners(g)}))(D.glyph('₩',w,own>cell?(cell-gain)/1.12:d,'poster',0,{barLift:0}));
 // One width for all weights keeps the arms in one direction. A narrow one gives up more, or a heavy one touches the cell.
 data['✕|poster|0']=(g=>({w:g.w,p:corners(g)}))(D.glyph('✕',w,(9.35*d-10-Math.max(0,125-d)*.95)/10.2,'poster',0,{barLift:0}));
}
fs.writeFileSync(output,JSON.stringify({pitch,data}));
