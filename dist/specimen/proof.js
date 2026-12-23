(() => {
  'use strict';
  const P=WWProportions, photos=WWPhotos, el=id=>document.getElementById(id);
  const clamp=(n,lo,hi)=>Math.min(Math.max(n,lo),hi);
  // Two photos were traced at a half step. Preserve the traced weight until the user moves the dial.
  let tracedWeight=null;
  const val=id=>id==='ink'&&tracedWeight!=null?tracedWeight:Number(el(id).value);
  function restoreWeight(){
    tracedWeight=photo.weight;
    el('ink').value=tracedWeight;
  }
  const press=(btn,on)=>btn.setAttribute('aria-pressed',String(on));
  const on=id=>el(id).getAttribute('aria-pressed')==='true';
  // Improve relief contrast without altering the underlying asset or its aspect.
  const filters={
    np28:'contrast(2.15) brightness(.98)',rail37:'grayscale(1) brightness(1.82) contrast(2.15)',
    ref06a:'grayscale(1) brightness(1.08) contrast(2.4)',ref06b:'grayscale(1) brightness(1.45) contrast(2.6)',
    ref07:'grayscale(1) brightness(1.16) contrast(1.58)',ref08:'grayscale(1) contrast(1.6)'
  };
  const asset=p=>'specimen/'+p.src;
  const img=p=>'<image href="'+asset(p)+'" width="'+p.w+'" height="'+p.h+'" x="0" y="0" style="filter:'+(filters[p.id]||'none')+'"/>';
  const svg=(vb,body)=>'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="'+vb.join(' ')+'">'+body+'</svg>';
  const tx=(x,y,k)=>'translate('+x+' '+y+') scale('+k+')';
  let photo=photos[0],ix=3,cut='beam',base='poster',extend=new Set(['N','H']),frame=null;
  function geometry(p,item,mode,weight){
    const [c,left,top,right,bottom]=item,mid=(left+right)/2,k=(bottom-top)/100;
    const {g,s}=P.letter(c,mode,P.options(weight,100));
    const {xMin,xMax}=g.bounds;
    return {mid,k,w:xMax-xMin,g,bar:c==='A'?s.bar:null,d:'<path class="trace" transform="'+tx(mid-(xMin+xMax)*k/2,top,k)+'" d="'+g.path+'"/>'};
  }
  function guide(x,w,top,bottom,bar){
    const ln=(y,c)=>'<line class="'+c+'" x1="'+x+'" x2="'+(x+w)+'" y1="'+y+'" y2="'+y+'"/>';
    return '<g class="guides">'+ln(top,'cap')+ln(bottom,'baseline')+(bar!=null?ln(bottom-(bottom-top)*bar/100,'bar'):'')+'</g>';
  }
  function markName(c){
    return ({'➳':'Feathered arrow','→':'Arrow','✕':'Cross','⋮':'Dots','.':'Period','[20]':'Framed 20','[20-]':'Divided 20'})[c]||c;
  }
  function showStrip(center=false){
    const p=photo,items=p.items,ys=items.map(x=>x[2]),bs=items.map(x=>x[4]);
    const top=Math.min(...ys),bottom=Math.max(...bs),cap=Math.max(...items.map(x=>x[4]-x[2]));
    const W=p.w,H=Math.max(W*.142,bottom-top+cap*.86),y=(top+bottom-H)/2;
    let paths='',hits='',selected='';
    for(const [i,it] of items.entries()){
      const [c,l,t,r,b]=it,{k,d}=geometry(p,it,cut,val('ink'));
      paths+=d;
      if(i===ix)selected='<rect x="'+(l-k*6)+'" y="'+(b+k*8)+'" width="'+(r-l+k*12)+'" height="'+W*.0036+'" fill="var(--hot)"/>';
      const lo=l-5*k,hi=r+5*k;
      hits+='<rect class="hit" data-i="'+i+'" x="'+lo+'" y="'+(t-k*12)+'" width="'+(hi-lo)+'" height="'+(b-t+k*24)+'"><title>'+markName(c)+'</title></rect>';
    }
    el('strip').innerHTML=svg([0,y,W,H],img(p)+'<g class="traces">'+paths+'</g>'+selected+hits);
    if(center){
      const it=items[ix],s=el('strip').parentElement;
      s.scrollLeft=(it[1]+it[3])/(2*W)*s.scrollWidth-s.clientWidth/2;
    }
  }
  function barMeasure(p,item){
    return item[0]==='A'&&p.barY!=null ? (item[4]-p.barY)/(item[4]-item[2])*100:null;
  }
  function measures(w,bar,original){
    const n=x=>(original?'~':'')+Math.round(x)+'%';
    return '<div class="metrics"><span>Width <b>'+n(w)+'</b></span>'+(bar==null?'':'<span>Bar <b>'+n(bar)+'</b></span>')+'</div>';
  }
  function view(p,it,geo,bar,span){
    const [c,l,t,r,b]=it,k=(b-t)/100,mid=(l+r)/2;
    const W=k*span,H=W*.87,x=mid-W/2,y=(t+b-H)/2-(/[ÓÖÜŚ]/.test(c)?k*16:0);
    return svg([x,y,W,H],img(p)+guide(x,W,t,b,bar)+(geo?'<g class="traces">'+geo.d+'</g>':''));
  }
  function detail(){
    const it=photo.items[ix],[c,l,t,r,b]=it,a=(r-l)*100/(b-t),bar=barMeasure(photo,it);
    const geos=Object.keys(P.names).map(mode=>({mode,...geometry(photo,it,mode,val('ink'))}));
    const span=Math.max(150,a+22,...geos.map(g=>g.w+22));
    const steel='<figure><div class="caption">Steel<span>Photo</span></div>'+view(photo,it,null,bar,span)+measures(a,bar,true)+'</figure>';
    const labels={earlier:'Draft',beam:'NP 28 study',poster:'Balanced'};
    el('zoom').innerHTML=steel+geos.map(g=>'<button data-cut="'+g.mode+'" aria-label="Overlay '+P.names[g.mode]+' on the full inscription" aria-pressed="'+(g.mode===cut)+'"><div class="caption">'+P.names[g.mode]+'<span>'+labels[g.mode]+'</span></div>'+view(photo,it,g,g.bar,span)+measures(g.w,g.bar,false)+'</button>').join('');
    el('focus-label').textContent=markName(c)+' · '+(ix+1)+' / '+photo.items.length;
    const notes={
      A:'The beam has a broad, flat crown and a high bar. The earlier A splays farther at the feet. Poster narrows the stance and lowers the bar a little.',
      H:'Look at the gap between the uprights. Beam gives the H more room. Poster keeps the uprights closer together.',
      N:'The beam N is almost as wide as its H. Try extending each one separately in words.',
      L:'The beam and the chalked rail show short returns at the top and the toe. Beam tests both. Poster keeps plain ends.',
      K:'On NP 28 the arms meet near the middle of the stem. The earlier K joins higher up.',
      'Ó':'The O on NP 28 is unusually narrow. Its accent rises above the cap line and is excluded from the height.',
      '8':'The upper and lower bowls are hard to separate under the paint. Check the waist as well as overall width.'
    };
    el('observation').textContent=notes[c]||(Math.abs(geos[0].w-geos[1].w)<.01?'This mark keeps the earlier proportions in Beam. Look for differences in the terminals and the space inside the outline.':'The same Beam drawing is used on every inscription. A gap here may reflect another mill stamp or the angle of the photograph.');
    el('ref-title').textContent=photo.title;
    el('ref-note').textContent=photo.note+' Measurements are approximate.';
    if(!el('index').open)el('index').querySelector('summary').textContent='Compare '+markName(c)+' across photographs';
  }
  function marks(){
    const o=P.options(530,100);
    el('marks').innerHTML=photo.items.map(([c],i)=>{
      const {g}=P.letter(c,'beam',o);
      let label=markName(c);
      return '<button data-i="'+i+'" aria-label="Inspect '+label+', mark '+(i+1)+'" title="'+label+'" aria-pressed="'+(i===ix)+'">'+svg([g.bounds.xMin-3,Math.min(-3,g.bounds.yMin-3),g.bounds.xMax-g.bounds.xMin+6,Math.max(106,106-g.bounds.yMin)],'<path fill="currentColor" fill-rule="evenodd" d="'+g.path+'"/>')+'</button>';
    }).join('');
  }
  function selectMark(i,center=true){
    ix=i;
    const buttons=el('marks').children;
    for(let j=0;j<buttons.length;j++)press(buttons[j],j===ix);
    const b=buttons[ix],sc=el('marks');
    if(b)sc.scrollLeft=b.getBoundingClientRect().left-sc.getBoundingClientRect().left+sc.scrollLeft-(sc.clientWidth-b.clientWidth)/2;
    showStrip(center); detail();
    el('letter-index').value=photo.items[ix][0]; across();
  }
  function selectSource(i,focus,save=true){
    photo=photos[(i+photos.length)%photos.length];
    if(save)saveLocation();
    el('inscription').value=photo.id;
    restoreWeight();
    const j=photo.items.findIndex(r=>r[0]==='A');
    ix=focus??(j<0?Math.max(0,photo.items.findIndex(r=>r[0]==='N')):j);
    values(); marks(); selectMark(ix);
  }
  function across(){
    if(!el('index').open)return;
    const c=el('letter-index').value;
    const list=photos.flatMap((p,i)=>p.items.map((it,j)=>({it,p,i,j}))).filter(e=>e.it[0]===c);
    const entries=list.map(e=>({...e,g:geometry(e.p,e.it,cut,e.p.weight),w:(e.it[3]-e.it[1])*100/(e.it[4]-e.it[2])}));
    const span=Math.max(150,...entries.map(e=>Math.max(e.g.w,e.w)+22));
    el('index').querySelector('summary').textContent='Compare '+markName(c)+' across photographs';
    el('index-caption').textContent=P.names[cut]+' · '+list.length+' '+(list.length===1?'mark':'marks')+' · Photo measurements';
    el('across').innerHTML=entries.map(({p,i,j,it,g,w})=>'<button data-source="'+i+'" data-id="'+j+'"><div class="caption">'+p.title+'</div>'+view(p,it,g,barMeasure(p,it),span)+measures(w,barMeasure(p,it),true)+'</button>').join('');
  }
  el('inscription').replaceChildren(...photos.map((p,i)=>new Option(String(i+1).padStart(2,'0')+' / '+p.title,p.id)));
  el('letter-index').replaceChildren(...[...new Set(photos.flatMap(p=>p.items.map(r=>r[0])))].sort().map(c=>new Option(markName(c),c)));
  el('inscription').onchange=e=>selectSource(e.target.selectedIndex);
  el('prev').onclick=()=>selectSource(photos.indexOf(photo)-1);
  el('next').onclick=()=>selectSource(photos.indexOf(photo)+1);
  el('strip').onclick=el('marks').onclick=e=>{const target=e.target.closest('[data-i]');if(target)selectMark(+target.dataset.i)};
  function setCut(mode){
    cut=mode;
    for(const b of el('cuts').children)press(b,b.dataset.cut===mode);
    for(const b of el('zoom').querySelectorAll('button'))press(b,b.dataset.cut===mode);
    showStrip(); across();
  }
  el('cuts').onclick=el('zoom').onclick=e=>{const b=e.target.closest('[data-cut]');if(b)setCut(b.dataset.cut)};
  el('index').ontoggle=()=>{
    if(el('index').open){el('letter-index').value=photo.items[ix][0];across()}
    else el('index').querySelector('summary').textContent='Compare '+markName(photo.items[ix][0])+' across photographs';
  };
  el('letter-index').onchange=across;
  el('across').onclick=e=>{
    const b=e.target.closest('button');
    if(b){selectSource(+b.dataset.source,+b.dataset.id);showComparison()}
  };
  el('guides').onclick=()=>{press(el('guides'),!on('guides'));el('steel').classList.toggle('hide-guides',!on('guides'))};
  el('original').onclick=()=>{el('image').src=asset(photo);el('image').alt=photo.title;el('photo').showModal()};
  el('close').onclick=()=>el('photo').close();
  el('photo').onclick=e=>{if(e.target===el('photo'))el('photo').close()};
  el('reset').onclick=()=>{
    restoreWeight();el('alpha').value=50;
    press(el('guides'),true);el('steel').classList.remove('hide-guides');values();setCut('beam');detail();
  };
  function values(){
    for(const id of ['ink','alpha','wdth','wght']){
      document.querySelector('output[for="'+id+'"]').value=val(id)+(['alpha','wdth'].includes(id)?'%':'');
    }
    el('steel').style.setProperty('--line-alpha',val('alpha')/100);
    el('ink').setAttribute('aria-valuetext',val('ink'));
    window.paintRanges?.();
  }
  function schedule(f){
    if(frame!=null)cancelAnimationFrame(frame);
    frame=requestAnimationFrame(()=>{frame=null;f()});
  }
  el('ink').oninput=()=>{tracedWeight=null;values();schedule(()=>{showStrip();detail()})};
  el('alpha').oninput=values;
  // Fit once per string at a reference size, so the width control really changes
  // the length on screen. Every row uses the same uniform scale and origin.
  let fitString=null,fitUnits=0;
  function words(){
    if(el('words').hidden)return;
    const text=el('text').value;
    if(fitString!==text){
      const reference=P.options(1000,125);
      fitUnits=Math.max(...['beam','poster'].map(c=>P.line(text,c,reference,new Set('MNHWA')).w))+32;
      fitString=text;
    }
    const o=P.options(val('wght'),val('wdth'));
    const lines=[P.line(text,'beam',o),P.line(text,'poster',o),P.line(text,base,o,extend)];
    const container=el('proofs').clientWidth;
    const letters=[...new Set(lines[0].marks.map(m=>P.root(m.c)).filter(c=>/^[A-Z]$/.test(c)))];
    // Allow the full word to fit even with unusually wide alternate combinations.
    // The small size floor retains legibility on phones for very long custom strings.
    const size=clamp((container-1)/Math.max(fitUnits,...lines.map(l=>l.w+28)),innerWidth<=590?.22:.30,Math.min(1.56,innerHeight/860));
    const maxW=Math.max((container-1)/size,...lines.map(l=>l.w+24));
    const minY=Math.min(-10,...lines.flatMap(l=>l.marks.map(m=>m.g.bounds?.yMin??0)))-4;
    const maxY=Math.max(110,...lines.flatMap(l=>l.marks.map(m=>m.g.bounds?.yMax??100)))+5;
    const scroll=el('run-beam').scrollLeft;
    const changed=letters.filter(c=>extend.has(c));
    el('custom-title').innerHTML=P.names[base]+' + extensions<span>'+(changed.join(' ')||'None')+'</span>';
    lines.forEach((l,i)=>{
      const run=el(['run-beam','run-poster','run-extended'][i]);
      const paths=l.marks.map(m=>m.g.path?'<path class="'+(m.wide&&on('tint')?'lit':'')+'" fill="currentColor" fill-rule="evenodd" transform="translate('+m.x+' 0)" d="'+m.g.path+'"/>':'').join('');
      run.innerHTML=svg([-12,minY,maxW,maxY-minY],paths);
      run.firstChild.style.width=(maxW*size)+'px';run.scrollLeft=scroll;
      run.setAttribute('role','img');run.setAttribute('aria-label',text);
    });
    el('unsupported').textContent=lines[0].missing.size?'Unavailable in this cut — '+[...lines[0].missing].join(' '):'';
    for(const btn of el('bases').children)press(btn,btn.dataset.base===base);
    const order=['M','N','H','W','A',...letters.filter(c=>!'MNHWA'.includes(c))].filter(c=>letters.includes(c));
    if(el('extend').dataset.order!==order.join('')){
      el('extend').dataset.order=order.join('');
      el('extend').innerHTML=order.map(c=>'<button data-c="'+c+'" aria-label="Extend '+c+'">'+c+'</button>').join('');
    }
    for(const b of el('extend').children)press(b,extend.has(b.dataset.c));
    el('group').disabled=!letters.some(c=>'MNHW'.includes(c));
    el('clear').disabled=!changed.length;
  }
  for(const node of document.querySelectorAll('.run')){
    node.onscroll=()=>{
      for(const row of document.querySelectorAll('.run'))if(row!==node&&row.scrollLeft!==node.scrollLeft)row.scrollLeft=node.scrollLeft;
    };
  }
  function updateText(){
    const t=el('text').value.toUpperCase();
    el('examples').value=[...el('examples').options].find(o=>o.value.toUpperCase()===t)?.value||'';
    el('run-beam').scrollLeft=0;
    words();
  }
  for(const id of ['wdth','wght'])el(id).oninput=()=>{values();schedule(words)};
  el('text').oninput=updateText;
  el('examples').onchange=e=>{el('text').value=e.target.value;updateText()};
  el('bases').onclick=e=>{if(e.target.dataset.base){base=e.target.dataset.base;words()}};
  el('extend').onclick=e=>{
    const c=e.target.dataset.c;
    if(c){if(extend.has(c))extend.delete(c);else extend.add(c);words()}
  };
  el('group').onclick=()=>{extend=new Set('MNHW');words()};
  el('clear').onclick=()=>{extend.clear();words()};
  el('tint').onclick=()=>{press(el('tint'),!on('tint'));words()};
  el('word-reset').onclick=()=>{
    base='poster';extend=new Set('NH');el('wdth').value=100;el('wght').value=580;
    el('text').value='HAMOWNIA';press(el('tint'),true);values();updateText();
  };
  // Keep the story and the selected inscription in the same document.
  function saveLocation(){
    const url=new URL(location.href);
    url.searchParams.set('photo',photo.id);
    if(el('words').hidden)url.searchParams.delete('view');
    else url.searchParams.set('view','words');
    url.hash='compare';
    history.replaceState(history.state,'',url);
  }
  function mode(isWords){
    el('words').hidden=!isWords;el('steel').hidden=isWords;
    press(el('steel-tab'),!isWords);press(el('words-tab'),isWords);
    if(isWords)words();
  }
  function showComparison(){
    const comparison=el('compare');
    comparison.focus({preventScroll:true});
    comparison.scrollIntoView({block:'start'});
  }
  function fromLocation(){
    const params=new URLSearchParams(location.search);
    const i=Math.max(0,photos.findIndex(p=>p.id===params.get('photo')));
    mode(false);
    selectSource(i,undefined,false);
    if(params.get('view')==='words')mode(true);
  }
  el('steel-tab').onclick=()=>{mode(false);selectMark(ix);saveLocation()};
  el('words-tab').onclick=()=>{mode(true);saveLocation()};
  el('photos').addEventListener('click',e=>{
    const link=e.target.closest('a[href]');
    if(!link||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    const url=new URL(link.href);
    if(url.hash!=='#compare'||!photos.some(p=>p.id===url.searchParams.get('photo')))return;
    e.preventDefault();
    history.pushState(null,'',url);
    el('alpha').value=el('ink-level').value;
    fromLocation();
    showComparison();
  });
  window.addEventListener('popstate',fromLocation);
  window.addEventListener('resize',()=>{if(!el('words').hidden)schedule(words)});
  for(const b of el('cuts').children)press(b,b.dataset.cut===cut);
  fromLocation();
})();
