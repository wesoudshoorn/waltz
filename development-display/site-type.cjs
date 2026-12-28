// Pre-render display lines from construction paths at a single cap scale.
// Fit by choosing the width parameter of each line, never by transforming its ink.
const vm=require('vm'),fs=require('fs'),path=require('path');
const d=path.resolve(__dirname,'../dist'),ctx={ClipperLib:require(d+'/clipper.js')};
ctx.window=ctx;
for(let f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js'])vm.runInNewContext(fs.readFileSync(path.join(d,f),'utf8'),ctx);
const P=ctx.WWProportions;
function shape(txt,w,wd,space){
 const o=P.options(w,wd);o.space=space;
 const a=P.line(txt,'poster',o);
 return {body:a.marks.map(m=>m.g.path?'<path transform="translate('+m.x.toFixed(2)+' 0)" d="'+m.g.path+'"/>':'').join(''),width:a.w};
}
function artwork(file,rows,w,wd,space,gap=10){
 let arr=rows.map(t=>shape(t.replace('.',''),w,wd,space)),dot=ctx.WaltzGeometry.settings(w).weight;
 const width=Math.max(...arr.map((v,i)=>v.width+(rows[i].endsWith('.')?dot+space:0)));
 const h=rows.length*(100+gap)-gap;
 let body=rows.map((txt,i)=>{
   let sub=txt.replace('.',''),lo=75,hi=135,dotWidth=txt.endsWith('.')?dot+space:0;
   for(let j=0;j<12;j++){let mid=(lo+hi)/2;if(shape(sub,w,mid,space).width+dotWidth<width)lo=mid;else hi=mid}
   let g=shape(sub,w,(lo+hi)/2,space);
   console.log(sub,w,(lo+hi)/2,g.width,width);
   return '<g transform="translate(0 '+i*(100+gap)+')">'+g.body+(dotWidth?'<rect x="'+(width-dot)+'" y="'+(100-dot)+'" width="'+dot+'" height="'+dot+'" fill="#ff602a"/>':'')+'</g>'
 }).join('');
 fs.writeFileSync(d+'/'+file+'.svg','<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="'+rows.join(' ')+'" fill="#f7f6f1" fill-rule="evenodd" viewBox="-1 -1 '+(width+2)+' '+(h+2)+'">'+body+'</svg>');
}
artwork('forged',['FORGED FROM','1930S STEEL.'],830,94,8.8,10);
artwork('signature',['WALTZ WORKS'],935,100,9);
