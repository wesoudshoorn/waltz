// The original downloads stay available even if the builder cannot start.
// The page is four steps. The first asks for the whole typeface or a smaller file, and only
// the second answer opens the other three: characters, styles and format.
// Four rules hold here:
//  - A size on this page is always a real file's size. While a file is being made the
//    page says so, and shows what it knows already. It never guesses a size.
//  - Opening the page fetches no font tools and no display font. Asking for a smaller file
//    fetches the display font, to draw the characters. The first choice that needs a new
//    file starts the tools (font-export.js).
//  - The whole font is the release file, linked as it is. It is never rebuilt in the browser.
//  - Each setting is variable until someone fixes it. Nothing is switched off to get a
//    variable font.
import {axes,naming,title} from './font-name.js';
const $=id=>document.getElementById(id),box=$('choices'),tools=window.WaltzFont;
if(box&&tools){
 // Both written by development-display/shell.py from the files themselves.
 const release=JSON.parse(box.dataset.release);
 const drawn=box.dataset.drawn.split(',').flatMap(run=>{const [a,b=a]=run.split('-').map(h=>parseInt(h,16));return Array.from({length:b-a+1},(_,i)=>a+i)}),has=new Set(drawn);
 // need: 'whole' shows the release downloads, 'smaller' the three steps that make a file.
 // styles: 'all' keeps every axis. 'choose' fixes each axis marked in `fixed`, none to begin with.
 const fresh=()=>({scope:'all',text:'',format:'woff2',styles:'all',fixed:Object.fromEntries(axes.map(a=>[a.tag,false])),value:Object.fromEntries(axes.map(a=>[a.tag,a.start]))});
 const state=fresh(),fixed=a=>state.styles==='choose'&&state.fixed[a.tag];
 let need='whole';
 const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
 const shown=(a,v)=>a.reversed?-v:v;
 const tidy=v=>String(Math.round(v*10)/10).replace('-','−');
 const label=(a,v)=>tidy(shown(a,v))+(a.scale?' / '+tidy(a.max):a.unit);
 // One row an axis: variable or fixed, and the value it is fixed at.
 $('axes').innerHTML=axes.map(a=>'<div class="axis" data-axis="'+a.tag+'"><span class="axis-name" id="axis-'+a.tag+'">'+a.name+'</span>'+
  '<div class="segments" role="group" aria-labelledby="axis-'+a.tag+'"><button type="button" data-fix="0">Variable</button><button type="button" data-fix="1">Fixed</button></div>'+
  '<input type="range" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+shown(a,a.start)+'" aria-labelledby="axis-'+a.tag+'">'+
  '<span class="axis-range">Every value, '+tidy(a.min)+' to '+tidy(a.max)+a.unit+'</span><output></output></div>').join('');
 const sample=$('sample'),size=$('size'),get=$('get'),only=$('font-only'),share=$('share');
 // Tell the page how tall the bar along the bottom is, so a focused control scrolls clear of it.
 new ResizeObserver(([bar])=>document.documentElement.style.setProperty('--file-bar',bar.target.offsetHeight+'px')).observe($('file'));
 // Prefer the explicit link, including in a new tab or with storage disabled.
 function fromPlayground(){
  try{
   const s=JSON.parse(location.hash.startsWith('#style=')?decodeURIComponent(location.hash.slice(7)):sessionStorage.getItem('waltz-download-style'));
   const values={wght:s.wght,wdth:s.wdth,RNDS:s.bowl,HAND:s.drift,XBAR:s.xbar,slnt:-s.lean};
   if(!axes.every(a=>Number.isFinite(values[a.tag])&&values[a.tag]>=a.min&&values[a.tag]<=a.max))return null;
   if(!Number.isFinite(s.tracking)||typeof s.kern!=='boolean'||typeof s.features!=='string'||!/^"[a-zA-Z0-9]{4}" [0-9](, "[a-zA-Z0-9]{4}" [0-9])*$/.test(s.features))return null;
   return {values,features:s.features.split(', ').filter(f=>!f.startsWith('"HSET"')),kern:s.kern,tracking:s.tracking};
  }catch{return null}
 }
 const style=fromPlayground();
 // The Playground's letter choices and spacing travel with its style, while styles are chosen.
 let applied=false;
 const used=()=>applied&&state.styles==='choose';
 function features(){
  const list=used()?[...style.features]:[];
  if(fixed(axes.find(a=>a.tag==='HAND'))&&state.value.HAND)list.push('"HSET" 1');
  return list.join(', ')||'normal';
 }
 // What the choices come to: a release file as it is, a new cut, or nothing yet.
 function plan(){
  const pins=Object.fromEntries(axes.filter(fixed).map(a=>[a.tag,state.value[a.tag]]));
  const any=Object.keys(pins).length>0,pick={scope:state.scope,text:state.scope==='typed'?state.text:'',fixed:pins,format:state.format};
  if(state.scope==='typed'&&!state.text.trim())return {kind:'empty'};
  if(!any&&state.scope==='all')return {kind:'release',...release[state.format]};
  return {kind:'cut',pick,name:title({axes:pins,scope:state.scope})+'.'+state.format};
 }
 function css(now){
  const pinned=tag=>fixed(axes.find(a=>a.tag===tag));
  const weight=pinned('wght')?state.value.wght:'100 1000',stretch=pinned('wdth')?state.value.wdth+'%':'80% 125%';
  const family=(now.kind==='release'?naming.release:naming.family)+' Display';
  const face=`@font-face {
  font-family: "${family}";
  src: url("./${now.name}") format("woff2");
  font-weight: ${weight};
  font-stretch: ${stretch};
  font-display: swap;
}`;
  if(!used()&&features()==='normal')return face;
  return face+`

.playground {
  font-family: "${family}", sans-serif;
  font-weight: ${pinned('wght')?state.value.wght:400};
  font-stretch: ${pinned('wdth')?state.value.wdth:100}%;
  font-feature-settings: ${features()};
  font-kerning: ${used()&&!style.kern?'none':'normal'};
  letter-spacing: ${used()?style.tracking/100:0}em;
  text-transform: uppercase;
}`;
 }
 // The characters a choice keeps, drawn in the font. One cell a drawing: a small letter is
 // drawn as its capital, so it has no cell of its own. scripts/check-download.py holds the font to that.
 const cells=new Map();
 let cutter=null,asked=false;
 function open(){
  if(asked)return;asked=true;
  for(const c of drawn){
   const s=String.fromCodePoint(c),capital=s.toUpperCase();
   if(!s.trim()||capital!==s&&capital.length===s.length&&has.has(capital.codePointAt(0)))continue;
   const cell=document.createElement('span');cell.textContent=s;cells.set(c,cell);
  }
  $('glyphs').append(...cells.values());
  // The lists of characters live with the cutter, which is small. The heavy tools start later.
  import('./font-cut.js').then(m=>{cutter=m;preview()},()=>{});
 }
 function preview(){
  const typed=state.scope==='typed',all=state.scope==='all';
  if(!all&&!cutter)return;
  const keep=all?has:new Set((typed?cutter.typed(state.text):cutter.sets[state.scope]).filter(c=>has.has(c)));
  for(const [c,cell] of cells)cell.classList.toggle('out',!keep.has(c));
  $('glyphs').classList.toggle('only',typed);
  const missing=typed?[...new Set(state.text.normalize('NFC'))].filter(c=>c.trim()&&!has.has(c.codePointAt(0))):[];
  $('kept-note').textContent=all?'All '+drawn.length+' characters.'
   :!typed?keep.size+' of '+drawn.length+' characters. The faded ones are left out.'
   :!state.text.trim()?'Type the words to keep. They show here.'
   :(keep.size<2?'None of these characters are in the font.':keep.size+' characters, counting the space and both cases.')+(missing.length&&keep.size>1?' Not in the font: '+missing.slice(0,12).join(' ')+(missing.length>12?' …':''):'');
 }
 let turn=0,timer=0,addresses=[],licence=null;
 const untouched=share.textContent;
 function file({href,name,bytes,characters,pack}){
  const whole=release[state.format].bytes,part=bytes/whole;
  size.classList.remove('waiting');size.textContent=tools.size(bytes);
  $('meter-box').classList.remove('busy');$('meter').style.width=Math.max(1,Math.min(100,part*100))+'%';
  share.classList.remove('problem');
  share.textContent=href===release[state.format].href?untouched:(part<.01?'Less than 1%':Math.round(part*100)+'%')+' of the whole font ('+tools.size(whole)+').';
  $('css-block').hidden=state.format!=='woff2';
  get.href=pack?pack.href:href;get.download=pack?pack.name:name;get.removeAttribute('aria-disabled');
  get.textContent=pack?'Download ZIP':'Download · '+tools.size(bytes);
  only.hidden=!pack;
  if(pack){only.href=href;only.download=name;$('fact-zip').textContent=pack.holds+' · '+tools.size(pack.blob.size)}
  $('zip-label').hidden=$('fact-zip').hidden=!pack;
  $('fact-characters').textContent=characters;
 }
 function waiting(big,note,button,{problem=false,busy=false}={}){
  size.classList.add('waiting');size.textContent=big;
  $('meter-box').classList.toggle('busy',busy);$('meter').style.width=busy?'':'0';
  share.textContent=note;share.classList.toggle('problem',problem);
  get.removeAttribute('href');get.setAttribute('aria-disabled','true');get.textContent=button;
  only.hidden=$('zip-label').hidden=$('fact-zip').hidden=true;
  $('fact-characters').textContent='–';
 }
 // The font a visitor made, with what belongs beside it: its CSS for the web, and the licence.
 async function bundle(made,sheet){
  const {zip}=await import('./zip.js'),stem=made.name.replace(/\.[^.]+$/,''),web=made.name.endsWith('.woff2');
  licence||=fetch('OFL.txt').then(async r=>{if(!r.ok)throw Error('No licence');return new Uint8Array(await r.arrayBuffer())});
  licence.catch(()=>{licence=null});
  const files=[{name:made.name,data:made.file,store:web}];
  if(web)files.push({name:stem+'.css',data:new TextEncoder().encode(sheet+'\n')});
  files.push({name:'OFL.txt',data:await licence});
  return {blob:await zip(files),name:stem+'.zip',holds:web?'Font, CSS and licence':'Font and licence'};
 }
 function settle(){
  const now=plan(),mine=++turn,left=axes.filter(a=>!fixed(a)),sheet=now.name?css(now):'';
  clearTimeout(timer);
  $('fact-axes').textContent=left.length+' of '+axes.length+(left.length&&left.length<4?' · '+left.map(a=>a.name.toLowerCase()).join(', '):'');
  $('fact-name').textContent=now.name||'–';
  $('name-note').hidden=now.kind!=='cut';
  $('css-block').hidden=true;
  $('css').textContent=sheet;
  $('copy-status').textContent='';
  $('reset').hidden=!applied&&JSON.stringify(state)===JSON.stringify(fresh());
  if(now.kind==='release')return file(now);
  if(now.kind==='empty')return waiting('No file yet','Type the words to keep.','Type something first');
  const slow=state.format==='woff2'&&left.length>0&&state.scope!=='typed';
  waiting('Making your file',tools.started()?(slow?'Packing a variable font takes a few seconds.':'Nearly there.'):$('tools-note').textContent,'Making your file',{busy:true});
  // A dragged slider asks many times a second. Wait for it to rest.
  timer=setTimeout(async()=>{
   try{
    const made=await tools.cut(now.pick,early=>{if(mine===turn)$('fact-characters').textContent=early.characters});
    if(!made||mine!==turn)return;
    // Without the ZIP the font is still offered alone.
    const pack=await bundle(made,sheet).catch(()=>null);
    if(mine!==turn)return;
    addresses.forEach(a=>URL.revokeObjectURL(a));
    const href=URL.createObjectURL(new Blob([made.file],{type:state.format==='ttf'?'font/ttf':'font/woff2'}));
    addresses=[href];
    if(pack)addresses.push(pack.href=URL.createObjectURL(pack.blob));
    file({href,name:made.name,bytes:made.file.length,characters:made.characters,pack});
   }catch(error){
    if(mine===turn)waiting('No file',error.message||'The file could not be made.','Not available',{problem:true});
   }
  },tools.started()?180:0);
 }
 // The line draws the fixed values. A variable axis shows at its default.
 function proof(){
  sample.style.fontFeatureSettings=features();
  sample.style.fontKerning=used()&&!style.kern?'none':'normal';
  sample.style.letterSpacing=(used()?style.tracking/100:0)+'em';
  $('style-note').hidden=!used();
  $('feature-list').textContent=features();
  sample.style.fontVariationSettings=axes.map(a=>'"'+a.tag+'" '+(fixed(a)?state.value[a.tag]:a.start)).join(', ');
 }
 const wake=()=>sample.classList.add('display','whole-font');
 function paint(){
  for(const button of $('need').children)pressed(button,button.dataset.need===need);
  $('whole').hidden=need!=='whole';$('builder').hidden=need!=='smaller';
  if(need!=='smaller')return;
  for(const button of $('kinds').children)pressed(button,button.dataset.scope===state.scope);
  $('words-row').hidden=state.scope!=='typed';
  for(const button of $('styles').children)pressed(button,button.dataset.styles===state.styles);
  $('style-panel').hidden=state.styles!=='choose';
  for(const button of $('format').children)pressed(button,button.dataset.format===state.format);
  for(const row of $('axes').children){
   const a=axes.find(a=>a.tag===row.dataset.axis),on=state.fixed[a.tag],input=row.querySelector('input');
   for(const button of row.querySelectorAll('button'))pressed(button,(button.dataset.fix==='1')===on);
   input.hidden=!on;row.querySelector('.axis-range').hidden=on;
   input.value=shown(a,state.value[a.tag]);row.querySelector('output').textContent=on?label(a,state.value[a.tag]):'';
   if(on&&state.styles==='choose')window.paintRange?.(input);
  }
  const count=axes.filter(a=>state.fixed[a.tag]).length;
  $('axes-note').textContent=!count?'Nothing is fixed yet, so this is still every style.':count===axes.length?'One style. The smallest file.':count+' fixed, '+(axes.length-count)+' variable.';
  $('fix-all').hidden=count===axes.length;
  $('reset-styles').hidden=!applied&&!count&&axes.every(a=>state.value[a.tag]===a.start);
  $('from-row').hidden=!style||used();
  preview();proof();settle();
 }
 $('need').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  need=button.dataset.need;
  if(need==='smaller')open();
  paint();
 };
 $('kinds').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.scope=button.dataset.scope;paint();
  if(state.scope==='typed')$('words').focus();
 };
 $('words').oninput=e=>{state.text=e.target.value;preview();settle()};
 $('styles').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.styles=button.dataset.styles;
  if(state.styles==='choose')wake();
  paint();
 };
 $('format').onclick=e=>{const button=e.target.closest('button');if(button){state.format=button.dataset.format;paint()}};
 $('axes').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.fixed[button.closest('.axis').dataset.axis]=button.dataset.fix==='1';paint();
 };
 $('axes').oninput=e=>{
  const row=e.target.closest('.axis'),a=axes.find(a=>a.tag===row.dataset.axis);
  state.value[a.tag]=shown(a,+e.target.value);row.querySelector('output').textContent=label(a,state.value[a.tag]);
  $('reset-styles').hidden=false;
  proof();settle();
 };
 sample.onfocus=wake;
 const every=on=>{for(const a of axes)state.fixed[a.tag]=on};
 $('fix-all').onclick=()=>{every(true);paint();$('reset-styles').focus()};
 // Back to every style: nothing fixed, every value at the font's own.
 $('reset-styles').onclick=()=>{
  every(false);applied=false;
  for(const a of axes)state.value[a.tag]=a.start;
  paint();$('fix-all').focus();
 };
 $('from-playground').onclick=()=>{
  if(!style)return;
  applied=true;need='smaller';state.styles='choose';
  for(const a of axes){state.fixed[a.tag]=true;state.value[a.tag]=style.values[a.tag]}
  open();wake();paint();
 };
 $('reset').onclick=()=>{
  Object.assign(state,fresh());
  applied=false;$('words').value='';paint();
 };
 $('copy-css').onclick=async()=>{
  try{await navigator.clipboard.writeText($('css').textContent);$('copy-status').textContent='Copied'}
  catch{
   const range=document.createRange();range.selectNodeContents($('css'));
   const selection=getSelection();selection.removeAllRanges();selection.addRange(range);
   $('copy-status').textContent='Select the CSS above and copy it on your device.';
  }
 };
 $('need').hidden=false;document.querySelector('.download').classList.add('stepper');
 if(style&&location.hash.startsWith('#style='))$('from-playground').click();else paint();
}
