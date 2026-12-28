(()=>{
 'use strict';
 const $=id=>document.getElementById(id),model=window.WWPairModel;
 const {alphabet,proof,hint}=model,params=new URLSearchParams(location.search);
 const tidy=s=>Array.from((s||'').normalize('NFC').toUpperCase()).filter(c=>alphabet.includes(c)).slice(0,2).join('');
 const sign=n=>n>0?'+'+n:n<0?'−'+Math.abs(n):'0';
 const root=$('kerning'),weight=$('weight'),width=$('width'),delta=$('delta'),order=$('order'),find=$('find'),rows=$('rows');
 const listSize=16,storage='waltzwork-086-pair-edits';
 const keyFor=x=>[x.pair,x.cut,x.w,x.d].join('.');
 const saved=new Map(),drafts=new Map();
 let cut=params.get('cut')==='beam'?'beam':'poster',pair=tidy(params.get('pair')),view='current',data,page=0,queue=[],volatile=false;
 if(pair.length!==2)pair='LT';
 if(!model.shortlist.includes(pair))find.value=pair;
 const current=()=>({pair,cut,w:+weight.value,d:+width.value});
 const key=()=>keyFor(current());
 const mode=()=>find.value?'find':order.value;
 function memoryOnly(){
  volatile=true;
  $('local').textContent='Storage is unavailable. Export CSV before closing this tab.';
 }
 try{
  // Keep absolute target values for saved edits from v0.85.
  const currentEdits=localStorage.getItem(storage);
  for(const x of JSON.parse(currentEdits??localStorage.getItem('waltzwork-085-pair-edits')??'[]')){
   if(!x||typeof x.pair!=='string'||tidy(x.pair)!==x.pair||x.pair.length!==2||!['poster','beam'].includes(x.cut))continue;
   if(![x.w,x.d,x.delta,x.kern,x.old].every(Number.isInteger)||x.w<100||x.w>1000||x.d<80||x.d>125||x.delta< -300||x.delta>200)continue;
   if(currentEdits===null){
    const {lookup,group}=window.WWSpacing, [a,b]=x.pair;
    const kern=lookup(group(a,x.cut),group(b,x.cut),x.w,x.d);
    if(x.delta)x.delta+=x.kern-kern;
    x.kern=kern;
   }
   saved.set(keyFor(x),x);
  }
 }catch{memoryOnly()}
 function store(){
  try{localStorage.setItem(storage,JSON.stringify([...saved.values()]))}catch{memoryOnly()}
 }
 function toggle(parent,attr,value){
  for(const b of $(parent).querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset[attr]===value));
 }
 function axes(){
  root.querySelector('.pair-bench').style.cssText='--w:'+weight.value+';--d:'+width.value+';--cut:'+Number(cut==='beam');
  $('w-out').value=weight.value;$('d-out').value=width.value+'%';
  toggle('styles','cut',cut);
  window.paintRange(weight);window.paintRange(width);
  data=model.measure(cut,+weight.value,+width.value);
  $('hh').textContent=data.reference;
 }
 function renderRun(el,text,highlight){
  el.replaceChildren();el.setAttribute('aria-label',text);
  let total=0,prev='';
  for(let i=0;i<text.length;i++){
   const c=text[i],k=prev+c,p=data.pairs[k],spot=k===pair;
   let offset=0;
   if(p)offset=view==='old'?p.old:p.kern+(spot&&view==='edit'?+delta.value:0);
   if(prev==='Q'&&view==='old')offset-=window.WWSpacing.tail(+weight.value);
   const span=document.createElement('span');
   span.setAttribute('aria-hidden','true');span.textContent=c;
   if(offset)span.style.marginLeft=(offset/1400)+'em';
   if(highlight&&(spot||text.slice(i,i+2)===pair))span.className='selected-ink';
   el.append(span);
   // One scale for every version, including the full range of positive edits.
   total+=(data.letters[c]?.width||550)+(p?Math.max(p.old,p.kern+(spot?+delta.max:0)):0);
   prev=c;
  }
  el.style.setProperty('--extent',Math.max(.35,total/1400));
 }
 function compare(){
  const p=data.pairs[pair],change=+delta.value;
  toggle('versions','view',view);
  renderRun($('big-pair'),pair,false);renderRun($('proof-word'),proof(pair),true);
  $('version-read').textContent=[cut,weight.value,width.value+'%'].join(' · ');
  $('kern-read').textContent='Kern '+sign(view==='old'?p.old:p.kern+(view==='edit'?change:0));
  $('delta-value').value=sign(change);
  delta.setAttribute('aria-valuetext',sign(change)+' font units');window.paintRange(delta);
  $('closer').disabled=change<=+delta.min;$('wider').disabled=change>=+delta.max;
  $('save').disabled=view==='old'||view==='current'&&change!==0;
  $('save').textContent=change?'Save edit':'Mark OK';
  $('remove').hidden=!saved.has(key());
  $('cue').textContent=hint[pair]||(p.min<90?'Check the closest point at the baseline and cap height before tightening the pair.':'Compare the pair between the straight sides of H and the curved sides of O. Try the reverse order too.');
  const note=$('edit-note');
  note.textContent=view==='edit'&&change+p.min<=0?'Possible overlap. Check the closest edges.':
   view==='edit'&&saved.get(key())?.delta===change?'Saved '+(volatile?'in this tab.':'in this browser.'):
   view==='edit'&&change?'Unsaved adjustment. Save to include it in the CSV.':
   pair[0]==='Q'?'The new Q also has '+window.WWSpacing.tail(+weight.value)+' extra units for its tail.':'';
 }
 function select(p,keepView=false){
  if(p.cut&&(p.cut!==cut||p.w!==+weight.value||p.d!==+width.value)){
   cut=p.cut;weight.value=p.w;width.value=p.d;axes();
  }
  pair=p.pair;
  delta.value=drafts.get(key())??saved.get(key())?.delta??0;
  if(!keepView)view=+delta.value||saved.has(key())?'edit':'current';
  compare();
  for(const b of rows.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.key===key()));
  const url=new URL(location.href);
  url.searchParams.delete('delta');
  url.searchParams.set('pair',pair);url.searchParams.set('cut',cut);
  if(location.search!==url.search)history.replaceState(null,'',url);
 }
 function refresh(){
  if(mode()==='saved')queue=[...saved.values()];
  else if(mode()==='find')queue=Object.values(data.pairs).filter(p=>p.pair.startsWith(find.value));
  else queue=model.rank(data.pairs,order.value);
  page=Math.min(page,Math.max(0,Math.ceil(queue.length/listSize)-1));
  showList();
 }
 function showList(){
  const start=page*listSize,end=Math.min(start+listSize,queue.length);
  const review=mode()==='saved';
  root.querySelector('.pair-head').hidden=review;
  rows.replaceChildren();
  if(!queue.length){
   const p=document.createElement('p');p.textContent='No edits yet. Adjust a pair and save it here.';rows.append(p);
  }
  for(const x of queue.slice(start,end)){
   const button=document.createElement('button');
   button.className='pair-row'+(review?' saved-row':'');
   button.dataset.key=keyFor({...current(),...x});
   const fields=review?[x.pair,x.cut+' · '+x.w+' · '+x.d+'%',sign(x.delta)]:[x.pair,x.air,x.min,sign(x.kern)];
   for(const [i,v] of fields.entries()){
    const part=document.createElement('span');part.textContent=v;
    if(i===0)part.className='display';
    button.append(part);
   }
   if(review)button.firstChild.style.cssText='--w:'+x.w+';--d:'+x.d+';--cut:'+Number(x.cut==='beam');
   button.setAttribute('aria-label',review?fields.join(', '):x.pair+', air '+x.air+', minimum gap '+x.min+', kerning '+x.kern);
   button.setAttribute('aria-pressed',String(button.dataset.key===key()));
   button.onclick=()=>{select(x);if(matchMedia('(max-width:900px)').matches)root.scrollIntoView({block:'start',behavior:'instant'})};
   rows.append(button);
  }
  $('count').textContent=queue.length?(start+1)+'–'+end+' / '+queue.length:'0 saved';
  $('next-page').disabled=end===queue.length;$('prev-page').disabled=page===0;
  $('show-saved').textContent='Saved ('+saved.size+')';$('csv').disabled=!saved.size;
  $('next').disabled=queue.length===0;$('next').textContent=mode()==='find'?'Watchlist':'Next pair';
 }
 function listStart(){
  page=0;refresh();rows.scrollTop=0;
  if(queue.length)select(queue[0]);
 }
 function movePage(n){
  page+=n;showList();rows.scrollTop=0;select(queue[page*listSize]);
  if(matchMedia('(max-width:900px)').matches)root.querySelector('.pair-tools').scrollIntoView({block:'start'});
 }
 function updateAxes(){
  if(mode()==='saved'){order.value='short';page=0}
  axes();refresh();select({pair},view==='old');
 }
 for(const el of [weight,width])el.oninput=updateAxes;
 for(const b of $('styles').querySelectorAll('button'))b.onclick=()=>{cut=b.dataset.cut;updateAxes()};
 for(const b of $('versions').querySelectorAll('button'))b.onclick=()=>{view=b.dataset.view;compare()};
 delta.oninput=()=>{drafts.set(key(),+delta.value);view='edit';compare()};
 $('closer').onclick=()=>{delta.stepDown(5);delta.oninput()};
 $('wider').onclick=()=>{delta.stepUp(5);delta.oninput()};
 $('save').onclick=()=>{
  const {kern,old}=data.pairs[pair];
  saved.set(key(),{...current(),delta:+delta.value,kern,old});
  drafts.delete(key());store();view='edit';refresh();compare();
 };
 $('remove').onclick=()=>{
  saved.delete(key());drafts.delete(key());store();refresh();select({pair});
 };
 $('show-saved').onclick=()=>{find.value='';order.value='saved';listStart()};
 $('csv').onclick=()=>{
  const csv=['pair,style,weight,width,roundness,kern_v084,kern_v090,adjustment,proposed_kern'];
  for(const x of saved.values())csv.push([x.pair,x.cut,x.w,x.d,50,x.old,x.kern,x.delta,x.kern+x.delta].join(','));
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff'+csv.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
  a.download='WaltzWorks-kerning-0.91.csv';document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
 };
 $('prev-page').onclick=()=>movePage(-1);$('next-page').onclick=()=>movePage(1);
 $('next').onclick=()=>{
  if(mode()==='find'){find.value='';order.value='short';listStart();return}
  const i=queue.findIndex(x=>keyFor({...current(),...x})===key()),j=(i+1)%queue.length;
  page=Math.floor(j/listSize);showList();select(queue[j]);
  const active=rows.querySelector('[aria-pressed=true]');
  if(active&&matchMedia('(min-width:901px)').matches)rows.scrollTop+=active.getBoundingClientRect().top-rows.getBoundingClientRect().top-rows.clientHeight/2;
 };
 order.onchange=()=>{find.value='';listStart()};
 find.onfocus=()=>find.select();
 find.oninput=e=>{if(!e.isComposing){find.value=tidy(find.value);listStart()}};
 find.oncompositionend=()=>{find.value=tidy(find.value);listStart()};
 find.onkeydown=e=>{
  if(e.key==='Escape'){find.value='';listStart()}
  if(e.key==='Enter'){find.blur();root.scrollIntoView({block:'start',behavior:'instant'})}
 };
 // A linked proof is a temporary draft. Never change saved edits on load.
 const trial=params.get('delta');
 if(tidy(params.get('pair'))===pair&&/^-?\d+$/.test(trial)&&+trial>=+delta.min&&+trial<=+delta.max){
  drafts.set(key(),+trial);
 }
 axes();refresh();select({pair});
})();
