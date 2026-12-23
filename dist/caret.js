// Measure an entire shaped line, including text after the insertion point.
// The native textarea remains the only editing and selection surface.
(()=>{
 'use strict';
 const field=document.querySelector('#playground #editable');
 if(!field||field.wrap!=='off'||!document.createRange||!window.ResizeObserver)return;
 const host=field.parentElement;
 const touch=matchMedia('(pointer:coarse)'),forced=matchMedia('(forced-colors:active)');
 const canTint=window.CSS?.supports('selector(::selection)');
 const layer=document.createElement('div'),mirror=document.createElement('div'),bar=document.createElement('div');
 layer.className='caret-layer';layer.setAttribute('aria-hidden','true');
 mirror.className='caret-measure';bar.className='caret-bar';
 const line=document.createTextNode('');
 const strips=document.createElement('div');
 strips.className='selection-strips';
 mirror.append(line);layer.append(mirror,strips,bar);
 layer.hidden=true;host.append(layer);
 const range=document.createRange();
 const props=['fontFamily','fontSize','fontWeight','fontStretch','fontStyle','fontVariationSettings',
  'fontFeatureSettings','fontKerning','fontVariantLigatures','fontOpticalSizing','lineHeight',
  'letterSpacing','wordSpacing','tabSize','textTransform','textRendering'];
 let pending=0,composing=false;
 function clear(){
  field.removeAttribute('data-caret');
  field.removeAttribute('data-selection');
  layer.hidden=true;
 }
 // The font reserves 1,910 units for accents and descenders in a 1,400-unit em.
 // Native highlights can cover adjacent lines at the poster's tight leading.
 // Only replace the paint. Let the browser own selection, copy, IME and handles.
 function selectLines(style,text,from,to,width,height,align,leading,glyph){
  line.data=text;
  const bands=document.createDocumentFragment();
  const gap=Math.min(leading*.08,Math.max(0,leading-.83*glyph));
  const top=parseFloat(style.paddingTop)-field.scrollTop;
  let start=0;
  for(const [index,row] of text.split('\n').entries()){
   if(start>=to)break;
   const end=start+row.length;
   const a=Math.max(start,from),b=Math.min(end,to);
   const y=top+leading*index;
   if(y>=height)break;
   if(end>=from&&y+leading>0){
    // Measure ranges in their original shaped context, including kerning and
    // contextual substitutes. Offsets stay in the textarea's UTF-16 units.
    range.setStart(line,start);range.setEnd(line,end);
    const full=range.getBoundingClientRect();
    let x=Math.max(0,width-full.width)*align-field.scrollLeft;
    let w;
    if(a<b){
     range.setStart(line,a);range.setEnd(line,b);
     const part=range.getBoundingClientRect();
     x+=part.left-full.left;
     w=part.width;
    }else{
     // A selected hard return needs its own visible mark on an empty line.
     w=Math.max(2,glyph*.08);
     x=Math.min(width-w,x+full.width);
    }
    const band=document.createElement('i');
    band.style.left=x+'px';band.style.width=w+'px';
    band.style.top=(y+gap/2)+'px';band.style.height=(leading-gap)+'px';
    bands.append(band);
   }
   start=end+1;
  }
  strips.replaceChildren(bands);
  field.removeAttribute('data-caret');
  field.setAttribute('data-selection','');
  bar.hidden=true;
 }
 function paint(){
  pending=0;
  const selected=field.selectionStart!==field.selectionEnd;
  if(document.activeElement!==field||!document.hasFocus()||forced.matches||composing||
     (selected?!canTint:touch.matches)||!field.clientWidth||!field.clientHeight){clear();return}
  const style=getComputedStyle(field);
  const pos=field.selectionStart,text=field.value;
  const start=pos?text.lastIndexOf('\n',pos-1)+1:0;
  const end=text.indexOf('\n',pos);
  const raw=text.slice(start,end===-1?undefined:end);
  // Let the platform determine caret affinity for bidirectional lines.
  if(style.direction!=='ltr'||/[\u0590-\u08FF\u200F\u202A-\u202E\u2066-\u2069]/.test(selected?text:raw)){clear();return}
  const glyph=parseFloat(style.fontSize),leading=parseFloat(style.lineHeight);
  const rect=field.getBoundingClientRect(),frame=host.getBoundingClientRect();
  const width=field.clientWidth,height=field.clientHeight;
  const originX=rect.left-frame.left+field.clientLeft,originY=rect.top-frame.top+field.clientTop;
  for(const prop of props)mirror.style[prop]=style[prop];
  layer.style.left=originX+'px';layer.style.top=originY+'px';
  layer.style.width=width+'px';layer.style.height=height+'px';
  layer.hidden=false;
  const align=style.textAlign==='right'?1:style.textAlign==='center'?.5:0;
  if(selected){
   selectLines(style,text,pos,field.selectionEnd,width,height,align,leading,glyph);
   return;
  }
  field.removeAttribute('data-selection');
  bar.hidden=false;
  line.data=raw;
  let x=width*align;
  if(raw.length){
   range.setStart(line,pos-start);range.collapse(true);
   const insertion=range.getClientRects()[0],row=mirror.getBoundingClientRect();
   if(!insertion||!row.width){clear();return}
   x=Math.max(0,(width-row.width)*align)+insertion.left-row.left;
  }
  const rowIndex=text.slice(0,start).split('\n').length-1;
  const thickness=Math.max(3,Math.min(16,Math.round(glyph*.052)));
  const h=Math.min(leading*.93,glyph*.87);
  const y=parseFloat(style.paddingTop)+rowIndex*leading+(leading-h)/2+glyph*.024-field.scrollTop;
  x-=field.scrollLeft;
  if(!Number.isFinite(x+y)||x< -1||x>width+1||y>=height||y+h<=0){clear();return}
  const left=Math.max(0,Math.min(width-thickness,Math.round(x-thickness/2)));
  bar.style.width=thickness+'px';bar.style.height=h+'px';
  bar.style.transform='translate('+left+'px,'+Math.round(y)+'px)';
  field.setAttribute('data-caret','');
  // Keep it solid while typing. Resume blinking after the last movement.
  for(const animation of bar.getAnimations?.()||[])animation.currentTime=0;
 }
 function refresh(){
  if(document.activeElement===field&&!pending)pending=requestAnimationFrame(paint);
 }
 field.addEventListener('compositionstart',()=>{composing=true;clear()});
 field.addEventListener('compositionend',()=>{composing=false;refresh()});
 field.addEventListener('blur',()=>{composing=false;clear()});
 for(const event of ['focus','input','selectionchange','select','keyup','pointerup','scroll']){
  field.addEventListener(event,refresh);
 }
 document.addEventListener('selectionchange',refresh);
 document.addEventListener('visibilitychange',refresh);
 window.addEventListener('resize',refresh);window.addEventListener('focus',refresh);
 window.addEventListener('blur',clear);
 document.fonts?.addEventListener?.('loadingdone',refresh);
 touch.addEventListener?.('change',refresh);forced.addEventListener?.('change',refresh);
 const resize=new ResizeObserver(refresh);resize.observe(field);resize.observe(host);
 const styles=new MutationObserver(refresh);
 styles.observe(field,{attributes:true,attributeFilter:['style','class']});
 styles.observe(document.body,{attributes:true,attributeFilter:['class']});
 refresh();
})();
