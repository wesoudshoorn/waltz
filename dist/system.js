(()=>{
 'use strict';
 const trigger=document.querySelector('.site-head .menu'),nav=document.querySelector('.site-head nav');
 function toggle(open){trigger.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)}
 if(trigger&&nav){
  trigger.onclick=()=>toggle(!nav.classList.contains('open'));
  document.addEventListener('click',e=>{if(!trigger.contains(e.target))toggle(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){toggle(false);trigger.focus()}});
 }
 const head=document.querySelector('.site-head');
 if(head&&document.querySelector('.standalone')){
  const fitHeader=()=>document.documentElement.style.setProperty('--head-size',head.offsetHeight+'px');
  fitHeader();
  if('ResizeObserver' in window)new ResizeObserver(fitHeader).observe(head);
 }
 const selector='input[type=range]';
 function paintRange(el){
  if(el.resetButton)el.resetButton.disabled=el.atDefault();
  const min=Number(el.min||0),max=Number(el.max||100),r=Math.min(1,Math.max(0,(+el.value-min)/(max-min||1)));
  el.style.setProperty('--pos','calc('+(100*r)+'% + '+((.5-r)*11)+'px)');
 }
 function paintRanges(scope=document){scope.querySelectorAll(selector).forEach(paintRange)}
 // A slider may follow a computed default, such as auto-fit or natural leading.
 function bindRangeReset(input,callback,atDefault,target){
  const label=input.labels?.[0];
  if(!label||input.resetButton)return;
  const button=document.createElement('button'),title=document.createElement('span');
  button.className='reset-one';button.type='button';button.innerHTML='<svg aria-hidden="true" viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.65"><path d="M2 3v5h5M2.5 8a7.1 7.1 0 1 1 .6 5"/></svg>';
  button.title='Reset '+label.firstChild.textContent.trim()+' to '+(target??input.defaultValue);
  button.setAttribute('aria-label',button.title);
  title.className='range-title';
  label.before(title);title.append(label,button);
  input.resetButton=button;
  input.atDefault=atDefault||(()=>+input.value===+input.defaultValue);
  button.onclick=()=>{
   if(callback)callback();
   else{
    input.value=input.defaultValue;
    for(const event of ['input','change'])input.dispatchEvent(new Event(event,{bubbles:true}));
   }
   paintRange(input);
   if(!input.disabled)input.focus({preventScroll:true});
  };
  const quickReset=e=>{e.preventDefault();if(!button.disabled)button.click()};
  const value=label.closest('.slider')?.querySelector('output');
  for(const node of [label,value,input]){
   if(!node)continue;
   node.addEventListener('dblclick',quickReset);
   if(node!==input)node.title='Double-click to reset';
  }
  paintRange(input);
 }
 Object.assign(window,{paintRange,paintRanges,bindRangeReset});
 for(const el of document.querySelectorAll('.slider input[type=range]')){
  if(!el.closest('.settings')&&el.defaultValue)bindRangeReset(el);
 }
 paintRanges();
 document.addEventListener('input',e=>{if(e.target.matches(selector))paintRange(e.target)},true);
 if(document.querySelector('.masthead')){
  new MutationObserver(events=>{for(const ev of events)for(const node of ev.addedNodes){
    if(node.nodeType!==1||node.namespaceURI!=='http://www.w3.org/1999/xhtml')continue;
    if(node.matches(selector))paintRange(node);else if(node.childElementCount)paintRanges(node);
  }}).observe(document.body,{childList:true,subtree:true});
 }
})();
