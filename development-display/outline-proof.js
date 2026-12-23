// Offline reference only. Load after geometry, accents, punctuation,
// proportions and display-forms. No font loading, measuring DOM or UI effects.
// draw(text, Playground state, CSS px per em, line height in em, tracking in
// hundredths of an em, root letter to tint) → {svg, width, height} in CSS px.
// Unknown characters take a space. This draws the source outlines, so the
// interpolated font and its older contextual frame components can differ.
(() => {
  'use strict';
  const G=WaltzGeometry, P=WWProportions, D=WWDisplay;
  const inventory=new Set([...G.chars,...G.accentChars,...punctuationInventory,' ']);
  // development-display/build.py uses 1400 units/em, 1000 units/cap and a
  // 57-unit sidebearing. All geometry below is in the 100-unit drawing grid.
  const em=140, side=5.7;
  const {lookup,group,tail}=window.WWSpacing;
  const bounded=(value,fallback,min=0,max=100)=>Number.isFinite(value)?G.clamp(value,min,max):fallback;

  function construction(state,stroke) {
    const opts={};
    // Each radius reaches the original cutter at its neutral slider position.
    // The angle multipliers let inside and outside turns vary independently.
    function radius(key,normal,maximum=12) {
      const mid=G.base[key], n=bounded(state[key],mid);
      return n<=mid?normal*n/mid:normal+(maximum-normal)*(n-mid)/(100-mid);
    }
    const bowl=bounded(state.bowl,50,0,60);
    opts.barLift=bounded(state.xbar,0,-100,100);
    if(bowl!==50)opts.bowlBlend=(bowl-50)/50;
    // At 49% of the stroke the two setbacks meet the engine's safety limit.
    if(bounded(state.ends,12)!==12)opts.terminalRadius=radius('ends',G.base.terminalRadius,stroke*.49);
    if(bounded(state.join,30)!==30)opts.insideAcute=opts.insideObtuse=radius('join',G.base.cutterRadius)*100/G.base.cutterRadius;
    if(bounded(state.outer,14)!==14)opts.outsideAcute=opts.outsideObtuse=radius('outer',G.base.cutterRadius)*100/G.base.cutterRadius;
    return opts;
  }

  // The same alternate widths and stroke limits as development-display/mono.cjs.
  // Redraw wide alternates for their cells before fitting oversized symbols.
  const widths={A:[0,105,128],Y:[0,103,126],M:[0,126,150,97],W:[0,97,126,150],
    V:[0,105,128],N:[0,0,67*1.65],H:[0,64*1.67],T:[0,74*1.36],E:[0,61*1.56]};
  function fixedAxes(key,v,w,d,t,pitch){
    const nominal=widths[key]?.[v];
    if(!nominal)return [w,d];
    const strokes=key==='M'?v%3:key==='W'?v-1:0;
    const limit=strokes===2?6.35:strokes===1?5.5:4.9;
    const goal=Math.min(pitch-7.8,Math.max(strokes?4.9*t:0,(v===(key==='M'?2:widths[key].length-1)?.93:.86)*d));
    if(strokes && limit*t>goal){
      let lo=100,hi=w;
      for(let i=0;i<20;i++){
        const mid=(lo+hi)/2;
        if(G.settings(mid).weight*limit>goal)hi=mid;
        else lo=mid;
      }
      w=lo;
    }
    return [w,goal*100/nominal];
  }

  function draw(text,state={},fontSizeInPx,lineHeightRatio,trackingPercent,highlightLetterOrNull){
    const weight=bounded(state.wght,750,100,1000), widthAxis=bounded(state.wdth,100,80,125);
    const unit=bounded(fontSizeInPx,100,.01,10000)/em;
    const advance=em*bounded(lineHeightRatio,1,.1,10);
    const tracking=em*bounded(trackingPercent,0,-5,25)/100;
    const mono=!!state.mono, kern=!mono && state.kern!==false;
    const stroke=G.settings(weight).weight;
    const cut=state.base==='beam'?'beam':'poster', opts=construction(state,stroke);
    const pitch=Math.round(Math.max(9.35*widthAxis+72,49*stroke+80))/10;
    const drift=bounded(state.drift,0)/100;
    // Match the font's positioning run, upright tilts and mid-cap slant.
    const seat=[23,-50,36,-13,54,-30,7,-56,28];
    const turns={A:-1.1,E:.9,F:-.85,H:1.1,I:-1.4,K:.8,L:-1.1,M:.65,N:-.75,T:1.35,V:-.8,W:.85,X:-1.15,Y:.95,Z:-.65};
    const lean=bounded(state.lean,0,-6,6)*Math.tan(Math.PI/30)/6;
    const align=state.align==='left'?0:state.align==='right'?1:.5;
    const frames=!mono && state.calt!==false, ligatures=!mono && state.dlig;
    const tokens=new RegExp([
      frames && String.raw`\[(?:\d{1,4}(?:-\d{0,4})?|-\d{1,4})\]`,
      ligatures && 'O/S','.'
    ].filter(Boolean).join('|'),'gu');
    const cache=new Map();
    function glyph(c){
      if(cache.has(c))return cache.get(c);
      const key=P.root(c);
      const v=state.custom===false?0:bounded(state.letters?.[key],0,0,D.forms[key]||0);
      const [w,d]=mono?fixedAxes(key,v,weight,widthAxis,stroke,pitch):[weight,widthAxis];
      const g=D.glyph(c,w,d,c==='O/S'?'poster':cut,v,opts);
      const result={g,key,klass:group(c,cut,v),step:mono?pitch:g.w+2*side+(c==='Q'?tail(weight)/10:0)};
      cache.set(c,result);
      return result;
    }

    const source=String(text??'').normalize('NFC').toUpperCase().replace(/\r\n?|[\u2028\u2029]/g,'\n');
    let widest=0;
    const lines=source.split('\n').map(line=>{
      let x=0, position=0, last='';
      const marks=[];
      for(let c of line.match(tokens)||[]){
        if(c.length===1 && !inventory.has(c))c=' ';
        const {g,key,step,klass}=glyph(c);
        if(kern&&last&&klass)x+=lookup(last,klass,weight,widthAxis,state.bowl??50)/10;
        const movable=/^[\p{L}\p{N}]$/u.test(c);
        if(g.path)marks.push({x,g,key,dy:movable?seat[position%seat.length]:0});
        position=movable?position+1:0;
        x+=step+tracking;
        last=klass;
      }
      const width=line?x-tracking:0;
      widest=Math.max(widest,width);
      return {marks,width};
    });

    // Rotate about each cap centre. An occurrence's offsets stay fixed through
    // axis edits, resizes and highlights, including for repeated characters.
    let left=0,right=Math.max(1,widest),top=0,bottom=100+(lines.length-1)*advance;
    const paths=[],painted=[];
    const round=n=>Math.round(n*1e6)/1e6;
    lines.forEach(({marks,width},row)=>{
      const start=(widest-width)*align;
      for(const {x,g,key,dy} of marks){
        const {xMin,xMax,yMin,yMax}=g.bounds;
        const cx=mono?(xMin+xMax)/2:g.w/2;
        const fit=mono?Math.min(1,(pitch-4.4)/(xMax-xMin)):1;
        const angle=(turns[key]||0)*1.65*drift*Math.PI/180;
        const a=round(fit), b=round(fit*angle), skew=round(-fit*(angle+lean));
        const tx=round(start+x+(mono?pitch/2:side+cx)-a*cx-skew*50);
        const ty=round(row*advance-dy*drift/10+50-b*cx-a*50);
        left=Math.min(left,tx+a*xMin+Math.min(skew*yMin,skew*yMax));
        right=Math.max(right,tx+a*xMax+Math.max(skew*yMin,skew*yMax));
        top=Math.min(top,ty+a*yMin+Math.min(b*xMin,b*xMax));
        bottom=Math.max(bottom,ty+a*yMax+Math.max(b*xMin,b*xMax));
        const tint=key===highlightLetterOrNull?' fill="#ff602a"':'';
        painted.push({matrix:[a,b,skew,a,tx,ty],path:g.path});
        paths.push('<path'+tint+' transform="matrix('+[a,b,skew,a,tx,ty].join(' ')+')" d="'+g.path+'"/>');
      }
    });
    const view=[left,top,right-left,bottom-top];
    const width=view[2]*unit, height=view[3]*unit;
    const svg='<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" fill="currentColor" fill-rule="evenodd" width="'+width+'" height="'+height+'" viewBox="'+view.join(' ')+'">'+paths.join('')+'</svg>';
    // Canvas consumers receive exactly the same curves and placements.
    function paint(ctx,x,y,scale=1){
      ctx.save();
      ctx.translate(x,y);ctx.scale(unit*scale,unit*scale);ctx.translate(-left,-top);
      for(const mark of painted){
        ctx.save();ctx.transform(...mark.matrix);ctx.fill(new Path2D(mark.path),'evenodd');ctx.restore();
      }
      ctx.restore();
    }
    return {svg,width,height,cap:100*unit,stroke:stroke*unit,paint};
  }
  window.WWPlayDrawing={draw};
})();
