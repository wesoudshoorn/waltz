(()=>{
 'use strict';
 const $=s=>document.querySelector(s);
 const reduced=matchMedia('(prefers-reduced-motion:reduce)');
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
 // Play film is a plain link to the film page, so it works with scripts off.
 // Here it opens the dialog instead. Modified clicks keep their browser meaning.
 const watch=$('#watch');
 watch.setAttribute('aria-haspopup','dialog');
 watch.onclick=e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();openFilm(true)};
 function followFilmLink(){if(location.hash==='#film')openFilm(false);else if(box.open)box.close()}
 window.addEventListener('hashchange',followFilmLink);
 followFilmLink();
 video.addEventListener('error',()=>{$('.film-error').hidden=false});
 src.addEventListener('error',()=>{$('.film-error').hidden=false});
 box.addEventListener('close',()=>{video.pause();if(location.hash==='#film')history.replaceState(null,'',location.pathname+location.search)});
})();
