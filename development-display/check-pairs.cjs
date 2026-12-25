// DOM-independent proof of the generated spacing tables and the kerning workbench.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=file=>fs.readFileSync(path.resolve(__dirname,'../dist',file),'utf8');
const scope={};scope.window=scope;
for(const id of ['spacing-data','spacing','pair-profiles','pair-model'])vm.runInNewContext(source(id+'.js'),scope);
const {WWPairModel:model,WWSpacing:spacing}=scope;
const expected={LT:-263,ST:-55,EA:-28,AA:-24,AT:-168,TH:-23,PA:-120,IL:12,LI:0,FO:-55,OV:-67};
const data=model.measure('poster',750,100);
for(const [k,n] of Object.entries(expected))assert.equal(data.pairs[k].kern,n,k);
assert.equal(data.pairs.LT.old,-75);
assert.equal(data.pairs.ST.old,0);
assert.equal(data.pairs.HH.air,114);
assert.equal(data.pairs.FO.min,111);
assert.equal(data.pairs.OV.min,142);
assert.equal(spacing.lookup('L','T',100),-293);
assert.equal(spacing.lookup('K','I',900,80),-45);
assert.equal(spacing.lookup('L','N'),-30);
assert.equal(spacing.lookup(spacing.group('K','beam'),'I',900,80),0);
assert.equal(spacing.lookup(spacing.group('K','beam',1),'I',900,80),-45);
assert.equal(spacing.lookup('R','k'),spacing.lookup('R','K'));
assert.equal(spacing.lookup('k','O'),spacing.lookup('K','O'));
assert.equal(model.proof('FO'),'FORGED');
assert.equal(model.proof('OV'),'OVERLOAD');
assert.equal(model.proof('KI'),'KILN');
assert.equal(model.proof('LN'),'KILN');
assert.equal(spacing.lookup('L','T',1000),-226);
assert.equal(spacing.lookup('Ł','T'),-198);
assert.equal(spacing.group('Ą','poster',1),'a');
assert.equal(spacing.group('Ł','beam',2),'Ł');
assert.equal(spacing.group('Ó','beam'),'o');
assert.equal(spacing.group('O/S','beam'),'');
for(const cut of ['poster','beam'])for(const w of [100,400,750,830,900,970,1000])for(const d of [80,94,100,125]){
 const {pairs}=model.measure(cut,w,d);
 assert.equal(Object.keys(pairs).length,1225);
 for(const x of Object.values(pairs)){
  assert(model.proof(x.pair).includes(x.pair));
  assert([x.kern,x.min,x.score,x.air,x.change].every(Number.isFinite));
  assert(x.min>0,x.pair+' '+x.min);
 }
 for(const [order,field,direction] of [['issue','score',1],['open','air',1],['tight','min',-1]]){
  const list=model.rank(pairs,order);
  for(let i=1;i<list.length;i++)assert((list[i-1][field]-list[i][field])*direction>=0);
 }
 assert(model.rank(pairs,'polish').every(x=>/[^A-Z]/.test(x.pair)));
}
const page=source('kerning.html'),script=source('pair-lab.js');
for(const [,id] of script.matchAll(/\$\('([\w-]+)'\)/g))assert.equal(page.split('id="'+id+'"').length,2,id);
const js=source('site.js'),api={};
vm.runInNewContext(js.slice(js.indexOf('const defaults='),js.indexOf('const txt='))+';Object.assign(this,{resetValue,state,defaults})',api);
const ranges=[...source('playground.html').split('id="settings"')[1].split('id="features"')[0].matchAll(/<input[^>]*type="range"[^>]*>/g)].map(m=>m[0].match(/id="([a-z]+)"/)[1]);
assert.deepEqual(ranges,['wght','wdth','bowl','drift','xbar','lean','size','tracking','leading']);
for(const id of ranges){
 Object.assign(api.state,{base:'beam',letters:{A:2},...Object.fromEntries(ranges.map(k=>[k,77]))});
 const expected={...api.state,[id]:api.defaults()[id]};
 api.resetValue(id);assert.deepEqual({...api.state},expected);
}
console.log('68,600 pair estimates, rankings, samples and 9 isolated resets passed.');
