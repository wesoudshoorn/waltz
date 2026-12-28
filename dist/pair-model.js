(()=>{
 'use strict';
 const {alphabet,poster,beam,weights,limits}=window.WWProfiles;
 const {group,mix,lookup,prior,tail}=window.WWSpacing;
 const shortlist='KI IL LN LT ST EA AA AT TH PA LI FO OV VO TA TS TE LA AV WA LY ŁT ŚT ÓV QI QU'.split(' ');
 const words={FO:'FORGED',KI:'KILN',LN:'KILN',FJ:'FJORD',LT:'WALTZ WORKS',ST:'STAINLESS',EA:'HEAT',AA:'AARHUS',AT:'PLATE',TH:'THE MILL',PA:'PATTERN',IL:'MILL',LI:'LINE',OV:'OVERLOAD',VO:'VOLT',TA:'STAL',TS:'BOLTS',TE:'STEEL',LA:'LAST',AV:'HEAVY',WA:'WALTZ',LY:'PLY',ŁT:'KSZTAŁT',QI:'QIN',QU:'QUENCH',LV:'VALVE',LW:'RAILWAY',LO:'BLOOM',TO:'TOOL',VA:'VALVE',FA:'FACTORY',AY:'RAILWAY',YO:'YOKE',TR:'TRADE',TY:'TYPE',TW:'TWIST',AL:'METAL',II:'VIII',ET:'METAL',TT:'CUTTING',OT:'HOT',OK:'COKE',KO:'KOPALNIA',ŁÓ:'ŁÓDŹ',ÓŁ:'STÓŁ',ĄT:'KĄT',PĄ:'PĄK',ŚL:'ŚLĄSK',LĄ:'ŚLĄSK',ŻE:'ŻELAZO',ŹN:'KUŹNIA',ĘŚ:'CZĘŚĆ',ŚĆ:'CZĘŚĆ',GĘ:'GĘSTY',ŃS:'GDAŃSK',OŚ:'OŚ',ZŁ:'ZŁOM',ĄĆ:'CIĄĆ',ŻÓ:'ŻÓŁTY',ŃC:'KOŃCE'};
 const hint={
  LT:'Watch the foot of L under the T. Compare the space beside the stem with the space above the foot.',
  ST:'Check the curve just below the T bar. Then read the whole word at a smaller size.',
  EA:'Look at the bottom bar of E. Closing the white triangle too far makes the feet touch.',
  AA:'The two feet are closest. Leave daylight between them, even in a heavy headline.',
  AT:'Let the bar of T sit above the diagonal of A. Check the top corner before tightening more.',
  TH:'Compare the short gap beside the T bar with the space between the two stems.',
  PA:'Tuck the diagonal of A under the bowl. Keep some air where the two curves approach.',
  KI:'Look at both diagonal ends beside the I. The space between them makes the gap feel larger.',
  LN:'Check the gap at the foot of L. The open space above it can make N look too far away.',
  IL:'Check the two parallel stems. Too little space makes the I look like part of the L.',
  LI:'Reverse the order and check the lower gap between the foot and the I.',
  FO:'Check the end of the middle arm against the curve of O. Compare the white space under the F with the gap before R.',
  OV:'Look at the shoulder of O where it approaches V. The opening below it can be deceptive.',
  QU:'The tail of Q reaches under its neighbour. Check the heavy end before closing the gap.',
  QI:'The tail needs room beside a straight stem. Check the baseline at weight 1000.'
 };
 function proof(pair){
  const word=words[pair]||Object.values(words).find(s=>s.includes(pair));
  return word&&word!==pair?word:'H'+pair+'H  O'+pair+'O';
 }
 function edges(c,cut,samples){
  const rows=(cut==='beam'&&beam[c])||poster[c],v=new Float64Array(81);
  for(const [index,amount] of samples){
   const row=rows[index];
   for(let n=0;n<v.length;n++)v[n]+=row[n]*amount;
  }
  return {width:v[0],left:v.slice(1,41),right:v.slice(41),key:group(c,cut)};
 }
 function measure(cut,w,d){
  const letters={},pairs={};
  const samples=[];
  for(const [i,x] of mix(0,w,weights))for(const [j,y] of mix(1,d))samples.push([3*i+j,x*y]);
  for(const c of alphabet)letters[c]=edges(c,cut,samples);
  let index=0;
  // Limit the contribution of deep pockets. Use the same slope in both
  // directions and retain the minimum separately for pinched junctions.
  const gap=new Float64Array(40);
  for(const a of alphabet)for(const b of alphabet){
   const A=letters[a],B=letters[b],kern=lookup(A.key,B.key,w,d,50);
   let min=kern;
   for(const [k,amount] of samples)min+=limits[cut][k][index]*amount;
   index++;
   for(let i=0;i<40;i++){
    gap[i]=A.right[i]+B.left[i]+kern;
   }
   for(let i=1;i<40;i++)gap[i]=Math.min(gap[i],gap[i-1]+12);
   for(let i=38;i>=0;i--)gap[i]=Math.min(gap[i],gap[i+1]+12);
   let area=0;
   for(const n of gap)area+=Math.min(n,min+190);
   const air=Math.round(.7*area/40+.3*min);
   const old=prior(a,b),change=kern-old+(a==='Q'?tail(w):0);
   pairs[a+b]={pair:a+b,kern,min:Math.round(min),air,old,change};
  }
  const reference=pairs.HH.air;
  for(const p of Object.values(pairs)){
   p.score=Math.round(Math.max(Math.abs(p.air-reference),1.6*(reference-p.min)));
  }
  return {letters,pairs,reference};
 }
 function rank(pairs,mode){
  if(mode==='short')return shortlist.map(k=>pairs[k]);
  const list=Object.values(pairs).filter(p=>mode!=='polish'||/[^A-Z]/.test(p.pair));
  const by={open:(a,b)=>b.air-a.air,tight:(a,b)=>a.min-b.min,change:(a,b)=>Math.abs(b.change)-Math.abs(a.change),alpha:(a,b)=>0};
  // Collapse repeated accent classes for quick review, keeping every combination searchable.
  const keep=mode==='polish'||mode==='alpha'?list:list.filter(p=>/^[A-ZŁ]{2}$/.test(p.pair));
  return keep.sort(by[mode]||((a,b)=>b.score-a.score));
 }
 window.WWPairModel={alphabet,measure,rank,proof,hint,shortlist};
})();
