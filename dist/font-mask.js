// Both steel simulations use a mask shaped by the downloadable variable font.
// Inline the WOFF2 in an isolated SVG so shaping includes GSUB, GPOS and all six axes.
(()=>{
 'use strict';
 // The Latin cut shapes its own characters exactly as the full font does, at less than
 // half the download. Text with any other character gets the full font.
 const beyondLatin=/[^\u0020-\u007e\u00a0\u00b7\u00d7\u2013\u2014\u2018\u2019\u201c\u201d\u2026\n]/;
 const faces={};
 function fontData(text){
  const file=beyondLatin.test(text)?'release/0.92/WaltzWorks-Display.woff2':'release/0.92/WaltzWorks-Display-Latin.woff2';
  if(!faces[file])faces[file]=fetch(file).then(r=>{
   if(!r.ok)throw Error('Could not load Waltz Works.');
   return r.blob();
  }).then(blob=>new Promise((resolve,reject)=>{
   const reader=new FileReader();
   reader.onload=()=>resolve('data:font/woff2;base64,'+reader.result.split(',')[1]);
   reader.onerror=reject;reader.readAsDataURL(blob);
  })).catch(e=>{faces[file]=null;throw e});
  return faces[file];
 }
 const bound=(n,min,max,fallback=0)=>Number.isFinite(n)?Math.max(min,Math.min(n,max)):fallback;
 const xml=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 function settings(style,text){
  const weight=bound(style.wght,100,1000,750),width=bound(style.wdth,80,125,100);
  const round=bound(style.bowl,0,60,50),hand=bound(style.drift,0,100),bar=bound(style.xbar,-100,100),lean=bound(style.lean,-6,6);
  // Session data never enters SVG styles verbatim. Accept only our own feature tags.
  const source=typeof style.features==='string'?style.features.slice(0,512):'';
  const features=source.split(',').map(s=>s.trim()).filter(s=>/^"(cv0[1-9]|cv1[012]|ss1[123]|HSET|kern|calt|dlig)" [0-3]$/.test(s));
  if(hand&&!features.includes('"HSET" 1'))features.push('"HSET" 1');
  const axes='"wght" '+weight+',"wdth" '+width+',"RNDS" '+round+',"HAND" '+hand+',"XBAR" '+bar+',"slnt" '+(-lean);
  const frame=features.includes('"calt" 1')&&/\[(?:\d{1,4}(?:-\d{0,4})?|-\d{1,4})\]/.test(text);
  const tracking=frame?0:bound(style.tracking,-5,25)/100;
  const leading=bound(style.leading,85,180,100)/100;
  const align=style.align==='left'?0:style.align==='right'?1:.5;
  const css='font-family:"Waltz Works";font-weight:'+weight+';font-variation-settings:'+axes+';font-feature-settings:'+(features.join(', ')||'normal')+';font-kerning:'+(style.kern===false?'none':'normal')+';letter-spacing:'+tracking+'em';
  return {css,weight,align,leading};
 }
 function crop(ctx){
  const {width:w,height:h}=ctx.canvas,pixels=ctx.getImageData(0,0,w,h).data;
  let l=w,t=h,r=-1,b=-1;
  for(let y=0;y<h;y++)for(let x=0,i=(y*w)*4+3;x<w;x++,i+=4){
   if(!pixels[i])continue;
   if(x<l)l=x;if(x>r)r=x;if(y<t)t=y;if(y>b)b=y;
  }
  if(r<l||b<t)throw Error('No visible letters in this line.');
  const canvas=document.createElement('canvas');
  canvas.width=r-l+1;canvas.height=b-t+1;
  canvas.getContext('2d').drawImage(ctx.canvas,-l,-t);
  return canvas;
 }
 async function render(text,style,{ink,large=false}={}){
  text=text.slice(0,240).toUpperCase().normalize('NFC').replace(/[\u0000-\u0009\u000b-\u001f]/g,' ');
  const {css,weight,align,leading}=settings(style,text);
  // Measure with the same single font the mask is drawn from.
  const family=beyondLatin.test(text)?'"Waltz Works Complete"':'"Waltz Works"';
  const [font]=await Promise.all([fontData(text),document.fonts.load('400 128px '+family,text)]);
  const probe=document.createElement('span');
  probe.setAttribute('aria-hidden','true');
  probe.style.cssText='visibility:hidden;position:fixed;left:0;top:0;white-space:pre;line-height:1;pointer-events:none;text-transform:none;width:max-content;font-size:128px;'+css.replace('"Waltz Works"',family);
  probe.textContent=text;
  document.body.append(probe);
  const advance=probe.getBoundingClientRect().width/128;
  probe.remove();
  // Reserve headroom for stacked accents, overhangs and the hand-set baseline.
  const lines=text.split('\n'),w=advance+1.2,h=1.8+leading*(lines.length-1);
  const px=Math.min(large?1100:276,3456/Math.max(w,h),Math.sqrt(4800000/(w*h)));
  const width=Math.ceil(w*px),height=Math.ceil(h*px);
  const fill=/^#[0-9a-f]{6}$/i.test(ink)?ink:'#ffffff';
  const anchor=align===0?'start':align===1?'end':'middle';
  const body=lines.map((line,i)=>'<text x="'+px*(.6+align*advance)+'" y="'+px*(1.24+i*leading)+'" text-anchor="'+anchor+'" xml:space="preserve" fill="'+fill+'">'+xml(line)+'</text>').join('');
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'"><style>'+
   '@font-face{font-family:"Waltz Works";font-weight:100 1000;font-stretch:80% 125%;src:url('+font+') format("woff2")}text{font-size:'+px+'px;white-space:pre;'+css+'}</style>'+body+'</svg>';
  const image=new Image(),url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml;charset=utf-8'}));
  const raster=document.createElement('canvas');
  raster.width=width;raster.height=height;
  const context=raster.getContext('2d',{willReadFrequently:true});
  try{
   await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=reject;image.src=url});
   context.drawImage(image,0,0);
  }finally{URL.revokeObjectURL(url)}
  const canvas=crop(context);
  // Release masters have a 1000-unit cap on 1400 UPM. Relief follows stem width.
  const cap=px*1000/1400;
  const stroke=cap*(weight<=400?weight/4:weight<=800?100+(weight-400)/8:150+(weight-800)*.4)/1000;
  return {canvas,width:canvas.width,height:canvas.height,cap,stroke,
   paint(ctx,x,y,scale){ctx.drawImage(canvas,x,y,canvas.width*scale,canvas.height*scale)}};
 }
 window.WaltzMask={render,crop};
})();
