'use strict';
const q=(s,e=document)=>e.querySelector(s),qa=(s,e=document)=>Array.from(e.querySelectorAll(s));
const NS='http://www.w3.org/2000/svg', defaultOpts={...base,studyK:true,drift:0,space:11};
const variantSets=[defaults,[1,1,1,2,1,0,0],[2,2,2,3,2,0,0]];
const escapeXML=x=>String(x).replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[a]));
function strokeValue(w){return settings(w).weight}
function tokenList(str,liga=true,offset=0){
 let re=liga?/\[\d+(?:-\d*)?\]?|[^\n]/gu:/[^\n]/gu;
 return [...str.matchAll(re)].map(m=>({raw:m[0],c:m[0]==='ß'?'ẞ':m[0].toUpperCase(),start:offset+m.index,end:offset+m.index+m[0].length}))
}
function resolvedGlyph(t,o,alts,f=1){
 if(/^\s$/u.test(t.c))return {w:29*o.width/100,path:'',profile:[]};
 if(t.c==='O/S')return get(t.c,o,0,f);
 if(accentChars.includes(t.c)||punctuationInventory.includes(t.c)||chars.includes(t.c)||/^\[\d+(?:-\d*)?\]?$/.test(t.c))return get(t.c,o,alts[special.indexOf(t.c)]??1,f);
 return {w:(t.c==='['||t.c===']'?30:60)*o.width/100,path:'',profile:[],fallback:t.c}
}
// Fix the advance before wrapping. The pitch belongs to the entire specimen,
// including punctuation, whitespace and the final caret on every line.
function monoPitch(o,alts){
 const caps=['A','M','W','Y','V','4','N'];
 return Math.max(78*o.width/100,...caps.map(c=>resolvedGlyph({c},o,alts).w))+o.space;
}
function lineLayout(tokens,o,alts,features={}){
 let x=0,previous=null,secondary=false;
 const entries=[],pitch=features.mono?(features.pitch||monoPitch(o,alts)):0;
 tokens.forEach((t,i)=>{
  if(t.c==='N'&&tokens[i+1]?.c==='P')secondary=true;
  const f=features.tiers&&(secondary||/\d/.test(t.c))?.73:1;
  const g=resolvedGlyph(t,features.mono&&t.c==='I'?{...o,barredI:true}:o,alts,f);
  let dx=0,scale=1;
  if(features.mono){
   const l=g.bounds?.xMin??0,r=g.bounds?.xMax??g.w;
   // A long mill arrow must fit one cell without changing its proportions.
   if(r-l>pitch)scale=(pitch-o.space)/(r-l);
   dx=(pitch-(r+l)*scale)/2;
  }else if(features.kern!==false)x-=pair(previous,g,o)*(/[AVY]/.test((tokens[i-1]?.c||'')+t.c)?.94:.60);
  const advance=features.mono?pitch:g.w+o.space;
  entries.push({...t,x:x+dx,startX:x,endX:x+advance,g,scale,dy:Math.sin(i*93)*o.drift*.065,angle:Math.sin(i*51)*o.drift*.034});
  x+=advance;previous=g;
 });
 return {entries,width:Math.max(1,x-(!features.mono&&tokens.length?o.space:0))};
}
function pathMarkup(e,index=0){
 const g=e.g;
 const shape=g.fallback?'<text x="0" y="100" font-size="116" textLength="'+round(g.w)+'" lengthAdjust="spacingAndGlyphs" fill="currentColor">'+escapeXML(g.fallback)+'</text>':'<path d="'+g.path+'" fill-rule="evenodd"/>';
 const fit=e.scale&&e.scale!==1?'translate(0 '+round(50*(1-e.scale))+') scale('+e.scale+') ':'';
 return '<g transform="translate('+round(e.x)+' '+round(e.dy||0)+') '+fit+'rotate('+round(e.angle||0)+' '+round(g.w/2)+' 50)"><g class="type-path" style="--i:'+index+'">'+shape+'</g></g>';
}
function rawLine(str,o=defaultOpts,alts=defaults){
 return lineLayout(tokenList(str,true),o,alts,{kern:true});
}
function renderLines(el,{text=el.dataset.text,weight=+(el.dataset.weight||10),width=+(el.dataset.width||100),space=+(el.dataset.space||11),alts=defaults,options={},fixedWidth,fit=true}={}){
 if(cache.size>6000)cache.clear();
 let words=text.split('|'),o={...defaultOpts,weight,width,space,...options};
 let lines=words.map(w=>rawLine(w,o,alts)),max=fixedWidth||Math.max(...lines.map(l=>l.width)),accent=words.some(w=>/[ÓÖÜŚ]/i.test(w)),top=accent?-32:-2,height=104-top;
 el.innerHTML=lines.map((l,i)=>{
  let w=fixedWidth?max:l.width;
  const markup='<svg viewBox="'+(-1-(w-l.width)/2)+' '+top+' '+(w+2)+' '+height+'" aria-hidden="true" xmlns="'+NS+'" fill="currentColor">'+l.entries.map((e,j)=>pathMarkup(e,j+i*12)).join('')+'</svg>';
  return '<span class="type-line" style="width:'+((fixedWidth||!fit)?100:100*(l.width+2)/(max+2))+'%">'+markup+'</span>';
 }).join('');
 el.setAttribute('aria-label',text.replaceAll('|',' '));
}
qa('.outline-lines,.line').forEach(el=>{if(el.dataset.text)renderLines(el)});

