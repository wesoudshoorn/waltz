// The flange, stem and crossbars use one registered outline. The other
// letters retain their HarfBuzz advances and enter on the same baseline.
(() => {
 'use strict';
 const smooth=(a,b,t)=>{const k=Math.min(1,Math.max(0,(t-a)/(b-a)));return k*k*k*(10+k*(-15+6*k))};
 const mix=(a,b,k)=>a+(b-a)*k;
 const ink='#111210', hot='#ff5b21';
 const mark=(path,x,y,s,color)=>'<path d="'+path+'" fill="'+color+'" transform="translate('+x+' '+y+') scale('+s+')"/>';
 const split=.68;
 function headline(q,w,h){
  const [top,bottom]=beamHeadline;
  const width=Math.min(.91*w,1.67*h);
  const upper=width/top.width, lower=width/(bottom.width+226);
  const gap=upper*83, y=h/2-(lower*1000+gap)*.5;
  const tuck=smooth(.035,.57,q), lift=smooth(.31,.76,q);
  const cap=mix(beamProfile.capHeight(w,h),upper*1000,tuck);
  const cy=mix(h/2,y,lift);
  const anchor=top.glyphs[2][1];
  const cx=w/2+anchor*upper*tuck;
  let svg=mark(beamProfile.letterPath,cx,cy,cap/1000,ink);
  for(const [char,x,gw,d] of top.glyphs){
   if(char==='I')continue;
   const sign=Math.sign(x-anchor);
   const settle=smooth(.08,.67,q);
   const shift=sign*(1-settle)*w*.67;
   svg+=mark(d,cx+(x-anchor)*cap/1000+shift,cy,cap/1000,ink);
  }
  const base=y+upper*500+gap, mid=base+lower*500;
  svg+='<defs><clipPath id="rise"><rect x="0" y="'+(base-lower*27)+'" width="'+w+'" height="'+lower*1050+'"/></clipPath></defs><g clip-path="url(#rise)">';
  bottom.glyphs.forEach(([,x,,d],j)=>{
   const start=.39+j*.035;
   const f=smooth(start,start+.34,q);
   if(f>0)svg+=mark(d,w/2+(x-113)*lower,mid+lower*1080*(1-f),lower,ink);
  });
  const point=lower*166*smooth(.83,.95,q);
  svg+='<rect x="'+(w/2+width/2-point)+'" y="'+(base+lower*1000-point)+'" width="'+point+'" height="'+point+'" fill="'+hot+'"/></g>';
  return svg;
 }
 function frame(value,w,h){
  const t=Math.min(1,value/split);
  if(value>split)return headline((value-split)/(1-split),w,h);
  let svg=beamProfile(t,w,h);
  const amount=smooth(.58,.64,t)*(1-smooth(.91,.976,t));
  if(amount>0){
   const portrait=w/h<1.25, label=t<.81?'NP 28':'BARRED I';
   const x=.038*w, y=portrait?.93*h:.50*h, sz=Math.min(w*.048,h*.054);
   svg+='<g fill="'+ink+'" opacity="'+amount+'" font-family="Work, sans-serif" font-size="'+sz+'" font-weight="820">'+
    '<text x="'+x+'" y="'+y+'">'+label+'</text><text text-anchor="end" x="'+(w-x)+'" y="'+y+'" letter-spacing=".04em" font-size="'+Math.max(14,sz*.61)+'" font-weight="530">'+(t<.81?'MILLIMETRES':'FONT UNITS')+'</text></g>';
  }
  return svg;
 }
 globalThis.beamSequence = {frame,paper:t=>smooth(.03,.20,t/split)};
})();
