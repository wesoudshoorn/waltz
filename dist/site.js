(() => {
'use strict';
const $=id=>document.getElementById(id);
const pressed=(el,v)=>el.setAttribute('aria-pressed',String(v));
const motion=()=>matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth';
const font='WaltzWorks-Display.woff2';
// Small, rendered proofs are served on the rail. Load the original vector poster on demand.
const series=[
 ['waltz','We rolled steel all night and called it a waltz','WE ROLLED|STEEL ALL NIGHT|AND CALLED IT|A WALTZ'],
 ['shift','Night shift','NIGHT|SHIFT'],
 ['weld','A spark in the dark','A SPARK|IN THE|DARK'],
 ['balls','Balls of steel','BALLS OF|STEEL'],
 ['temper','I lost my temper at the hardening shop','I LOST MY|TEMPER'],
 ['room','Nothing good was ever made at room temperature','NOTHING GOOD|WAS EVER MADE|AT ROOM|TEMPERATURE.'],
 ['metal','Heavy metal','HEAVY|METAL'],
 ['mark','Waltz Works','WALTZ|WORKS®']
];
const rail=$('rail'), poster=$('poster');
for(const modal of document.querySelectorAll('dialog')){
 modal.querySelector('.close').onclick=()=>modal.close();
 modal.onclick=e=>{if(e.target===modal){const r=modal.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()}};
}
const gallery=!!rail?.closest('.gallery');
if(rail){
let shown=0;
rail.innerHTML=series.map(([id,name],i)=>'<button aria-label="Enlarge '+name+'"><img width="580" height="820" '+(i?'loading="lazy" ':'')+'decoding="async" alt="'+name+'" data-file="specimen/thumbs/'+id+'.webp?v=091"></button>').join('');
const loadThumb=img=>{if(!img.src)img.src=img.dataset.file};
if('IntersectionObserver' in window){
 const visible=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){loadThumb(e.target);visible.unobserve(e.target)}}),{root:gallery?null:rail,rootMargin:gallery?'400px 0px':'0px 14%'});
 rail.querySelectorAll('img').forEach(img=>visible.observe(img));
}else rail.querySelectorAll('img').forEach(loadThumb);
function step(){return rail.children[1].offsetLeft-rail.children[0].offsetLeft}
function scroll(axis){rail.scrollBy({left:step()*axis,behavior:motion()})}
if(!gallery)rail.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();scroll(e.key==='ArrowRight'?1:-1)}};
function openPoster(n){
 shown=(n+series.length)%series.length;
 const [id,label]=series[shown];
 $('print').src=$('save-print').href='specimen/posters/'+id+'.svg?v=091';$('print').alt=label;
 $('save-print').download='Waltz-Works-'+id+'.svg';
 if(!poster.open)poster.showModal();
}
Array.from(rail.children).forEach((b,i)=>b.onclick=()=>openPoster(i));
poster.querySelector('.next').onclick=()=>openPoster(shown+1);
poster.querySelector('.previous').onclick=()=>openPoster(shown-1);
poster.onkeydown=e=>{if(e.key==='ArrowRight')openPoster(shown+1);if(e.key==='ArrowLeft')openPoster(shown-1)};
$('try-print').onclick=()=>{
 poster.close();
 if(gallery){location.assign('playground.html?poster='+series[shown][0]);return}
 chooseText(series[shown][2],series[shown][1]);$('playground').scrollIntoView({behavior:motion()});
};

}
// The same OpenType tags drive the live specimen, thumbnails and exported rule.
const forms={
 K:['ss14','KLAXON',['Angled','Flat'],'K ends on a diagonal cut. Flat levels it with the top of the capitals and the baseline, like the foot of R.'],
 X:['ss15','AXLE',['Angled','Flat'],'X ends on a diagonal cut. Flat levels it with the top of the capitals and the baseline.'],
 I:['cv09','MILL',['Stem','Barred'],'The plain I stays a single stroke at every width. The alternate adds a head and a foot.'],
 A:['cv01','ATLAS',['Base','Wide','Extra'],'The alternate spreads the feet, broadens the flat crown and lowers the bar.'],
 M:['cv03','MASS',['Base','Wide','Extra','Classic'],'Classic echoes the open legs of the classic W. Wide spreads the shoulders. Extra lifts the centre.'],
 N:['cv06','NINE',['Base','Projecting','Extra'],'The projecting form moves the diagonal in from the ends. Extra also spreads the uprights.'],
 H:['cv08','HEAT',['Base','Extra'],'The alternate raises the crossbar as it moves the uprights apart.'],
 W:['cv04','WORK',['Base','Classic','Wide','Extra'],'Classic opens the outside legs. The wide forms flatten both feet and move the middle join.'],
 T:['cv11','TYPE',['Base','Wide'],'The wider top stroke turns down at both ends, echoing the returns on the beam.'],
 E:['cv12','STEEL',['Base','Extra'],'A shorter, higher middle arm opens up the space between the longer arms.'],
 L:['cv10','ROLL',['Base','Plain','Returns'],'The little projecting strokes on the head and foot appear on the painted L.'],
 P:['cv07','PRESS',['Base','Open'],'A gap opens between the bowl and the stem. The overall width changes only when needed to keep the gap open.'],
 Y:['cv02','YARD',['Base','Wide','Extra'],'The fork rises and gains a horizontal bridge between its arms.'],
 V:['cv05','VALVE',['Base','Wide','Extra'],'The point gives way to a flat base that echoes the crown of the A.']
};
// Drag the poster strip with a mouse. Touch and trackpad use native scrolling.
if(rail&&!gallery){
let drag=null,dragged=false;
rail.onpointerdown=e=>{dragged=false;if(e.pointerType==='mouse'&&e.button===0)drag={x:e.clientX,left:rail.scrollLeft}};
rail.addEventListener('pointermove',e=>{
 if(!drag||!e.buttons)return;
 if(!dragged&&Math.abs(e.clientX-drag.x)<6)return;
 if(!dragged){rail.setPointerCapture(e.pointerId);rail.classList.add('dragging');dragged=true}
 rail.scrollLeft=drag.left+drag.x-e.clientX;
});
rail.ondragstart=e=>e.preventDefault();
window.addEventListener('pointerup',finishDrag);window.addEventListener('pointercancel',finishDrag);
function finishDrag(){drag=null;rail.classList.remove('dragging')}
rail.addEventListener('click',e=>{if(dragged&&e.detail){e.stopImmediatePropagation();dragged=false}},true);
}
if(!$('playground'))return;
// The editor and the exported CSS share one production font.
const defaults=()=>({bowl:50,drift:0,lean:0,xbar:0,base:'poster',wght:750,wdth:100,letters:{},mono:false,custom:true,kern:true,calt:true,dlig:false,leading:0,tracking:0,size:0,align:"center"});
const proofName=typeof location!=='undefined'&&new URLSearchParams(location.search).get('sample');
const proofLink=['wooop','hand','bars','slant','reverse','names','kerning','kiln','mill','industry','sliced','loose','nocna','beam-a','mass','letterpick','fox-hand','overtime','nightshift','split','two-ws','classic-ws','all-forms','wide-i','masthead','fox-wide'].includes(proofName);
let state=defaults();
function resetValue(id){state[id]=defaults()[id]}
const txt=$('editable'),code=$('code'),sentence=$('sentence'),choices=$('forms');
const demonstration='SIX HEAVY PLATES\nMADE IN THE\nSTEELWORKS';
const roundProof='WOOOP\nWOOOP';
const barProof='FEEL\nTHE HEAT';
const help='Choose a form to change that letter throughout your text.';
const active=()=>state.custom?state.letters:{};
function tags(cut,letters,mono=false){
 const f=cut==='beam'?['"ss11" 1']:[];
 for(const key of Object.keys(forms)){ const v=letters[key];if(v)f.push('"'+forms[key][0]+'" '+v); }
 if(!mono)f.push('"kern" '+Number(state.kern),'"calt" '+Number(state.calt),'"dlig" '+Number(state.dlig));
 if(mono)f.push('"ss12" 1','"kern" 0','"calt" 0','"dlig" 0');
 if(state.drift)f.push('"HSET" 1');
 return f.join(', ')||'normal';
}
function fontAxes(w,d){
 return '"wght" '+w+', "wdth" '+d+', "RNDS" '+state.bowl+', "HAND" '+state.drift+', "XBAR" '+state.xbar+', "slnt" '+(-state.lean);
}
function apply(node,w,d,cut,letters,mono=false){
 node.style.fontVariationSettings=fontAxes(w,d);
 node.style.fontFeatureSettings=tags(cut,letters,mono);
 node.style.fontKerning=mono||!state.kern?'none':'normal';
}
// Keep the homepage and Playground in sync in this tab.
let draft=txt?.defaultValue??'';
const sessionKey='waltz-display-v081';
let savedSample=null;
// The name shown for words that came from a poster or an older link, not from the menu or the visitor.
let named=null;
const sampleValue=()=>txt?txt.value:draft;
function snapshot(){
 if(proofLink)return;
 try{sessionStorage.setItem(sessionKey,JSON.stringify({state,text:sampleValue(),savedSample,split:true,named}))}catch{}
}
function restore(){
 try{
  const saved=JSON.parse(sessionStorage.getItem(sessionKey));
  if(!saved||typeof saved.text!=='string'||!saved.state)return;
  const v=saved.state;
  const clean=defaults();
  clean.base=v.base==='beam'?'beam':'poster';
  if(Number.isInteger(v.wght)&&v.wght>=100&&v.wght<=1000&&v.wght%10===0)clean.wght=v.wght;
  if(Number.isInteger(v.wdth)&&v.wdth>=80&&v.wdth<=125)clean.wdth=v.wdth;
  if(['left','center','right'].includes(v.align))clean.align=v.align;
  for(const [k,lo,hi] of [['tracking',-5,25],['leading',85,180],['size',14,420]]){
   if(Number.isInteger(v[k])&&v[k]>=lo&&v[k]<=hi)clean[k]=v[k];
  }
  if(Number.isInteger(v.bowl))clean.bowl=Math.min(60,Math.max(0,v.bowl));
  if(Number.isInteger(v.xbar)&&Math.abs(v.xbar)<=100)clean.xbar=v.xbar;
  if(Number.isFinite(v.lean)&&Math.abs(v.lean)<=6)clean.lean=v.lean;
  if(Number.isInteger(v.drift)&&v.drift>=0&&v.drift<=100)clean.drift=v.drift;
  for(const k of ['custom','mono','kern','calt','dlig'])if(typeof v[k]==='boolean')clean[k]=v[k];
  for(const k of Object.keys(forms)){
   const n=v.letters?.[k];
   if(Number.isInteger(n)&&n>0&&n<forms[k][2].length)clean.letters[k]=n;
  }
  // K and X once shared one switch (ss13, still in the font). A choice saved then meant both.
  if(!saved.split&&clean.letters.K)clean.letters.X=clean.letters.K;
  state=clean;savedSample=typeof saved.savedSample==="string"?saved.savedSample.slice(0,240):null;named=typeof saved.named==="string"?saved.named.slice(0,240):null;draft=saved.text.slice(0,240);
  if(txt){
    txt.value=draft;
    syncPicker();
  }
 }catch{}
}
window.addEventListener('pagehide',snapshot);
window.addEventListener('pageshow',e=>{if(e.persisted&&!proofLink){restore();render()}});
const measure=document.createElement('span');
measure.className='display measure';measure.setAttribute('aria-hidden','true');
measure.style.cssText='position:absolute;visibility:hidden;pointer-events:none;white-space:pre;line-height:1;width:max-content;font-size:100px';
const hiddenBox=document.createElement('div');
hiddenBox.style.cssText='position:absolute;top:0;left:0;width:1px;height:1px;overflow:hidden;pointer-events:none';
hiddenBox.append(measure);document.body.append(hiddenBox);
// The menu has two kinds of entry. A text changes the words and leaves the style alone.
// A style preset sets the words and every setting, exactly as its link (?sample=name) does.
// An edited draft stays at the top of the menu through both, and through tab-local navigation.
function syncPicker(){
 const menu=$('sample'),other=$('linked-text'),value=txt.value.replaceAll('\n','|');
 const listed=!txt.value.includes('|')&&Array.from(menu.options).some(o=>o.id!=='linked-text'&&o.value===value&&o.value!=='');
 if(listed)named=null;
 if(!listed&&named===null&&savedSample===null)savedSample=txt.value;
 $('your-text').hidden=savedSample===null;
 // Words from a poster or an older link are not in the menu. Show them under their own name,
 // so they never pass for the visitor's draft.
 other.hidden=named===null;other.textContent=named??'';other.value=named===null?'|':value;
 menu.value=listed||named!==null?value:'';
}
function setText(text){
 txt.value=text;
 syncPicker();
 firstEdit=true;highlight(null);fit();
}
function chooseText(value,name=null){
 if(value===''){if(savedSample!==null){named=null;setText(savedSample)}}
 else{named=name;setText(value.split('|').join('\n'))}
}
function pickSample(option){
 if(option.id==='linked-text')return;
 if(option.dataset.style){loadExample(option.dataset.style);render()}
 else chooseText(option.value);
}
function typed(){wholeFont();savedSample=txt.value;named=null;$('your-text').hidden=false;$('linked-text').hidden=true;$('sample').value='';highlight(null);fit()}
function rangeValue(id,v,unit=''){
 const input=$(id);input.value=v;
 window.paintRange(input);
 const output=document.querySelector('output[for="'+id+'"]');
 if(unit==='scale')return window.scaleValue(input,output);
 const label=id==='lean'&&v?(Math.abs(v)+'° '+(v<0?'left':'right')):String(v)+unit;
 output.value=label;
 input.setAttribute('aria-valuetext',label);
}
function lineHeightNatural(text){return /[^A-Z0-9 .,:;!?\n-]/.test(text.toUpperCase())?132:100}
function lineHeight(text){return state.leading||lineHeightNatural(text)}
// Frame rails live on adjoining glyphs. A single native textarea has one
// letter-spacing value, so keep the preferred tracking separate from the proof.
function frameActive(text){
 return state.calt&&!state.mono&&/\[(?:\d{1,4}(?:-\d{0,4})?|-\d{1,4})\]/.test(text);
}
function trackingFor(text){return frameActive(text)?0:state.tracking}
function spacingUI(text){
 const locked=frameActive(text);
 $('tracking').disabled=locked;
 rangeValue('tracking',trackingFor(text),'%');
 $('tracking-note').hidden=!locked;
 $('unframe').textContent=state.tracking?'Turn off frames to restore '+state.tracking+'%':'Turn off frames';
 const note=state.mono?'Monospacing pauses kerning, frames and ligatures.':
  !state.calt?'Turn on number frames to join bracketed digits.':
  locked?'Tracking stays at 0% for this sample to keep the frame joined.':'Type [20] or [20-37] for a framed number.';
 if($('feature-note').textContent!==note)$('feature-note').textContent=note;
}
function fitNode(node,text){
 spacingUI(text);
 const limit=node.parentElement,w=limit.clientWidth,h=limit.clientHeight;
 if(!w||!h)return;
 const v=text.toUpperCase().normalize('NFC'),lines=v.split('\n').length;
 const lead=lineHeight(v),lh=lead/100;
 apply(measure,state.wght,125,state.base,active(),state.mono);
 measure.style.letterSpacing=trackingFor(v)/100+'em';
 measure.textContent=v||'I';
 const em=measure.getBoundingClientRect().width/100;
 // Leave room at the ends of the text for the tall native font box.
 // The browser counts the last descender toward scrollHeight even for caps.
 // Budget both ends in the fit, then leave the lower inset unpadded.
 const pad=Math.max(0,(1.39-lh)/2);
 const size=state.size||Math.max(14,Math.min(420,(w-14)/Math.max(.4,em),(h-6)/(lh*lines+2*pad)));
 const padding=Math.ceil(size*pad);
 const align=state.align;
 for(const el of [node,sentence]){
  el.style.setProperty('--glyph-size',size+'px');el.style.lineHeight=lh;
  el.style.height=Math.min(h,Math.ceil(size*lh*lines)+padding*2+4)+'px';
  el.style.paddingBlock=padding+'px 0px';
  el.style.letterSpacing=measure.style.letterSpacing;
  el.style.textAlign=align;
 }
 pressed($('fit'),!state.size);
 rangeValue('size',Math.round(size),'px');
 rangeValue('leading',lead,'%');

 window.dispatchEvent(new Event('work-proof'));
}
function fit(){
 // Carry the same active overrides as Copy SVG, including on ?sample= links.
 // Only settings travel in the fragment. The visitor's text stays in this tab.
 const {text,...style}=window.waltzProof();
 const encoded=JSON.stringify(style);
 $('this-style').href='download.html#style='+encodeURIComponent(encoded);
 try{sessionStorage.setItem('waltz-download-style',encoded)}catch{}
 fitNode(txt,txt.value);

 if(!sentence.hidden)syncMirror();
}
let firstEdit=true;
txt.onfocus=()=>{
 highlight(null);
 if(firstEdit){firstEdit=false;requestAnimationFrame(()=>{if(document.activeElement===txt)txt.select()})}
};
function edit(){txt.focus({preventScroll:true});txt.select()}
txt.parentElement.onclick=e=>{if(e.target!==txt)edit()};
txt.oninput=typed;
$('sample').onchange=e=>pickSample(e.target.selectedOptions[0]);
for(const b of document.querySelectorAll('button.flip'))b.onclick=()=>pressed(b,b.closest('.paper').classList.toggle('inverse'));
// Place corresponding forms in facing groups. Keep feature IDs independent of layout.
const keys=['I','T','M','W','A','Y','V','N','H','E','K','X','L','P'];
for(const c of keys){
 const group=document.createElement('div');group.dataset.letter=c;group.className='segments';group.setAttribute('role','group');group.setAttribute('aria-label',(forms[c][4]||c)+' forms');
 // Keep feature numbers stable for existing CSS. Pair the two Classic forms visually.
 const order=c==='M'?[0,3,1,2]:forms[c][2].map((_,i)=>i);
 order.forEach(n=>{
  const label=forms[c][2][n];
  if(c==='L'&&n===0)return;
  const b=document.createElement('button');b.type='button';b.dataset.option=n;
  b.title=(forms[c][4]||c)+' · '+label;b.setAttribute('aria-label',label+' '+(forms[c][4]||c));
  b.innerHTML='<span class="display" aria-hidden="true">'+c+'</span>';
  group.append(b);
 });
 choices.append(group);
}
// Highlight the existing preview without changing the native selection or caret.
function syncMirror(){
 sentence.style.setProperty('--glyph-size',txt.style.getPropertyValue('--glyph-size'));
 sentence.style.lineHeight=txt.style.lineHeight;
 sentence.style.height=txt.style.height;
 sentence.style.width=txt.clientWidth+'px';
 sentence.scrollTop=txt.scrollTop;sentence.scrollLeft=txt.scrollLeft;
}
function highlight(c,n){
 const text=txt.value.toUpperCase().normalize('NFC');
 const tint=c&&document.activeElement!==txt;
 let found=false;
 if(tint){
  const run=document.createDocumentFragment();
  for(const ch of text){
   const root=ch==='Ł'?'L':ch.normalize('NFD')[0];
   if(!(forms[c][5]||c).includes(root)){run.append(ch);continue}
   const mark=document.createElement('span');mark.className='lit';mark.textContent=ch;
   run.append(mark);found=true;
  }
  if(found)sentence.replaceChildren(run);
 }
 sentence.hidden=!found;txt.classList.toggle('masked',found);
 if(found)syncMirror();
 const note=c?(forms[c][4]||c)+' · '+forms[c][2][n]+' — '+forms[c][3]:help;
 if($('detail').textContent!==note)$('detail').textContent=note;
}
txt.addEventListener('scroll',()=>{if(!sentence.hidden)syncMirror()});
function hover(e){
 const b=e.target.closest('button[data-option]');
 if(!b){highlight(null);return}
 highlight(b.parentElement.dataset.letter,+b.dataset.option);
}
choices.addEventListener('pointerover',hover);choices.addEventListener('focusin',hover);
choices.addEventListener('pointerleave',()=>highlight(null));
choices.addEventListener('focusout',e=>{if(!choices.contains(e.relatedTarget))highlight(null)});
const machine=$('playground'),settings=$('settings');
function enterLetters(){
 // Open letter proofs at the variants without a native fragment scroll
 // that would pull the entire editor past the top of the viewport.
 const panel=location.hash||(['kiln','mill','letterpick','fox-hand','all-forms','masthead','fox-wide'].includes(proofName)?'#letters':'');
 if(panel!=='#letters')return;
 const letters=$(panel.slice(1));
 requestAnimationFrame(()=>{
  if(settings.scrollHeight>settings.clientHeight+1){
   settings.scrollTop+=letters.getBoundingClientRect().top-settings.getBoundingClientRect().top;
  }else letters.scrollIntoView({block:'start',behavior:'instant'});
 });
}
window.addEventListener('hashchange',enterLetters);
const inertNodes=[];
function expand(on){
 const was=machine.classList.contains('enlarged');
 if(was===on)return;
 machine.classList.toggle('enlarged',on);
 pressed($('expand'),on);$('expand').querySelector('span').textContent=$('expand').title=on?'Exit full screen':'Full screen';
 if(on){
  for(const node of document.querySelectorAll('body > header,body > footer,main > :not(#playground)')){
   if(!node.inert){node.inert=true;inertNodes.push(node)}
  }
 }else{
  for(const node of inertNodes)node.inert=false;
  inertNodes.length=0;
 }
 fit();
}
$('expand').onclick=()=>expand(!machine.classList.contains('enlarged'));
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!document.querySelector('dialog[open]'))expand(false);
});
window.waltzProof=(text=txt.value)=>({text:txt.value,wght:state.wght,wdth:state.wdth,bowl:state.bowl,drift:state.drift,xbar:state.xbar,lean:state.lean,tracking:trackingFor(text),
 features:tags(state.base,active(),state.mono),kern:state.kern&&!state.mono});