const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function figures(el,v){el.replaceChildren(...Array.from(String(v),c=>{let n=document.createElement('span');n.textContent=c;if(/[0-9]/.test(c))n.className='digit';return n}))}
figures($('title-value'),$('title-w').value);
$('title-w').oninput=e=>{const v=+e.target.value;figures($('title-value'),v);renderLines($('hero-name'),{weight:strokeValue(v),options:{squareDot:$('hero-dot').getAttribute('aria-pressed')==='true'}})};
$('hero-dot').onclick=()=>{const b=$('hero-dot');b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');$('title-w').dispatchEvent(new Event('input'))};
qa('[data-photo]').forEach(b=>b.onclick=()=>{$('photo-large').src=b.dataset.photo;$('photo-large').alt=b.querySelector('img').alt;$('photo-caption').textContent=b.dataset.caption;$('photo-dialog').showModal()});
$('photo-close').onclick=()=>$('photo-dialog').close();$('photo-dialog').addEventListener('click',e=>{if(e.target===$('photo-dialog'))$('photo-dialog').close()});

// Independent controls: each one owns only the specimen above it.
const weightSample=$('weight-sample'),widthSample=$('width-sample'),altSample=$('alt-sample'),cornerSample=$('corner-sample');
const weightMax=Math.max(...[2.5,10,15,23].map(weight=>rawLine(weightSample.dataset.text,{...defaultOpts,weight}).width));
const widthMax=rawLine(widthSample.dataset.text,{...defaultOpts,weight:12,width:125}).width;
const cornerMax=Math.max(...[0,100].map(bowl=>rawLine(cornerSample.dataset.text,{...defaultOpts,bowl}).width));
function selectButtons(id,value){qa('#'+id+' button').forEach(b=>{let yes=+b.dataset.value===+value;b.classList.toggle('selected',yes);b.setAttribute('aria-pressed',yes)})}
function localRange(input,buttons,fn){
 input.addEventListener('input',()=>fn(+input.value));
 if(buttons)qa('#'+buttons+' button').forEach(b=>b.onclick=()=>{input.value=b.dataset.value;fn(+input.value)});
 fn(+input.value)
}
localRange($('weight-demo'),'weight-buttons',v=>{renderLines(weightSample,{weight:strokeValue(v)});figures($('weight-demo-value'),v);selectButtons('weight-buttons',v)});
localRange($('width-demo'),'width-buttons',v=>{renderLines(widthSample,{width:v});figures($('width-demo-value'),v+'%');selectButtons('width-buttons',v)});
function altDemo(i){
 const cuts=[[0,2,3],[0,1,2],[0,1,2]];
 altSample.innerHTML=[...'WAY'].map((c,k)=>{
  const layers=cuts[k].map(a=>get(c,{...defaultOpts,weight:12},a));
  return '<svg viewBox="-6 -6 162 112" aria-hidden="true">'+[0,1,2].sort((a,b)=>(a===i)-(b===i)).map(j=>{
   const g=layers[j];
   return '<path transform="translate('+((150-g.w)/2)+' 0)" fill-rule="evenodd" fill="'+(j===i?'#f8f8f3':'none')+'" stroke="'+(j===i?'none':j===0?'#ff6339':j===1?'#ff9963':'#ff6339')+'" stroke-width=".68" d="'+g.path+'"/>'
  }).join('')+'</svg>'
 }).join('');
 selectButtons('alt-buttons',i)
}
qa('#alt-buttons button').forEach(b=>b.onclick=()=>altDemo(+b.dataset.value));altDemo(0);
localRange($('corner-range'),null,v=>{renderLines(cornerSample,{options:{bowl:v},fixedWidth:cornerMax});figures($('corner-value'),v+'%')});

function glyphSVG(c,alt=c==='.'?0:defaults[special.indexOf(c)]??1,large=false,mark=false){
 let g=resolvedGlyph({c},c==='.'?{...defaultOpts,squareDot:alt===1}:['→','➳'].includes(c)?{...defaultOpts,weight:17}:defaultOpts,Array.from(defaults,(v,i)=>special[i]===c?alt:v));
 const bounds=g.bounds||{xMin:0,xMax:g.w};let vw=Math.max(160,bounds.xMax-bounds.xMin+32),x=(vw-bounds.xMax-bounds.xMin)/2;
 const top=Math.min(-24,bounds.yMin-6),bottom=Math.max(124,bounds.yMax+6);
 return '<svg viewBox="0 '+top+' '+vw+' '+(bottom-top)+'" fill="currentColor" aria-hidden="true"><g transform="translate('+x+' 0)"><path fill-rule="evenodd" d="'+g.path+'"/>'+(mark?'<circle cx="'+(c==='A'?g.w/2:c==='K'?g.w-5:16)+'" cy="'+(c==='A'?5:c==='K'?6:90)+'" r="13" fill="none" stroke="#e95120" stroke-width="1.2"/>':'')+'</g></svg>';
}
qa('.anatomy-glyph').forEach(el=>{el.innerHTML=glyphSVG(el.dataset.glyph,undefined,false,true)});
const groups={'A–Z':[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'],Polish:polishChars,Latin:accentChars.filter(c=>!polishChars.includes(c)),Marks:[...new Set([...punctuationInventory,...chars].filter(c=>!/[A-Z0-9]/.test(c)&&!accentChars.includes(c)&&!/[⓪①-⑳Ⓚ→➳⋮✕←-↙]/u.test(c)))],Stamps:[...'✕Ⓚ⋮←↑→↓↔↖↗↘↙➳⓪①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳','[20]','[20-37]','O/S']};
const inventory=Object.values(groups).flat();
const glyphNotes={L:'The beam has flared tips. The digital L has flat terminals.',X:'The narrower X has four angled ends. Compare the broad cross on the 1936 rail.', '✕':'The broad crossed mark from the rail.', '[20]':'Single number frame.',A:'Wide stance, flat crown, low crossbar.',U:'A straight base joins two rounded turns.',K:'Angled ends meet the cap line and baseline.',G:'Open bowl and short inward bar.',M:'Upright stems and a lowered centre.',W:'Original compact form. Try wider constructions.',Y:'A compact fork by default, with a wider alternative.',P:'Closed bowl or open centre.',N:'Flush terminals or projecting verticals.', '➳':'The fletched arrow found on the 1937 rail.', '[20-37]':'Numbers inside a divided frame.', '8':'A smaller upper bowl balances the larger lower bowl.'};
let selectedGlyph=0,glyphAlt=defaults[0];
function showGlyph(i,a){selectedGlyph=(i+inventory.length)%inventory.length;let c=inventory[selectedGlyph],k=special.indexOf(c);const forms=c==='.'?['Round','Square']:names[k];glyphAlt=a??(c==='.'?0:defaults[k]??1);$('glyph-large').innerHTML=glyphSVG(c,glyphAlt,true);$('glyph-label').textContent=c+' / '+(forms?.[glyphAlt]||'Regular');const src=$('glyph-source'),ref=c==='A'||c==='L'?'.beam-photo':['X','✕'].includes(c)?'.p2':['[20]','[20-37]','→','➳'].includes(c)?'.p4':null;
 src.hidden=!ref;if(ref){let original=document.querySelector(ref+'[data-photo]');src.dataset.photo=original.dataset.photo;src.dataset.caption=original.dataset.caption;src.querySelector('img').src=original.dataset.photo;src.querySelector('img').alt=original.querySelector('img').alt}
 $('glyph-note').textContent=glyphNotes[c]||'Drawn from the same constant-width geometry.';
 const group=Object.keys(groups).find(n=>groups[n].includes(c));
 qa('#groups button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===group));
 qa('[data-glyph-index]').forEach(b=>{b.hidden=!groups[group].includes(b.getAttribute('aria-label'));let yes=+b.dataset.glyphIndex===selectedGlyph;b.classList.toggle('selected',yes);b.setAttribute('aria-pressed',yes)});
 $('glyph-alts').replaceChildren();(forms||[]).forEach((name,j)=>{let b=document.createElement('button');b.textContent=name;b.classList.toggle('selected',j===glyphAlt);b.setAttribute('aria-pressed',j===glyphAlt);b.onclick=()=>showGlyph(selectedGlyph,j);$('glyph-alts').append(b)})
}
for(const [name,list] of Object.entries(groups)){
 let btn=document.createElement('button');btn.textContent=name;btn.onclick=()=>{showGlyph(inventory.indexOf(list[0]));q('.glyph-scroll').scrollTop=0};$('groups').append(btn)
}
inventory.forEach((c,i)=>{let b=document.createElement('button');b.dataset.glyphIndex=i;b.setAttribute('aria-label',c);b.innerHTML=glyphSVG(c);b.onclick=()=>showGlyph(i);(groups.Stamps.includes(c)?$('symbol-grid'):$('glyph-grid')).append(b)});
$('glyph-prev').onclick=()=>moveGlyph(-1);$('glyph-next').onclick=()=>moveGlyph(1);
function moveGlyph(d){showGlyph(selectedGlyph+d);const el=q('[data-glyph-index].selected'),box=q('.glyph-scroll'),a=el.getBoundingClientRect(),b=box.getBoundingClientRect();if(a.bottom>b.bottom)box.scrollTop+=a.bottom-b.bottom;if(a.top<b.top)box.scrollTop+=a.top-b.top}
showGlyph(0);

// Direct editing surface. A native textarea supplies text input, selection, clipboard and undo;
// its visual representation is the same vector drawing used in the specimens and exports.
const input=$('edit-text'),canvas=$('canvas'),editorSVG=$('editor-svg'),windowEl=$('canvas-window');
let editor={...defaultOpts,weight:10,space:12,gap:35,size:Math.min(112,Math.round(innerWidth*.084)),choices:[...defaults],mono:false,liga:true,kern:true,tiers:false,align:0,inverted:false};
let layout=null,focused=false,dragging=false,anchor=0,raf=0,composing=false;
const prim=[['size','Size',24,240,1,' px'],['wght','Weight',100,1000,5,''],['width','Width',75,125,1,'%'],['space','Tracking',0,52,1,'']];
const extras=[['gap','Line gap',12,100,1,'%'],...defs.filter(d=>['bowl','flat','bar','fork','mid','node','wear','drift'].includes(d[0])).map(([k,n,l,h,d,step])=>[k,n,l,h,step||1,'%'])];
function valueOf(k){return k==='wght'?Math.round(editor.weight<=10?editor.weight*40:editor.weight<=15?400+(editor.weight-10)*80:800+(editor.weight-15)*25):editor[k]}
function addControls(rows,where){rows.forEach(([k,n,l,h,step,suffix])=>{let wrap=document.createElement('div');wrap.className='edit-slider';wrap.innerHTML='<label for="e-'+k+'">'+n+' <output id="e-val-'+k+'"></output></label><input class="ticks" id="e-'+k+'" type="range" min="'+l+'" max="'+h+'" step="'+step+'">';where.append(wrap);$('e-'+k).oninput=e=>{let v=+e.target.value;if(k==='wght')editor.weight=strokeValue(v);else editor[k]=v;figures($('e-val-'+k),v+suffix);renderEditor(false)};$('e-'+k).ondblclick=()=>{if(k==='size')editor.size=Math.min(112,Math.round(innerWidth*.084));else if(k==='wght')editor.weight=10;else editor[k]=defaultOpts[k];updateSidebar();renderEditor(false)}})}
addControls(prim,$('primary-controls'));addControls(extras,$('extra-controls'));
qa('#form-group button').forEach((btn,i)=>btn.onclick=()=>{editor.choices=[...variantSets[i]];updateSidebar();renderEditor(false)});
special.split('').forEach((c,i)=>{
 let row=document.createElement('div');row.className='segments';row.setAttribute('role','group');row.setAttribute('aria-label',c+' alternates');
 names[i].forEach((name,j)=>{
  let b=document.createElement('button');b.title=c+' / '+name;b.setAttribute('aria-label',b.title);
  b.innerHTML=glyphSVG(c,j);b.onclick=()=>{editor.choices[i]=j;updateSidebar();renderEditor(false)};row.append(b)
 });$('editor-alt-controls').append(row)
});
qa('#period-set button').forEach((b,i)=>b.onclick=()=>{editor.squareDot=!!i;updateSidebar();renderEditor(false)});
function updateSidebar(){
 qa('#period-set button').forEach((b,i)=>b.setAttribute('aria-pressed',!!i===!!editor.squareDot));
 [...prim,...extras].forEach(([k,n,l,h,step,suffix])=>{$('e-'+k).value=valueOf(k);figures($('e-val-'+k),valueOf(k)+suffix)});
 $('ligatures').disabled=$('kerning').disabled=editor.mono;
 $('ligatures').checked=!editor.mono&&editor.liga;$('monospace').checked=editor.mono;$('kerning').checked=!editor.mono&&editor.kern;$('light-codes').checked=editor.tiers;
 let idx=variantSets.findIndex(set=>set.every((a,i)=>editor.choices[i]===a));
 qa('#form-group button').forEach((b,i)=>b.setAttribute('aria-pressed',i===idx));
 qa('#editor-alt-controls .segments').forEach((row,i)=>qa('button',row).forEach((b,j)=>b.setAttribute('aria-pressed',editor.choices[i]===j)));
 q('.editor').classList.toggle('negative',editor.inverted);
 qa('[data-align]').forEach(b=>b.classList.toggle('selected',+b.dataset.align===editor.align));
 $('invert').setAttribute('aria-pressed',editor.inverted);canvas.classList.toggle('inverted',editor.inverted)
}
function editorTokens(line,offset){return tokenList(line,editor.liga&&!editor.mono,offset)}
function wrapEditor(str,maxUnits,features){
 const tooWide=(list,t)=>features.mono?(list.length+1)*features.pitch>maxUnits:lineLayout([...list,t],editor,editor.choices,features).width>maxUnits;
 let out=[],off=0;
 for(let line of str.split('\n')){
  const tokens=editorTokens(line,off);
  if(!tokens.length){out.push({tokens:[],start:off,end:off});off+=line.length+1;continue}
  let current=[],lastBreak=-1;
  const push=(list)=>out.push({tokens:list,start:list[0]?.start??off,end:list.at(-1)?.end??off});
  for(let t of tokens){
   if(current.length&&tooWide(current,t)){
    if(lastBreak>=0){push(current.slice(0,lastBreak+1));current=current.slice(lastBreak+1)}else{push(current);current=[]}
    lastBreak=current.map(t=>t.c).lastIndexOf(' ');
    if(current.length&&tooWide(current,t)){push(current);current=[];lastBreak=-1}
   }
   current.push(t);if(t.c===' ')lastBreak=current.length-1;
  }
  push(current);off+=line.length+1;
 }
 return out;
}
function editorLayout(){
 const W=Math.max(120,canvas.clientWidth),pad=Math.max(18,Math.min(48,W*.045)),scale=editor.size/100,available=(W-pad*2)/scale,step=(100+editor.gap)*scale,head=editor.size*.34;
 const features=editor.mono?{...editor,pitch:monoPitch(editor,editor.choices)}:editor;
 let rows=wrapEditor(input.value,available,features),height=Math.max(windowEl.clientHeight,Math.ceil(pad*2+head+editor.size+Math.max(0,rows.length-1)*step+editor.size*.15));
 let marks=[],parts=[],positions=[];
 rows.forEach((row,i)=>{
  let l=lineLayout(row.tokens,editor,editor.choices,features),x=pad+Math.max(0,(available-l.width)*scale)*editor.align/2,y=pad+head+i*step;
  let carets=[];
  let add=(idx,cx)=>{carets.push({idx,x:cx,y,row:i});positions[idx]={idx,x:cx,y,row:i}};
  if(!l.entries.length)add(row.start,x);
  l.entries.forEach((e,j)=>{
   const start=x+e.startX*scale,end=x+(features.mono?e.endX:j===l.entries.length-1?e.x+e.g.w:l.entries[j+1].startX)*scale;
   for(let k=e.start;k<e.end;k++)add(k,start+(end-start)*(k-e.start)/(e.end-e.start));
   add(e.end,end);
   parts.push('<g transform="translate('+round(x)+' '+round(y)+') scale('+scale+')">'+pathMarkup(e)+'</g>');
   marks.push({start:e.start,end:e.end,x:start,endX:end,y,row:i});
  });
  row.carets=carets;row.y=y;row.x=x;row.endX=x+l.width*scale;
 });
 return {width:W,height,rows,marks,positions,parts,scale,pad};
}
function editorSelection(scroll=false){
 if(!layout)return;
 let a=input.selectionStart,b=input.selectionEnd;let sel=focused&&a!==b,selectParts=[];
 if(sel){for(let row of layout.rows){let left=Math.max(a,row.start),right=Math.min(b,row.end);if(right>left){const p=row.carets.find(c=>c.idx===left),r=row.carets.findLast(c=>c.idx===right);if(p&&r)selectParts.push('<rect x="'+round(p.x)+'" y="'+round(row.y-editor.size*.26)+'" width="'+Math.max(3,r.x-p.x)+'" height="'+round(editor.size*1.32)+'" fill="#e9512044"/>') }}}
 q('#selection-layer',editorSVG).innerHTML=selectParts.join('');
 let caret=layout.positions[input.selectionDirection==='backward'?a:b]||layout.positions[b]||layout.rows[0]?.carets[0];
 const c=q('#caret-layer',editorSVG);
 c.innerHTML=focused&&a===b&&caret?'<path class="editor-caret" d="M'+round(caret.x)+' '+round(caret.y-editor.size*.25)+'v'+round(editor.size*1.34)+'" stroke="#e95120" stroke-width="2" fill="none"/>':'';
 if(caret){input.style.left=Math.min(layout.width-3,Math.max(0,caret.x))+'px';input.style.top=Math.max(0,caret.y)+'px';
  if(scroll&&focused){if(caret.y+editor.size>windowEl.scrollTop+windowEl.clientHeight-12)windowEl.scrollTop=caret.y+editor.size-windowEl.clientHeight+24;else if(caret.y-editor.size*.34<windowEl.scrollTop+12)windowEl.scrollTop=Math.max(0,caret.y-editor.size*.34-24)}}
}
function renderEditor(scroll=false){
 if(cache.size>8000)cache.clear();
 layout=editorLayout();
 editorSVG.setAttribute('viewBox','0 0 '+layout.width+' '+layout.height);editorSVG.setAttribute('width',layout.width);editorSVG.setAttribute('height',layout.height);
 editorSVG.innerHTML='<g id="selection-layer"></g><g fill="currentColor" id="editor-ink">'+layout.parts.join('')+'</g><g id="caret-layer"></g>';
 canvas.style.minHeight=layout.height+'px';
 editorSelection(scroll);
 const count=input.value.length;$('editor-info').textContent=focused?count+' characters / Ctrl or Cmd + A to select all':'Click to edit / '+count+' characters';
}
function schedule(scroll=false){cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>renderEditor(scroll))}
input.addEventListener('input',()=>{$('editor-preset').value='custom';schedule(true)});input.addEventListener('focus',()=>{focused=true;editorSelection();$('editor-info').textContent=input.value.length+' characters / Ctrl or Cmd + A to select all'});input.addEventListener('blur',()=>{focused=false;editorSelection()});
document.addEventListener('selectionchange',()=>{if(document.activeElement===input)editorSelection()});input.addEventListener('select',()=>editorSelection());input.addEventListener('keyup',()=>editorSelection(true));
function caretAt(e){if(!layout)return 0;let rect=editorSVG.getBoundingClientRect(),x=(e.clientX-rect.left)*layout.width/rect.width,y=(e.clientY-rect.top)*layout.height/rect.height;
 let row=layout.rows.reduce((best,r)=>Math.abs(r.y+editor.size*.45-y)<Math.abs(best.y+editor.size*.45-y)?r:best,layout.rows[0]);
 return row.carets.reduce((best,c)=>Math.abs(c.x-x)<Math.abs(best.x-x)?c:best,row.carets[0]).idx
}
canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;if(e.pointerType==='touch'){return}e.preventDefault();let idx=caretAt(e);input.focus({preventScroll:true});anchor=e.shiftKey?input.selectionStart:idx;input.setSelectionRange(Math.min(anchor,idx),Math.max(anchor,idx),idx<anchor?'backward':'forward');dragging=true;canvas.setPointerCapture(e.pointerId);editorSelection()});
canvas.addEventListener('pointermove',e=>{if(!dragging)return;let idx=caretAt(e);input.setSelectionRange(Math.min(anchor,idx),Math.max(anchor,idx),idx<anchor?'backward':'forward');editorSelection()});
canvas.addEventListener('pointerup',()=>{dragging=false});canvas.addEventListener('pointercancel',()=>{dragging=false});
canvas.addEventListener('click',e=>{if(e.pointerType==='touch'){let idx=caretAt(e);input.focus({preventScroll:true});input.setSelectionRange(idx,idx);editorSelection()}});
canvas.addEventListener('dblclick',e=>{let i=caretAt(e),v=input.value,a=i,b=i;while(a>0&&!/\s/.test(v[a-1]))a--;while(b<v.length&&!/\s/.test(v[b]))b++;input.setSelectionRange(a,b);editorSelection()});
input.addEventListener('keydown',e=>{
 if(e.key==='Escape'){input.blur();return}if(e.ctrlKey||e.metaKey||e.altKey||!layout)return;
 if(['ArrowUp','ArrowDown','Home','End'].includes(e.key)){
  let idx=input.selectionDirection==='backward'?input.selectionStart:input.selectionEnd,p=layout.positions[idx];if(!p)return;
  let row=layout.rows[p.row],target;if(e.key==='Home')target=row.carets[0];else if(e.key==='End')target=row.carets.at(-1);else{
   let next=layout.rows[p.row+(e.key==='ArrowUp'?-1:1)];if(!next)return;target=next.carets.reduce((best,c)=>Math.abs(c.x-p.x)<Math.abs(best.x-p.x)?c:best,next.carets[0])
  }
  e.preventDefault();let a=e.shiftKey?(input.selectionDirection==='backward'?input.selectionEnd:input.selectionStart):target.idx;input.setSelectionRange(Math.min(a,target.idx),Math.max(a,target.idx),target.idx<a?'backward':'forward');editorSelection(true);
 }
});
function setText(v){input.value=v;input.setSelectionRange(v.length,v.length);renderEditor(false)}
$('editor-preset').onchange=e=>{if(e.target.value!=='custom')setText(e.target.value)};
for(let [id,key] of [['ligatures','liga'],['monospace','mono'],['kerning','kern'],['light-codes','tiers']])$(id).onchange=e=>{editor[key]=e.target.checked;if(key==='mono')updateSidebar();renderEditor(false)};

qa('[data-align]').forEach(b=>b.onclick=()=>{editor.align=+b.dataset.align;updateSidebar();renderEditor(false)});
$('reset-editor').onclick=()=>{editor={...defaultOpts,weight:10,space:12,gap:35,size:Math.min(112,Math.round(innerWidth*.084)),choices:[...defaults],mono:false,liga:true,kern:true,tiers:false,align:0,inverted:false};updateSidebar();renderEditor(false)};
$('invert').onclick=()=>{editor.inverted=!editor.inverted;updateSidebar()};
const stage=q('.editor');
function focusMode(on){
 stage.classList.toggle('expanded',on);
 document.documentElement.classList.toggle('editing',on);
 $('full-screen').textContent=on?'Exit screen':'Full screen';
 $('full-screen').setAttribute('aria-pressed',on);
 if(!on)$('playground').scrollIntoView({behavior:'instant',block:'start'});
 schedule()
}
$('full-screen').onclick=async()=>{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 if(stage.classList.contains('expanded')){focusMode(false);return}
 focusMode(true);
 if(document.fullscreenEnabled&&stage.requestFullscreen)try{await stage.requestFullscreen()}catch{}
};
document.addEventListener('fullscreenchange',()=>focusMode(!!document.fullscreenElement));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&stage.classList.contains('expanded')&&!document.fullscreenElement)focusMode(false)});
new ResizeObserver(()=>schedule()).observe(windowEl);
function downloadBlob(filename,blob){let url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)}
function exportMarkup(){const fg=editor.inverted?'#fff':'#181917',bg=editor.inverted?'#181917':'#fff';
 return '<svg xmlns="'+NS+'" width="'+layout.width+'" height="'+layout.height+'" viewBox="0 0 '+layout.width+' '+layout.height+'" color="'+fg+'"><rect width="100%" height="100%" fill="'+bg+'"/><g fill="'+fg+'">'+layout.parts.join('')+'</g></svg>'}
