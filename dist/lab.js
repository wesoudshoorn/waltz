'use strict';
(()=>{
const G=globalThis.WaltzGeometry, q=id=>document.getElementById(id), qa=(sel,el=document)=>Array.from(el.querySelectorAll(sel)), esc=s=>String(s).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x])), n=v=>Number.isFinite(v)?Math.round(v*100)/100:0;
if(!G){window.showWeightStudy();q('glyph-stage').innerHTML='<p class="missing-stage">The outline engine could not be loaded.</p>';return;}
const unique=a=>[...new Set(a)], weightSteps=[100,200,300,400,500,600,700,800,900,1000], auditWeightSteps=Array.from({length:10},(_,i)=>(i+1)*100), pChars=typeof polishChars!=='undefined'?polishChars:Array.from('ĄĆĘŁŃÓŚŹŻ'), aChars=typeof accentChars!=='undefined'?accentChars:Array.from('ÀÁÂÃÄÅÆÇČÐÈÉÊËÌÍÎÏŁÑÒÓÔÕÖØŒŚÙÚÛÜÝŸŽ'), punct=typeof punctuationInventory!=='undefined'?punctuationInventory:Array.from('.,:;?!()[]{}–—-+*/%&@#©®™€£$¥±×÷=<>„”‘’"…'), historic=['✕','Ⓚ','①','⑳','⋮','→','➳','[20]','[20-37]','O/S'];
const groups={'All':[], 'Latin':Array.from('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 'Polish':Array.from(pChars), 'European':unique(Array.from(aChars)).filter(c=>!Array.from(pChars).includes(c)), 'Numbers':Array.from('0123456789'), 'Symbols':unique([...Array.from(punct),...Array.from(G.chars||'').filter(c=>!/^[A-Z0-9]$/u.test(c)&&!aChars.includes(c)&&!pChars.includes(c))]).filter(c=>!historic.includes(c)), 'Marks':historic};
groups.All=unique(Object.entries(groups).filter(([k])=>k!=='All').flatMap(([,v])=>v));
const code=c=>Array.from(c).map(x=>'U+'+x.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ');
const variants=c=>G.names[G.special.indexOf(c.normalize('NFD')[0])]||[];
const get=(c,w=400,over={},alt=G.defaultAlt(c))=>{try{return G.get(c,G.settings(w,over),alt)}catch(err){return {w:50,path:'',contours:[],skeleton:[],profile:[],error:err.message}}};
function parse(d=''){
 const t=(d.match(/[a-z]|[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:e[-+]?\d+)?/ig)||[]);let i=0,cmd='',p=[0,0],s=[0,0],nodes=[],handles=[];
 const read=()=>Number(t[i++]),pt=()=>[read(),read()],add=(a,type)=>nodes.push({x:a[0],y:a[1],type});
 while(i<t.length){let start=i;
  if(/^[a-z]$/i.test(t[i]))cmd=t[i++];
  const c=cmd.toUpperCase(),rel=cmd!==c,abs=a=>rel?[a[0]+p[0],a[1]+p[1]]:a;
  if(c==='Z'){p=s.slice();cmd='';}
  else if(c==='M'||c==='L'||c==='T'){
   if(i+1>=t.length)break;let end=abs(pt());add(end,c==='M'?'move':'point');p=end;
   if(c==='M'){s=end.slice();cmd=rel?'l':'L'}
  }else if(c==='Q'&&i+3<t.length){let a=abs(pt()),b=abs(pt());handles.push({p:p.slice(),a,b});add(a,'control');add(b,'point');p=b}
  else if(c==='C'&&i+5<t.length){let a=abs(pt()),b=abs(pt()),end=abs(pt());handles.push({p:p.slice(),a,b:end,c:b});add(a,'control');add(b,'control');add(end,'point');p=end}
  else if(c==='S'&&i+3<t.length){let a=abs(pt()),b=abs(pt());handles.push({p:p.slice(),a,b});add(a,'control');add(b,'point');p=b}
  else if(c==='H'&&i<t.length){let v=read();p=[rel?p[0]+v:v,p[1]];add(p,'point')}
  else if(c==='V'&&i<t.length){let v=read();p=[p[0],rel?p[1]+v:v];add(p,'point')}
  else if(c==='A'&&i+6<t.length){i+=5;p=abs(pt());add(p,'point')}
  else if(i===start){i++;cmd=''}
  if(i===start)break;
 }
 return {nodes:nodes.filter(a=>Number.isFinite(a.x)&&Number.isFinite(a.y)),handles};
}
function bounds(g){let b=g.bounds;if(b&&[b.xMin,b.xMax,b.yMin,b.yMax].every(Number.isFinite)&&(b.xMax>b.xMin||b.yMax>b.yMin))return b;const p=parse(g.path).nodes;return p.length?{xMin:Math.min(...p.map(a=>a.x)),xMax:Math.max(...p.map(a=>a.x)),yMin:Math.min(...p.map(a=>a.y)),yMax:Math.max(...p.map(a=>a.y))}:{xMin:0,yMin:0,xMax:g.w||0,yMax:100}}
function mini(c,w=400,g=get(c,w),options={}){
 if(!g.path)return '<span class="missing" aria-hidden="true">—</span>';
 let b=bounds(g),y0=Math.min(-32,b.yMin-3),y1=Math.max(132,b.yMax+4),x0=Math.min(-4,b.xMin-3),x1=Math.max(g.w+4,b.xMax+3), minW=options.fixed?160:0, actual=x1-x0;
 if(actual<minW){x0-=(minW-actual)/2;x1+=(minW-actual)/2;}
 return '<svg viewBox="'+[x0,y0,x1-x0,y1-y0].map(n).join(' ')+'" aria-hidden="true" preserveAspectRatio="xMidYMid meet"><path d="'+esc(g.path)+'" fill="currentColor" fill-rule="evenodd"/></svg>'
}
function exportFile(name,mime,content){const blob=new Blob([content],{type:mime}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1500)}
function exportSVG(name,svg){let clone=svg.cloneNode(true);clone.setAttribute('xmlns','http://www.w3.org/2000/svg');clone.style.color='#171817';for(const p of clone.querySelectorAll('[fill="currentColor"]'))p.setAttribute('fill','#171817');exportFile(name,'image/svg+xml',new XMLSerializer().serializeToString(clone))}
const svgWrap=(view,content,extra='')=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+view.map(n).join(' ')+'" '+extra+'>'+content+'</svg>';
function textTokens(text,liga){const re=liga?/\[\d+(?:-\d+)?\]|O\/S|[\s\S]/gu:/[\s\S]/gu;return Array.from(text.toUpperCase().matchAll(re),m=>m[0]);}
function layout(text,o,{kern=true,track=12,space=34,custom={},liga=true,minGap=null}={}){
 let x=0,prev=null,prevc='',missing=[],parts=[],entries=[], y0=0,y1=100,maxx=0,minx=0;
 for(const c of textTokens(text,liga)){if(c===' '||c==='\t'){x+=space;prev=null;prevc='';continue}
  let g;try{g=G.get(c,o,G.defaultAlt(c))}catch(err){g={w:50,path:''}}
  if(!g?.path){missing.push(c);x+=45+track;prev=null;prevc='';continue}
  let k=prev&&kern?G.pair(prev,g,{...o,space:track})*.65:0;
  let manual=prev&&kern?(custom[prevc+c]||0):0;
  let delta=manual-k;
  if(prev&&minGap!==null){const clear=prev.profile?.length&&g.profile?.length?Math.min(...prev.profile.map((p,i)=>p[1]+(g.profile[Math.min(g.profile.length-1,i)]?.[0]||0))):prev.w-bounds(prev).xMax+bounds(g).xMin;delta=Math.max(delta,minGap-track-clear)}
  if(prev)x+=delta;
  let b=bounds(g);
  parts.push({x,c,g});entries.push({c,x,w:g.w,kern:-delta});
  minx=Math.min(minx,x+b.xMin);maxx=Math.max(maxx,x+b.xMax);
  y0=Math.min(y0,b.yMin);y1=Math.max(y1,b.yMax);
  x+=g.w+track;prev=g;prevc=c;
 }
 return {width:Math.max(1,x-track,maxx),parts,entries,y0,y1,minx,missing};
}
function drawLayout(l,metrics=false,ink='currentColor'){
 return l.parts.map(({x,c,g})=>'<g transform="translate('+n(x)+' 0)"><path d="'+esc(g.path)+'" fill="'+ink+'" fill-rule="evenodd"/>'+(metrics?'<rect x="0" y="-35" width="'+n(g.w)+'" height="165" fill="none" stroke="#eb521f" stroke-width=".5" stroke-dasharray="2 2"/>':'')+'</g>').join('');
}
let tab='weights';
function setTab(s){if(!['weights','inspector','proof','wordmark','audit','advanced'].includes(s))s='weights';tab=s;qa('.workspace').forEach(el=>el.hidden=el.id!==s);qa('.studio-tools [data-tab]').forEach(b=>{if(b.dataset.tab===s)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});if(s==='weights')window.showWeightStudy();if(s==='proof')renderProof();if(s==='wordmark')renderWordmark();if(s==='audit'&&!auditStarted)runAudit();if(s==='inspector')renderGlyph();if(s==='advanced')window.renderWaltzAdvanced?.();}
qa('.studio-tools [data-tab]').forEach(b=>b.addEventListener('click',()=>{history.replaceState(null,'','#'+b.dataset.tab);setTab(b.dataset.tab);document.querySelector('.studio-tools').scrollIntoView({block:'start',behavior:'instant'})}));
window.addEventListener('hashchange',()=>setTab(location.hash.slice(1)));
const s={c:'A',group:'Latin',alt:G.defaultAlt('A'),selected:-1};
let gridChars=[];
const layer=x=>q('layer-'+x).checked;
let current=null;
function selectGlyph(c,w){if(!c)return;s.c=c;s.alt=G.defaultAlt(c);s.selected=-1;if(w)q('weight').value=w;renderVariant();qa('#glyph-grid button').forEach(b=>b.classList.toggle('selected',b.dataset.glyph===s.c));renderGlyph();renderWeightStrip();}
function renderVariant(){let v=variants(s.c);q('variant-control').hidden=!v.length;q('variant').innerHTML=v.map((name,i)=>'<option value="'+i+'"'+(i===s.alt?' selected':'')+'>'+esc(name)+'</option>').join('')}
function drawFilters(id,active,handler){const el=q(id);el.innerHTML=Object.entries(groups).map(([k,v])=>'<button data-group="'+k+'" class="'+(k===active?'selected':'')+'" aria-pressed="'+(k===active)+'">'+k+'</button>').join('');qa('button',el).forEach(b=>b.addEventListener('click',()=>handler(b.dataset.group)))}
function renderInventory(){
 let text=q('glyph-search').value.trim().toUpperCase();gridChars=groups[text?'All':s.group].filter(c=>!text||c.toUpperCase().includes(text)||code(c).includes(text)||c.normalize('NFD')[0]===text);
 const el=q('glyph-grid');el.innerHTML=window.studioPage('glyph-grid',gridChars,renderInventory).map(c=>'<button type="button" title="'+esc(c+' · '+code(c))+'" aria-label="'+esc(c+' '+code(c))+'" class="'+(s.c===c?'selected':'')+'" data-glyph="'+esc(c)+'">'+mini(c,400,get(c,400),{fixed:true})+'</button>').join('');
 q('glyph-count').textContent=gridChars.length+'/'+groups.All.length;qa('button',el).forEach(b=>b.addEventListener('click',()=>selectGlyph(b.dataset.glyph)));
 drawFilters('glyph-filters',s.group,k=>{s.group=k;q('glyph-grid').dataset.from=0;q('glyph-search').value='';renderInventory()});
}
function moveGlyph(delta){let a=gridChars.length?gridChars:groups.All,i=a.indexOf(s.c);let target=(i+delta+a.length)%a.length;const offset=Math.floor(target/24)*24;if(+q('glyph-grid').dataset.from!==offset){q('glyph-grid').dataset.from=offset;renderInventory()}selectGlyph(a[target]);}
function glyphOverrides(){return {width:+q('width').value,join:+q('corner').value,outer:+q('corner').value*.47,ends:+q('ends').value}}
function glyphOptions(){return G.settings(+q('weight').value,glyphOverrides())}
function renderGlyph(){
 const g=(()=>{try{return G.get(s.c,glyphOptions(),s.alt)}catch(err){return {w:50,path:'',error:err.message}}})(),b=bounds(g),p=parse(g.path),stage=q('glyph-stage'),weight=+q('weight').value;current={g,p,b};
 window.paintRanges?.(q('inspector'));q('weight-value').value=weight;q('width-value').value=q('width').value+'%';q('corner-value').value=q('corner').value+'%';q('ends-value').value=q('ends').value+'%';
 q('glyph-title').textContent=s.c+' · '+code(s.c);q('glyph-mode').textContent='WEIGHT '+weight+' · '+(variants(s.c)[s.alt]||'DEFAULT');
 stage.classList.toggle('dark',layer('dark'));
 if(!g.path){stage.innerHTML='<p class="missing-stage">This glyph does not yet have an outline.</p>';q('metrics').innerHTML='';return;}
 const xmin=Math.min(-25,b.xMin-15),xmax=Math.max(g.w+25,b.xMax+15),ymin=Math.min(-42,b.yMin-13),ymax=Math.max(132,b.yMax+14);
 // Give narrow glyphs a full, fixed-height construction grid.
 let center=(xmin+xmax)/2,span=Math.max(155,xmax-xmin),left=center-span/2,right=center+span/2,grid='';
 for(let x=Math.ceil(left/10)*10;x<right;x+=10)grid+='<path d="M'+x+' '+ymin+'V'+ymax+'" stroke="var(--canvas-grid)" stroke-width=".24"/>';
 for(let y=Math.ceil(ymin/10)*10;y<ymax;y+=10)grid+='<path d="M'+left+' '+y+'H'+right+'" stroke="var(--canvas-grid)" stroke-width=".24"/>';
 let guide='';
 if(layer('metrics')){
  const metric=(y,label)=>'<path d="M'+left+' '+y+'H'+right+'" stroke="var(--canvas-guide)" stroke-width=".5" stroke-dasharray="2 2"/><text x="'+(left+2)+'" y="'+(y-1.6)+'" fill="var(--canvas-guide)" font-family="var(--face)" font-size="3.3">'+label+'</text>';
  guide+=metric(0,'CAP HEIGHT')+metric(100,'BASELINE')+metric(50,'MIDLINE');
  guide+='<path d="M0 '+(ymin+5)+'V'+(ymax-5)+' M'+g.w+' '+(ymin+5)+'V'+(ymax-5)+'" stroke="#eb521f" stroke-width=".55" stroke-dasharray="2 2"/><path d="M0 123H'+g.w+' M0 121V125 M'+g.w+' 121V125" stroke="#eb521f" stroke-width=".55" /><text x="'+n(g.w/2)+'" y="128" fill="#eb521f" text-anchor="middle" font-family="var(--face)" font-size="3.5">WIDTH '+n(g.w)+'</text>';
 }
 let path='<path d="'+esc(g.path)+'" fill="'+(layer('fill')?'var(--canvas-ink)':'none')+'" fill-rule="evenodd" '+(layer('outline')?'stroke="var(--canvas-ink)" stroke-width=".48"':'')+' opacity="'+(layer('fill')&&(layer('skeleton')||layer('nodes'))?'.22':'1')+'"/>';
 if(layer('outline'))path+='<path d="'+esc(g.path)+'" fill="none" stroke="var(--canvas-ink)" stroke-width=".48"/>';
 let skeleton='',raw='',handles='',nodes='';
 if(layer('skeleton'))for(let item of g.skeleton||[]){let a=item.points||[];if(!a.length)continue;let d='M'+a.map(p=>p.join(' ')).join(' L')+(item.closed?' Z':'');skeleton+='<path d="'+d+'" fill="none" stroke="#ed5620" stroke-width=".5" stroke-dasharray="1.8 1.1"/>';for(let pt of a)skeleton+='<circle cx="'+pt[0]+'" cy="'+pt[1]+'" r=".75" fill="#ed5620"/>';}
 if(layer('raw'))for(let contour of g.contours||[])if(contour.length)raw+='<polygon points="'+contour.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="#508ab1" stroke-width=".4" stroke-dasharray="2 1"/>';
 if(layer('handles'))for(let h of p.handles){let target=h.c??h.b;handles+='<path d="M'+h.p.join(' ')+' L'+h.a.join(' ')+' M'+target.join(' ')+' L'+(h.c?h.b:h.a).join(' ')+'" fill="none" stroke="#ed5620" opacity=".7" stroke-width=".33"/>';}
 if(layer('nodes'))p.nodes.forEach((a,i)=>{const control=a.type==='control';nodes+=control?'<circle class="node" data-node="'+i+'" cx="'+a.x+'" cy="'+a.y+'" r=".8" fill="var(--canvas-ink)" stroke="var(--canvas-ink)" stroke-width=".35" tabindex="0" aria-label="Control '+n(a.x)+', '+n(a.y)+'"/>':'<rect class="node" data-node="'+i+'" x="'+(a.x-.9)+'" y="'+(a.y-.9)+'" width="1.8" height="1.8" fill="white" stroke="#ed5620" stroke-width=".45" tabindex="0" aria-label="Node '+n(a.x)+', '+n(a.y)+'"/>';});
 stage.innerHTML=svgWrap([left,ymin,span,ymax-ymin],grid+guide+path+raw+skeleton+handles+nodes,'role="img" aria-label="'+esc(s.c+' outline at weight '+weight)+'"');
 qa('.node',stage).forEach(el=>{let select=()=>{qa('.node',stage).forEach(a=>a.classList.remove('selected'));el.classList.add('selected');s.selected=+el.dataset.node;let a=p.nodes[s.selected];q('node-readout').textContent=(a.type==='control'?'Control':'On-curve')+' '+(s.selected+1)+' · X '+n(a.x)+' / Y '+n(a.y)};el.onclick=select;el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select()}}});
 q('node-readout').textContent=(g.skeleton?.length?'':'No centerline for this construction · ')+p.nodes.length+' curve points · '+(g.contours?.length||p.nodes.filter(x=>x.type==='move').length)+' contours';
 const mm=[['Body width',n(g.w)],['Stroke',n(g.stroke||G.effectiveStroke(glyphOptions()))],['Ink bounds',n(b.xMax-b.xMin)+' × '+n(b.yMax-b.yMin)],['L/R bearings',n(b.xMin)+' / '+n(g.w-b.xMax)]];
 q('metrics').innerHTML=mm.map(([label,val])=>'<div class="metric"><small>'+label+'</small><strong>'+val+'</strong></div>').join('');
 renderWeightStrip();
}
function renderWeightStrip(){const active=+q('weight').value;q('glyph-weight-strip').innerHTML=weightSteps.map(w=>'<button data-weight="'+w+'" title="Set weight '+w+'" class="'+(w===active?'selected':'')+'">'+mini(s.c,w,get(s.c,w,glyphOverrides(),s.alt),{fixed:true})+'<span>'+w+'</span></button>').join('');qa('#glyph-weight-strip button').forEach(b=>b.onclick=()=>{q('weight').value=b.dataset.weight;renderGlyph();q('glyph-stage').scrollIntoView({block:'center'})});}
['weight','width','corner','ends'].forEach(id=>q(id).addEventListener('input',renderGlyph));
['fill','outline','skeleton','nodes','handles','metrics','raw','dark'].forEach(id=>q('layer-'+id).addEventListener('change',renderGlyph));
q('variant').onchange=()=>{s.alt=+q('variant').value;renderGlyph()};q('glyph-search').oninput=()=>{q('glyph-grid').dataset.from=0;renderInventory()};q('glyph-prev').onclick=()=>moveGlyph(-1);q('glyph-next').onclick=()=>moveGlyph(1);
q('reset-inspector').onclick=()=>{q('weight').value=400;q('width').value=100;q('corner').value=30;q('ends').value=12;['fill','outline','skeleton','nodes','handles','metrics'].forEach(x=>q('layer-'+x).checked=true);['raw','dark'].forEach(x=>q('layer-'+x).checked=false);s.alt=G.defaultAlt(s.c);renderVariant();renderGlyph()};
q('copy-path').onclick=async()=>{try{await navigator.clipboard.writeText(current?.g.path||'');q('node-readout').textContent='Copied actual SVG outline.'}catch(e){q('node-readout').textContent='Clipboard unavailable; use SVG export.'}};
q('download-svg').onclick=()=>{if(!current?.g.path)return;let g=current.g,b=current.b,view=[b.xMin-2,b.yMin-2,b.xMax-b.xMin+4,b.yMax-b.yMin+4];exportFile('WaltzWorks-'+s.c.replace(/[^\p{L}\p{N}]/gu,'_')+'-'+q('weight').value+'.svg','image/svg+xml',svgWrap(view,'<path d="'+esc(g.path)+'" fill="#171817" fill-rule="evenodd"/>'))};
const proofPresets=[['Polish','ZAŻÓŁĆ GĘŚLĄ JAŹŃ.\nBUDUJEMY NOWĄ HUTĘ\nPOCZTA POLSKA\nGÓRNY ŚLĄSK'],['Rail mark','P.K.P. [20-37] 1937. S.\nHUTA KRÓLEWSKA ➳\nKÖNIGSHÜTTE O/S 1900'],['Latin','THE QUICK BROWN FOX\nJUMPS OVER THE LAZY DOG.'],['European','ÄÖÜ ĄĆĘŁŃÓŚŹŻ\nÆŒ ØÐÞ ÑÇ ŠŽ\nÀÁÂÃÅ ÈÉÊË ÌÍÎÏ'],['Punctuation','(WALTZ) [WORK] {1936}\n„KONSTRUKCJA!” — ZNAK?\n€100 + 50% = ¥200'],['Spacing','WA AL LT TZ WO OR RK\nAV VA AT TA AY YA\nĄĆ ĘŁ ŹŻ ĆŹ ÓŚ\n0123456789']];
q('proof-presets').innerHTML=proofPresets.map(([k,t],i)=>'<button data-preset="'+i+'">'+k+'</button>').join('');
qa('#proof-presets button').forEach(b=>b.onclick=()=>{q('proof-text').value=proofPresets[+b.dataset.preset][1];renderProof()});
function renderProof(){
 const w=+q('proof-weight').value,sz=+q('proof-size').value,scale=sz/100,track=+q('proof-track').value,leading=+q('proof-line').value,kern=q('proof-kern').checked,liga=q('proof-liga').checked,metric=q('proof-metrics').checked;
 window.paintRanges?.(q('proof'));q('proof-weight-value').value=w;q('proof-size-value').value=sz+' px';q('proof-track-value').value=track;q('proof-line-value').value=leading+'%';q('proof-status').textContent='WEIGHT '+w+' · '+sz+' PX EXPORT';
 const text=q('proof-text').value.normalize('NFC'),o=G.settings(w),lines=text.split('\n').slice(0,60).map(t=>layout(t,o,{track,kern,liga,space:32})),firstPad=Math.max(36,...lines.map(l=>-l.y0+3)),high=Math.max(135,...lines.map(l=>l.y1+8)),linegap=Math.max(leading,firstPad+high-12),xpad=10;let widest=Math.max(1,...lines.map(l=>l.width-l.minx))+xpad*2, height=firstPad+(lines.length-1)*linegap+high;
 const colors=q('proof-dark').checked;const stage=q('proof-stage');stage.classList.toggle('dark',colors);let ink=colors?'#f4f4ef':'#171817';
 stage.innerHTML=svgWrap([0,0,widest,height],lines.map((l,i)=>'<g transform="translate('+(xpad-l.minx)+' '+(firstPad+linegap*i)+')">'+drawLayout(l,metric,ink)+'</g>').join(''),'width="'+n(widest*scale)+'" height="'+n(height*scale)+'" role="img" aria-label="Live outline proof"');
 const missing=unique(lines.flatMap(l=>l.missing));q('proof-missing').textContent=missing.length?'Missing outlines: '+missing.join(' '):'All typed glyphs have outlines.';q('proof-missing').classList.toggle('missing',!!missing.length);
 let pairs=q('pair-text').value.toUpperCase().normalize('NFC').split(/\s+/).filter(Boolean).slice(0,28).map(t=>{
   let on=layout(t,o,{track,kern:true,liga:false,space:30});return '<div class="pair-card">'+svgWrap([Math.min(-3,on.minx),Math.min(-35,on.y0-2),on.width-Math.min(-3,on.minx)+3,Math.max(135,on.y1)-Math.min(-35,on.y0-2)],drawLayout(on,true))+'<small><span>'+esc(t)+'</span><span>'+n(on.entries.slice(1).reduce((v,e)=>v-e.kern,0))+'</span></small></div>';
 });q('pair-grid').innerHTML=pairs.join('');
 if(q('font-proof-details').open)renderFontProof();
} 
// Load the archived four-axis font once, only for the two explicit comparisons.
// The site interface and the interactive vector drawings never need this file.
let archiveLoad;
const revisions=new WeakMap();
window.studioArchiveProof=async function(node,text,paint){
 const rev=(revisions.get(node)||0)+1;
 revisions.set(node,rev);
 try{
  if(!archiveLoad){
   const url=q('archive-v071').href;
   const font=new FontFace('WaltzArchive','url("'+url+'")',{weight:'100 1000'});
   archiveLoad=font.load().then(loaded=>document.fonts.add(loaded));
  }
  if(!node.textContent) node.textContent='Loading the v0.71 prototype…';
  await archiveLoad;
  if(revisions.get(node)!==rev)return;
  node.style.fontFamily='WaltzArchive';
  paint();
  node.textContent=text;
 }catch{
  archiveLoad=null;
  if(revisions.get(node)===rev)node.textContent='The archived font could not load. Close and reopen to retry.';
 }
};
function renderFontProof(){
 const w=+q('proof-weight').value,sz=+q('proof-size').value,node=q('font-proof');
 window.studioArchiveProof(node,q('proof-text').value.normalize('NFC'),()=>{
  node.style.fontSize=sz+'px';
  node.style.fontWeight=w;
  node.style.fontVariationSettings='"wght" '+w;
  node.style.letterSpacing=(+q('proof-track').value*sz/100)+'px';
  node.style.lineHeight=(+q('proof-line').value/100);
  node.style.fontKerning=q('proof-kern').checked?'normal':'none';
  node.style.fontVariantLigatures=q('proof-liga').checked?'common-ligatures contextual':'none';
 });
}
['proof-text','proof-weight','proof-size','proof-track','proof-line','pair-text'].forEach(id=>q(id).addEventListener('input',renderProof));['proof-kern','proof-liga','proof-metrics','proof-dark'].forEach(id=>q(id).onchange=renderProof);
q('reset-proof').onclick=()=>{q('proof-text').value=proofPresets[0][1];q('proof-weight').value=400;q('proof-size').value=72;q('proof-track').value=12;q('proof-line').value=145;q('proof-kern').checked=q('proof-liga').checked=true;q('proof-metrics').checked=q('proof-dark').checked=false;renderProof()};
q('font-proof-details').addEventListener('toggle',()=>{if(q('font-proof-details').open)renderFontProof()});
q('proof-download').onclick=()=>{let svg=q('proof-stage').querySelector('svg');if(svg)exportSVG('WaltzWorks-proof.svg',svg)};
const defaults={'WA':-2.2,'AL':-1,'LT':-1.8,'TZ':-.6,'WO':-1.2,'OR':0,'RK':1.3},custom={...defaults};
function renderPairControls(){q('wordmark-pairs').innerHTML=Object.entries(custom).map(([p,v])=>'<div class="control slider"><label for="pair-'+p+'">'+p+' <output id="pv-'+p+'">'+(v>0?'+':'')+v+'</output></label><input id="pair-'+p+'" data-pair="'+p+'" type="range" min="-12" max="12" step=".1" value="'+v+'"></div>').join('');qa('#wordmark-pairs input').forEach(el=>el.oninput=()=>{custom[el.dataset.pair]=+el.value;q('pv-'+el.dataset.pair).value=(+el.value>0?'+':'')+el.value;renderWordmark()})}
function renderWordmark(){
 let selected=+q('wordmark-weight').value,track=+q('wordmark-track').value,space=+q('wordmark-space').value,kern=q('wordmark-kern').checked,dark=q('wordmark-dark').checked, opts={track,space,kern,custom,minGap:4.5};
 window.paintRanges?.(q('wordmark'));q('wordmark-weight-value').value=selected;q('wordmark-track-value').value=track;q('wordmark-space-value').value=space;q('wordmark-mode').textContent=kern?'OPTICAL KERNING':'TRACKING ONLY';
 const ws=unique([700,800,900,1000,selected]).sort((a,b)=>a-b),layouts=ws.map(w=>({w,l:layout('WALTZ WORKS',G.settings(w),opts)})),maxwidth=Math.max(...layouts.map(({l})=>l.width-l.minx)),style=dark?'#fafaf5':'#171817';
 q('wordmark-list').classList.toggle('dark',dark);q('wordmark-list').innerHTML=layouts.map(({w,l})=>'<div class="wordmark-row '+(w===selected?'selected':'')+'"><div class="wordmark-meta"><button data-w="'+w+'" class="'+(w===selected?'active':'')+'">'+w+'</button><span>'+n(l.width)+' units</span></div>'+svgWrap([0,-4,maxwidth+2,110],'<g transform="translate('+n(-l.minx)+' 0)">'+drawLayout(l,false,style)+'</g>','preserveAspectRatio="xMinYMid meet" aria-label="WALTZ WORKS weight '+w+'"')+'</div>').join('');
 qa('#wordmark-list button').forEach(b=>b.onclick=()=>{q('wordmark-weight').value=b.dataset.w;renderWordmark()});
 const o=G.settings(selected),a=layout('WW',o,{track:5,kern:false}),b=layout('WALTZ',o,{track:8,kern:true,custom}),c=layout('WORK',o,{track:8,kern:true,custom}),d=layout('W',o,{track:8});
 const shape=(l,width,cx,y,ink='#171817')=>{let sc=width/l.width;return '<g transform="translate('+n(cx-width/2)+' '+y+') scale('+n(sc)+')">'+drawLayout(l,false,ink)+'</g>'};
 q('monograms').innerHTML=[
   ['Circular mill mark',svgWrap([0,0,160,160],'<circle cx="80" cy="80" r="69" fill="none" stroke="#171817" stroke-width="4"/>'+shape(a,113,80,80-113/a.width*50))],
   ['Stacked maker mark',svgWrap([0,0,160,160],'<rect x="14" y="14" width="132" height="132" fill="#171817"/>'+shape(b,107,80,44,'#f7f7f3')+shape(c,107,80,92,'#f7f7f3'))],
   ['Tool signature',svgWrap([0,0,160,160],'<path d="M80 8L152 80L80 152L8 80Z" fill="none" stroke="#171817" stroke-width="4"/>'+shape(d,76,80,80-76/d.width*50))]
 ].map(([k,svg])=>'<div>'+svg+'<small>'+k+'</small></div>').join('');
}
['wordmark-weight','wordmark-track','wordmark-space'].forEach(id=>q(id).oninput=renderWordmark);['wordmark-kern','wordmark-dark'].forEach(id=>q(id).onchange=renderWordmark);q('reset-wordmark').onclick=()=>{Object.assign(custom,defaults);q('wordmark-weight').value=900;q('wordmark-track').value=12;q('wordmark-space').value=34;q('wordmark-kern').checked=true;q('wordmark-dark').checked=false;renderPairControls();renderWordmark()};
q('wordmark-export').onclick=()=>{const l=layout('WALTZ WORKS',G.settings(+q('wordmark-weight').value),{track:+q('wordmark-track').value,space:+q('wordmark-space').value,kern:q('wordmark-kern').checked,custom,minGap:4.5});exportFile('WaltzWorks-wordmark-'+q('wordmark-weight').value+'.svg','image/svg+xml',svgWrap([l.minx,-2,l.width-l.minx+2,104],drawLayout(l,false,'#171817')))};
let auditGroup='Polish',auditStarted=false,auditVersion=0,auditResults=[];
function signedArea(p){let a=0;for(let i=0;i<p.length;i++){let b=p[(i+1)%p.length];a+=p[i][0]*b[1]-b[0]*p[i][1]}return a/2}
function checks(c,w,g){let issues=[];if(!g.path){issues.push('Missing outline');return issues}
 const p=parse(g.path),b=bounds(g);
 if(!Number.isFinite(g.w)||g.w<=0)issues.push('Invalid width');
 if(/NaN|Infinity|undefined/.test(g.path)||!p.nodes.length)issues.push('Invalid coordinates');
 if(b.yMin<-65||b.yMax>150||b.xMin<-30||b.xMax>g.w+30)issues.push('Excessive overhang');
 for(let contour of g.contours||[]){if(contour.length<3||Math.abs(signedArea(contour))<.01)issues.push('Degenerate contour');for(let i=0;i<contour.length;i++){let a=contour[i],b=contour[(i+1)%contour.length];if(Math.hypot(a[0]-b[0],a[1]-b[1])<.001){issues.push('Duplicate vertex');break}}}
 if(!g.contours?.length)issues.push('Raw contour metadata absent');
 return unique(issues)}
function auditRow(c){let results=auditWeightSteps.map(w=>{let g=get(c,w);return {w,g,issues:checks(c,w,g)}});
 let issues=unique(results.flatMap(x=>x.issues));let topology=results.map(x=>x.g.contours?.length||parse(x.g.path).nodes.filter(p=>p.type==='move').length);if(new Set(topology).size>1)issues.push('Contour count varies');
 return {c,results,issues,topology};}
function showAudit(){const results=auditResults.filter(r=>!q('audit-flagged').checked||r.issues.length);const tb=q('audit-table').querySelector('tbody');tb.innerHTML=results.map(r=>'<tr><td><button class="audit-glyph" data-glyph="'+esc(r.c)+'">'+esc(r.c)+'</button></td>'+r.results.map(x=>'<td><button class="audit-cell" data-glyph="'+esc(r.c)+'" data-weight="'+x.w+'" title="'+esc(x.issues.join('; ')||'Inspect '+x.w)+'">'+mini(r.c,x.w,x.g,{fixed:true})+'<span class="audit-weight">'+x.w+'</span>'+(x.issues.length?'<span class="flag">!</span>':'')+'</button></td>').join('')+'<td class="audit-note '+(r.issues.length?'flagged':'')+'">'+esc(r.issues.join(' · ')||'No automated flags')+'</td></tr>').join('');
 qa('button[data-glyph]',tb).forEach(b=>b.onclick=()=>{s.group='All';q('glyph-search').value='';q('glyph-grid').dataset.from=Math.floor(groups.All.indexOf(b.dataset.glyph)/24)*24;renderInventory();selectGlyph(b.dataset.glyph,+b.dataset.weight||400);history.replaceState(null,'','#inspector');setTab('inspector');document.querySelector('.studio-tools').scrollIntoView({block:'start',behavior:'instant'})});q('audit-summary').textContent=auditResults.length+' glyphs · '+(auditResults.length*auditWeightSteps.length)+' constructions · '+auditResults.filter(r=>r.issues.length).length+' glyphs with flags. Contour count changes may require compatible font masters.';
}
async function runAudit(){auditStarted=true;const v=++auditVersion,arr=groups[auditGroup];auditResults=[];q('audit-summary').textContent='Checking '+arr.length+' glyphs…';q('audit-table').querySelector('tbody').innerHTML='';for(let i=0;i<arr.length;i++){if(v!==auditVersion)return;auditResults.push(auditRow(arr[i]));if((i+1)%12===0){q('audit-summary').textContent='Checking '+(i+1)+' / '+arr.length+' glyphs…';await new Promise(r=>setTimeout(r,0))}}if(v===auditVersion)showAudit();}
function auditFilters(){drawFilters('audit-filter',auditGroup,k=>{auditGroup=k;auditFilters();runAudit()})}
q('run-audit').onclick=()=>{auditGroup='All';auditFilters();runAudit()};q('audit-flagged').onchange=showAudit;
q('export-audit').onclick=()=>{let csv='glyph,weight,bodyWidth,contourCount,flags\n';for(let r of auditResults)for(let x of r.results)csv+=[r.c,x.w,n(x.g.w),x.g.contours?.length||0,unique([...x.issues,...r.issues.filter(x=>x==='Contour count varies')]).join('; ')].map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(',')+'\n';exportFile('WaltzWorks-outline-audit.csv','text/csv',csv)};
renderPairControls();auditFilters();renderInventory();renderVariant();setTab(location.hash.slice(1)||(new URLSearchParams(location.search).has('print')?'advanced':'weights'));
})();
