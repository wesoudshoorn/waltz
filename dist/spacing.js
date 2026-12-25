// Same edge classes and axis order as development-display/spacing.py.
(()=>{
 'use strict';
 const {axes,pairs,tail:tails,previous}=window.WWSpacingData;
 const base=c=>c.normalize('NFD')[0]||'';
 function group(c,cut='poster',v=0){
  if(c.length!==1)return '';
  const k=base(c);
  if(k==='L'&&(v===2||!v&&cut==='beam'&&c==='L'))return 'l';
  if(k==='T')return v?'x':cut==='beam'?'t':'T';
  if(k==='K'&&cut==='beam'&&!v)return 'k';
  if(k==='I'&&v)return 'i';
  if(k==='O'&&cut==='beam')return 'o';
  return v&&'AVWY'.includes(k)?k.toLowerCase():k;
 }
 function mix(axis,x,stops=axes[axis]){
  const i=stops.findIndex(t=>t>=x);
  if(i<=0)return [[i===0?0:stops.length-1,1]];
  if(stops[i]===x)return [[i,1]];
  // Use the font's normalized 2.14 coordinate precision, including
  // at the intermediate 800 and 900 masters.
  const origin=stops[1],span=x>origin?stops.at(-1)-origin:origin-stops[0];
  const coord=v=>Math.round(16384*(v-origin)/span);
  const f=(coord(x)-coord(stops[i-1]))/(coord(stops[i])-coord(stops[i-1]));
  return [[i-1,1-f],[i,f]];
 }
 function lookup(a,b,w=750,d=100,r=50){
  if(a==='k'&&b==='I')return 0;
  const array=pairs[(a==='k'?'K':a)+(b==='k'?'K':b)];
  if(!Array.isArray(array))return array||0;
  let value=0;
  for(const [i,x] of mix(0,w))for(const [j,y] of mix(1,d))for(const [k,z] of mix(2,r))
   value+=x*y*z*array[(i*axes[1].length+j)*axes[2].length+k];
  return Math.round(value);
 }
 const tail=w=>Math.round(mix(0,w).reduce((n,[i,x])=>n+x*tails[i],0));
 const prior=(a,b)=>previous[base(a)+base(b)]||0;
 window.WWSpacing={group,lookup,mix,tail,prior};
})();
