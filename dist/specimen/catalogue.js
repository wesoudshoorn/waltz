(() => {
 'use strict';
 const {groups,variants,aliases,names,count}=window.WWCatalogue;
 const $=key=>document.getElementById('cat-'+key);
 const page=document.getElementById('characters');
 const keys=[],byLetter=new Map(),sections=[];
 const press=(button,value)=>button.setAttribute('aria-pressed',String(value));
 const weight=$('weight'),width=$('width'),roundness=$('round'), art=$('art');
 let current, cut=0, option=0, previousLetter='', timer;
 for(const [tag,letters,labels] of Object.values(variants)){
  // M kept its original cv03 numbers when Classic joined the family.
  const order=tag==='cv03'?[0,3,1,2]:[0,...labels.map((_,i)=>i+1)];
  for(const c of letters)byLetter.set(c,{tag,labels:['Base',...labels],order});
 }
 function make(tag,text,cls){
  const el=document.createElement(tag);
  if(cls)el.className=cls;
  if(text)el.textContent=text;
  return el;
 }
 function features(entry,n=entry.n){
  if(entry.text==='O/S')return '"dlig" 1';
  if(entry.text.length>1)return '"calt" 1';
  return n?'"'+byLetter.get(entry.text).tag+'" '+n:'';
 }
 function draw(el,entry,n=entry.n){
  const {text,extent}=entry;
  el.textContent=text===' '?'SPACE':text==='\u00a0'?'NBSP':text;
  el.classList.toggle('cat-blank',!text.trim());
  el.style.setProperty('--extent',extent);
  el.style.setProperty('--alternate',features(entry,n));
 }
 function group(title,description){
  const heading='cat-section-'+sections.length;
  const section=make('section','','cat-group'),h=make('h2',title);
  h.id=heading;
  section.setAttribute('aria-labelledby',heading);
  section.append(h);
  if(description)section.append(make('p',description));
  const grid=make('div','','cat-grid');
  section.append(grid);$('groups').append(section);sections.push(section);
  return grid;
 }
 function add(grid,text,n=0,label=''){
  const frame=text.length>1, long=text==='→'||text==='➳';
  // Size once for the widest drawing, keeping cap height stable as width changes.
  const extent=long?5.2:frame?(text==='O/S'?1.15:text.length*.4):1.35;
  const btn=make('button','','cat-key');
  btn.type='button';press(btn,false);
  if(frame)btn.classList.add('cat-frame');
  else if(long)btn.classList.add('cat-long');
  else if(!text.trim())btn.classList.add('cat-double');
  const caption=label||names[text],entry={text,n,extent,caption,btn};
  btn.tabIndex=grid.childElementCount?-1:0;
  const glyph=make('span','','cat-art display');
  draw(glyph,entry);btn.append(glyph);
  btn.setAttribute('aria-label',caption);btn.title=caption;
  btn.onclick=()=>select(entry);
  keys.push(entry);
  grid.append(btn);
 }
 function choose(n){
  option=n;
  draw(art,current,n);
  if(current.row)for(const el of current.row.querySelectorAll('.cat-art'))draw(el,current,n);
  syncWeight();
  const {text,caption}=current, form=byLetter.get(text);
  $('name').textContent=names[text]||caption;
  $('identity').textContent=text.length>1?text:!text.trim()?unicode(text):[unicode(text),aliases[text]?unicode(aliases[text]):''].filter(Boolean).join(' · ');
  $('alias').hidden=!aliases[text];
  $('copy').textContent=aliases[text]?'Copy capital':text.length>1?'Copy input':'Copy character';
  const options=$('variants');options.hidden=!form;
  if(previousLetter!==text){
   options.replaceChildren();
   if(form)form.order.forEach(i=>{
    const label=form.labels[i];
    const button=make('button',label);button.type='button';button.dataset.choice=i;
    button.onclick=()=>choose(i);
    options.append(button);
   });
   previousLetter=text;
  }
  Array.from(options.children).forEach(button=>press(button,+button.dataset.choice===n));
  $('status').textContent='';
 }
 function unicode(c){return 'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')}
 function select(entry){
  if(current){
   press(current.btn,false);
   if(current.row&&current.n!==option)for(const el of current.row.querySelectorAll('.cat-art'))draw(el,current);
  }
  current=entry;
  const active=entry.btn.parentElement.querySelector('[tabindex="0"]');
  if(active)active.tabIndex=-1;
  entry.btn.tabIndex=0;
  press(current.btn,true);
  choose(current.n);
 }
 function exportedCSS(){
  const tags=[cut?'"ss11" 1':'',features(current,option)].filter(Boolean).join(', ')||'normal';
  return '.waltz-work {\n  font-family: "Waltz Works", sans-serif;\n  font-weight: '+weight.value+';\n  font-variation-settings: "wght" '+weight.value+', "wdth" '+width.value+', "RNDS" '+roundness.value+';\n  font-feature-settings: '+tags+';\n  letter-spacing: 0;\n}';
 }
 async function copy(text){
  clearTimeout(timer);
  try{
   await navigator.clipboard.writeText(text);
   $('status').textContent='Copied';
   timer=setTimeout(()=>{$('status').textContent=''},1600);
  }catch{
   $('status').textContent=text;
   const selection=window.getSelection(),range=document.createRange();
   range.selectNodeContents($('status'));selection.removeAllRanges();selection.addRange(range);
  }
 }
 $('copy').onclick=()=>copy(current.text);
 $('alias').onclick=()=>copy(aliases[current.text]);
 $('copy-css').onclick=()=>copy(exportedCSS());
 $('count').textContent=count;
 for(const [title,letters] of Object.entries(groups)){
  const grid=group(title);
  for(const letter of letters)add(grid,letter);
 }
 const alt=group('Alternate letters','Select a version to see its name and copy the OpenType setting.');
 for(const letter of Object.keys(variants).sort()){
  const form=byLetter.get(letter);
  form.order.forEach(i=>{if(i)add(alt,letter,i,letter+' · '+form.labels[i])});
 }
 const lig=group('Ligatures and frames','Type numbers in brackets at zero tracking. A hyphen divides the frame. Enable discretionary ligatures to combine O/S.');
 for(const text of ['[20]','[20-37]','[19-]','[0123]','[4567]','[89]','O/S']){
  add(lig,text,0,text==='O/S'?'Mill mark':'Number frame');
 }
 // Keep each alphabet group to one Tab stop. Arrow keys move within it.
 $('groups').addEventListener('keydown',event=>{
  const button=event.target.closest('.cat-key');
  if(!button||!['ArrowRight','ArrowLeft','ArrowDown','ArrowUp','Home','End'].includes(event.key))return;
  event.preventDefault();
  const row=Array.from(button.parentElement.children),i=row.indexOf(button);
  let next;
  if(event.key==='Home')next=row[0];
  if(event.key==='End')next=row.at(-1);
  if(event.key==='ArrowLeft')next=row[i-1];
  if(event.key==='ArrowRight')next=row[i+1];
  if(event.key==='ArrowUp'||event.key==='ArrowDown'){
   const sign=event.key==='ArrowUp'?-1:1;
   const center=key=>key.offsetLeft+key.offsetWidth/2;
   const candidates=row.filter(key=>sign*(key.offsetTop-button.offsetTop)>0);
   const distance=key=>Math.abs(center(key)-center(button));
   candidates.sort((a,b)=>sign*(a.offsetTop-b.offsetTop)||distance(a)-distance(b));
   next=candidates[0];
  }
  if(next){
   select(keys.find(key=>key.btn===next));
   next.focus();
   next.scrollIntoView({block:'nearest',behavior:'instant'});
  }
 });
 // The study shares every group, cut and selected alternate with the grid.
 // Build its rows only on request. Spacing characters have no visible outlines.
 const view=$('view'),comparison=$('comparison'),stepWeights=Array.from({length:10},(_,i)=>100*(i+1));
 let studying=false,selectedTile=null;
 function syncWeight(){
  if(selectedTile)press(selectedTile,false);
  selectedTile=current?.row?.querySelector('[data-weight="'+weight.value+'"]');
  if(selectedTile)press(selectedTile,true);
 }
 function studyRow(entry){
  const row=make('div','','cat-row');
  row.setAttribute('role','group');row.setAttribute('aria-label',entry.caption);
  if(entry.extent>1.5)row.classList.add('cat-broad');
  entry.row=row;
  for(const w of stepWeights){
   const b=make('button'),glyph=make('span','','cat-art display');
   b.type='button';b.dataset.weight=w;b.style.setProperty('--cat-weight',w);
   b.tabIndex=w===500?0:-1;
   b.setAttribute('aria-label',entry.caption+' · '+w);press(b,false);
   draw(glyph,entry,entry===current?option:entry.n);
   b.append(glyph,make('small',String(w)));
   b.onclick=()=>{
    weight.value=w;setWeight();
    if(entry!==current)select(entry);
    row.querySelector('[tabindex="0"]').tabIndex=-1;b.tabIndex=0;
   };
   row.append(b);
  }
  return row;
 }
 function study(){
  if(comparison.childElementCount)return;
  const frag=document.createDocumentFragment();
  for(const section of sections){
   const entries=keys.filter(k=>section.contains(k.btn)&&k.text.trim());
   if(!entries.length)continue;
   const part=make('section','','cat-group');
   part.append(make('h2',section.querySelector('h2').textContent));
   for(const entry of entries)part.append(entry.row||studyRow(entry));
   frag.append(part);
  }
  comparison.replaceChildren(frag);
  syncWeight();
 }
 function showStudy(on){
  studying=on;
  [...view.children].forEach((b,i)=>press(b,i===Number(on)));
  $('groups').hidden=on;comparison.hidden=!on;
  if(on){
   if(!current.text.trim())select(keys.find(k=>k.text.trim()));
   study();
  }
  const link=new URL(location.href);
  link.hash=on?'weights':'';
  if(link.href!==location.href)history.replaceState(null,'',link);
 }
 function switchView(on){
  if(on===studying)return;
  // Keep the place in the catalogue even when the selection has scrolled away.
  const lowerEdge=view.getBoundingClientRect().bottom;
  const inspector=page.querySelector('.cat-inspector');
  const results=page.querySelector('.cat-results');
  const stacked=inspector.offsetLeft===results.offsetLeft;
  const top=stacked?Math.max(lowerEdge,inspector.getBoundingClientRect().bottom):Math.max(0,lowerEdge);
  const visible=k=>{
   const box=(studying?k.row:k.btn)?.getBoundingClientRect();
   return k.text.trim()&&box&&box.bottom>top&&box.top<innerHeight;
  };
  const anchor=visible(current)?current:keys.find(visible);
  showStudy(on);
  const entry=anchor||current;
  const target=on?entry.row.querySelector('[tabindex="0"]'):entry.btn;
  const rect=target.getBoundingClientRect();
  if(rect.top<top||rect.bottom>innerHeight)target.scrollIntoView({block:'start',behavior:'instant'});
 }
 view.children[0].onclick=()=>switchView(false);
 view.children[1].onclick=()=>switchView(true);
 comparison.onkeydown=e=>{
  const b=e.target.closest('[data-weight]');if(!b)return;
  const row=b.parentElement,tiles=Array.from(row.children),index=tiles.indexOf(b);
  const cols=getComputedStyle(row).gridTemplateColumns.split(' ').length;
  const next={ArrowRight:tiles[index+1],ArrowLeft:tiles[index-1],Home:tiles[0],End:tiles.at(-1),
    ArrowUp:tiles[index-cols]||row.previousElementSibling?.querySelectorAll('button')[index],
    ArrowDown:tiles[index+cols]||row.nextElementSibling?.querySelectorAll('button')[index]}[e.key];
  if(!next)return;
  e.preventDefault();
  next.parentElement.querySelector('[tabindex="0"]').tabIndex=-1;
  next.tabIndex=0;next.focus({preventScroll:true});next.scrollIntoView({block:'nearest',behavior:'instant'});
 };
 $('cuts').onclick=e=>{
  const b=e.target.closest('button');
  if(!b)return;
  cut=Number(b.dataset.beam);
  page.style.setProperty('--beam',cut);
  for(const button of $('cuts').children)press(button,button===b);
 };
 function setWeight(){
  page.style.setProperty('--cat-weight',weight.value);
  $('mass').textContent=weight.value;
  page.querySelector('output[for="cat-weight"]').value=weight.value;
  window.paintRange(weight);syncWeight();
 }
 weight.oninput=setWeight;
 width.oninput=()=>{
  page.style.setProperty('--cat-width',width.value);
  page.querySelector('output[for="cat-width"]').value=width.value+'%';
 };
 roundness.oninput=()=>{
  page.style.setProperty('--cat-round',roundness.value);
  window.scaleValue(roundness,page.querySelector('output[for="cat-round"]'));
 };
 select(keys[0]);
 setWeight();width.oninput();roundness.oninput();
 if(location.hash==='#weights')showStudy(true);
})();
