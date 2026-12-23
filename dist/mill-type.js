// Draw the line once per edit. Both surfaces use the same coverage mask.
(()=>{
 'use strict';
 const $=id=>document.getElementById(id);
 const frame=$('mill-drawing'),field=$('mill-text'),select=$('mill-font'),file=$('mill-file'),notice=$('mill-message');
 const original=field.defaultValue,ink=getComputedStyle(frame).getPropertyValue('--ink').trim();
 const baseLabel=frame.getAttribute('aria-label');
 let generation=0,timer,source='beam',follow=false,custom=null,serial=0;
 const raster=document.createElement('canvas'),context=raster.getContext('2d',{willReadFrequently:true});
 const simplify=s=>s.normalize('NFC').replace(/\s+/g,' ').trim();
 function resize(w,h){
  raster.width=Math.ceil(w);raster.height=Math.ceil(h);
 }
 function impression(canvas){
  const factor=Math.min(928/canvas.width,98/canvas.height);
  return {canvas,width:canvas.width*factor,height:canvas.height*factor};
 }
 function renderLocal(text){
  const name=custom.family;
  context.font='216px "'+name+'"';
  const m=context.measureText(text),left=m.actualBoundingBoxLeft??0,right=m.actualBoundingBoxRight??m.width;
  const up=m.actualBoundingBoxAscent??216,down=m.actualBoundingBoxDescent??64;
  const scale=Math.min(1.6,3456/Math.max(left+right,1),540/Math.max(up+down,1));
  resize((left+right)*scale+18,(up+down)*scale+18);
  context.scale(scale,scale);context.font='216px "'+name+'"';context.fillStyle=ink;
  context.fillText(text,9/scale+left,9/scale+up);
  return impression(window.WaltzMask.crop(context));
 }
 function emit(detail,label){
  frame.dispatchEvent(new CustomEvent('mill-impression',{detail}));
  frame.setAttribute('aria-label',detail?'Finishing rolls pressing “'+label+'” into the steel.':baseLabel);
 }
 async function refresh(id){
  try{
   let text=simplify(field.value);
   if(source!=='local')text=text.toUpperCase();
   if(!text||(source==='beam'&&text===original)){emit(null,original);notice.textContent='';return}
   const options=source==='style'?window.waltzProof(text):{wght:source==='beam'?550:810,wdth:100,features:source==='beam'?'"ss11" 1':'normal',kern:true,tracking:0};
   const detail=source==='local'?renderLocal(text):impression((await window.WaltzMask.render(text,options,{ink})).canvas);
   if(id!==generation||!detail)return;
   emit(detail,text);
   notice.textContent=detail.height<26?'A shorter line will make the letters larger.':source==='local'?'Your font stays on this device.':'';
  }catch(e){
   if(id!==generation)return;
   notice.textContent='Could not draw this line. Try another font or reset the roller.';
  }
 }
 function schedule(immediate=false){
  clearTimeout(timer);const id=++generation;
  if(immediate)refresh(id);else timer=setTimeout(()=>refresh(id),105);
 }
 function usePlayground(){
  follow=true;source=select.value='style';field.classList.remove('as-entered');
  field.value=simplify(window.waltzProof().text);
  schedule(true);
 }
 function playSample(){
  usePlayground();
  if(!matchMedia('(prefers-reduced-motion:reduce)').matches)frame.dispatchEvent(new Event('mill-resume'));
 }
 window.addEventListener('work-proof',()=>{
  if(source!=='style')return;
  if(follow)field.value=simplify(window.waltzProof().text);
  schedule();
 });
 field.addEventListener('input',()=>{follow=false;schedule()});
 $('mill-use').onclick=playSample;
 $('mill-reset').onclick=()=>{
  follow=false;source=select.value='beam';field.classList.remove('as-entered');field.value=original;notice.textContent='';
  schedule(true);
 };
 select.onchange=()=>{
  if(select.value==='file'){select.value=source;file.value='';file.click();return}
  source=select.value;follow=false;
  field.classList.toggle('as-entered',source==='local');schedule(true);
 };
 file.onchange=async()=>{
  const chosen=file.files[0];if(!chosen)return;
  const ticket=++serial;
  try{
   if(!/\.(otf|ttf|woff2?)$/i.test(chosen.name))throw Error();
   const face=await new FontFace('LocalMill'+ticket,await chosen.arrayBuffer()).load();
   if(ticket!==serial)return;
   if(custom)document.fonts.delete(custom);
   custom=face;document.fonts.add(custom);
   let opt=select.querySelector('option[value="local"]');
   if(!opt){opt=new Option('','local');select.insertBefore(opt,select.lastElementChild)}
   opt.textContent=chosen.name.replace(/\.[^.]+$/,'');
   select.value=source='local';follow=false;field.classList.add('as-entered');schedule(true);
  }catch{notice.textContent='Could not open that font. Choose a TTF, OTF, WOFF or WOFF2 file.'}
 };
})();