function variantDefault(c){return c==='L'?(state.base==='beam'?2:1):0}
// The page loads a Latin cut of the display face. Text with any other character is set
// from the whole font in one piece, so kerning never stops where the two files meet.
// Switch only once that font has arrived, so the headline never drops to the fallback.
const beyondLatin=/[^\u0020-\u007e\u00a0\u00b7\u00d7\u2013\u2014\u2018\u2019\u201c\u201d\u2026\n]/;
let whole=false;
function wholeFont(){
 if(whole||!txt||!beyondLatin.test(txt.value))return;
 whole=true;
 // On the root, so the hidden line that measures the fit is set from the same font.
 document.fonts.load('400 90px "Waltz Works Complete"').then(()=>{document.documentElement.classList.add('whole-font');fit()}).catch(()=>{whole=false});
}
function render(){
 wholeFont();
 for(const b of document.querySelectorAll('[data-base]'))pressed(b,b.dataset.base===state.base);
 for(const b of document.querySelectorAll('.mono'))pressed(b,state.mono);
 const total=Object.keys(state.letters).length;
 $('form-count').textContent=total?' · '+total:'';
 $('letter-actions').hidden=!total;pressed($('apply-forms'),state.custom);
 $('clear').disabled=!total;
 for(const b of document.querySelectorAll('[data-tag]')){
  b.disabled=state.mono;pressed(b,!state.mono&&state[b.dataset.tag]);
 }
 for(const b of document.querySelectorAll('[data-align]'))pressed(b,b.dataset.align===state.align);
 for(const g of choices.children){
  const c=g.dataset.letter;
  for(const b of g.children){
   const v=+b.dataset.option;
   pressed(b,v===(active()[c]||variantDefault(c)));
   apply(b.firstChild,580,100,state.base,{[c]:v},state.mono);
  }
 }
 axes();
}
function axes(){
 rangeValue('wght',state.wght);rangeValue('wdth',state.wdth,'%');rangeValue('bowl',state.bowl,'scale');
 rangeValue('drift',state.drift,'%');rangeValue('xbar',state.xbar,'%');rangeValue('lean',state.lean,'°');
 $('reset').disabled=JSON.stringify(state)===JSON.stringify(defaults());
 for(const el of [txt,sentence])apply(el,state.wght,state.wdth,state.base,active(),state.mono);
 fit();
}
for(const key of ['bowl','drift','xbar','lean'])$(key).oninput=e=>{state[key]=+e.target.value;render()};
for(const tag of ['wght','wdth','tracking','leading','size'])$(tag).oninput=e=>{state[tag]=+e.target.value;axes()};
for(const b of document.querySelectorAll('button[data-base]'))b.onclick=()=>{
 state.base=b.dataset.base;
 if(state.letters.L===variantDefault('L'))delete state.letters.L;
 render();
};
for(const b of document.querySelectorAll('.mono'))b.onclick=()=>{state.mono=!state.mono;render()};
$('apply-forms').onclick=()=>{state.custom=!state.custom;render()};
choices.onclick=e=>{
 const b=e.target.closest('button[data-option]');if(!b)return;
 const c=b.parentElement.dataset.letter,v=+b.dataset.option;
 if(v===variantDefault(c))delete state.letters[c];else state.letters[c]=v;
 state.custom=true;render();highlight(c,v);
};
$('fit').onclick=()=>{state.size=state.size?0:Number($('size').value);fit()};
for(const b of document.querySelectorAll('[data-tag]'))b.onclick=()=>{
 const key=b.dataset.tag;
 state[key]=!state[key];render();
};
for(const b of document.querySelectorAll('[data-align]'))b.onclick=()=>{state.align=b.dataset.align;render()};
$('unframe').onclick=()=>{
 state.calt=false;render();$('tracking').focus({preventScroll:true});
};
// Both buttons leave the page once they have done their work. Hand the keyboard to the settings
// instead of dropping it at the top of the page.
const keep=button=>{if(document.activeElement===button)settings.focus({preventScroll:true})};
$('clear').onclick=()=>{keep($('clear'));state.letters={};state.custom=true;render();highlight(null)};
$('reset').onclick=()=>{
 keep($('reset'));state=defaults();
 highlight(null);render();settings.scrollTop=0;txt.scrollTop=txt.scrollLeft=0;
};
function cssText(text=sampleValue()){
 return '@font-face {\n  font-family: "Waltz Works";\n  src: url("./'+font+'") format("woff2");\n  font-weight: 100 1000;\n  font-stretch: 80% 125%;\n  font-display: swap;\n}\n\n.waltz-work {\n  font-family: "Waltz Works", sans-serif;\n  font-weight: '+state.wght+';\n  font-variation-settings: '+fontAxes(state.wght,state.wdth)+';\n  font-feature-settings: '+tags(state.base,active(),state.mono)+';\n  font-kerning: '+(state.mono||!state.kern?'none':'normal')+';\n  letter-spacing: '+(trackingFor(text)/100)+'em;\n  text-align: '+state.align+';\n  line-height: '+(lineHeight(text)/100)+';\n  '+(state.size?'font-size: '+state.size+'px;\n  ':'')+'text-transform: uppercase;\n}';
}
function cssModal(){
 $('hand-note').hidden=!state.drift;
 $('snippet').textContent=cssText(txt.value);$('copy-status').textContent='';
 $('copy').textContent='Copy CSS';code.showModal();
}
for(const button of document.querySelectorAll('.export-css'))button.onclick=cssModal;
$('copy').onclick=async()=>{
 const text=$('snippet').textContent;
 try{await navigator.clipboard.writeText(text);$('copy').textContent='Copied'}
 catch(e){
  const range=document.createRange();range.selectNodeContents($('snippet'));const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);
  try{if(document.execCommand('copy')){$('copy').textContent='Copied';return}}catch{}
  $('copy-status').textContent='Select the CSS above and copy it on your device.';
 }
};
for(const input of settings.querySelectorAll('.slider input[type=range]')){
 const id=input.id,initial=defaults()[id];
 if(typeof initial!=='number')continue;
 const target=({size:'auto fit',leading:'natural line height',lean:'upright'})[id]??initial;
 window.bindRangeReset(input,()=>{resetValue(id);render()},()=>state[id]===initial,target);
}
restore();
const selectedPoster=series.find(([id])=>id===new URLSearchParams(location.search).get('poster'));
function loadExample(key){
 const samples={
  // Motion examples load by URL and leave the visitor's saved draft alone.
  'beam-a':['A',{wght:550,base:'beam'}],
  'wide-i':['WIDE',{wght:820,wdth:125,tracking:-1,letters:{I:1}}],
  masthead:['OVERTIME',{wght:920,wdth:81,tracking:-1,letters:{V:1,T:1,I:1,M:1}}],
  'fox-wide':['THE QUICK BROWN\nFOX JUMPS OVER\nTHE LAZY DOG.',{wght:820,wdth:97,tracking:-1,drift:92,letters:{I:1,W:1,L:2,A:2,Y:2,P:1}}],
  mass:['MASS',{wght:800,wdth:125,tracking:-1}],
  letterpick:['WALTZ',{wght:680,wdth:92,letters:{W:3,A:2,L:2,T:1}}],
  'fox-hand':['THE QUICK\nBROWN FOX\nJUMPS\nOVER THE\nLAZY DOG.',{wght:820,drift:92,letters:{I:1,W:1,L:2,A:2,Y:2,P:1}}],
  'all-forms':['SIX HEAVY PLATES\nMADE IN THE\nSTEELWORKS',{wght:590}],
  overtime:['OVERTIME',{wght:950,wdth:81,tracking:-1}],
  nightshift:['NIGHT\nSHIFT',{wght:960,wdth:80,tracking:-2}],
  split:['NOWAK\n10.08',{wght:940,wdth:113,lean:6}],
  'classic-ws':['WALTZ\nWORK',{wght:940,wdth:100,tracking:-1,align:'left',letters:{W:1}}],
  'two-ws':['WALTZ\nWORK',{wght:940,wdth:100,tracking:-1,align:'left'}],
  wooop:[roundProof,{wght:200,bowl:60}],
  hand:[roundProof,{wght:220,bowl:56,drift:90}],
  bars:[barProof,{wght:600,xbar:95}],
  industry:['HEAVY\nINDUSTRY',{wght:1000,wdth:125}],
  sliced:['PRECISELY\nSLICED',{wght:160,wdth:92}],
  loose:['LOOSE\nSCREWS',{wght:650,wdth:100,drift:100}],
  nocna:['NOCNA\nZMIANA',{wght:220,wdth:125}],
  mill:['MILL\nTOWN\nWALTZ',{wght:700,letters:{M:3,I:1,W:1,T:1}}],
  kiln:['KILN\nWORK\nKRAKÓW',{wght:900,wdth:80}],
  kerning:['WALTZ WORKS\nSTAL STEEL\nBUILT TO LAST',{}],
  names:['WALTZ WORKS\nWALZ WORKS',{wght:780}],
  reverse:['HOT\nROLLED',{wght:830,lean:-6}],
  slant:['HOT\nROLLED',{wght:830,lean:6}]
 };
 const [proofText,position]=samples[key];
 state={...defaults(),...position};
 named=proofText.replaceAll('\n',' ');
 setText(proofText);
 settings.scrollTop=0;txt.scrollTop=txt.scrollLeft=0;
}
if(proofLink)loadExample(proofName);
else if(selectedPoster){
 chooseText(selectedPoster[2],selectedPoster[1]);
 history.replaceState(null,'',location.pathname+location.hash);
}
render();enterLetters();
for(const link of document.querySelectorAll('#type-samples [data-example]')){
 link.addEventListener('click',e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  e.preventDefault();
  loadExample(link.dataset.example);
  render();
  machine.scrollIntoView({block:'start',behavior:motion()});
  $('sample').focus({preventScroll:true});
 });
}
window.addEventListener('resize',fit);
if('ResizeObserver' in window){
 const sizes=new ResizeObserver(fit);
 sizes.observe(txt.parentElement);
}
document.fonts.ready.then(fit);
let started=false;
function loadDisplay(){
 if(started)return;started=true;
 document.fonts.load('400 90px "Waltz Works"').then(faces=>{
  if(!faces.length)throw Error('Font missing');
  document.body.classList.add('web-ready');fit();
 }).catch(()=>{
  if($('detail'))$('detail').textContent='The display font could not load. Refresh to retry.';
  $('detail').textContent='Font unavailable. Reload to try again.';
 });
}
if('IntersectionObserver' in window){
 const near=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){near.disconnect();loadDisplay()}},{rootMargin:'440px'});
 for(const n of document.querySelectorAll('.machine,#process'))near.observe(n);
}else loadDisplay();
})();
