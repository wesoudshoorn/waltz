'use strict';
if(['opening','section','roll','date','alpha','joint','curve','scale','width','key'].includes(location.hash.slice(1))){
 location.replace('first.html'+location.hash);
}
const $=id=>document.getElementById(id);
const stamp=f=>String(Math.floor(f/30)).padStart(2,'0')+'.'+Math.floor((f%30)/3);
const index=i=>String(i+1).padStart(2,'0');
const url=(s,j)=>'frames/'+s.id+'-'+'abc'[j]+'.webp';
const rail=$('strip'),board=$('board'),dialog=document.querySelector('dialog');
const video=$('movie'),still=$('still');
let clock=0;
shots.forEach((s,i)=>{
 s.start=clock;
 clock+=s.length;
 const num=index(i);
 const link=document.createElement('a');
 link.href='#'+s.id;
 link.style.flex=s.length+' 1 0%';
 link.title=num+' · '+s.title;
 link.setAttribute('aria-label',link.title);
 link.innerHTML=num+(s.short?'<span class="sectionName">'+s.short+'</span>':'');
 rail.appendChild(link);
 const row=document.createElement('section');
 row.className='shot';
 row.id=s.id;
 row.setAttribute('aria-labelledby','name-'+i);
 row.innerHTML='<div class="info"><div class="shotBar"><div><b>'+num+'</b>'+stamp(s.start)+' – '+stamp(clock)+' s</div><span class="'+(s.old?'previous':'')+'">'+(s.old?'From 01':'New')+'</span></div>'+
 '<h2 id="name-'+i+'">'+s.title+'</h2><p>'+s.note+'</p></div>';
 {
  const wrap=document.createElement('div');wrap.className='actionsDemo';
  s.target=s.href||'../../playground.html?sample='+s.sample;
  const trial=document.createElement('a');trial.href=s.target;trial.textContent=s.link+' ↗';
  const b=document.createElement('button');
  b.className='play';
  b.innerHTML='Play &nbsp;'+(s.length/30).toFixed(1)+'s';
  b.setAttribute('aria-label','Play '+s.title+', '+s.length/30+' seconds');
  b.onclick=()=>show(i,0,true);
  wrap.append(b,trial);row.firstChild.appendChild(wrap);
 }
 s.labels.forEach((name,j)=>{
  const col=document.createElement('button');
  col.className='frame';
  col.setAttribute('aria-label','Enlarge '+s.title+' · '+name);
  col.innerHTML='<img width="1080" height="1080" decoding="async" alt="'+s.cues[j]+'" src="'+url(s,j)+'">'+
   '<span class="sub"><span>'+name+'</span><time>'+stamp(s.start+s.at[j])+'s</time></span>';
  col.onclick=()=>show(i,j);
  row.appendChild(col);
 });
 board.appendChild(row);
});
let active=-1,requested=false;
function update(){
 requested=false;
 let n=0;
 const target=Math.max(128,innerHeight*.34);
 for(const [i,s] of shots.entries())if($(s.id).getBoundingClientRect().top<=target)n=i;
 if(scrollY>0&&innerHeight+scrollY>=document.documentElement.scrollHeight-3)n=shots.length-1;
 if(active===n)return;
 if(active>=0)rail.children[active].removeAttribute('aria-current');
 active=n;
 rail.children[active].setAttribute('aria-current','true');
 $('where').textContent=stamp(shots[n].start)+' s   /   '+stamp(clock)+' s';
}
function refresh(){if(!requested){requested=true;requestAnimationFrame(update)}}
addEventListener('scroll',refresh,{passive:true});
addEventListener('resize',refresh);
addEventListener('load',()=>{
 if(shots.some(s=>location.hash==='#'+s.id))$(location.hash.slice(1)).scrollIntoView();
 refresh();
});
$('print').onclick=()=>window.print();
$('top').onclick=()=>{history.replaceState(null,'',location.pathname);window.scrollTo(0,0)};
let ix=0,pose=0,action=false,request;
const cache=new Map();
function stop(){
 request?.abort();
 video.pause();video.onerror=null;
 video.removeAttribute('src');video.load();
 video.hidden=true;$('loading').hidden=true;
}
async function play(s){
 const control=request=new AbortController();
 const file='frames/'+s.id+'.mp4';
 video.loop=s!==reel;
 video.poster=s===reel?url(shots[0],0):url(s,0);
 video.hidden=false;
 $('loading').hidden=false;
 function fail(){
  if(control.signal.aborted)return;
  $('loading').hidden=true;
  $('details').innerHTML='<a href="'+file+'">Open motion test directly</a>';
 }
 video.onerror=fail;
 try{
  if(!cache.has(file)){
   const result=await fetch(file,{signal:control.signal});
   if(!result.ok)throw Error('clip');
   const buffer=await result.blob();
   if(control.signal.aborted)return;
   if(cache.size>=2){
    const old=cache.keys().next().value;
    URL.revokeObjectURL(cache.get(old));cache.delete(old);
   }
   cache.set(file,URL.createObjectURL(new Blob([buffer],{type:'video/mp4'})));
  }
  video.src=cache.get(file);
  $('loading').hidden=true;
  try{await video.play()}
  catch(error){
   if(control.signal.aborted)return;
   if(error.name==='NotAllowedError')$('details').textContent='Press play for sound and motion';
   else fail();
  }
 }catch(error){fail()}
}
function show(i,j,film=false){
 stop();
 dialog.classList.remove('reel');
 $('prev').setAttribute('aria-label',film?'Previous clip':'Previous frame');
 $('next').setAttribute('aria-label',film?'Next clip':'Next frame');
 ix=i;pose=j;action=film;
 const s=shots[i];
 const isOpen=dialog.open;
 const wasChoice=$('choices').contains(document.activeElement);
 $('focus').textContent=index(i)+' / '+s.title;
 $('choices').replaceChildren();
 const tabs=[...s.labels,'Play'];
 tabs.forEach((label,k)=>{
  const button=document.createElement('button');
  button.textContent=label;
  if(k===3)button.dataset.film='';
  button.setAttribute('aria-pressed',String(film?k===3:k===j));
  button.onclick=()=>show(i,k===3?0:k,k===3);
  $('choices').appendChild(button);
 });
 still.hidden=film;
 if(!film){still.src=url(s,j);still.alt=s.cues[j]}
 if(film)$('details').innerHTML='<a href="frames/'+s.id+'.mp4" download>MP4</a> &nbsp; · &nbsp; '+(s.length/30).toFixed(1)+' s<a class="jump" href="'+s.target+'">'+s.link+' ↗</a>';
 else $('details').textContent=s.cues[j];
 if(!isOpen)dialog.showModal();
 if(wasChoice)$('choices').children[film?3:j].focus({preventScroll:true});
 if(film)play(s);
}
function current(){
 return Math.max(0,shots.findLastIndex(s=>video.currentTime*30>=s.start));
}
function progress(){
 if(!dialog.classList.contains('reel'))return;
 const i=current();
 if($('focus').textContent===index(i)+' / '+shots[i].title)return;
 $('focus').textContent=index(i)+' / '+shots[i].title;
 $('details').innerHTML='<a href="frames/'+reel.id+'.mp4" download>MP4 ↓</a> &nbsp; 46.4s<a class="jump" href="'+shots[i].target+'">'+shots[i].link+' ↗</a>';
}
function showAll(){
 stop();
 dialog.classList.add('reel');
 $('prev').setAttribute('aria-label','Previous scene');
 $('next').setAttribute('aria-label','Next scene');
 $('choices').replaceChildren();
 still.hidden=true;
 $('focus').textContent='Type in motion';
 $('details').textContent='All nine scenes';
 dialog.showModal();
 play(reel);
}
$('all').onclick=showAll;
document.querySelector('.thumb').onclick=showAll;
video.addEventListener('timeupdate',progress);
function delta(n){
 if(dialog.classList.contains('reel')){
  if(video.readyState){
   const dest=(current()+shots.length+n)%shots.length;
   video.currentTime=shots[dest].start/30;
   video.play().catch(()=>{});
  }
  return;
 }
 if(action){show((ix+shots.length+n)%shots.length,0,true);return}
 const total=shots.length*3;
 const pos=(ix*3+pose+n+total)%total;
 show(Math.floor(pos/3),pos%3);
}
$('prev').onclick=()=>delta(-1);
$('next').onclick=()=>delta(1);
$('close').onclick=()=>dialog.close();
dialog.addEventListener('close',stop);
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
dialog.addEventListener('keydown',e=>{
 if(e.target===video)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();delta(e.key==='ArrowRight'?1:-1)}
});
let startTouch;
still.addEventListener('touchstart',e=>{startTouch=e.touches.length===1?e.touches[0]:null},{passive:true});
still.addEventListener('touchend',e=>{
 if(!startTouch)return;
 const dx=e.changedTouches[0].clientX-startTouch.clientX,dy=e.changedTouches[0].clientY-startTouch.clientY;
 if(Math.abs(dx)>Math.max(Math.abs(dy),42)){e.preventDefault();delta(dx<0?1:-1)}
 startTouch=null;
},{passive:false});
still.onclick=e=>delta(e.clientX<innerWidth/2?-1:1);
