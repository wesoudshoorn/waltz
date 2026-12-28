'use strict';
const byId=s=>document.getElementById(s);
const movie=byId('movie'),button=byId('start'),poster=byId('poster'),loop=byId('loop'),trial=byId('test');
const chapters=[...byId('timeline').querySelectorAll('button')];
const demos=[['all-forms','Try all 14 letters'],['beam-a','Try the beam A'],['wide-i','Try WIDE'],['all-forms','Try all 14 letters'],['letterpick','Try WALTZ'],['masthead','Try Overtime'],['nightshift','Try Night Shift'],['classic-ws','Try Waltz Works']];
let index=-1, wanted=null;
function state(){
 const time=movie.currentTime;
 const n=chapters.findLastIndex(b=>Number(b.dataset.pos)<=time+.006);
 const active=(!movie.paused && !movie.ended);
 button.classList.toggle('running',active);
 button.querySelector('span').textContent=movie.ended?'Play again':active?'Pause':time>0?'Resume':'Play film';
 byId('runtime').textContent='00:'+String(Math.max(0,Math.ceil(53.76-time))).padStart(2,'0');
 if(index!==n||n===4||n===6){
  index=n;
  chapters.forEach((b,i)=>i===n?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));
  const [slug,name]=n===4&&time>=30.72?['fox-wide','Try the fox']:n===6&&time<42.24?demos[5]:demos[n];
  trial.href='../../playground.html?sample='+slug;trial.textContent=name;
 }
}
// Start the native player during the click. A chapter can be selected
// before the browser has loaded enough metadata to seek.
function seekToChapter(){
 if(wanted==null||!movie.readyState)return;
 movie.currentTime=wanted;
 wanted=null;
}
async function start(pos){
 if(pos!=null)wanted=pos;
 loop.pause();
 poster.hidden=true;
 movie.controls=true;
 seekToChapter();
 try{await movie.play()}catch(e){
  if(e.name==='NotSupportedError')byId('warnings').hidden=false;
  state();
 }
}
movie.addEventListener('loadedmetadata',seekToChapter);
for(const ev of ['play','pause','ended','timeupdate','seeked'])movie.addEventListener(ev,state);
movie.addEventListener('play',()=>loop.pause());
loop.addEventListener('play',()=>movie.pause());
movie.addEventListener('error',()=>byId('warnings').hidden=false);
movie.controls=false;poster.hidden=false;
poster.onclick=()=>start(0);
button.onclick=()=>movie.paused?start(movie.ended?0:null):movie.pause();
chapters.forEach(b=>b.onclick=()=>start(Number(b.dataset.pos)));
// The loop uses native video controls and honors reduced motion.
if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
 new IntersectionObserver(([entry])=>{
  if(!entry.isIntersecting)loop.pause();
  else if(movie.paused)loop.play().catch(()=>{});
 },{threshold:.36}).observe(loop);
}
state();
