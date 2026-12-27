// The original downloads stay available even if the builder cannot start.
// Three rules hold here:
//  - A size on this page is always a real file's size. While a file is being made the
//    page says "Measuring", never a guess.
//  - Opening the page fetches no font tools. The first choice that needs a new file starts
//    them (font-export.js), and the sample line asks for the display font at that moment too.
//  - The whole font is the release file, linked as it is. It is never rebuilt in the browser.
import {axes,naming,title} from './font-name.js';
const $=id=>document.getElementById(id),box=$('choices'),tools=window.WaltzFont;
if(box&&tools){
 // Written by development-display/shell.py from the files themselves.
 const release=JSON.parse(box.dataset.release);
 const state={scope:'all',text:'',format:'woff2',fixed:{},value:Object.fromEntries(axes.map(a=>[a.tag,a.start]))};
 const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
 const shown=(a,v)=>a.reversed?-v:v;
 const tidy=v=>String(Math.round(v*10)/10).replace('-','−');
 const label=(a,v)=>tidy(shown(a,v))+(a.scale?' / '+tidy(a.max):a.unit);
 $('axes').innerHTML=axes.map(a=>'<div class="axis" data-axis="'+a.tag+'"><span class="axis-name" id="axis-'+a.tag+'">'+a.name+'</span>'+
  '<div class="segments" role="group" aria-labelledby="axis-'+a.tag+'"><button type="button" aria-pressed="true">Variable</button><button type="button" data-fixed aria-pressed="false">Fixed</button></div>'+
  '<input type="range" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+shown(a,a.start)+'" aria-labelledby="axis-'+a.tag+'" hidden>'+
  '<span class="axis-range">'+tidy(a.min)+' to '+tidy(a.max)+a.unit+'</span><output></output></div>').join('');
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
  if(state.fixed.HAND&&state.value.HAND)list.push('"HSET" 1');
  return list.join(', ')||'normal';
 }
 // What the choices come to: a release file as it is, a new cut, or nothing yet.
 function plan(){
  const fixed=Object.fromEntries(axes.filter(a=>state.fixed[a.tag]).map(a=>[a.tag,state.value[a.tag]]));
  const any=Object.keys(fixed).length>0,pick={scope:state.scope,text:state.text,fixed,format:state.format};
  if(state.scope==='typed'&&!state.text.trim())return {kind:'empty',fixed};
  if(!any&&state.scope==='all')return {kind:'release',fixed,...release[state.format]};
  return {kind:'cut',fixed,pick,name:title({axes:fixed,scope:state.scope})+'.'+state.format};
 }
 function css(now){
  const weight=state.fixed.wght?state.value.wght:'100 1000',stretch=state.fixed.wdth?state.value.wdth+'%':'80% 125%';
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
  font-weight: ${state.fixed.wght?state.value.wght:400};
  font-stretch: ${state.fixed.wdth?state.value.wdth:100}%;
  font-feature-settings: ${features()};
  font-kerning: ${applied&&!style.kern?'none':'normal'};
  letter-spacing: ${applied?style.tracking/100:0}em;
  text-transform: uppercase;
}`;
 }
 let turn=0,timer=0,address='';
 function file(href,name,bytes,characters){
  const whole=release[state.format].bytes,part=bytes/whole;
  size.classList.remove('waiting');size.textContent=tools.size(bytes);
  $('meter').style.width=Math.max(1,Math.min(100,part*100))+'%';
  share.classList.remove('problem');
  share.textContent=href===release[state.format].href?'The whole font: every character, every style.':(part<.01?'Less than 1%':Math.round(part*100)+'%')+' of the whole font ('+tools.size(whole)+').';
  $('css-block').hidden=state.format!=='woff2';
  get.href=href;get.download=name;get.removeAttribute('aria-disabled');get.textContent='Download · '+tools.size(bytes);
  $('fact-characters').textContent=characters;
 }
 function waiting(big,note,button,problem=false){
  size.classList.add('waiting');size.textContent=big;$('meter').style.width='0';
  share.textContent=note;share.classList.toggle('problem',problem);
  get.removeAttribute('href');get.setAttribute('aria-disabled','true');get.textContent=button;
  $('fact-characters').textContent='–';
 }
 function settle(){
  const now=plan(),mine=++turn,left=axes.filter(a=>!state.fixed[a.tag]);
  clearTimeout(timer);
  $('fact-axes').textContent=left.length+' of '+axes.length+(left.length&&left.length<3?' · '+left.map(a=>a.name.toLowerCase()).join(', '):'');
  $('fact-name').textContent=now.name||'–';
  $('css-block').hidden=true;
  if(now.name)$('css').textContent=css(now);
  $('copy-status').textContent='';
  if(now.kind==='release')return file(now.href,now.name,now.bytes,now.characters);
  if(now.kind==='empty')return waiting('No file yet','Type the words to keep.','Type something first');
  waiting('Measuring',tools.started()?'Making the file to read its real size.':'Fetching the font tools. This happens once.','Measuring');
  // A dragged slider asks many times a second. Wait for it to rest.
  timer=setTimeout(async()=>{
   try{
    const made=await tools.cut(now.pick);
    if(!made||mine!==turn)return;
    if(address)URL.revokeObjectURL(address);
    address=URL.createObjectURL(new Blob([made.file],{type:state.format==='ttf'?'font/ttf':'font/woff2'}));
    file(address,made.name,made.file.length,made.characters);
   }catch(error){
    if(mine===turn)waiting('No file',error.message||'The file could not be made.','Not available',true);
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
  sample.style.fontVariationSettings=axes.map(a=>'"'+a.tag+'" '+(state.fixed[a.tag]?state.value[a.tag]:a.start)).join(', ');
 }
 const wake=()=>sample.classList.add('display','whole-font');
 function paint(){
  for(const button of $('kinds').children)pressed(button,button.dataset.scope===state.scope);
  $('words-row').hidden=state.scope!=='typed';
  for(const button of $('format').children)pressed(button,button.dataset.format===state.format);
  for(const row of $('axes').children){
   const a=axes.find(a=>a.tag===row.dataset.axis),fixed=!!state.fixed[a.tag],[free,fix]=row.querySelectorAll('button'),input=row.querySelector('input');
   pressed(free,!fixed);pressed(fix,fixed);
   input.hidden=!fixed;row.querySelector('.axis-range').hidden=fixed;
   input.value=shown(a,state.value[a.tag]);row.querySelector('output').textContent=fixed?label(a,state.value[a.tag]):'';
   if(fixed)window.paintRange?.(input);
  }
  $('from-playground').hidden=!style;
  proof();settle();
 }
 $('kinds').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.scope=button.dataset.scope;paint();
  if(state.scope==='typed')$('words').focus();
 };
 $('words').oninput=e=>{state.text=e.target.value;settle()};
 $('format').onclick=e=>{const button=e.target.closest('button');if(button){state.format=button.dataset.format;paint()}};
 $('axes').onclick=e=>{
  const button=e.target.closest('button');if(!button)return;
  state.fixed[button.closest('.axis').dataset.axis]='fixed' in button.dataset;wake();paint();
 };
 $('axes').oninput=e=>{
  const row=e.target.closest('.axis'),a=axes.find(a=>a.tag===row.dataset.axis);
  state.value[a.tag]=shown(a,+e.target.value);row.querySelector('output').textContent=label(a,state.value[a.tag]);
  proof();settle();
 };
 sample.onfocus=wake;
 $('from-playground').onclick=()=>{
  if(!style)return;
  applied=true;
  for(const a of axes){state.fixed[a.tag]=true;state.value[a.tag]=style.values[a.tag]}
  wake();paint();
 };
 $('fix-all').onclick=()=>{for(const a of axes)state.fixed[a.tag]=true;wake();paint()};
 $('reset').onclick=()=>{
  Object.assign(state,{scope:'all',text:'',format:'woff2',fixed:{},value:Object.fromEntries(axes.map(a=>[a.tag,a.start]))});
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
 $('builder').hidden=false;box.hidden=false;
 if(style&&location.hash.startsWith('#style='))$('from-playground').click();else paint();
}
