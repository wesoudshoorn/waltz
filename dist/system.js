(()=>{
 'use strict';
 const trigger=document.querySelector('.site-head .menu'),nav=document.querySelector('.site-head nav');
 function toggle(open){trigger.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)}
 if(trigger&&nav){
  trigger.onclick=()=>toggle(!nav.classList.contains('open'));
  document.addEventListener('click',e=>{if(!trigger.contains(e.target))toggle(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){toggle(false);trigger.focus()}});
 }
 const head=document.querySelector('.site-head');
 if(head&&document.querySelector('.standalone')){
  const fitHeader=()=>document.documentElement.style.setProperty('--head-size',head.offsetHeight+'px');
  fitHeader();
  if('ResizeObserver' in window)new ResizeObserver(fitHeader).observe(head);
 }
 const selector='input[type=range]';
 // The three marks on each side of the thumb stand taller, one step each. The first step
 // moves with the thumb. The second and third are sprung behind it, one after the other.
 // A step always ends between two marks, so each mark jumps from one height to the next:
 // the second and third step trail the thumb and settle a beat after it.
 // The marks travel with the thumb (see paintRange), so it is always centred between them.
 // The homepage keeps its flat marks.
 const stepped=!document.body.classList.contains('premiere');
 const pitch=7,mark=1.8,clear=9.5; // mark spacing, mark width, room kept beside the thumb (3px at least), in px
 const springs=[[46,.72],[30,.68]]; // second and third step: rad/s and damping ratio
 const still=matchMedia('(prefers-reduced-motion: reduce)'),moving=new Set();
 const sized='ResizeObserver' in window&&new ResizeObserver(all=>{for(const {target} of all)paintRange(target)});
 let clock=0,then=0;
 function raise(el){
  const first=el.first; // centre of the first mark
  // The gap after the last mark at or before x, and the gap before the first mark at or after x.
  const after=x=>first+Math.floor((x-first)/pitch)*pitch+pitch/2;
  const before=x=>first+Math.ceil((x-first)/pitch)*pitch-pitch/2;
  let left=before(el.at-clear+.01),right=after(el.at+clear-.01);
  const ends=[left,right];
  [el.at,...el.trail.map(t=>t.x)].forEach((x,i)=>{
   const reach=clear+(i+1)*pitch;
   left=Math.min(left,before(x-reach));right=Math.max(right,after(x+reach));
   ends.push(left,right);
  });
  ends.forEach((x,i)=>{
   if(el.steps[i]===x)return;
   el.steps[i]=x;
   el.style.setProperty((i%2?'--r':'--l')+(i>>1),x.toFixed(1)+'px');
  });
 }
 function follow(now){
  const dt=then?Math.min(48,now-then):16,turns=Math.ceil(dt/4),h=dt/turns/1000;
  then=now;
  for(const el of moving){
   for(let n=0;n<turns;n++){
    let lead=el.at;
    el.trail.forEach((t,i)=>{
     const [rate,damping]=springs[i];
     t.v+=(rate*rate*(lead-t.x)-2*damping*rate*t.v)*h;t.x+=t.v*h;lead=t.x;
    });
   }
   // Close and slow counts as arrived, so no mark is left to click over a moment late.
   if(!el.isConnected||el.trail.every(t=>Math.abs(el.at-t.x)<2&&Math.abs(t.v)<60)){
    for(const t of el.trail){t.x=el.at;t.v=0}
    moving.delete(el);
   }
   raise(el);
  }
  clock=moving.size?requestAnimationFrame(follow):0;
  if(!clock)then=0;
 }
 function paintRange(el){
  if(el.resetButton)el.resetButton.disabled=el.atDefault();
  const min=Number(el.min||0),max=Number(el.max||100),r=Math.min(1,Math.max(0,(+el.value-min)/(max-min||1)));
  if(!stepped){el.style.setProperty('--pos','calc('+(100*r)+'% + '+((.5-r)*11)+'px)');return}
  if(!el.steps){el.steps=[];if(sized)sized.observe(el)}
  const span=parseFloat(getComputedStyle(el).width)||el.clientWidth;
  if(!span)return;
  // The handle and the scale are both drawn from one number, the middle of the handle, on whole
  // device pixels. One mark always lies under that middle, so the raised marks stand equally far
  // from the handle on both sides, at every value and every width. On a scale fixed to the track
  // the handle sat up to 2.5px off centre between them, and browsers place their own thumb on
  // whole pixels by rules of their own, so the handle is drawn here (see system.css).
  // At the far end it stops one device pixel short, or the edge of the box can cut into it.
  const dot=window.devicePixelRatio||1,at=Math.min(Math.round(r*(span-11)*dot),Math.floor((span-11)*dot)-1)/dot+5.5;
  const shift=((at-mark/2)%pitch+pitch)%pitch;
  el.first=shift+mark/2;
  if(el.at!==at)el.style.setProperty('--pos',at+'px');
  if(el.shift!==shift){el.shift=shift;el.style.setProperty('--shift',shift.toFixed(3)+'px')}
  // Arrive in place on the first paint, after a resize, and when motion is reduced.
  if(!el.trail||el.span!==span||still.matches){
   el.at=at;el.span=span;el.trail=springs.map(()=>({x:at,v:0}));
   moving.delete(el);raise(el);
   return;
  }
  el.at=at;
  moving.add(el);
  if(!clock)clock=requestAnimationFrame(follow);
 }
 function paintRanges(scope=document){scope.querySelectorAll(selector).forEach(paintRange)}
 // A slider may follow a computed default, such as auto-fit or natural leading.
 function bindRangeReset(input,callback,atDefault,target){
  const label=input.labels?.[0];
  if(!label||input.resetButton)return;
  const button=document.createElement('button'),title=document.createElement('span');
  button.className='reset-one';button.type='button';button.innerHTML='<svg aria-hidden="true" viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.65"><path d="M2 3v5h5M2.5 8a7.1 7.1 0 1 1 .6 5"/></svg>';
  button.title='Reset '+label.firstChild.textContent.trim()+' to '+(target??input.defaultValue);
  button.setAttribute('aria-label',button.title);
  title.className='range-title';
  label.before(title);title.append(label,button);
  input.resetButton=button;
  input.atDefault=atDefault||(()=>+input.value===+input.defaultValue);
  button.onclick=()=>{
   if(callback)callback();
   else{
    input.value=input.defaultValue;
    for(const event of ['input','change'])input.dispatchEvent(new Event(event,{bubbles:true}));
   }
   paintRange(input);
   if(!input.disabled)input.focus({preventScroll:true});
  };
  const quickReset=e=>{e.preventDefault();if(!button.disabled)button.click()};
  const value=label.closest('.slider')?.querySelector('output');
  for(const node of [label,value,input]){
   if(!node)continue;
   node.addEventListener('dblclick',quickReset);
   if(node!==input)node.title='Double-click to reset';
  }
  paintRange(input);
 }
 // A scale that is not a percentage shows its top: 18 on a scale to 60 must not read as 18%.
 function scaleValue(input,output){
  const top=document.createElement('span');
  top.className='of';top.textContent=' / '+input.max;
  output.replaceChildren(input.value,top);
  input.setAttribute('aria-valuetext',input.value+' of '+input.max);
 }
 Object.assign(window,{paintRange,paintRanges,bindRangeReset,scaleValue});
 for(const el of document.querySelectorAll('.slider input[type=range]')){
  if(!el.closest('.settings')&&el.defaultValue)bindRangeReset(el);
 }
 paintRanges();
 document.addEventListener('input',e=>{if(e.target.matches(selector))paintRange(e.target)},true);
 if(document.querySelector('.masthead')){
  new MutationObserver(events=>{for(const ev of events)for(const node of ev.addedNodes){
    if(node.nodeType!==1||node.namespaceURI!=='http://www.w3.org/1999/xhtml')continue;
    if(node.matches(selector))paintRange(node);else if(node.childElementCount)paintRanges(node);
  }}).observe(document.body,{childList:true,subtree:true});
 }
})();
