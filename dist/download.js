// The original downloads stay available even if the builder cannot start.
// Three rules hold here:
//  - A size on this page is always a real file's size. While a file is being made the
//    page says so, and shows what it knows already. It never guesses a size.
//  - Opening the page fetches no font tools. The first choice that needs a new file starts
//    them (font-export.js), and the sample line asks for the display font at that moment too.
//  - The whole font is the release file, linked as it is. It is never rebuilt in the browser.
import {axes,naming,title} from './font-name.js';
const $=id=>document.getElementById(id),box=$('choices'),tools=window.WaltzFont;
if(box&&tools){
 // Written by development-display/shell.py from the files themselves.
 const release=JSON.parse(box.dataset.release);
 // styles: 'variable' keeps every axis. 'fixed' fixes each axis ticked in `fixed`, all six to begin with.
 const fresh=()=>({scope:'all',text:'',format:'woff2',styles:'variable',fixed:Object.fromEntries(axes.map(a=>[a.tag,true])),value:Object.fromEntries(axes.map(a=>[a.tag,a.start]))});
 const state=fresh(),fixed=a=>state.styles==='fixed'&&state.fixed[a.tag];
 const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
 const shown=(a,v)=>a.reversed?-v:v;
 const tidy=v=>String(Math.round(v*10)/10).replace('-','−');
 const label=(a,v)=>tidy(shown(a,v))+(a.scale?' / '+tidy(a.max):a.unit);
 // One row an axis: a tick to fix it, and the value it is fixed at.
 $('axes').innerHTML=axes.map(a=>'<div class="axis" data-axis="'+a.tag+'"><button type="button" class="toggle" id="axis-'+a.tag+'" aria-pressed="true">'+a.name+'</button>'+
  '<input type="range" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+shown(a,a.start)+'" aria-labelledby="axis-'+a.tag+'">'+
  '<span class="axis-range" hidden>Variable, '+tidy(a.min)+' to '+tidy(a.max)+a.unit+'</span><output></output></div>').join('');
 const sample=$('sample'),size=$('size'),get=$('get'),share=$('share');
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
 let applied=false;
 function features(){
  const list=applied?[...style.features]:[];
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
  if(!applied&&features()==='normal')return face;
  return face+`

.playground {
  font-family: "${family}", sans-serif;
  font-weight: ${pinned('wght')?state.value.wght:400};
  font-stretch: ${pinned('wdth')?state.value.wdth:100}%;
  font-feature-settings: ${features()};
  font-kerning: ${applied&&!style.kern?'none':'normal'};
  letter-spacing: ${applied?style.tracking/100:0}em;
  text-transform: uppercase;
}`;
 }
 let turn=0,timer=0,address='';
 const untouched='The whole font. Choose fewer characters or one style to make it smaller.';
 function file(href,name,bytes,characters){
  const whole=release[state.format].bytes,part=bytes/whole;
  size.classList.remove('waiting');size.textContent=tools.size(bytes);
  $('meter-box').classList.remove('busy');$('meter').style.width=Math.max(1,Math.min(100,part*100))+'%';
  share.classList.remove('problem');
  share.textContent=href===release[state.format].href?untouched:(part<.01?'Less than 1%':Math.round(part*100)+'%')+' of the whole font ('+tools.size(whole)+').';
  $('css-block').hidden=state.format!=='woff2';
  get.href=href;get.download=name;get.removeAttribute('aria-disabled');get.textContent='Download · '+tools.size(bytes);
  $('fact-characters').textContent=characters;
 }
 function waiting(big,note,button,{problem=false,busy=false}={}){
  size.classList.add('waiting');size.textContent=big;
  $('meter-box').classList.toggle('busy',busy);$('meter').style.width=busy?'':'0';
  share.textContent=note;share.classList.toggle('problem',problem);
  get.removeAttribute('href');get.setAttribute('aria-disabled','true');get.textContent=button;
  $('fact-characters').textContent='–';
 }
 function settle(){
  const now=plan(),mine=++turn,left=axes.filter(a=>!fixed(a));
  clearTimeout(timer);
  $('fact-axes').textContent=left.length+' of '+axes.length+(left.length&&left.length<3?' · '+left.map(a=>a.name.toLowerCase()).join(', '):'');
  $('fact-name').textContent=now.name||'–';
  $('css-block').hidden=true;
  if(now.name)$('css').textContent=css(now);
  $('copy-status').textContent='';
  $('reset').hidden=now.kind==='release'&&state.format==='woff2';
  if(now.kind==='release')return file(now.href,now.name,now.bytes,now.characters);
  if(now.kind==='empty')return waiting('No file yet','Type the words to keep.','Type something first');
  const slow=state.format==='woff2'&&left.length>0&&state.scope!=='typed';
  waiting('Making your file',tools.started()?(slow?'Packing a variable font takes a few seconds.':'Nearly there.'):$('tools-note').textContent,'Making your file',{busy:true});
  // A dragged slider asks many times a second. Wait for it to rest.
  timer=setTimeout(async()=>{
   try{
    const made=await tools.cut(now.pick,early=>{if(mine===turn)$('fact-characters').textContent=early.characters});
    if(!made||mine!==turn)return;
    if(address)URL.revokeObjectURL(address);
    address=URL.createObjectURL(new Blob([made.file],{type:state.format==='ttf'?'font/ttf':'font/woff2'}));
    file(address,made.name,made.file.length,made.characters);
   }catch(error){
    if(mine===turn)waiting('No file',error.message||'The file could not be made.','Not available',{problem:true});
   }
  },tools.started()?180:0);
 }
 // The line draws the fixed values. A variable axis shows at its default.
 function proof(){
  sample.style.fontFeatureSettings=features();
  sample.style.fontKerning=applied&&!style.kern?'none':'normal';
  sample.style.letterSpacing=(applied?style.tracking/100:0)+'em';
  $('style-note').hidden=!applied;
  $('feature-list').textContent=features();
  sample.style.fontVariationSettings=axes.map(a=>'"'+a.tag+'" '+(fixed(a)?state.value[a.tag]:a.start)).join(', ');
 }
 const wake=()=>sample.classList.add('display','whole-font');
 function paint(){
  for(const button of $('kinds').children)pressed(button,button.dataset.scope===state.scope);
  $('words-row').hidden=state.scope!=='typed';
  for(const button of $('styles').children)pressed(button,button.dataset.styles===state.styles);
  $('style-panel').hidden=state.styles!=='fixed';
  for(const button of $('format').children)pressed(button,button.dataset.format===state.format);
  for(const row of $('axes').children){
   const a=axes.find(a=>a.tag===row.dataset.axis),on=!!state.fixed[a.tag],input=row.querySelector('input');
   pressed(row.querySelector('button'),on);
   input.hidden=!on;row.querySelector('.axis-range').hidden=on;
   input.value=shown(a,state.value[a.tag]);row.querySelector('output').textContent=on?label(a,state.value[a.tag]):'';
   if(on&&state.styles==='fixed')window.paintRange?.(input);
  }
  $('from-row').hidden=!style||applied;
  proof();settle();
 }
 $('kinds').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.scope=button.dataset.scope;paint();
  if(state.scope==='typed')$('words').focus();
 };
 $('words').oninput=e=>{state.text=e.target.value;settle()};
 $('styles').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.styles=button.dataset.styles;
  if(state.styles==='fixed')wake();else applied=false;
  paint();
 };
 $('format').onclick=e=>{const button=e.target.closest('button');if(button){state.format=button.dataset.format;paint()}};
 $('axes').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  const tag=button.closest('.axis').dataset.axis;state.fixed[tag]=!state.fixed[tag];paint();
 };
 $('axes').oninput=e=>{
  const row=e.target.closest('.axis'),a=axes.find(a=>a.tag===row.dataset.axis);
  state.value[a.tag]=shown(a,+e.target.value);row.querySelector('output').textContent=label(a,state.value[a.tag]);
  proof();settle();
 };
 sample.onfocus=wake;
 $('from-playground').onclick=()=>{
  if(!style)return;
  applied=true;state.styles='fixed';
  for(const a of axes){state.fixed[a.tag]=true;state.value[a.tag]=style.values[a.tag]}
  wake();paint();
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
 $('builder').hidden=false;
 if(style&&location.hash.startsWith('#style='))$('from-playground').click();else paint();
}
