// Copy SVG. The Playground setting as outlines, for design tools that cannot
// load a variable web font. HarfBuzz shapes the release TTF with the editor's
// own computed axes, features, tracking, leading and alignment, so the paths
// match the proof on screen. The engine (vendor/harfbuzzjs-1.6.4, MIT) and the
// TTF load on first use only.
(()=>{
 'use strict';
 const button=document.getElementById('copy-svg'),field=document.getElementById('editable'),status=document.getElementById('svg-status');
 if(!button||!field)return;
 const engine='./vendor/harfbuzzjs-1.6.4/index.mjs',release='WaltzWorks-Display.ttf?v=091';
 let ready;
 function load(){
  if(!ready)ready=Promise.all([
   import(engine),
   fetch(release).then(r=>{if(!r.ok)throw Error('Could not load Waltz Works.');return r.arrayBuffer()})
  ]).then(([hb,data])=>({hb,face:new hb.Face(new hb.Blob(data))})).catch(e=>{ready=null;throw e});
  return ready;
 }
 // "wght" 750, "ss11" 1 → [['wght',750],['ss11',1]]. Only four-character tags pass.
 const pairs=css=>css==='normal'?[]:Array.from(css.matchAll(/"([\x20-\x7e]{4})"(?:\s+(-?[\d.]+|on|off))?/g),([,tag,v])=>[tag,v===undefined||v==='on'?1:v==='off'?0:+v]);
 const hex=rgb=>{const c=rgb.match(/[\d.]+/g);return c&&c.length>=3?'#'+c.slice(0,3).map(n=>Math.round(n).toString(16).padStart(2,'0')).join(''):'#141513'};
 const xml=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 // Read what the editor is showing, not a second copy of its state.
 function setting(){
  const css=getComputedStyle(field),size=parseFloat(css.fontSize)||120;
  const tracking=(parseFloat(css.letterSpacing)||0)/size;
  const features=pairs(css.fontFeatureSettings);
  if(css.fontKerning==='none')features.push(['kern',0]);
  // Browsers drop common ligatures once letters are spaced.
  if(tracking)features.push(['liga',0],['clig',0]);
  const align=css.textAlign==='center'?.5:css.textAlign==='right'||css.textAlign==='end'?1:0;
  return {text:field.value.slice(0,240).toUpperCase().normalize('NFC').replace(/[\u0000-\u0009\u000b-\u001f]/g,' '),
   size,tracking,features,axes:pairs(css.fontVariationSettings),leading:(parseFloat(css.lineHeight)||size)/size,align,ink:hex(css.color)};
 }
 const n=v=>String(Math.round(v*100)/100);
 function build({hb,face},{text,size,tracking,features,axes,leading,align,ink}){
  const font=new hb.Font(face),unit=size/face.upem,space=tracking*face.upem;
  font.setVariations(axes.map(([tag,v])=>new hb.Variation(tag,v)));
  const tags=features.map(([tag,v])=>new hb.Feature(tag,v));
  const shapes=new Map();
  const outline=id=>{
   if(!shapes.has(id))shapes.set(id,Array.from(font.glyphToPath(id).matchAll(/([MLQCZ])([^MLQCZ]*)/g),([,c,v])=>[c,...(v.match(/-?[\d.]+(?:e-?\d+)?/g)||[]).map(Number)]));
   return shapes.get(id);
  };
  const lines=text.split('\n').map((line,row)=>{
   const buffer=new hb.Buffer();buffer.addText(line);buffer.guessSegmentProperties();
   hb.shape(font,buffer,tags);
   const infos=buffer.getGlyphInfos(),positions=buffer.getGlyphPositions(),glyphs=[];
   let pen=0;
   infos.forEach((info,i)=>{
    const p=positions[i],commands=outline(info.codepoint);
    if(commands.length)glyphs.push({commands,x:pen+p.xOffset,y:p.yOffset});
    // Letter-spacing follows each cluster, as it does in the editor.
    pen+=p.xAdvance+(space&&infos[i+1]?.cluster!==info.cluster?space:0);
   });
   return {glyphs,width:infos.length&&space?pen-space:pen,base:row*leading*size};
  });
  const measure=Math.max(...lines.map(l=>l.width));
  let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
  for(const line of lines){
   const start=(measure-line.width)*align;
   for(const g of line.glyphs)g.points=g.commands.map(([c,...v])=>[c,...v.map((value,i)=>{
    const out=i%2?line.base-(g.y+value)*unit:(start+g.x+value)*unit;
    if(i%2){if(out<t)t=out;if(out>b)b=out}else{if(out<l)l=out;if(out>r)r=out}
    return out;
   })]);
  }
  if(r<l||b<t)throw Error('No visible letters to copy.');
  const body=lines.filter(line=>line.glyphs.length).map(line=>'<g>'+line.glyphs.map(g=>'<path d="'+
   g.points.map(([c,...v])=>c+v.map((value,i)=>n(value-(i%2?t:l))).join(' ')).join('')+'"/>').join('')+'</g>').join('');
  const w=n(r-l),h=n(b-t);
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'" fill="'+ink+'"><title>'+
   xml(text.replace(/\s+/g,' ').trim())+'</title>'+body+'</svg>';
 }
 const idle=button.textContent;
 let busy=false,timer;
 function say(label,message=''){
  button.textContent=label;if(status)status.textContent=message;
  clearTimeout(timer);
  if(label!==idle&&!busy)timer=setTimeout(()=>{button.textContent=idle},2200);
 }
 function save(svg){
  const link=document.createElement('a'),url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
  link.href=url;link.download='Waltz-Works.svg';document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 button.onclick=async()=>{
  if(busy)return;
  const now=setting();
  if(!now.text.trim()){say('No letters','Type something to copy as SVG.');return}
  busy=true;button.setAttribute('aria-busy','true');say('Preparing');
  const svg=load().then(tools=>build(tools,now));
  let label='Copied',message='SVG outlines copied. Paste them into your design tool.';
  try{
   // Hand the clipboard a promise so the copy still counts as part of this click.
   if(navigator.clipboard?.write&&window.ClipboardItem)await navigator.clipboard.write([new ClipboardItem({'text/plain':svg.then(s=>new Blob([s],{type:'text/plain'}))})]);
   else await navigator.clipboard.writeText(await svg);
  }catch(e){
   try{save(await svg);label='Saved';message='Copying was blocked, so the SVG was saved as a file.'}
   catch(error){label='Try again';message=error.message||'Could not make the SVG.'}
  }
  busy=false;button.removeAttribute('aria-busy');say(label,message);
 };
 // The checks compare these outlines with the browser's own setting.
 window.WaltzSVG={setting,build:async change=>build(await load(),{...setting(),...change})};
})();
