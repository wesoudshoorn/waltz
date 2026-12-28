'use strict';
(()=>{
const G=window.WaltzGeometry,q=id=>document.getElementById(id),esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),num=x=>Math.round(x*100)/100;
if(!G)return;
const base={weight:400,width:100,cutter:3,eccentricity:0,terminalRadius:.7,insideAcute:100,insideObtuse:100,outsideAcute:100,outsideObtuse:100,overrides:{},features:{kerning:true,ligatures:true}};
let state=structuredClone(base),selected='A',baselineMode='sharp',detail=0,showSkeleton=false,started=false,frame=0,analysisFrame=0,proofFocus='';
const chars=[...new Set([...Array.from('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'),...(typeof polishChars==='undefined'?Array.from('ĄĆĘŁŃÓŚŹŻ'):polishChars),...(typeof accentChars==='undefined'?[]:accentChars),...(typeof punctuationInventory==='undefined'?[]:punctuationInventory),'O/S','[20]','[20-37]'])];
const specs=[['weight','Weight',100,1000,10,''],['width','Width',80,160,1,'%'],['cutter','Cutter radius',0,12,.1,''],['eccentricity','Industrial eccentricity',-100,100,1,'%']], fine=[['terminalRadius','Terminal radius',0,6,.1,''],['insideAcute','Acute inside',0,200,1,'%'],['insideObtuse','Obtuse inside',0,200,1,'%'],['outsideAcute','Acute outside',0,200,1,'%'],['outsideObtuse','Obtuse outside',0,200,1,'%']];
const local=[['width','Glyph width',65,180,1,'%'],['eccentricity','Glyph eccentricity',-100,100,1,'%']];
const featureMap={A:'cv01',Y:'cv02',M:'cv03',W:'cv04',V:'cv05',N:'cv06',P:'cv07'};
const actualBase=c=>c.normalize('NFD')[0],variants=c=>G.names[G.special.indexOf(actualBase(c))]||[],altFor=c=>{const b=actualBase(c),a=state.overrides[c]?.alt??state.overrides[b]?.alt,cv=state.features[featureMap[b]]||0;return a??(cv?variants(b).map((_,i)=>i).filter(i=>i!==G.defaultAlt(b))[cv-1]:G.defaultAlt(c))??G.defaultAlt(c)};
function geometryOverrides(c,sharp=false){
 const a=state.overrides[c]||state.overrides[actualBase(c)]||{};
 return {width:state.width,cutterRadius:sharp?0:state.cutter,terminalRadius:sharp?0:state.terminalRadius,insideAcute:state.insideAcute,insideObtuse:state.insideObtuse,outsideAcute:state.outsideAcute,outsideObtuse:state.outsideObtuse,glyphWidth:a.width??100,eccentricity:a.eccentricity??state.eccentricity};
}
window.waltzCustomState=()=>structuredClone(state);
window.waltzCustomGeometry=(c,sharp=false)=>geometryOverrides(c,sharp);
function get(c,w=state.weight,sharp=false){try{return G.render(c,w,geometryOverrides(c,sharp),altFor(c))}catch(e){return {path:'',w:50,contours:[],skeleton:[],error:e.message}}}
// A saved poster can have an exact weight between the normal ten-unit stops.
function rangeStep(k,step,value){return k==='weight'&&value%step!==0 ? 1 : step}
function rangeUI(group,arr,values,prefix){q(group).innerHTML=arr.map(([k,label,min,max,step,suffix])=>'<div class="control slider"><label for="'+prefix+k+'">'+label+' <output id="'+prefix+k+'-v">'+values[k]+suffix+'</output></label><input type="range" id="'+prefix+k+'" min="'+min+'" max="'+max+'" step="'+rangeStep(k,step,values[k])+'" value="'+values[k]+'">'+(k==='eccentricity'&&prefix==='adv-g-'?'<div class="adv-axis-marks"><span>Balanced</span><span>Original</span><span>Expressive</span></div>':'')+'</div>').join('');}
function updateRanges(arr,values,prefix){arr.forEach(([k,label,min,max,step,suffix])=>{q(prefix+k).step=rangeStep(k,step,values[k]);q(prefix+k).value=values[k];window.paintRange?.(q(prefix+k));q(prefix+k+'-v').value=values[k]+suffix});}
function bindRanges(arr,prefix,callback){arr.forEach(([k,label,min,max,step,suffix])=>{q(prefix+k).oninput=e=>{if(k==='weight'&&+e.target.step!==step){const snapped=Math.round(+e.target.value/step)*step;e.target.step=step;e.target.value=snapped;window.paintRange?.(e.target)}const v=Number(e.target.value);q(prefix+k+'-v').value=v+suffix;callback(k,v);schedule()}})}
function localValues(){const o=state.overrides[selected]||{};return {width:o.width??100,eccentricity:o.eccentricity??state.eccentricity}}
function pin(){if(!state.overrides[selected])state.overrides[selected]={lock:true,width:100,eccentricity:state.eccentricity,alt:altFor(selected)};else state.overrides[selected].lock=true}
function schedule(){cancelAnimationFrame(frame);cancelAnimationFrame(analysisFrame);frame=requestAnimationFrame(()=>{renderProof();renderPins();analysisFrame=requestAnimationFrame(()=>renderCanvas())})}
function box(g){const b=g.bounds;if(!b||!Number.isFinite(b.xMin))return [0,0,g.w||50,100];return [b.xMin,b.yMin,b.xMax-b.xMin,b.yMax-b.yMin]}
function outline(g,color='currentColor'){return g.path?'<path d="'+esc(g.path)+'" fill="'+color+'" fill-rule="evenodd"/>':''}
function svg(vb,inside,cl=''){return '<svg class="'+cl+'" xmlns="http://www.w3.org/2000/svg" viewBox="'+vb.join(' ')+'" aria-hidden="true">'+inside+'</svg>'}
function tiny(g){let b=box(g);return svg([b[0]-6,b[1]-6,b[2]+12,b[3]+12],outline(g))}
function getDetails(g){
 const corners=(g.cornerData||[]).flat().filter(c=>c?.point?.every(Number.isFinite));
 if(corners.length){let top=corners.filter(c=>c.terminal||c.angle<170);return (top.length?top:corners).slice(0,60).map(c=>({pt:c.point,kind:c.kind||'corner',terminal:c.terminal}));}
 let points=[];
 const rings=g.contours||[];for(const ring of rings){if(ring.length){for(let i=0;i<ring.length;i+=Math.max(1,Math.floor(ring.length/12)))points.push(ring[i]);}}
 if(!points.length)for(const sk of g.skeleton||[]){if(!sk.closed&&sk.points?.length){points.push(sk.points[0],sk.points[sk.points.length-1])}}
 const seen=new Set();points=points.filter(p=>Array.isArray(p)&&p.every(Number.isFinite)&&!seen.has(p.map(num).join(','))&&seen.add(p.map(num).join(',')));
 const b=box(g);
 if(!points.length)points=[[b[0]+b[2]/2,b[1]+b[3]/2]];
 return points.slice(0,24).map(pt=>({pt,kind:'outline point'}));
}
function skeleton(g){return (g.skeleton||[]).map(s=>'<polyline points="'+s.points.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="#eb521f" stroke-width=".8" stroke-dasharray="2 1"'+(s.closed?'':'')+'/>').join('')}
function drawLarge(g,point,vb,highlight){return svg(vb,outline(g,highlight?'#252623':'#71736c')+(showSkeleton?skeleton(g):'')+'<circle cx="'+point[0]+'" cy="'+point[1]+'" r="13" fill="none" stroke="#eb521f" stroke-width=".9"/><circle cx="'+point[0]+'" cy="'+point[1]+'" r="1.6" fill="#eb521f"/>')}
function zoom(g,point,color){const r=15;return svg([point[0]-r,point[1]-r,r*2,r*2],'<defs><clipPath id="zoom-'+color+'"><circle cx="'+point[0]+'" cy="'+point[1]+'" r="14.5"/></clipPath></defs><g clip-path="url(#zoom-'+color+')"><rect x="'+(point[0]-r)+'" y="'+(point[1]-r)+'" width="30" height="30" fill="#fff"/>'+outline(g,color==='b'?'#71736c':'#252623')+(showSkeleton?skeleton(g):'')+'<path d="M'+(point[0]-r)+' '+point[1]+'h30 M'+point[0]+' '+(point[1]-r)+'v30" stroke="#eb521f" stroke-width=".15" stroke-dasharray="1 1" fill="none"/></g><circle cx="'+point[0]+'" cy="'+point[1]+'" r="14.5" stroke="#eb521f" stroke-width=".3" fill="none"/>')}
function renderCanvas(){
 const b=baselineMode==='v06'?window.WaltzBaselineV06.render(selected,state.weight,{},window.WaltzBaselineV06.defaultAlt(selected)):get(selected,state.weight,true),g=get(selected),pts=getDetails(b);detail=Math.min(detail,pts.length-1);const pt=pts[detail].pt;
 q('adv-detail').innerHTML=pts.map((p,i)=>'<option value="'+i+'"'+(i===detail?' selected':'')+'>'+(p.terminal?'Terminal':p.kind)+' '+(i+1)+' · '+num(p.pt[0])+', '+num(p.pt[1])+'</option>').join('');
 const bounds=[box(b),box(g)];const left=Math.min(...bounds.map(x=>x[0]))-12,top=Math.min(...bounds.map(x=>x[1]))-12,right=Math.max(...bounds.map(x=>x[0]+x[2]))+12,bottom=Math.max(...bounds.map(x=>x[1]+x[3]))+12,vb=[left,top,right-left,bottom-top];
 let target=pt;if(baselineMode==='v06'){let bp=box(b),gp=box(g),approx=[gp[0]+(pt[0]-bp[0])*gp[2]/Math.max(1,bp[2]),gp[1]+(pt[1]-bp[1])*gp[3]/Math.max(1,bp[3])],points=getDetails(g).map(v=>v.pt);if(points.length)target=points.reduce((best,p)=>Math.hypot(p[0]-approx[0],p[1]-approx[1])<Math.hypot(best[0]-approx[0],best[1]-approx[1])?p:best)}
 q('adv-baseline').innerHTML=drawLarge(b,pt,vb,false);q('adv-corrected').innerHTML=drawLarge(g,target,vb,true);q('adv-zoom-base').innerHTML=zoom(b,pt,'b');q('adv-zoom-corrected').innerHTML=zoom(g,target,'c');
 const bp=box(b),gp=box(g),corners=(g.cornerData||[]).flat().filter(c=>Array.isArray(c?.point)),corner=corners.length?corners.reduce((best,c)=>Math.hypot(c.point[0]-target[0],c.point[1]-target[1])<Math.hypot(best.point[0]-target[0],best.point[1]-target[1])?c:best):null;q('adv-summary').textContent=(baselineMode==='v06'?'V0.6 default proportions vs current construction':'Same nominal construction and cap height')+' · Weight '+state.weight+(baselineMode==='v06'?' · V0.6 ':' · sharp ')+num(bp[2])+' / corrected '+num(gp[2])+' outline width · '+(g.contours?.length||0)+' contours · cutter radius '+state.cutter+(corner?' · '+corner.kind+', actual radius '+num(corner.actualRadius)+(corner.limited?' (limited to fit)':''):'')+' · '+(b.path===g.path?'No visible correction at this configuration.':baselineMode==='v06'?'Orange rings identify nearby corresponding outline points.':'Orange ring locates the same coordinate in both magnified outlines.');
 q('adv-weights').innerHTML=Array.from({length:10},(_,i)=>{let w=(i+1)*100;return '<button data-adv-w="'+w+'" aria-pressed="'+(state.weight===w)+'">'+tiny(get(selected,w))+'<small>'+w+'</small></button>'}).join('');
 q('adv-weights').querySelectorAll('button').forEach(b=>b.onclick=()=>{state.weight=+b.dataset.advW;updateRanges(specs,state,'adv-g-');schedule()});
}
function renderInventory(){const search=q('adv-search').value.trim().toUpperCase();let list=chars.filter(c=>!search||c===search||(search.startsWith('U+')&&Array.from(c).some(ch=>ch.codePointAt(0).toString(16).toUpperCase()===search.slice(2))));q('adv-inventory').innerHTML=window.studioPage('adv-inventory',list,renderInventory).map(c=>'<button title="'+esc(c)+'" data-adv-glyph="'+esc(c)+'" class="'+(c===selected?'selected ':'')+(state.overrides[c]?.lock?'pinned':'')+'">'+tiny(get(c,400))+'</button>').join('');q('adv-inventory').querySelectorAll('button').forEach(b=>b.onclick=()=>select(b.dataset.advGlyph));}
function select(c){selected=c;proofFocus=c;detail=0;renderInventory();renderLocal();schedule()}
function renderLocal(){
 q('adv-glyph-meta').textContent=selected+' · '+Array.from(selected).map(c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ');
 const p=state.overrides[selected]?.lock;q('adv-local-title').textContent=selected+' · '+(p?'pinned':'inherits');
 q('adv-pin').textContent=p?'Unpin / reset':'Pin this glyph';q('adv-local-note').textContent=p?'Local width factor, eccentricity and letterform are pinned; overall weight and width still apply.':'Inherits global values. Adjust or pin to set a local exception.';const ctrl=G.glyphControls?.[actualBase(selected)];if(ctrl)q('adv-local-note').textContent+=' Eccentricity: '+ctrl.join(', ')+'.';
 updateRanges(local,localValues(),'adv-l-');let v=variants(selected);q('adv-variant-control').hidden=!v.length;q('adv-variant').innerHTML=v.map((name,i)=>'<option value="'+i+'"'+(i===altFor(selected)?' selected':'')+'>'+esc(name)+(i===G.defaultAlt(selected)?' (default)':'')+'</option>').join('');
}
function renderPins(){let list=Object.entries(state.overrides).filter(([,v])=>v.lock);q('adv-pins').innerHTML=list.length?'<div class="adv-pins">'+list.map(([c,v])=>'<button data-adv-pin="'+esc(c)+'" title="Inspect pinned glyph">'+esc(c)+' · '+(v.width??100)+'%</button>').join('')+'</div>':'<p class="help">No glyph exceptions.</p>';q('adv-pins').querySelectorAll('button').forEach(b=>b.onclick=()=>select(b.dataset.advPin));}
function tokens(s){let a=[];s=s.toLocaleUpperCase('pl').normalize('NFC');while(s.length){const m=state.features.ligatures?s.match(/^(\[\d+(?:-\d+)?\]|O\/S)/):null;if(m){a.push(m[0]);s=s.slice(m[0].length)}else{let c=Array.from(s)[0];a.push(c);s=s.slice(c.length)}}return a}
function proofSVG(){
 let lines=q('adv-text').value.split('\n').slice(0,20),all=[],wid=10,ht=lines.length*142;
 for(let i=0;i<lines.length;i++){let x=0,prev=null,str='';for(let c of tokens(lines[i]).slice(0,140)){if(c===' '){x+=34;prev=null;continue}let g=get(c);let opts=G.settings(state.weight,{width:state.width,space:12});if(prev&&state.features.kerning)x-=G.pair(prev,g,opts)||0;str+='<g transform="translate('+num(x)+' '+(i*142)+')">'+outline(g,'#171817')+'</g>';x+=g.w+12;prev=g}wid=Math.max(wid,x);all.push(str)}
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -28 '+(wid+16)+' '+(ht+25)+'" role="img" aria-label="'+esc(q('adv-text').value)+'">'+all.join('')+'</svg>';
}
function renderVF(){if(!q('adv-vf-details').open)return;const node=q('adv-vf-stage');
 window.studioArchiveProof(node,q('adv-text').value,()=>{
  node.style.fontVariationSettings='"wght" '+state.weight+', "wdth" '+state.width+', "CUTR" '+state.cutter+', "ECCN" '+state.eccentricity;node.style.fontWeight=state.weight;node.style.fontKerning=state.features.kerning?'normal':'none';node.style.fontVariantLigatures=state.features.ligatures?'common-ligatures contextual':'none';node.style.fontFeatureSettings=Object.entries(featureMap).map(([c,f])=>'"'+f+'" '+(state.features[f]||0)).join(', ');
 });
}
function sizeProof(){
 const stage=q('adv-proof-stage'),svg=stage.querySelector('svg');if(!svg||!stage.clientWidth)return;
 const vb=svg.viewBox.baseVal;
 // Scale depends on the viewport, never on the current advance width or weight.
 const len=Math.max(1,...q('adv-text').value.split('\n').map(line=>[...line].length));
 const scale=Math.min(1.52,(stage.clientWidth-4)/Math.max(680,len*93,vb.width),innerHeight*.24/vb.height);
 svg.setAttribute('width',Math.ceil(vb.width*scale));svg.setAttribute('height',Math.ceil(vb.height*scale));
 svg.style.width=Math.ceil(vb.width*scale)+'px';svg.style.height=Math.ceil(vb.height*scale)+'px';
}
function renderProof(){
 const stage=q('adv-proof-stage');
 stage.innerHTML=proofSVG();sizeProof();
 const raw=q('adv-text').value.toLocaleUpperCase('pl').normalize('NFC');
 q('adv-proof-meta').textContent='Actual outlines · '+state.weight+' / '+state.width+'%';
 const context=q('adv-proof-context');context.textContent='';
 const target=proofFocus||(!raw.includes(selected)?selected:'');
 if(target){const b=document.createElement('button');b.className='adv-target';b.innerHTML=tiny(get(target))+'<span>'+esc(target)+' · '+(raw.includes(target)?'affected glyph':'add to text')+'</span>';b.title=raw.includes(target)?'Select '+target+' in the preview':'Add '+target+' to the preview';b.onclick=()=>{const field=q('adv-text');if(!raw.includes(target)){field.value+=(field.value?' ':'')+target;renderProof();}else{field.focus({preventScroll:true});field.setSelectionRange(raw.indexOf(target),raw.indexOf(target)+target.length)}};context.append(b)}

 renderVF();
}
function renderFeatures(){q('adv-feature-variants').innerHTML=Object.entries(featureMap).map(([c,f])=>'<div class="control"><label for="adv-'+f+'">'+c+' · '+f.toUpperCase()+'</label><select id="adv-'+f+'"><option value="0">Default</option>'+variants(c).map((name,i)=>({name,i})).filter(x=>x.i!==G.defaultAlt(c)).map((x,j)=>'<option value="'+(j+1)+'"'+(state.features[f]===j+1?' selected':'')+'>'+esc(x.name)+'</option>').join('')+'</select></div>').join('');Object.entries(featureMap).forEach(([c,f])=>q('adv-'+f).onchange=e=>{state.features[f]=+e.target.value;proofFocus=c;renderLocal();schedule()});}

function save(content,name,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}
function setup(){
 const poster=new URLSearchParams(location.search).get('poster');
 if(poster){q('adv-text').value=poster.slice(0,100);state.weight=900;state.width=100;}
 const runs=window.wwRuns?.[new URLSearchParams(location.search).get('print')];
 if(Array.isArray(runs)){
   const menu=document.createElement('select');menu.setAttribute('aria-label','Poster line and weight');
   runs.forEach(({t,wt},i)=>menu.add(new Option(t+' / '+wt,i)));
   q('adv-presets').before(menu);
   menu.onchange=()=>{const {t,wt}=runs[+menu.value];q('adv-text').value=t;state=structuredClone(base);state.weight=wt;updateRanges([...specs,...fine],state,'adv-g-');q('adv-kern').checked=q('adv-liga').checked=true;renderFeatures();renderLocal();renderInventory();schedule()};
   q('adv-text').value=runs[0].t;state.weight=runs[0].wt;
 }
 rangeUI('adv-global-controls',specs,state,'adv-g-');rangeUI('adv-cutter-controls',fine,state,'adv-g-');rangeUI('adv-local-controls',local,localValues(),'adv-l-');
 bindRanges([...specs,...fine],'adv-g-',(k,v)=>{state[k]=v;if(k==='eccentricity')renderLocal()});bindRanges(local,'adv-l-',(k,v)=>{pin();proofFocus=selected;state.overrides[selected][k]=v;renderLocal()});
 q('adv-pin').onclick=()=>{proofFocus=selected;if(state.overrides[selected]?.lock){delete state.overrides[selected];}else pin();renderInventory();renderLocal();schedule()};
 q('adv-variant').onchange=e=>{proofFocus=selected;pin();let alt=+e.target.value;state.overrides[selected].alt=alt;renderLocal();schedule()};
 q('adv-search').oninput=()=>{q('adv-inventory').dataset.from=0;renderInventory()};q('adv-detail').onchange=e=>{detail=+e.target.value;renderCanvas()};q('adv-baseline-mode').onchange=e=>{baselineMode=e.target.value;detail=0;q('adv-baseline-label').textContent=baselineMode==='v06'?'V0.6 geometry':'Sharp construction';renderCanvas()};q('adv-text').oninput=()=>renderProof();q('adv-kern').onchange=e=>{state.features.kerning=e.target.checked;renderProof()};q('adv-liga').onchange=e=>{state.features.ligatures=e.target.checked;renderProof()};q('adv-skeleton').onchange=e=>{showSkeleton=e.target.checked;renderCanvas()};
 q('adv-reset').onclick=()=>{state=structuredClone(base);proofFocus='';baselineMode='sharp';q('adv-baseline-mode').value='sharp';q('adv-baseline-label').textContent='Sharp construction';showSkeleton=false;q('adv-skeleton').checked=false;q('adv-kern').checked=q('adv-liga').checked=true;updateRanges([...specs,...fine],state,'adv-g-');renderInventory();renderLocal();renderFeatures();schedule()};
 q('adv-vf-details').ontoggle=renderVF;renderFeatures();
 const samples=['WALTZ WORKS','SẞB 3469 &?@','AYMWVNP · [20-37] O/S','BUDUJEMY NOWĄ HUTĘ','ZAŻÓŁĆ GĘŚLĄ JAŹŃ.','POCZTA POLSKA','HUTA KRÓLEWSKA · O/S [20-37]','PÓJDŹŻE KIŃ TĘ CHMURNOŚĆ W GŁĄB FLASZY','„ŁÓDŹ — GDAŃSK”; 1 234,56 ZŁ'];
 const presets=q('adv-presets');presets.innerHTML='<option value="">Text samples</option>'+samples.map((s,i)=>'<option value="'+i+'">'+esc(s)+'</option>').join('');presets.onchange=()=>{if(presets.value==='')return;q('adv-text').value=samples[+presets.value];presets.value='';renderProof()};
 const stage=q('adv-proof-stage');stage.addEventListener('click',()=>q('adv-text').focus());stage.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();q('adv-text').focus()}});new ResizeObserver(sizeProof).observe(stage);

 q('adv-copy-svg').onclick=()=>save(proofSVG(),'WaltzWorks-custom-proof.svg','image/svg+xml');q('adv-export-settings').onclick=()=>save(JSON.stringify(window.waltzCustomState(),null,2),'WaltzWorks-custom-settings.json','application/json');
}
window.renderWaltzAdvanced=()=>{if(!started){started=true;setup();renderInventory();renderLocal();}renderProof();renderCanvas();renderPins()};
})();
