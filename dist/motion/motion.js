'use strict';
const studies=[
  ['detent','Type lock',120,'Five steel drums, five separate stops. Listen for the moment they lock into place.'],
  ['palimpsest','The first A',144,'Six photographs, one letter. The A on the beam gives way to its digital twin.'],
  ['pull','Pull',120,'Four blows set the word. Then the weight of the whole sentence comes down on it.'],
  ['opor','Opór',144,'Polish for resistance. Dive through four letters and hear the sound of each outline.'],
  ['arc','Sparks',135,'A point of light runs along a cut edge. Pull back far enough and the visor comes into view.'],
  ['gauge','Wide',120,'Every tick is an I. The orange handle takes its place in the word as the width runs from 80% to 125%.'],
  ['ricochet','Ricochet',144,'A full stop gets loose. The six and nine trade places with the eight caught in the middle.'],
  ['pleat','Fold',132,'Two lines of type on a single metal sheet. Watch the profile of the fold from the side.'],
  ['register-lock','K, revised',126,'Thirteen font builds share a stem. Three versions of the K land in different inks and sound together.'],
  ['temper','Temper',138,'The barred I lands first. Then the rest of the joke piles up in scraps of cut paper.'],
  ['relief','Relief',144,'The beam A on an imagined steel seal. A sliver of light brings the raised letter into focus.'],
  ['turbine','Turbine',120,'One W splits into a twelve-tooth wheel. Watch the spaces between the letters as it spins.'],
  ['section','Section',144,'The web of an I-beam thickens into the stem of Waltz Works’s barred I.'],
  ['timeline','Imprint',144,'Three rail marks. One beam. Follow the A from steel to screen.'],
  ['curve','Roundness',144,'Five outlines settle into one O. The corner opens from 0 to 60%.'],
  ['scale','Tonnes',144,'Each number carries its own weight. At 1000, look inside the final zero.'],
  ['roll','One turn',144,'The roll carries a reversed cut. The steel leaves with the letters raised.'],
  ['width','Wide open',144,'One slider sets three weights in motion. Watch the width travel from 80% to 125%.'],
  ['joint','The joint',144,'Start with the current K. Follow the two handles as the weight changes.'],
  ['stomp','One finger',144,'How do you lift a ton of steel?'],
  ['fold','On edge',144,'The underline folds with the letters. Turn it on its edge and there’s the W.']
];
const $=id=>document.getElementById(id);
const video=$('video'), seek=$('seek'), root=document.body;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
const num=i=>String(i+1).padStart(2,'0');
let chapter=1;
const startAt=[0,12], count=[12,9], lastSeen=[0,12];
let current=-1,rate=1,raf=0,drag=false,wantPlay=false,lastFrame=-1;
const key='waltzwork.motion.favourites.v1';
let saved=new Set();
try{saved=new Set(JSON.parse(localStorage.getItem(key)||'[]').filter(k=>studies.some(s=>s[0]===k)))}catch{}
const thumbs=studies.map(([id,title],i)=>{
  const btn=document.createElement('button');
  btn.title=title;
  btn.setAttribute('aria-label',num(i)+' '+title);
  btn.innerHTML='<img width="600" height="600" alt="" src="'+id+'.webp" decoding="async"><span>'+num(i)+'</span>';
  btn.onclick=()=>select(i);
  $('index').append(btn);
  return btn;
});
function marks(){
  thumbs.forEach((b,i)=>b.classList.toggle('saved',saved.has(studies[i][0])));
  const chosen=saved.has(studies[current][0]);
  $('pick').setAttribute('aria-pressed',chosen);
  $('pick').querySelector('span').textContent=chosen?'Shortlisted':'Shortlist';
  $('copy').hidden=!saved.size;
  $('copy').textContent='Copy picks ('+saved.size+')';
  $('pickText').hidden=true;
}
$('pick').onclick=()=>{
  const id=studies[current][0];
  if(saved.has(id))saved.delete(id);else saved.add(id);
  try{localStorage.setItem(key,JSON.stringify([...saved]))}catch{}
  marks();
};
let copied;
$('copy').onclick=async()=>{
  const list=studies.map(([id,title],i)=>saved.has(id)?num(i)+' '+title:'').filter(Boolean).join(', ');
  try{
    await navigator.clipboard.writeText(list);
    $('copy').textContent='Copied';
    clearTimeout(copied);copied=setTimeout(marks,1600);
  }catch{
    $('pickText').hidden=false;
    const text=$('pickText').querySelector('textarea');
    text.value=list;text.focus();text.select();
  }
};
function read(f){
  const frame=Math.max(0,Math.min(+seek.max,f));
  if(frame===lastFrame)return;
  lastFrame=frame;
  seek.value=frame;
  seek.style.setProperty('--pos',(5.5+frame/seek.max*(seek.clientWidth-11))+'px');
  seek.setAttribute('aria-valuetext','Frame '+(frame+1)+' of '+(+seek.max+1));
  $('frame').textContent=String(frame+1).padStart(3,'0');
}
function tick(){
  if(!drag)read(Math.floor(video.currentTime*30+.00001));
  if(!video.paused)raf=requestAnimationFrame(tick);
}
function controls(){
  const active=!video.paused;
  root.classList.toggle('playing',active);
  for(const id of ['surface','play'])$(id).setAttribute('aria-label',active?'Pause':'Play');
  cancelAnimationFrame(raf);
  if(active)tick();
}
// A static host can return a full response for byte-range requests. Give
// the decoder a seekable local MP4 instead. Only load the chosen study.
const recent=new Map();
let request,fetching=false,pendingFrame=null;
function loadClip(id,autoplay){
  request?.abort();
  const controller=request=new AbortController();
  const file=id+'.mp4';
  video.pause();
  video.removeAttribute('src');
  video.load();
  pendingFrame=null;
  fetching=true;
  wantPlay=autoplay;
  root.classList.toggle('prompt',!autoplay);
  function attach(url){
    if(controller.signal.aborted)return;
    fetching=false;
    video.defaultPlaybackRate=rate;
    video.src=url;
    if(wantPlay)start();
  }
  if(recent.has(file)){
    const url=recent.get(file);
    recent.delete(file);
    recent.set(file,url);
    attach(url);
    return;
  }
  fetch(file,{signal:controller.signal}).then(async response=>{
    if(!response.ok)throw Error('Media unavailable');
    const blob=await response.blob();
    if(controller.signal.aborted)return;
    const url=URL.createObjectURL(blob.slice(0,blob.size,'video/mp4'));
    recent.set(file,url);
    if(recent.size>4){
      const oldest=recent.keys().next().value;
      URL.revokeObjectURL(recent.get(oldest));
      recent.delete(oldest);
    }
    attach(url);
  }).catch(()=>attach(file));
}
function start(){
  wantPlay=true;root.classList.remove('prompt');
  if(fetching)return;
  video.playbackRate=rate;
  video.play().catch(e=>{
    if(e.name==='AbortError')return;
    wantPlay=false;root.classList.add('prompt');root.classList.remove('loading');controls();
  });
}
function pause(){root.classList.remove('prompt');wantPlay=false;video.pause();controls()}
function toggle(){if(video.paused)start();else pause()}
function sound(){
  video.muted=!video.muted;
  $('sound').setAttribute('aria-pressed',!video.muted);
  $('sound').querySelector('span').textContent=video.muted?'Unmute':'Mute';
  if(video.paused)start();
}
function step(direction){
  const a=startAt[chapter],size=count[chapter];
  select(a+(current-a+direction+size)%size);
}
$('archive').onclick=()=>select(lastSeen[0]);
$('current').onclick=()=>select(lastSeen[1]);
function select(n,initial=false){
  current=n;
  chapter=n<12?0:1;
  lastSeen[chapter]=n;
  $('archive').setAttribute('aria-pressed',!chapter);
  $('current').setAttribute('aria-pressed',!!chapter);
  root.classList.toggle('second',!!chapter);
  document.querySelector("h1").textContent=chapter?"Vectors in motion":"Motion studies";
  thumbs.forEach((b,i)=>{b.hidden=(i<12)!==(n<12)});
  $('num').parentElement.title=chapter?'Round 2, studies 13 to 21':'Round 1, studies 1 to 12';
  const [id,title,frames,description]=studies[current];
  drag=false;
  root.classList.remove('scrubbing');
  root.classList.add('loading');
  $('error').hidden=true;
  $('name').textContent=title;
  $('caption').textContent=description;
  $('num').textContent=num(current);
  $('duration').textContent=(frames/30).toFixed(1)+' s';
  $('file').href=$('direct').href=id+'.mp4';
  $('file').download='Waltz-Works-'+num(current)+'-'+id+'.mp4';
  thumbs.forEach((b,i)=>b.setAttribute('aria-pressed',i===current));
  video.setAttribute('aria-label',title+'. '+description);
  video.poster=id+'.webp';
  loadClip(id,!initial||!reduced);
  seek.max=frames-1;
  lastFrame=-1;
  read(0);marks();
  if(location.hash!=='#'+id)history.replaceState(null,'','#'+id);
  if(!initial&&video.getBoundingClientRect().top<0)window.scrollTo({top:0,behavior:'instant'});
}
function byHash(initial=false){
  const i=studies.findIndex(s=>s[0]===location.hash.slice(1));
  select(i<0?12:i,initial);
}
function go(f){
  pause();
  f=Math.max(0,Math.min(+seek.max,f));
  if(!video.readyState||fetching)pendingFrame=f;
  else video.currentTime=(f+.35)/30;
  read(f);
}
seek.onpointerdown=()=>{drag=true;root.classList.add('scrubbing');pause()};
function done(){drag=false;root.classList.remove('scrubbing')}
window.addEventListener('pointerup',done);
window.addEventListener('pointercancel',done);
seek.oninput=()=>go(+seek.value);
$('back').onclick=()=>go(lastFrame-1);
$('forward').onclick=()=>go(lastFrame+1);
$('speed').onclick=()=>{
  rate=rate===1?.5:1;
  video.playbackRate=video.defaultPlaybackRate=rate;
  $('speed').textContent=rate===1?'1×':'½×';
  $('speed').setAttribute('aria-pressed',rate!==1);
};
$('full').onclick=async()=>{
  try{
    if(video.webkitEnterFullscreen)video.webkitEnterFullscreen();
    else if(video.requestFullscreen)await video.requestFullscreen();
    else if(video.webkitRequestFullscreen)video.webkitRequestFullscreen();
    else throw Error();
    video.controls=true;
  }catch{window.open($('direct').href,'_blank','noopener')}
};
function exitFull(){if(!document.fullscreenElement&&!document.webkitFullscreenElement)video.controls=false}
document.addEventListener('fullscreenchange',exitFull);
document.addEventListener('webkitfullscreenchange',exitFull);
video.addEventListener('webkitendfullscreen',exitFull);
video.addEventListener('volumechange',()=>{
  $('sound').setAttribute('aria-pressed',!video.muted);
  $('sound').querySelector('span').textContent=video.muted?'Unmute':'Mute';
});
video.onloadedmetadata=()=>{
  if(pendingFrame!==null){
    video.currentTime=(pendingFrame+.35)/30;
    pendingFrame=null;
  }
};
video.onpause=video.onplay=controls;
video.onplaying=video.oncanplay=video.onloadeddata=()=>{root.classList.remove('loading');controls()};
video.onwaiting=()=>{if(wantPlay)root.classList.add('loading')};
video.onseeked=()=>{if(video.paused&&!drag)read(Math.floor(video.currentTime*30))};
video.onerror=()=>{
  if(fetching||!video.hasAttribute('src'))return;
  if(video.src.startsWith('blob:')){
    video.src=$('direct').href;
    if(wantPlay)start();
    return;
  }
  root.classList.remove('loading');$('error').hidden=false;
};
$('sound').onclick=sound;
$('play').onclick=$('surface').onclick=toggle;
$('prev').onclick=()=>step(-1);
$('next').onclick=()=>step(1);
let origin;
$('surface').onpointerdown=e=>{origin=[e.clientX,e.clientY];e.currentTarget.setPointerCapture(e.pointerId)};
$('surface').onpointerup=e=>{
  if(!origin)return;
  const x=e.clientX-origin[0],y=e.clientY-origin[1];
  origin=null;
  if(Math.abs(x)>50&&Math.abs(x)>Math.abs(y)*1.5){
    $('surface').addEventListener('click',e=>e.stopImmediatePropagation(),{capture:true,once:true,signal:AbortSignal.timeout(400)});
    step(x<0?1:-1);
  }
};
window.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,textarea,video'))return;
  if(e.code==='Space'&&!e.target.matches('button,summary,a'))toggle();
  else if(e.code==='ArrowRight'||e.code==='ArrowLeft')go(lastFrame+(e.code==='ArrowRight'?1:-1));
  else if(e.code==='KeyM')sound();
  else if(e.code==='KeyN')step(1);
  else if(e.code==='KeyP')step(-1);
  else return;
  e.preventDefault();
});
window.addEventListener('hashchange',()=>byHash());
window.addEventListener('resize',()=>{const f=lastFrame;lastFrame=-1;read(f)});
document.addEventListener('visibilitychange',()=>{
  if(document.hidden){if(!video.paused)video.pause()}
  else if(wantPlay&&!drag)start();
});
byHash(true);
