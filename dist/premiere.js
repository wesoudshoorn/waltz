(()=>{
 'use strict';
 const $=s=>document.querySelector(s);
 const word=$('#word'),row=$('.type-line'),weight=$('#headline-weight'),number=$('output[for="headline-weight"]');
 const follow=matchMedia('(hover:hover) and (pointer:fine)');
 const reduced=matchMedia('(prefers-reduced-motion:reduce)');
 const cover=$('.opening'),fire=$('.fire');
 const clamp=(n,l,h)=>Math.max(l,Math.min(n,h));
 let active=true,heatX=.7,heatY=.7,x=.68,y=.74,hot=0,travel=0;
 // Follow the actual tick spacing. The native range remains in charge of
 // dragging and keyboard input. Taps, resets and mouse drags stay silent.
 if(typeof navigator.vibrate==='function'){
  for(const input of document.querySelectorAll('input[type=range]')){
   let dragging=false,moved=false,lastTick,lastPulse=-Infinity,trackWidth,spacing;
   // The first 2px mark is centered at 1px, the 11px thumb at 5.5px.
   const tick=()=>Math.round((4.5+trackWidth*(input.valueAsNumber-input.min)/(input.max-input.min))/spacing);
   input.addEventListener('touchstart',e=>{
    dragging=e.isTrusted&&e.touches.length===1&&!reduced.matches;
    moved=false;
    if(!dragging)return;
    spacing=parseFloat(getComputedStyle(input).getPropertyValue('--tick-spacing'))||7;
    trackWidth=Math.max(1,input.clientWidth-11);
    lastTick=tick();
   },{passive:true});
   input.addEventListener('touchmove',()=>{moved=true},{passive:true});
   const stop=()=>{dragging=false};
   input.addEventListener('touchend',stop,{passive:true});
   input.addEventListener('touchcancel',stop,{passive:true});
   input.addEventListener('input',e=>{
    if(!dragging||!e.isTrusted)return;
    const next=tick(),now=performance.now();
    if(next===lastTick)return;
    lastTick=next;
    if(!moved||now-lastPulse<54||navigator.userActivation?.hasBeenActive===false)return;
    lastPulse=now;
    navigator.vibrate(7);
   });
  }
 }
 // Fill the measure with the face itself. The point tracks stem thickness.
 function fit(){
  const f=+weight.value;
  word.style.setProperty('--word-weight',f);
  number.value=f;
  word.style.setProperty('--point',Math.max(.033,(f<=400?f/4:f<=800?100+(f-400)/8:150+(f-800)*.32)/1400)+'em');
  const stacked=getComputedStyle(row).flexDirection==='column';
  const width=word.clientWidth;
  const spans=Array.from(row.children);
  if(!stacked)spans.forEach(el=>{el.style.removeProperty('font-size');el.style.removeProperty('--glyph-size')});
  const nodes=stacked?spans:[row];
  for(const node of nodes){
   const size=parseFloat(getComputedStyle(node).fontSize);
   const length=node.getBoundingClientRect().width;
   if(length>0){
    // Compensate the small sidebearing on W so its outside edge sits on the grid.
    const over=(stacked && node===spans[0]) ? .081 : .041;
    const fitted=width/(length/size-over);
    (stacked?node:word).style.setProperty('--glyph-size',fitted+'px');
    if(stacked)node.style.fontSize='var(--glyph-size)';
   }
  }
  if(stacked)word.style.setProperty('--glyph-size',spans[0].style.getPropertyValue('--glyph-size'));
  if(!follow.matches)heatX=.22+(f-100)*.00058;
 }
 weight.addEventListener('input',fit);
 weight.addEventListener('dblclick',()=>{weight.value=weight.defaultValue;weight.dispatchEvent(new Event('input',{bubbles:true}))});
 fit();window.addEventListener('resize',fit);
 document.fonts.ready.then(fit);
 document.fonts.load('880 80px "Waltz Work"','WALTZ WORK').then(fit);
 function track(){
  if(reduced.matches||document.hidden||!active||$('#film').open)return;
  const now=performance.now(),dt=Math.min(64,now-travel);travel=now;
  const speed=1-Math.exp(-dt/390);
  x+=(heatX-x)*speed;y+=(heatY-y)*speed;
  const drift=Math.sin(now*.00063)*.052;
  fire.style.setProperty('--heatX',(x+drift)*100+'%');
  fire.style.setProperty('--heatY',(y+.039*Math.cos(now*.00086))*100+'%');
  hot=requestAnimationFrame(track);
 }
 function animate(){cancelAnimationFrame(hot);hot=requestAnimationFrame(track)}
 cover.addEventListener('pointermove',e=>{
  if(!follow.matches||e.pointerType==='touch')return;
  const r=cover.getBoundingClientRect();
  heatX=clamp((e.clientX-r.left)/r.width,.09,.91);
  heatY=clamp((e.clientY-r.top)/r.height,.22,.85);
 });
 cover.addEventListener('pointerleave',()=>{heatX=.7;heatY=.7});
 if(window.IntersectionObserver)new IntersectionObserver(e=>{active=e[0].isIntersecting;animate()}).observe(cover);
 reduced.addEventListener('change',animate);document.addEventListener('visibilitychange',animate);animate();
 // Each linked specimen uses its own real weight and width. Only change the point size to fit.
 const lines=[...document.querySelectorAll('#type-samples a')];
 function refit(){
  for(const a of lines){
   const line=a.firstElementChild;
   const em=parseFloat(getComputedStyle(line).fontSize);
   const size=line.getBoundingClientRect().width;
   if(size>0)a.style.setProperty('--glyph-size',a.clientWidth*em/size+'px');
  }
 }
 refit();window.addEventListener('resize',refit);document.fonts.ready.then(refit);
 document.fonts.load('1000 80px "Waltz Work"','HEAVY INDUSTRY').then(refit);
 // Fetch the film only on demand, in the user gesture that permits audio on mobile.
 const box=$('#film'),video=box.querySelector('video'),src=video.querySelector('source');
 function openFilm(play){
  if(box.open)return;
  box.showModal();
  if(!src.hasAttribute('src')){src.src=src.dataset.src;video.load()}
  if(video.ended)video.currentTime=0;
  if(play)video.play().catch(()=>{ /* Browser controls stay available if playback requires a second gesture. */ });
 }
 $('#watch').onclick=()=>openFilm(true);
 function followFilmLink(){if(location.hash==='#film')openFilm(false);else if(box.open)box.close()}
 window.addEventListener('hashchange',followFilmLink);
 followFilmLink();
 video.addEventListener('error',()=>{$('.film-error').hidden=false});
 src.addEventListener('error',()=>{$('.film-error').hidden=false});
 box.addEventListener('close',()=>{video.pause();if(location.hash==='#film')history.replaceState(null,'',location.pathname+location.search);animate()});
})();
