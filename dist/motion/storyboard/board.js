'use strict';
/* Timing in source frames at 30 fps. Each sketch is a pose within its shot.
   Motion tests have sample-accurate, zero-based frame references. */
const shots=[
 {id:'opening',title:'In my living room',length:96,at:[0,21,53],labels:['Grey paint','The A','The beam'],
 note:'Start close enough to mistake the paint for a landscape. Pull back twice. Let the room come as the surprise on the last beat.',
 cues:['A dry scrape under the first image.','The groove is the crossbar of an A.','The strip of steel flattens into a drawing.']},
 {id:'section',title:'The first letter',length:120,at:[0,38,110],labels:['NP 28','Section','I-beam'],film:true,
 note:'Turn the beam end on. Its web thickens into the barred I. Keep the hatching as the other letters arrive, then turn the page into the face of the roll.',
 cues:['The section turns to face us.','The flanges become the head and foot of the I.','Hold the word for a second in the same ink.']},
 {id:'roll',title:'One turn',length:240,at:[31,128,200],labels:['Reversed cut','Contact','Raised type'],film:true,
 note:'Read HUTA backwards on the roll. Slow down where the hot steel meets the cut. Follow the raised letters out and stop on the A.',
 cues:['The lettering is recessed and reversed.','Hot steel fills the cut. Depth is exaggerated here.','The last letter gives the next shot its centre.']},
 {id:'date',title:'The same A?',length:96,at:[7,39,71],labels:['1934','1936','1937'],
 note:'Fix the A in one place. Move a single orange index through three rail photographs. The dates change above it. Listen for three dry clicks.',
 cues:['1934 · P.K.P. rail.','1936 · A nut hides one foot of the A.','1937 · Cut back to the painted beam.']},
 {id:'alpha',title:'The missing letters',length:108,at:[8,43,83],labels:['NP 28','Beam A','A to Z'],
 note:'Return to the living room. Match the outline to the paint, then pull back to the alphabet Wes drew with AI. Leave the A lit until the K takes over.',
 cues:['Overlay the Beam A at the same cap height.','The paint falls away.','The A moves to the start of the alphabet.']},
 {id:'joint',title:'Four cuts of K',length:96,at:[16,52,85],labels:['0.60 to 0.88','The joint','Król.'],
 note:'Keep the latest K in front while the earlier cuts register behind it. Dive into the join, move the handles, then pull back to the name on the beam.',
 cues:['Compare the reach of the arms.','Follow the actual curve through the inside corner.','Król. is the abbreviation on the beam.']},
 {id:'curve',title:'Round the corner',length:84,at:[3,36,73],labels:['0%','15%','60%'],
 note:'Let the accent lift off the Ó. Push straight into the upper corner and follow the curve as it opens. The O comes back as a zero.',
 cues:['Roundness at zero.','Only the two points that define the corner stay on screen.','At sixty percent, the loop closes the shot.']},
 {id:'scale',title:'Weight in numbers',length:144,at:[24,78,100],labels:['100','800','1000'],film:true,
 note:'Set each number in the weight it names. Accelerate through the middle. Let the 8 burst past the frame, then give 1000 a beat in the clear.',
 cues:['The thinnest setting.','The 8 at weight 800 exceeds the frame.','Exit through the last zero.']},
 {id:'width',title:'Make it wide',length:72,at:[4,33,64],labels:['80%','100%','125%'],
 note:'One handle pulls three weights wider. Keep the cap height fixed. The handle stops, the pulse drops out and a whole sentence takes its place.',
 cues:['Width at 80 percent.','All three lines at their normal width.','The widest setting in the font.']},
 {id:'fox',title:'The quick brown fox',length:192,at:[36,114,174],labels:['As set','Six swaps','Hand-set'],film:true,
 note:'Give the sentence 2.4 seconds in regular. Change I, W, L, A, Y and P one at a time, each on its own note. Then turn up weight and hand setting together.',
 cues:['Weight 400 · Width 100% · Default letters','Same weight and width · Six alternate letters','Weight 820 · Width 100% · Hand setting 92%']},
 {id:'key',title:'Find the W',length:108,at:[12,48,91],labels:['Brown','W key','First lockup'],
 note:'Push into the W in BROWN. The letters beside it become the neighbouring keys. One keystroke sets the name on two lines.',
 cues:['Stay on the same W as the type grows.','The W lands between Q and E.','Set both words flush left, using the same W.']},
 {id:'fold',title:'Fold it back',length:144,at:[51,65,138],labels:['Fold','Edge on','Waltz Work'],film:true,
 note:'Give each face its own shade. Turn the name on edge to find a single W, then pull straight back into WALTZ. The last frame matches the first frame of the loop.',
 cues:['Each crease catches a different amount of light.','One solid W fills the frame.','Both Ws use weight 940 and width 100%.']}
];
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
 if(s.film)link.className='hasfilm';
 link.textContent=num;
 rail.appendChild(link);
 const row=document.createElement('section');
 row.className='shot';
 row.id=s.id;
 row.setAttribute('aria-labelledby','name-'+i);
 row.innerHTML='<div class="info"><div class="shotBar"><b>'+num+'</b>'+stamp(s.start)+' – '+stamp(clock)+' s</div>'+
 '<h2 id="name-'+i+'">'+s.title+'</h2><p>'+s.note+'</p></div>';
 if(s.film){
  const b=document.createElement('button');
  b.className='play';
  b.innerHTML='Play '+(i===11?'loop':'test')+' &nbsp; '+(s.length/30).toFixed(1)+'s';
  b.setAttribute('aria-label','Play '+s.title+', '+s.length/30+' seconds');
  b.onclick=()=>show(i,0,true);
  row.firstChild.appendChild(b);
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
 if(innerHeight+scrollY>=document.documentElement.scrollHeight-3)n=shots.length-1;
 if(active===n)return;
 if(active>=0)rail.children[active].removeAttribute('aria-current');
 active=n;
 rail.children[active].setAttribute('aria-current','true');
 $('where').textContent=stamp(shots[n].start)+' s   /   50.0 s';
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
 video.loop=s.id==='fold';
 video.poster=url(s,0);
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
 ix=i;pose=j;action=film;
 const s=shots[i];
 const isOpen=dialog.open;
 const wasChoice=$('choices').contains(document.activeElement);
 $('focus').textContent=index(i)+' / '+s.title;
 $('choices').replaceChildren();
 const tabs=s.film?[...s.labels,s.id==='fold'?'Loop':'Play']:s.labels;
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
 if(film)$('details').innerHTML='<a href="frames/'+s.id+'.mp4" download>MP4</a> &nbsp; · &nbsp; '+(s.length/30).toFixed(1)+' s &nbsp; · &nbsp; Sound on';
 else $('details').textContent=s.cues[j];
 if(!isOpen)dialog.showModal();
 if(wasChoice)$('choices').children[film?3:j].focus({preventScroll:true});
 if(film)play(s);
}
function delta(n){
 const total=shots.length*3;
 const pos=(ix*3+(action&&n>0?2:pose)+n+total)%total;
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
