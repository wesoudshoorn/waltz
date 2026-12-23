// Run with node development-display/test-drawing.cjs. No browser or DOM.
const assert=require('node:assert/strict');
const vm=require('node:vm'), fs=require('node:fs'), path=require('node:path');
const dir=path.resolve(__dirname,'../dist');
const ctx={ClipperLib:require(path.join(dir,'clipper.js'))};
ctx.window=ctx;
for(const name of ['geometry','accents','punctuation','specimen/proportions','specimen/display-forms','spacing-data','spacing','../development-display/outline-proof']){
  vm.runInNewContext(fs.readFileSync(path.join(dir,name+'.js'),'utf8'),ctx);
}
const {draw}=ctx.WWPlayDrawing, D=ctx.WWDisplay, G=ctx.WaltzGeometry;
const show=(text,s={})=>draw(text,s,140,1,0);
const paths=svg=>[...svg.matchAll(/<path[^>]* d="([^"]*)"/g)].map(m=>m[1]);
const matrices=svg=>[...svg.matchAll(/matrix\(([^)]*)\)/g)].map(m=>m[1].split(' ').map(Number));
const close=(x,y)=>assert.ok(Math.abs(x-y)<.001,x+' ≠ '+y);
const neutral={bowl:50,ends:12,join:30,outer:14,drift:0,xbar:0,lean:0};
for(const base of ['beam','poster']){
  const text='ZAŻÓŁĆ GĘŚLĄ JAŹŃ OQU0D [20-37]';
  assert.equal(show(text,{base,...neutral}).svg,show(text,{base}).svg);
  const wght=750,wdth=91;
  for(const [k,max] of Object.entries({...D.forms,Ó:0,Ł:0,Ć:0,U:0})){
    for(let v=0;v<=max;v++){
      const state={wght,wdth,base,letters:{[k]:v},...neutral};
      assert.equal(paths(show(k,state).svg)[0],D.glyph(k,wght,wdth,base,v).path);
      state.custom=false;
      assert.equal(paths(show(k,state).svg)[0],D.glyph(k,wght,wdth,base).path);
    }
  }
  for(const [wght,wdth] of [[100,125],[400,100],[750,91],[1000,80]]){
    for(const [key,letters] of [['bowl','OQD0U'],['xbar','AEFH'],['ends','I'],['join','K'],['outer','A']]){
      for(const letter of letters){
        const shapes=(key==='bowl'?[0,20,30,50,55,60]:key==='xbar'?[-100,-40,0,40,100]:[0,25,50,75,95,100]).map(n=>show(letter,{base,wght,wdth,[key]:n}).svg);
        assert.equal(new Set(shapes).size,shapes.length,[base,wght,wdth,key,letter].join(' '));
      }
    }
  }
}
const count=(text,s)=>paths(show(text,s).svg).length;
assert.equal(count('[20-37]'),1);
assert.equal(count('[20-37]',{calt:false}),7);
assert.equal(count('[-7][3-][12][1234-1234]'),4);
assert.equal(count('O/S'),3);
assert.equal(count('o/s',{dlig:true}),1);
assert.equal(count('O/S [20-37]',{mono:true,dlig:true}),10);
assert.equal(count('ĄĆĘŁŃÓŚŹŻ'),9);
assert.equal(show('ŻÓŁĆ').svg,show('żółć'.normalize('NFD')).svg);
assert.equal((draw('AĄÁŁ',{},140,1,0,'A').svg.match(/#ff602a/g)||[]).length,3);
assert.doesNotMatch(show('<script>alert("💬")</script>').svg,/<script|alert|💬/i);
const m={mono:true,letters:{W:3,M:2,T:1,H:1}};
close(show('WMTH',m).width,show('IIII',m).width);
close(show('AV',{kern:false}).width-show('AV').width,-ctx.WWSpacing.lookup('A','V')/10);
close(draw('AV',{},140,1,10).width-show('AV').width,14);
close(draw('A\nB',{},140,1.4,0).height,296);
const [l,c,r]=['left','center','right'].map(align=>matrices(show('MILL\nI',{align}).svg).at(-1)[4]);
assert.ok(l<c && c<r);
close(c,(l+r)/2);
const dr={drift:100};
const hand=show('IIII',dr).svg;
assert.equal(hand,show('IIII',dr).svg);
assert.equal(new Set(matrices(hand).map(m=>m[1])).size,1);
assert.equal(new Set(matrices(hand).map(m=>m[0])).size,1);
assert.equal(show('OOO',{bowl:60}).svg,show('OOO',{bowl:100}).svg);
assert.equal(new Set(matrices(show('OOO',dr).svg).map(m=>m[5])).size,3);
assert.notEqual(show('FEEL',{lean:6}).svg,show('FEEL').svg);
assert.notEqual(show('FEEL',{lean:-6}).svg,show('FEEL').svg);
assert.notEqual(show('FEEL',{lean:6}).svg,show('FEEL',{lean:-6}).svg);
assert.equal(new Set([0,1,2,3].map(n=>show('M',{letters:{M:n}}).svg)).size,4);
assert.equal(new Set(matrices(hand).map(m=>m[5])).size,4);
for(const mono of [true,false]){
  const display=show('ĄĆĘŁŃÓŚŹŻ\n[20-37] O/S\nQ Ź Ü Ø Ð' ,{drift:100,bowl:60,lean:6,xbar:-100,ends:100,join:100,outer:100,wght:1000,wdth:80,dlig:true,mono});
  assert.doesNotMatch(display.svg,/NaN|Infinity|undefined/);
  const [left,top,width,height]=display.svg.match(/viewBox="([^"]*)"/)[1].split(' ').map(Number);
  const matricesByPath=matrices(display.svg);
  paths(display.svg).forEach((p,i)=>{
    const [a,b,c,d,e,f]=matricesByPath[i];
    for(const [x,y] of G.samplePathContours(p,8).flat()){
      const u=x*a+y*c+e-left,v=x*b+y*d+f-top;
      assert.ok(u>=-.01 && u<=width+.01 && v>=-.01 && v<=height+.01);
    }
  });
}
console.log('Live Display outline, spacing and layout checks passed.');
// All public controls share one set of defaults on both entry points.
for(const file of ['index.html','playground.html']){
 const html=fs.readFileSync(path.join(dir,file),'utf8');
 for(const [key,initial] of Object.entries({bowl:50,xbar:0,lean:0,drift:0})){
   const row=html.match(new RegExp('<input id="'+key+'"[^>]+>'));
   assert.ok(row,key);
   assert.ok(row[0].includes('value="'+initial+'"') && row[0].includes(({bowl:'min="0" max="60"',xbar:'min="-100" max="100"',lean:'min="-6" max="6"'})[key]||'min="0" max="100"'));
 }
 assert(!html.includes('id="heat-proof"') && !html.includes('src="draw-loader.js"'));
 assert.equal(html.includes('src="font-mask.js"'),file==='index.html');
}
const heat=fs.readFileSync(path.join(dir,'heat.html'),'utf8');
for(const [,f] of heat.matchAll(/(?:src|href)="([^"?]+)(?:\?[^"]*)?"/g)){
 const [file,fragment]=f.split('#');
 if(file)assert.ok(fs.existsSync(path.join(dir,file)),file);
 if(fragment){
  const html=file?fs.readFileSync(path.join(dir,file),'utf8'):heat;
  assert.ok(html.includes('id="'+fragment+'"'),f);
 }
}
const canvasDraw=show('POWTÓRZ\n[20-37]',{base:'beam',bowl:55,drift:60,lean:3.4,xbar:85,ends:60});
const output=[];
ctx.Path2D=class {constructor(d){this.d=d}};
canvasDraw.paint({save(){},restore(){},translate(){},scale(){},transform(){},fill(p,rule){
  assert.equal(rule,'evenodd');output.push(p.d);
}},0,0);
assert.deepEqual(output,paths(canvasDraw.svg));
console.log('Verified heat links and the offline canvas/SVG reference curves.');
// The metal profile must survive the range of on-screen stroke widths.
// Check that the crown rises a little in the middle, that the shoulder
// is steeper, and that the surface returns to the web continuously.
const {emboss}=require(path.join(dir,'heat/steel.js')).MillSteel;
for(const stroke of [6,18,36,64]){
 const w=4*stroke,h=3*stroke,mask=new Uint8Array(4*w*h);
 for(let y=4;y<h-4;y++)for(let x=(w-stroke)/2;x<(w+stroke)/2;x++)mask[4*(y*w+x)+3]=255;
 const {field,spill}=emboss(mask,w,h,stroke);
 const at=t=>field[w*(h/2)+w/2+Math.round((stroke-1)*t)];
 assert(field.every(v=>v>=-1e-6&&v<=1.000001)&&spill.every(Number.isFinite));
 assert(at(0)>.9&&at(0)>at(.25)&&at(.25)>.83);
 assert(at(.25)-at(.5)>at(0)-at(.25)&&at(.5)>0&&at(.5)<.6);
 assert(at(.75)>at(1)&&at(1)<.05);
}
console.log('Checked rounded relief on narrow, regular and large strokes.');
