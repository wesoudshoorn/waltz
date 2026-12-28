// Test exported CSS against the settings sent to the live specimen.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict');
const get=f=>fs.readFileSync(path.resolve(__dirname,'../dist',f),'utf8'),js=get('site.js'),html=get('index.html');
function pick(a,b){let start=js.indexOf(a),end=js.indexOf(b,start+1);assert(start>=0&&end>start);return js.slice(start,end)}
const context={};vm.runInNewContext([pick('const font=','// Small'),pick('const forms=','// Drag the poster'),pick('const defaults=','const txt='),pick('const demonstration=','// Keep the homepage'),pick('function lineHeightNatural','function fitNode'),'const sampleValue=()=> demonstration',pick('function cssText','function cssModal'),'this.api={state,cssText,apply,forms,demonstration,active}'].join('\n'),context);
const {state,cssText,apply,forms,demonstration,active}=context.api;
// The shared curve proof must open in font mode and preserve the draft.
for(const [key,text,field,amount] of [
 ['wooop','WOOOP\nWOOOP','bowl',60],['hand','WOOOP\nWOOOP','drift',90],
 ['bars','FEEL\nTHE HEAT','xbar',95],['slant','HOT\nROLLED','lean',6],['reverse','HOT\nROLLED','lean',-6],
 ['mill','MILL\nTOWN\nWALTZ','wght',700],
 ['kiln','KILN\nWORK\nKRAKÓW','wdth',80],
 ['industry','HEAVY\nINDUSTRY','wdth',125],['sliced','PRECISELY\nSLICED','wght',160],['loose','LOOSE\nSCREWS','drift',100],
 ['industry','HEAVY\nINDUSTRY','wght',1000],['nocna','NOCNA\nZMIANA','wdth',125],
 ['names','WALTZ WORKS\nWALZ WORKS','wght',780]
]){
 const proofTest={location:{search:'?sample='+key},URLSearchParams};
 vm.runInNewContext([
  pick('const defaults=','const txt='),pick('const demonstration=','// Keep the homepage'),
  'const txt={value:"HUTA"},settings={},series=[];function setText(t){txt.value=t}',
  pick('const selectedPoster=','render();enterLetters();'),
  'this.demo={...state,text:txt.value};'
 ].join('\n'),proofTest);
 assert.equal(proofTest.demo.text,text);
 assert(playground('?sample='+key).label(),key+' needs a label in the sample menu');
 if(key==='mill')assert.deepEqual({...proofTest.demo.letters},{M:3,I:1,W:1,T:1});
 assert.equal(proofTest.demo[field],amount);
 for(const k of ['drawOn','ends','join','outer'])assert(!(k in proofTest.demo));
 assert(proofTest.demo.text && js.includes('if(proofLink)return;'));
}
let count=0;
for(const [c,[tag,,variants]] of Object.entries(forms)){
 assert(demonstration.includes(c),c);
 for(const base of ['beam','poster'])for(const [wght,wdth] of [[100,80],[550,100],[1000,125]])for(const mono of [false,true])for(let n=0;n<variants.length;n++){
 Object.assign(state,{wght,wdth,base,mono,bowl:[0,25,50,55,60][count%5],drift:count%101,lean:(count%121-60)/10,xbar:count%201-100,letters:{[c]:n}});
 const output={style:{}};apply(output,wght,wdth,base,active(),mono);
 const css=cssText();
 assert(css.includes('font-feature-settings: '+output.style.fontFeatureSettings+';'));
 assert(css.includes('font-variation-settings: '+output.style.fontVariationSettings+';'));
 assert(css.includes('"RNDS" '+state.bowl+','));
 assert(css.includes('"HAND" '+state.drift+', "XBAR" '+state.xbar+', "slnt" '+(-state.lean)+';'));
 assert.equal(css.includes('"HSET" 1'),!!state.drift);
 assert(css.includes('font-kerning: '+output.style.fontKerning+';'));
 assert.equal(css.includes('"ss11" 1'),base==='beam');assert.equal(css.includes('"ss12" 1'),mono);
 assert.equal(css.includes('"'+tag+'" '+n),!!n);assert(css.includes('WaltzWorks-Display.woff2'));count++;
 }
}
for(const [,id] of js.matchAll(/\$\('([\w-]+)'\)/g))assert(id==='roll-dialog'||html.includes('id="'+id+'"'),id);
for(const [,name] of pick('const series=','const rail=').matchAll(/\['(\w+)',/g)){
 for(const file of ['specimen/thumbs/'+name+'.webp','specimen/posters/'+name+'.svg'])assert(fs.statSync(path.join(__dirname,'../dist',file)).size>100);
}
console.log(count,'CSS settings match their previews.');

// All primary destinations must work without depending on the homepage.
const menu=['in-use.html','origins.html','playground.html','specimen/'];
const pages=['index.html',...menu.map(p=>p.endsWith('/')?p+'index.html':p),'studio.html','kerning.html','download.html'];
for(const file of pages){
 const page=get(file),nav=page.match(/<nav id="site-nav"[^>]*>([\s\S]*?)<\/nav>/)[1];
 assert.deepEqual([...nav.matchAll(/href="([^"]+)"/g)].map(m=>m[1].replace(/^\.\.\//,'')),menu,file);
 if(file!=='studio.html'){
  const rows=page.match(/<nav class="directory"[^>]*>([\s\S]*?)<\/nav>/)[1];
  assert(!rows.includes('studio.html')&&!rows.includes('kerning.html'));
  assert.equal(rows.match(/<small>[^<]+<\/small>/g)?.length,['index.html','kerning.html','download.html'].includes(file)?4:3,file);
 }
 if(['index.html','playground.html'].includes(file)){
  const controls=['wght','wdth','bowl','drift','lean','xbar','your-text','code','snippet','copy','copy-status'];
  controls.push('editable','sample','reset','apply-forms','invert','size','leading','tracking','fit','expand','settings','features','alignment',
    'style-options','letters','sentence','detail','clear','forms','form-count');
  assert.equal(page.match(/<textarea/g)?.length,1);
  assert(!page.includes('id="builder"'));
  assert(!page.includes('href="builder.html"'));
  for(const id of controls)assert.equal(page.split('id="'+id+'"').length,2,file+' #'+id);
 }
}
for(const [name,total] of [['index.html',3],['origins.html',13]]){
 const page=get(name),layers=Array.from(page.matchAll(/src="specimen\/layers\/(\w+)\.svg"/g),m=>m[1]);
 assert.equal(new Set(layers).size,total);assert.equal(layers.length,total);
 assert.match(page,/value="50" id="ink-level"/);
 for(const mark of layers)assert(page.includes(name==='index.html'?'origins.html#photo-'+mark+'"':'id="photo-'+mark+'"'));
}
const register=new Map(),s={sessionStorage:{setItem:(k,v)=>register.set(k,v),getItem:k=>register.get(k)}};
vm.runInNewContext([pick('const font=','// Small'),pick('const forms=','// Drag the poster'),
 pick('const defaults=','const txt='),pick('const demonstration=','// Keep the homepage'),
 'let txt=null;',pick('// Keep the homepage',"window.addEventListener('pagehide'"),pick('function lineHeightNatural','function fitNode'),pick('function cssText','function cssModal'),
 'this.api={snapshot,restore,cssText,sampleValue,start(text){txt=text==null?null:{value:text};state=defaults();return state},state:()=>state}'].join('\n'),s);
const userText='PIĘĆ TON\nSTALI',shared=s.api;
Object.assign(shared.start(userText),{base:'beam',wdth:116,wght:840,bowl:57,drift:72,lean:-3.5,xbar:-47,mono:true,letters:{A:2,H:1,K:1}});
const rule=shared.cssText();
assert.match(rule,/"ss14" 1/);assert.doesNotMatch(rule,/"ss1[35]"/);
assert.equal(forms.K[0],'ss14');assert.equal(forms.X[0],'ss15');
// K and X switch apart, in every combination, and never through the old shared tag.
for(const [k,x] of [[0,0],[1,0],[0,1],[1,1]]){
 shared.state().letters={...(k&&{K:1}),...(x&&{X:1})};
 const both=shared.cssText();
 assert.equal(/"ss14" 1/.test(both),!!k);assert.equal(/"ss15" 1/.test(both),!!x);assert.doesNotMatch(both,/"ss13"/);
 shared.snapshot();shared.start(userText);shared.restore();
 assert.deepEqual({...shared.state().letters},{...(k&&{K:1}),...(x&&{X:1})});
}
// A choice saved while one switch moved both letters comes back as both.
register.set('waltz-display-v081',JSON.stringify({state:{letters:{K:1}},text:userText,savedSample:null}));
shared.start(userText);shared.restore();assert.deepEqual({...shared.state().letters},{K:1,X:1});
Object.assign(shared.start(userText),{base:'beam',wdth:116,wght:840,bowl:57,drift:72,lean:-3.5,xbar:-47,mono:true,letters:{A:2,H:1,K:1}});
shared.snapshot();shared.start();shared.restore();
assert.equal(shared.sampleValue(),userText);assert.equal(shared.cssText(),rule);assert.equal(shared.state().bowl,57);
shared.state().bowl=93;shared.snapshot();shared.start();shared.restore();assert.equal(shared.state().bowl,60);
shared.state().letters.N=2;shared.state().wght=100;shared.snapshot();shared.start();shared.restore();
assert.match(shared.cssText(),/"cv06" 2/);assert.equal(shared.state().wght,100);assert.equal(shared.sampleValue(),userText);
shared.start('HEAVY\nINDUSTRY');shared.snapshot();shared.start();shared.restore();
assert.equal(shared.sampleValue(),'HEAVY\nINDUSTRY');assert.equal(shared.state().base,'poster');assert.equal(shared.state().wght,750);assert.equal(shared.state().bowl,50);assert.equal(shared.state().mono,false);assert.equal(Object.keys(shared.state().letters).length,0);
console.log('Verified page navigation, workspace controls, photo links, text, reset and CSS across pages.');

// Single-column origins with embedded registered views and no second inspector.
const story=get('origins.html'),legacy=get('specimen/proof.html');
assert(!story.includes('specimen/proof.js')&&!story.includes('id="compare"'));
assert(!story.includes('text-align:center')&&!get('research.css').includes('text-align:center'));
assert(story.indexOf('id="process-story"')<story.indexOf('id="references"'));
assert(story.indexOf('id="references"')<story.indexOf('id="sources"'));
const mapping=JSON.parse(get('specimen/layers/index.json'));
const go=legacy.match(/<script>([\s\S]*?)<\/script>/)[1];
const getTarget=new Function('location',go.replace('location.replace(destination.href);','return destination;'));
for(const photo of mapping){
 assert(story.includes('id="photo-'+photo.id+'"'));
 assert(story.includes('href="'+photo.src+'"'));
 const dest=getTarget(new URL('https://site.test/specimen/proof.html?photo='+photo.id));
 assert.equal(dest.pathname,'/origins.html');
 assert.equal(dest.searchParams.get('photo'),photo.id);
 assert.equal(dest.hash,'#references');
}
console.log('13 origin photographs and legacy links verified.');
// The sample menu, run with the page's own entries and the site's own functions.
function menuOf(page){
 const block=page.match(/<select id="sample"[^>]*>([\s\S]*?)<\/select>/)[1];
 return [...block.matchAll(/<option([^>]*)>([^<]*)<\/option>/g)].map(([,attrs,label])=>({
  value:attrs.match(/value="([^"]*)"/)[1],id:attrs.match(/id="([^"]*)"/)?.[1]||'',hidden:/\bhidden\b/.test(attrs),
  dataset:{style:attrs.match(/data-style="([^"]*)"/)?.[1]},textContent:label}));
}
function playground(search=''){
 const options=menuOf(html);
 const menu={options,chosen:options[0],get value(){return this.chosen?this.chosen.value:''},set value(v){this.chosen=options.find(o=>o.value===v)||null},get selectedOptions(){return [this.chosen]}};
 const ctx={location:{search,pathname:'/playground',hash:''},URLSearchParams,history:{replaceState(){}},byId:id=>id==='sample'?menu:options.find(o=>o.id===id)};
 vm.runInNewContext([
  'const $=byId,txt={value:"THE QUICK\\nBROWN FOX\\nJUMPS OVER\\nTHE LAZY DOG."},settings={};let savedSample=null,named=null,firstEdit=true,rendered=0;',
  'function fit(){}function highlight(){}function wholeFont(){}function render(){rendered++}',
  pick('const series=','const rail='),pick('const defaults=','const txt='),pick('const demonstration=','// Keep the homepage'),
  pick('// The menu has two kinds','function rangeValue'),pick('const selectedPoster=','render();enterLetters();'),
  'this.api={pick:pickSample,label:()=>$("sample").chosen?.textContent||"",entry:()=>$("sample").chosen,state:()=>JSON.stringify(state),set(v){Object.assign(state,v)},',
  ' text:()=>txt.value,draft:()=>savedSample,type(t){txt.value=t;typed()},rendered:()=>rendered,keys:Object.keys(defaults()),all:()=>$("sample").options}'].join('\n'),ctx);
 // Read the settings back in this realm, so they compare by value.
 return {...ctx.api,state:()=>JSON.parse(ctx.api.state())};
}
{
 const menus=['index.html','playground.html'].map(name=>menuOf(get(name)));
 assert.deepEqual(menus[0],menus[1]);
 for(const name of ['index.html','playground.html'])assert.deepEqual([...get(name).match(/<select id="sample"[\s\S]*?<\/select>/)[0].matchAll(/<optgroup label="([^"]+)"/g)].map(m=>m[1]),['Text only','Style presets']);
 const entries=menus[0],texts=entries.filter(o=>!o.dataset.style&&!o.id),presets=entries.filter(o=>o.dataset.style);
 assert.deepEqual(texts.map(o=>o.textContent),['Quick brown fox','Waltz Works','Beam mark','Polish','Figures']);
 assert.deepEqual(entries.filter(o=>o.id).map(o=>[o.id,o.hidden]),[['your-text',true],['linked-text',true]]);
 assert(presets.length>=5&&presets.length<=8&&entries.length<=16,'the menu stays short');
 assert.equal(new Set(entries.map(o=>o.value)).size,entries.length);assert.equal(new Set(entries.map(o=>o.textContent)).size,entries.length);
 const links=js.match(/const proofLink=\[(.*?)\]/)[1].match(/[a-z-]+/g);
 assert.equal(links.length,26);
 const moved=new Set(),untouched={base:'beam',wght:310,wdth:119,bowl:7,drift:33,lean:-2.5,xbar:-64,tracking:9,align:'right',letters:{A:1}};
 for(const option of presets){
  const key=option.dataset.style;assert(links.includes(key),key);
  // Choosing a preset gives the same words and the same settings as its link, whatever was set before.
  const byLink=playground('?sample='+key),byMenu=playground();
  byMenu.set(untouched);byMenu.pick(menuEntry(byMenu,option));
  assert.deepEqual(byMenu.state(),byLink.state(),key);assert.equal(byMenu.text(),byLink.text());assert.equal(byMenu.text(),option.value.replaceAll('|','\n'));
  assert.equal(byMenu.label(),option.textContent);assert.equal(byLink.label(),option.textContent);
  assert.equal(byMenu.rendered(),1);assert.equal(byMenu.draft(),null);assert.equal(byLink.draft(),null);
  const fresh=playground().state();for(const k of byMenu.keys)if(JSON.stringify(byMenu.state()[k])!==JSON.stringify(fresh[k]))moved.add(k);
 }
 // Between them the presets show every axis, and one shows every letter with a choice.
 for(const axis of ['wght','wdth','bowl','drift','xbar','lean'])assert(moved.has(axis),axis);
 assert.equal(presets.find(o=>o.dataset.style==='all-forms').value,demonstration.replaceAll('\n','|'));
 // A text changes the words and nothing else.
 for(const option of texts){
  const page=playground();page.set(untouched);const before=page.state();
  page.pick(menuEntry(page,option));
  assert.deepEqual(page.state(),before);assert.equal(page.text(),option.value.replaceAll('|','\n'));assert.equal(page.label(),option.textContent);assert.equal(page.draft(),null);
 }
 // A typed draft survives presets and texts, and comes back with the style of the moment.
 const page=playground(),mine='MY OWN\nWORDS';
 page.type(mine);assert.equal(page.label(),'Your text');assert.equal(page.entry().hidden,false);
 page.pick(menuEntry(page,presets[1]));assert.equal(page.label(),presets[1].textContent);assert.equal(page.draft(),mine);
 const styled=page.state();
 page.pick(menuEntry(page,texts[1]));assert.equal(page.draft(),mine);assert.deepEqual(page.state(),styled);
 page.pick(menuEntry(page,{id:'your-text'}));assert.equal(page.text(),mine);assert.equal(page.label(),'Your text');assert.deepEqual(page.state(),styled);
 // Every older link still loads, shows a name, and is never taken for the visitor's draft.
 for(const key of links){
  const old=playground('?sample='+key);
  assert(old.label(),key);assert.equal(old.draft(),null,key);assert.equal(old.entry().hidden,false,key);
  old.type(mine);assert.equal(old.label(),'Your text');assert.equal(menuEntry(old,{id:'linked-text'}).hidden,true);
 }
 // So does a poster from the homepage or the collection.
 for(const [id,name,words] of [['weld','A spark in the dark','A SPARK\nIN THE\nDARK'],['temper','I lost my temper at the hardening shop','I LOST MY\nTEMPER']]){
  const poster=playground('?poster='+id);
  assert.equal(poster.text(),words);assert.equal(poster.label(),name);assert.equal(poster.draft(),null);assert.deepEqual(poster.state(),playground().state());
  poster.pick(poster.entry());assert.equal(poster.label(),name);assert.equal(poster.draft(),null);
 }
 function menuEntry(page,like){return page.all().find(o=>like.id?o.id===like.id:o.value===like.value)}
 console.log('Verified the sample menu: '+texts.length+' texts, '+presets.length+' style presets, '+links.length+' older links and the posters.');
}
// A single editor must preserve a custom line when testing the complete set.
const demo={demo:demonstration,original:'WALCOWNIA\nŁÓDŹ | 1936'};
vm.runInNewContext(["let savedSample=original,named=null,txt={value:original},firstEdit=true;const picker={options:[{value:'WOOOP|WOOOP'}]};const $=()=>picker;function fit(){}function highlight(){}",
 pick('function syncPicker','function rangeValue'),
 "chooseText('WOOOP|WOOOP');this.proof=txt.value;chooseText('FEEL|THE HEAT');chooseText('');this.after=txt.value;"].join('\n'),demo);
assert.equal(demo.proof,'WOOOP\nWOOOP');assert.equal(demo.after,demo.original);
assert.match(get('builder.html'),/playground\.html.+#letters/);
// The download is named after the version the font itself states.
const ttf=fs.readFileSync(path.resolve(__dirname,'../dist/WaltzWorks-Display.ttf'));let download;
for(let i=0;i<ttf.readUInt16BE(4);i++)if(ttf.toString('latin1',12+16*i,16+16*i)==='head')download='WaltzWorks-Display-'+(ttf.readInt32BE(ttf.readUInt32BE(20+16*i)+4)/65536).toFixed(2)+'.zip';
for(const page of pages){
 assert(get(page).includes(download));
 assert.match(get(page),/<a class="action hot" href="(?:\.\.\/)?download\.html">Download font<\/a>/);
 assert(!get(page).includes('href="builder.html"'));
}
const studio=get('studio.html'),weightScript=get('studio-weights.js');
for(const [,id] of weightScript.matchAll(/el\('([\w-]+)'\)/g))assert.equal(studio.split('id="study-'+id+'"').length,2,id);
assert.equal(studio.match(/data-tab="/g).length,6);
for(const [,name] of studio.matchAll(/data-tab="(\w+)"/g))assert(studio.includes('id="'+name+'"'));
assert(get('studio-shell.css').includes("'wdth' var(--stretch)"));
const demoJs=get('mill-motion.js');
for(const [,id] of demoJs.matchAll(/getElementById\('([\w-]+)'\)/g))assert(html.includes('id="'+id+'"'),id);
assert.equal(get('specimen/layers/np28.svg').match(/class="trace"/g)?.length,13);
console.log('Verified single editor, test sample round trip, Studio controls, mill and download links.');
let configs=0;
for(const mono of [false,true])for(const kern of [false,true])for(const calt of [false,true])for(const dlig of [false,true])for(const align of ['left','center','right'])for(const tracking of [-5,0,25]){
 Object.assign(state,{mono,kern,calt,dlig,tracking,leading:128,size:160,align});
 const output={style:{}};
 apply(output,state.wght,state.wdth,state.base,active(),mono);
 const css=cssText();
 for(const [tag,value] of Object.entries({kern,calt,dlig})){
  assert(output.style.fontFeatureSettings.includes('"'+tag+'" '+Number(value&&!mono)));
 }
 assert(css.includes('font-feature-settings: '+output.style.fontFeatureSettings+';'));
 assert(css.includes('text-align: '+align+';'));
 assert(css.includes('line-height: 1.28;')&&css.includes('font-size: 160px;'));
 assert(css.includes('letter-spacing: '+tracking/100+'em;'));configs++;
}
for(const name of ['index.html','playground.html']){
 const page=get(name);
 if(name==='index.html')for(const [,id] of get('mill-type.js').matchAll(/\$\('([\w-]+)'\)/g))assert(page.includes('id="'+id+'"'),id);
 for(const id of ['mill-motion.js','mill-type.js','site.js'])assert.equal(page.split('src="'+id+'"').length,name==='index.html'||id==='site.js'?2:1);
 assert(!page.includes('id="edit-mode"'));
 assert(page.indexOf('id="settings"')<page.indexOf('id="wght"'));
 assert(page.indexOf('id="forms"')<page.indexOf('id="features"'));
 for(const [,target] of page.matchAll(/aria-controls="([^"]+)"/g))for(const id of target.split(/\s+/))assert(page.includes('id="'+id+'"'),id);
}
console.log('Verified',configs,'spacing, alignment and OpenType configurations plus both rolling demos.');

// Activation must match BeginFrame in build.py, including open left/right halves.
let frameTests=0;
for(const tracking of [-5,1,25])for(const calt of [true,false])for(const mono of [false,true]){
 Object.assign(state,{tracking,calt,mono});
 for(let a=0;a<=5;a++)for(let b=-1;b<=5;b++){
  const text='MILL ['+'2'.repeat(a)+(b<0?'':'-'+'7'.repeat(b))+'] NP';
  const joins=a<=4&&b<=4&&(a>0||b>0)&&calt&&!mono;
  assert(cssText(text).includes('letter-spacing: '+(joins?0:tracking/100)+'em;'),text);
  assert.equal(state.tracking,tracking);frameTests++;
 }
 assert(cssText('PLAIN').includes('letter-spacing: '+tracking/100+'em;'));
}
for(const filename of ['index.html','playground.html']){
 const page=get(filename),initial=page.match(/<textarea[^>]*>([\s\S]*?)<\/textarea>/)[1];
 assert.equal(initial.replaceAll('\n',' '),'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG.');
 assert.equal(new Set(initial.match(/[A-Z]/g)).size,26);
 assert.equal(page.match(/<select id="sample"[^>]*>\s*<optgroup[^>]*>\s*<option value="([^"]+)"/)[1],initial.replaceAll('\n','|'));
 for(const id of ['tracking-note','unframe','your-text'])assert(page.includes('id="'+id+'"'));
 // The "all alternates" entry sets the sentence that shows every letter with a choice, and counts them.
 const [,all,counted]=page.match(/<option data-style="all-forms" value="([^"]+)">All (\d+) alternates<\/option>/);
 assert.equal(all,demonstration.replaceAll('\n','|'));assert.equal(+counted,Object.keys(forms).length);
}
for(const name of ['motion/film/index.html','motion/film/watch.js','motion/storyboard/index.html']){
 const labels=get(name).match(/Try all \d+ letters/g);
 assert(labels?.length);for(const label of labels)assert.equal(+label.match(/\d+/)[0],Object.keys(forms).length,name);
}
assert(js.includes("'all-forms':["+JSON.stringify(demonstration).replaceAll('"',"'")+","));
assert(!js.includes('setText(txt.defaultValue)'));
for(const doc of [story,html]){
 assert(doc.includes('id="mill-section"') && doc.includes('src="mill-motion.js"'));
 assert(!doc.includes('mill-explain'));
}
assert(get('mill-type.js').includes('window.waltzProof(text)'));
const catalog=get('specimen/index.html'),logic=get('specimen/catalogue.js');
for(const [,key] of logic.matchAll(/\$\('([a-z-]+)'\)/g))assert(catalog.includes('id="cat-'+key+'"'),key);
assert(!catalog.includes('studio-weights.js')&&!catalog.includes('geometry.js'));
assert(logic.includes("page.style.setProperty('--cat-width',width.value)"));
assert(logic.includes("'--cat-weight',w"));
assert(get('site.css').includes('scroll-snap-type:y proximity'));
assert(!get('system.css').includes('var(--pos) - 37%'));
console.log('Verified',frameTests,'tracking/frame combinations, pangram defaults, Glyphs controls and mill section controls.');

// The playground exposes only the six font axes. Both simulations use this same release.
for(const name of ['index.html','playground.html']){
 const doc=get(name);
 const style=doc.split('id="style-options"')[1].split('id="letters"')[0];
 assert.equal((style.match(/type="range"/g)||[]).length,6);
 assert(doc.includes('value="WOOOP|WOOOP"'));
 assert(doc.includes('id="lean" type="range" min="-6" max="6"'));
 assert(!/id="(?:heat-proof|edit|to-mill|test-hand|test-curves|test-bars|proof-switch|marks-proof)"/.test(doc));
 assert(doc.includes('value="FEEL|THE HEAT"')&&doc.includes('value="LOOSE|SCREWS"'));
 assert(!/id="(?:draw-proof|drawing|save-drawing|ends|outer|join|css-drawing)"/.test(doc));
 assert(!doc.includes('href="kerning.html"'));
}
assert(!story.includes('Studio archive'));
assert.equal(forms.M[2][3],'Classic');assert.equal(forms.W[2][1],'Classic');
assert.deepEqual([...new Set(js.match(/const keys=\[(.*?)\]/)[1].match(/[A-Z]/g))].sort(), Object.keys(forms).sort());
for(const name of ['mill-type.js','heat/heat.js'])assert(get(name).includes('WaltzMask.render'));
for(const tag of ['RNDS','slnt','XBAR','HAND','wght','wdth'])assert(get('font-mask.js').includes('"'+tag+'" '));
assert(logic.includes('"RNDS" ')&&get('specimen/catalogue.css').includes("'RNDS' var(--cat-round)"));
assert(get('studio-shell.css').includes("'RNDS' var(--roundness,50)"));
assert(html.includes('<h2>A 90-year-old<br> new typeface<i class="fullstop"></i></h2>'));
assert(story.includes('<span class="beam-word">I-beam</span><i class="fullstop"></i>'));
for (const tag of ['watch','film','type-samples','mill-section','mill-roll-view'])assert.equal(html.split('id="'+tag+'"').length,2);
assert(!/drawn in tokens|proof-stack|film\/cuts\.js|from the film/i.test(html));
for(const key of ['industry','sliced','loose'])assert(html.includes('href="#playground" data-example="'+key+'"'));
assert(!catalog.includes('cat-filter') && !logic.includes('filter.onchange'));
assert.deepEqual([...pick('const series=','const rail=').matchAll(/\['(\w+)',/g)].map(x=>x[1]),['waltz','shift','weld','balls','temper','room','metal','mark']);
assert(html.includes('data-src="motion/film/Waltz-Work-16x9.mp4?v=orchestra"') && html.includes('preload="none"'));
assert(fs.statSync(path.resolve(__dirname,'../dist/motion/film/Waltz-Work-16x9.mp4')).size>10000);
const archive={window:{}};
vm.runInNewContext(get('film/cuts.js'),archive);
for (const glyph of ['A','K','W','4'])assert.equal(archive.window.drawings.paths[glyph].length,12);
assert(get('site.css').includes('font-feature-settings:"cv09" 1'));
assert.equal(html.match(/class="[^"]*light stock/g).length,2);
console.log('Verified native axes, shared shaping and the production-only controls.');