$('export-svg').onclick=()=>downloadBlob('Waltz-Works-specimen.svg',new Blob([exportMarkup()],{type:'image/svg+xml'}));
$('export-png').onclick=()=>{const img=new Image(),url=URL.createObjectURL(new Blob([exportMarkup()],{type:'image/svg+xml'}));img.onload=()=>{let cv=document.createElement('canvas'),mult=Math.min(3,5000/img.width,7000/img.height);cv.width=img.width*mult;cv.height=img.height*mult;cv.getContext('2d').drawImage(img,0,0,cv.width,cv.height);URL.revokeObjectURL(url);cv.toBlob(blob=>downloadBlob('Waltz-Works-specimen.png',blob))};img.src=url};
updateSidebar();renderEditor();

// The only saturated colors belong to the print studies.
// Scroll reveal is deliberately limited to large headline outlines.
if(!reduce&&'IntersectionObserver' in window){
 document.body.classList.add('has-motion');
 const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in-view');observer.unobserve(e.target)}}),{threshold:.12});
 qa('.reveal').forEach(el=>observer.observe(el));
}

{
 const series=[['balls','Balls|of steel'],['temper','I lost|my temper|at the hardening shop'],['shift','Night shift'],['coil','High strung'],['roll','Hot rolled|Cold hearted'],['nerve','Nerwy|ze|stali'],['weld','A spark|in the dark'],['pressure','Pressure'],['beam','Load bearing'],['scrap','Scrap|me|again'],['after','After dark'],['stress','Yield under pressure'],['waltz','We rolled steel|all night and|called it a waltz'],['room','Nothing good was ever made|at room temperature'],['metal','Heavy metal'],['mark','Waltz Works']];
 const view=$('steel-view'),image=view.querySelector('img'),file=view.querySelector('a');
 let active=0;
 function show(i){
   active=(i+series.length)%series.length;
   const [id,title]=series[active];
   image.src=file.href='posters/'+id+'.svg';image.alt=title.replaceAll('|',' ');file.download='Waltz-Works-'+id+'.svg';
   if(!view.open)view.showModal()
 }
 series.forEach(([id,title],i)=>{
   const item=document.createElement('article'),name=title.replaceAll('|',' ');
   item.innerHTML='<button class="print" aria-label="Enlarge '+name+'"><img loading="lazy" width="700" height="990" src="posters/'+id+'.svg" alt="'+name+'"></button><div class="poster-caption"><span>'+name+'</span><button>Try text</button></div>';
   item.firstChild.onclick=()=>show(i);
   item.querySelector('.poster-caption button').onclick=()=>{location.href='../studio.html?print='+id+'#advanced'};
   $('steel-grid').append(item)
 });
 $('next-print').onclick=()=>show(active+1);$('prev-print').onclick=()=>show(active-1);$('close-print').onclick=()=>view.close();
 view.onclick=e=>{if(e.target===view)view.close()};
 view.onkeydown=e=>{if(e.key==='ArrowRight')show(active+1);if(e.key==='ArrowLeft')show(active-1)};
}

// Equal marks across the native travel, with exact keyboard steps.
const rulerObserver=new ResizeObserver(entries=>{
 for(const {target:r,contentRect:{width}} of entries){
  if(width<15)continue;
  const travel=width-11,count=Math.max(1,Math.round(travel/9));
  const lines=Array.from({length:count+1},(_,i)=>'M'+(5.5+travel*i/count).toFixed(2)+' 4v30').join('');
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="38"><path stroke="#888982" stroke-width="1.4" d="'+lines+'"/></svg>';
  r.style.setProperty('--ruler','url("data:image/svg+xml,'+encodeURIComponent(svg)+'")')
 }
});
qa('.ticks').forEach(r=>rulerObserver.observe(r));
