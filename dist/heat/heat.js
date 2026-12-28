(()=>{
'use strict';
const supported=new Set(" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~ ¡¢£¥§©«®°±²³¶·¹»¼½¾¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠġĢģĤĥĨĩĪīĬĭĮįİĴĵĶķĹĺĻļĽľŁłŃńŅņŇňŌōŎŏŐőŒœŔŕŖŗŘřŚśŜŝŞşŠšŢţŤťŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽžƒǍǎǏǐǑǒǓǔǦǧǺǻǼǽǾǿȘșȚțẀẁẂẃẄẅẞỲỳ‐‑–—‘’‚‛“”„†‡•…′″‹›₩€₴₹₺₽₿℅№™⅓⅔←↑→↓↔↖↗↘↙−∞≈≠≤≥⋮①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳Ⓚⓚ⓪✕➳");
const $=id=>document.getElementById(id);
const box=$('furnace'),slab=$('slab'),air=$('air'),sparks=$('embers'),status=$('loading');
const dial=$('degrees'),button=$('pause'),strike=$('hit'),modal=$('typebox'),field=$('inscription');
const ctx=slab.getContext('2d',{willReadFrequently:true}),fx=sparks.getContext('2d');
const reduce=matchMedia('(prefers-reduced-motion:reduce)');
let style=null,mask=null,effect,steel,images,phrase=field.defaultValue,paused=reduce.matches,heat=+dial.value,dirty=true;
let request=0,last=0,clock=0,impact=-3,parts=[],delay;
async function importStyle(){
 if(location.hash!=='#playground')return;
 let saved;
 try{saved=JSON.parse(sessionStorage.getItem('waltz-heat'))}catch{return}
 if(!saved||!saved.style||typeof saved.text!=='string'||!saved.text.slice(0,240).trim())return;
 if(typeof saved.style!=='object'||typeof saved.style.features!=='string')return;
 style=saved.style;phrase=saved.text.slice(0,240).toUpperCase().normalize('NFC');
 const back=$('heat-head').querySelector('a');
 back.href='playground.html';back.lastChild.textContent='Playground';
 back.setAttribute('aria-label','Back to Playground');
 mask=await window.WaltzMask.render(phrase,style,{large:true});
}
function image(src){
 return new Promise((resolve,reject)=>{
  const img=new Image();img.onload=()=>resolve(img);img.onerror=reject;img.src=src;
 });
}
function loading(label){
 status.textContent=label;status.hidden=!label;
}
// Re-use the photograph registration used on Origins. Never infer letter
// shapes from image brightness, which also encodes rust, paint and shadows.
const reference=$('np28'),sun=$('sun');
let lighting,lightFrame=0,loadingBeam=false,rebuildOnClose=false;
function relight(){
 if(!lighting)return;
 sun.setAttribute('aria-valuetext',sun.value+' degrees');
 if(!lightFrame)lightFrame=requestAnimationFrame(()=>{lightFrame=0;lighting(+sun.value)});
}
sun.oninput=relight;
$('relight').onclick=()=>{sun.value=sun.defaultValue;window.paintRange(sun);relight()};
async function compareBeam(){
 if(!reference.open)reference.showModal();
 if(lighting||loadingBeam)return;
 loadingBeam=true;
 try{
  const [photo,svg]=await Promise.all([
   image('specimen/assets/painted-beam.webp'),
   fetch('specimen/layers/np28.svg').then(r=>{if(!r.ok)throw Error('No registration');return r.text()})
  ]);
  const xml=new DOMParser().parseFromString(svg,'image/svg+xml');
  const marks=Array.from(xml.querySelectorAll('path.trace')).slice(1,4).map(path=>{
   const [x,y,scale]=path.getAttribute('transform').match(/-?[\d.]+/g).map(Number);
   return {x,y,scale,d:path.getAttribute('d')};
  });
  if(marks.length!==3)throw Error('Missing glyphs');
  const original=$('source');
  original.getContext('2d').drawImage(photo,...WWBeam.crop,0,0,original.width,original.height);
  lighting=WWBeam.painted($('relief').getContext('2d',{willReadFrequently:true}),photo,marks,Path2D);
  $('beam-wait').hidden=true;$('study').hidden=false;relight();
 }catch{
  $('beam-wait').textContent='The comparison could not load. Close and try again.';
 }finally{loadingBeam=false}
}
$('open-beam').onclick=e=>{e.preventDefault();compareBeam()};
$('close-beam').onclick=()=>reference.close();
reference.addEventListener('close',()=>{
 if(location.hash==='#np28')history.replaceState(null,'',location.pathname+location.search);
 if(rebuildOnClose)build();
 schedule();
});
window.addEventListener('hashchange',()=>{if(location.hash==='#np28')compareBeam()});
if(location.hash==='#np28')compareBeam();
function build(){
 if(!images)return;
 if(reference.open){rebuildOnClose=true;return}
 rebuildOnClose=false;
 const width=box.clientWidth,height=box.clientHeight;
 if(!width||!height)return;
 const dpr=Math.min(devicePixelRatio||1,Math.sqrt(1800000/(width*height)),3456/Math.max(width,height));
 const w=slab.width=Math.round(width*dpr),h=slab.height=Math.round(height*dpr);
 sparks.width=width;sparks.height=height;
 const margin=Math.max(10*dpr,h*.033);
 const top=Math.max(h*.103,$('heat-head').offsetHeight*dpr+margin);
 const bottom=Math.max(h*.115,$('heat-controls').offsetHeight*dpr+margin);
 const area={x:w*.046,y:top,width:w*.908,height:h-top-bottom};
 steel=MillSteel.build(ctx,...images,phrase,area,'Waltz Works',mask);
 slab.setAttribute('aria-label',phrase.replaceAll('\n',' ')+' in glowing hot steel');
 strike.disabled=false;parts=[];dirty=true;
 loading('');schedule();
}
function schedule(){
 if(!request&&!document.hidden&&steel&&!reference.open)request=requestAnimationFrame(paint);
}
function ember(force){
 const from=steel.sources;
 if(!from.length)return;
 const i=Math.floor(Math.random()*from.length/2)*2;
 const s=Math.min(sparks.width,sparks.height),angle=Math.random()*6.2832;
 const speed=s*(force?.12+Math.random()*.85:.015+Math.random()*.052);
 parts.push({x:from[i]*sparks.width,y:from[i+1]*sparks.height,vx:speed*Math.cos(angle),
  vy:force?speed*Math.sin(angle)-s*.24:-speed-s*.045,age:0,life:(force?.25:1)+Math.random()*1.65,
  radius:(.4+Math.pow(Math.random(),4)*1.75)*Math.min(1.4,s/560+.36),force});
}
function paint(time){
 request=0;
 if(document.hidden||!steel||reference.open)return;
 if(!dirty&&!paused&&time-last<29){schedule();return}
 const dt=paused?0:Math.min(.055,(time-last)/1000);
 last=time;clock+=dt;
 if(dirty){
  steel.expose(heat);
  if(effect){try{effect.refresh()}catch{effect=null;air.hidden=true}}
  dirty=false;
 }
 const t=clock-impact,flash=paused?0:Math.exp(-6.8*t);
 const warm=Math.max(0,(heat-630)/720);
 if(effect){try{effect.draw(clock,warm,flash)}catch{effect=null;air.hidden=true}}
 const w=sparks.width,h=sparks.height,s=Math.min(w,h);
 fx.clearRect(0,0,w,h);
 if(paused||warm===0){parts=[];return}
 const n=dt*warm*warm*26;
 for(let i=0;i+Math.random()<n;i++)ember(false);
 fx.globalCompositeOperation='lighter';
 if(!effect&&flash>.01){fx.fillStyle='rgba(255,151,53,'+flash*.4+')';fx.fillRect(0,0,w,h)}
 for(const p of parts){
  p.age+=dt;
  if(p.age>=p.life)continue;
  const decay=1-p.age/p.life;
  p.vx+=(Math.sin(clock*4+p.y*.018)*s*.05-p.vx*(p.force?1.1:.56))*dt;
  p.vy+=s*(p.force?.73:-.066)*dt;
  p.x+=p.vx*dt;p.y+=p.vy*dt;
  const r=p.radius*(.42+.58*decay);
  fx.globalAlpha=decay*(p.force?1:.86);
  const glow=fx.createRadialGradient(p.x,p.y,0,p.x,p.y,6*r);
  glow.addColorStop(0,'#ff6a18');glow.addColorStop(.24,'#ff430489');glow.addColorStop(1,'#d92b0000');
  fx.fillStyle=glow;fx.fillRect(p.x-6*r,p.y-6*r,12*r,12*r);
  fx.strokeStyle=p.age<.13?'#fff6cb':'#ffad40';fx.lineWidth=r*1.3;fx.lineCap='round';
  fx.beginPath();fx.moveTo(p.x,p.y);fx.lineTo(p.x-p.vx*.018,p.y-p.vy*.018);fx.stroke();
 }
 fx.globalAlpha=1;
 parts=parts.filter(p=>p.age<p.life&&p.x>-10&&p.x<w+10&&p.y<h+10);
 schedule();
}
function setHeat(){
 heat=+dial.value;
 $('readout').value=heat+'°C';dial.setAttribute('aria-valuetext',heat+' degrees Celsius');
 window.paintRange(dial);dirty=true;schedule();
}
dial.oninput=setHeat;
function strikeNow(){
 dial.value=1350;setHeat();
 if(paused)return;
 impact=clock;
 if(parts.length>160)parts=parts.slice(-160);
 for(let i=0;i<125;i++)ember(true);
 if(!reduce.matches)$('scene').animate?.([{transform:'scale(1.014) translateY(3px)'},{transform:'scale(1.008) translateY(-2px)'},{transform:'none'}],{duration:240,easing:'ease-out'});
}
function setPause(value){
 paused=value;parts=[];impact=-3;
 button.textContent=paused?'Play':'Pause';
 button.setAttribute('aria-label',button.textContent+' animation');
 strike.textContent=paused?'Reheat':'Strike';schedule();
}
strike.onclick=strikeNow;
button.onclick=()=>setPause(!paused);
reduce.addEventListener?.('change',e=>setPause(e.matches));
document.addEventListener('visibilitychange',schedule);
air.addEventListener('webglcontextlost',()=>{effect=null;air.hidden=true});
function normalize(raw){
 return raw.toUpperCase().normalize('NFC').trim().split('\n').map(t=>t.trim()).join('\n');
}
function validation(){
 const value=normalize(field.value);
 const unsupported=[...new Set([...value].filter(c=>c!=='\n'&&!supported.has(c)))];
 const error=!value?'Enter a word or phrase.':unsupported.length?'Unavailable in Waltz Works · '+unsupported.join(' '):
 value.length>240?'Use up to 240 characters.':'';
 $('limit').textContent=error||'Up to 240 characters. Short lines work best.';
 field.setCustomValidity(error);
 return !error;
}
$('change').onclick=()=>{field.value=phrase;validation();modal.showModal();field.focus();field.select()};
$('original').onclick=()=>{field.value=field.defaultValue;validation();field.focus();field.select()};
$('cancel').onclick=()=>modal.close();
field.oninput=validation;
// Resizing or changing temperature reuses the shaped mask. Only edits need re-shaping.
let editId=0;
modal.addEventListener('close',()=>{editId++});
$('setting').onsubmit=async e=>{
 e.preventDefault();if(!validation()||!images)return;
 const text=normalize(field.value),id=++editId;
 try{
  const next=style?await window.WaltzMask.render(text,style,{large:true}):null;
  if(!modal.open||id!==editId||text!==normalize(field.value))return;
  mask=next;phrase=text;modal.close();build();strikeNow();
 }catch{
  if(id===editId)$('limit').textContent='Could not shape this text. Try again.';
 }
};
$('change').disabled=true;
setPause(paused);setHeat();
Promise.all([image('heat/bed.webp'),image('heat/scale.webp'),document.fonts.load('900 300px "Waltz Works"'),importStyle()]).then(([bed,scale,fonts])=>{
 if(!fonts.length)throw Error('Missing font');
 try{effect=window.heatAir(air,slab)}catch{air.hidden=true}
 images=[bed,scale];build();$('change').disabled=false;
 if(steel&&!paused)for(let i=0;i<26;i++)ember(true);
 window.addEventListener('resize',()=>{clearTimeout(delay);delay=setTimeout(build,180)});
}).catch(()=>{loading('Steel could not load. Refresh to try again.');air.hidden=true});
})();
