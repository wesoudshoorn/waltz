// The study uses the released variable font, independent of Studio's experimental outlines.
(()=>{
 const el=name=>document.getElementById('study-'+name);
 const {groups,names}=window.WWCatalogue;
 const set=el('set'),search=el('search'),width=el('width'),roundness=el('round'),weight=el('weight');
 const zoom=el('zoom'),rows=el('rows'),cuts=Array.from(el('cuts').children);
 const all=Object.entries(groups).filter(([k])=>k!=='Spacing');
 const inventory=[...all.map(([,letters])=>letters).join('')];
 const weights=Array.from({length:10},(_,i)=>(i+1)*100);
 let visible=[],selected=0,beam=false;
 function glyphWidth(c){return c==='→'||c==='➳'?5.3:1.25}
 function label(c){return names[c]||c}
 function paint(){
  const art=el('art'),c=visible[selected];
  if(!c)return;
  el('label').textContent=label(c);
  el('cut').textContent=(beam?'Beam':'Poster')+' · '+width.value+'%';
  art.textContent=c;art.style.setProperty('--ink-size',glyphWidth(c));
  art.style.setProperty('--mass',weight.value);
  weight.previousElementSibling.value=weight.value;window.paintRange(weight);
 }
 function move(direction){
  selected=(selected+direction+visible.length)%visible.length;
  paint();
 }
 function axes(){
  const study=document.getElementById('weights');
  study.style.setProperty('--stretch',width.value);
  study.style.setProperty('--roundness',roundness.value);
  window.scaleValue(roundness,roundness.previousElementSibling);window.paintRange(roundness);
  study.style.setProperty('--source',beam?1:0);
  width.previousElementSibling.value=width.value+'%';window.paintRange(width);
  cuts.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===Number(beam))));
 }
 function render(){
  const query=search.value.trim().normalize('NFC').toUpperCase();
  const desired=new Set(query);
  visible=query?(query.startsWith('U+')?inventory.filter(c=>c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')===query.slice(2)):inventory.filter(c=>desired.has(c))):set.value==='all'?inventory:[...groups[set.value]];
  el('empty').hidden=!!visible.length;
  const frag=document.createDocumentFragment();
  visible.forEach((c,index)=>{
   const row=document.createElement('div');
   row.className='study-row';row.style.setProperty('--ink-size',glyphWidth(c));
   row.setAttribute('role','group');row.setAttribute('aria-label',label(c));
   weights.forEach(w=>{
    const key=document.createElement('button'),art=document.createElement('span'),num=document.createElement('small');
    key.setAttribute('aria-label',label(c)+' · '+w);
    key.title=label(c)+' · '+w;
    key.tabIndex=w===400?0:-1;
    art.className='display';art.textContent=c;art.style.setProperty('--mass',w);
    num.textContent=w;key.append(art,num);
    key.onclick=()=>{selected=index;weight.value=w;paint();zoom.showModal()};
    row.append(key);
   });
   frag.append(row);
  });
  rows.replaceChildren(frag);
  if(rows.getBoundingClientRect().top<document.querySelector('.study-tools').offsetHeight){
   window.scrollTo({top:window.scrollY+rows.getBoundingClientRect().top-document.querySelector('.study-tools').offsetHeight,behavior:'instant'});
  }
 }
 rows.addEventListener('keydown',e=>{
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;
  const button=e.target.closest('button');if(!button)return;
  const row=button.parentElement,col=[...row.children].indexOf(button);
  const next={ArrowLeft:button.previousElementSibling,ArrowRight:button.nextElementSibling,ArrowUp:row.previousElementSibling?.children[col],ArrowDown:row.nextElementSibling?.children[col]}[e.key];
  if(!next)return;
  e.preventDefault();
  next.parentElement.querySelector('[tabindex="0"]').tabIndex=-1;
  next.tabIndex=0;next.focus({preventScroll:true});next.scrollIntoView({block:'nearest'});
 });
 for(const [key] of all)set.add(new Option(key,key));
 set.add(new Option('All characters','all'));
 for(const w of weights){const s=document.createElement('span');s.textContent=w;el('scale').append(s)}
 cuts.forEach((b,i)=>b.onclick=()=>{beam=!!i;axes()});
 set.onchange=()=>{search.value='';render()};
 search.oninput=()=>{if(search.value)set.value='all';render()};
 width.oninput=roundness.oninput=axes;weight.oninput=paint;
 el('reset').onclick=()=>{
  const url=new URL(location.href);
  for(const k of ['letters','style','width'])url.searchParams.delete(k);
  history.replaceState(history.state,'',url);beam=false;set.selectedIndex=0;search.value='';width.value=100;roundness.value=50;axes();render()};
 el('close').onclick=()=>zoom.close();
 zoom.onclick=e=>{if(e.target===zoom){const r=zoom.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)zoom.close()}};
 el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
 zoom.onkeydown=e=>{if(e.target===weight)return;if(e.key==='ArrowLeft')move(-1);if(e.key==='ArrowRight')move(1)};
 // A shared link can open a specific proof. Typing in search stays local.
 const params=new URLSearchParams(location.search);
 const sample=params.get('letters')?.trim().slice(0,64);
 if(sample){set.value='all';search.value=sample}
 const desiredWidth=Number(params.get('width'));
 if(Number.isInteger(desiredWidth)&&desiredWidth>=80&&desiredWidth<=125)width.value=desiredWidth;
 beam=params.get('style')==='beam';
 let built=false;
 window.showWeightStudy=()=>{if(!built){axes();render();built=true}};
})();

// Keep small glyph pickers in the document flow without scrollable panels.
window.studioPage=(id,items,paint)=>{
 const grid=document.getElementById(id),bar=document.getElementById(id+'-pages');
 const size=24,from=Math.min(Math.max(0,Number(grid.dataset.from)||0),Math.max(0,(Math.ceil(items.length/size)-1)*size));
 const [prev,readout,next]=bar.children;
 grid.dataset.from=from;
 readout.value=(from+1)+'–'+Math.min(from+size,items.length)+' / '+items.length;
 bar.hidden=items.length<=size;prev.disabled=!from;next.disabled=from+size>=items.length;
 prev.onclick=()=>{grid.dataset.from=from-size;paint()};
 next.onclick=()=>{grid.dataset.from=from+size;paint()};
 return items.slice(from,from+size);
};
