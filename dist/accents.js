/* Waltz Works — Latin extension / Polish-first.
   Uses the actual Huta offset/boolean contours, cap metrics, weight and rounding.
   Sources: Adam Twardoch, Polish Diacritics: how to?
   https://www.twardoch.com/download/polishhowto/
   and Language Culture Type, pp. 154–157 (https://www.twardoch.com/download/pickled_text_free.pdf)
   This is a capitals display family. U+00D3 defaults to Polish kreska.
   For the conventional Western acute use {accentLanguage:'general'}; not a replacement font. */
const polishChars=[...'ĄĆĘŁŃÓŚŹŻ'];
const polishProofs=['ZAŻÓŁĆ GĘŚLĄ JAŹŃ.','HUTA KRÓLEWSKA','GÓRNY ŚLĄSK','ŁÓDŹ • ŚWIĘTOCHŁOWICE','WĄSKOTORÓWKA • ŻELAZO • DŹWIĘK','ŻÓŁTA STAL • ŁĄCZENIE SZYN','PÓŁNOC – PÓŁNOCNY ZACHÓD','ĄA ĘE ŁL ŃN ÓO ŚS ŹZ ŻZ','WŁ ŁW TŁ ŁT ŁY YŁ ZAŻ ÓW KÓ'];
const accentMarkNames={
 '\u0300':'grave','\u0301':'acute','\u0302':'circumflex','\u0303':'tilde','\u0304':'macron','\u0306':'breve','\u0307':'dot','\u0308':'diaeresis','\u030A':'ring','\u030B':'doubleacute','\u030C':'caron','\u0326':'commabelow','\u0327':'cedilla','\u0328':'ogonek'
};
const accentSpecial='ŁĐÐØÆŒÞẞ';
const accentChars=[...new Set([...Array.from({length:0x180-0xc0},(_,i)=>String.fromCodePoint(i+0xc0)),...'ȘȚǍǦǏǑǓǾǺǼẀẂẄỲẞ',...accentSpecial].filter(c=>{
 if(c!==c.toUpperCase()||c===c.toLowerCase())return false;
 if(accentSpecial.includes(c))return true;
 const [b,...marks]=[...c.normalize('NFD')];
 return /^[A-Z]$/.test(b)||accentSpecial.includes(b)?marks.length>0&&marks.every(m=>m in accentMarkNames):false;
}))].sort();
function accentQ(a,b,c,count=8){return Array.from({length:count+1},(_,i)=>{let t=i/count,u=1-t;return [u*u*a[0]+2*u*t*b[0]+t*t*c[0],u*u*a[1]+2*u*t*b[1]+t*t*c[1]]})}
function accentArc(x,y,rx,ry,a,b,n=16){return Array.from({length:n+1},(_,i)=>{let theta=(a+(b-a)*i/n)*Math.PI/180;return [x+rx*Math.cos(theta),y+ry*Math.sin(theta)]})}
function accentContourStroke(points,th,closed=false){
 if(th<.1||points.length<2)return [];
 const co=new C.ClipperOffset(3,.1),out=[];
 co.AddPath(coords(points),C.JoinType.jtMiter,closed?C.EndType.etClosedLine:C.EndType.etOpenButt);co.Execute(out,th*50);
 return out;
}
function accentRaw(c){return coords(c)}
function accentClean(p){return boolean(p).map(q=>C.Clipper.CleanPolygon(q,.35)).filter(q=>q.length>=3&&Math.abs(C.Clipper.Area(q))>18)}
function accentProfile(contours,w){
 return Array.from({length:33},(_,i)=>{let y=1+3*i,min=Infinity,max=-Infinity;
  for(let p of contours){let a=p.at(-1);for(let b of p){if((a[1]>y)!==(b[1]>y)){let x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]);min=Math.min(x,min);max=Math.max(x,max)}a=b}}
  return Number.isFinite(min)?[min,w-max]:[0,0];
 })
}
function accentBoundsShift(contours,dx=0,dy=0){return contours.map(p=>p.map(([x,y])=>[round(x+dx),round(y+dy)]))}
function accentSkeletonShift(skeleton,dx=0,dy=0){return (skeleton||[]).map(s=>({...s,points:s.points.map(([x,y])=>[x+dx,y+dy])}))}
function accentSpan(contours,y){
 let xs=[];for(let p of contours){let a=p.at(-1);for(let b of p){if((a[1]>y)!==(b[1]>y))xs.push(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]));a=b}}
 xs.sort((a,b)=>a-b);return Array.from({length:Math.floor(xs.length/2)},(_,i)=>[xs[2*i],xs[2*i+1]]);
}
function accentResult(raw,skeleton,w,o,t,tips=[],extra={}){
 let contours=raw.map(p=>p.map(q=>[q.X/100,q.Y/100]));let bb=getBounds(contours),dx=Math.max(0,-bb.xMin);
 if(dx>.01){contours=accentBoundsShift(contours,dx);raw=contours.map(accentRaw);skeleton=accentSkeletonShift(skeleton,dx);tips=tips.map(([x,y])=>[x+dx,y]);w+=dx;bb=getBounds(contours)}
 w=Math.max(w,bb.xMax);
 return {w,path:raw.map(p=>rounded(p,t,o,tips)).join(' '),contours,skeleton,bounds:bb,profile:accentProfile(contours,w),stroke:t,tips,cornerData:typeof cornerInfo==='function'?raw.map(p=>p.map((_,i)=>cornerInfo(p,i,t,o,tips))):[],...extra};
}
function accentBase(g,c){
 return g||glyph(c,base,defaultAlt(c));
}
function accentSpecialGlyph(c,o,alt,f=1){
 const t=effectiveStroke(o,f);
 let skeleton=[],parts=[],tips=[],w=0;
 const add=(points,th=t,closed=false)=>{
  parts.push(...accentContourStroke(points,th,closed));skeleton.push({points,thickness:th,closed});
  if(!closed)tips.push(points[0],points.at(-1))
 };
 const use=(g,dx=0,dy=0,clip=null)=>{
  let raw=g.contours.map(accentRaw);
  if(clip)raw=boolean(raw,clip);
  parts.push(...accentBoundsShift(raw.map(p=>p.map(q=>[q.X/100,q.Y/100])),dx,dy).map(accentRaw));
  skeleton.push(...accentSkeletonShift(g.skeleton,dx,dy));
  tips.push(...(g.tips||[]).map(([x,y])=>[x+dx,y+dy]));
 };
 if(c==='Ł'||c==='Đ'||c==='Ð'||c==='Ø'){
  // The slash already runs past both lines, and where it meets the bowl is set to the unit: Ø keeps the O that stops on them.
  const b=c==='Ł'?'L':c==='Ø'?'O':'D',g=glyph(b,c==='Ø'?{...o,overshoot:0}:o,defaultAlt(b),f);w=g.w;use(g);
  if(c==='Ł'){
   // Cross the L at the height of E's crossbar, rising ~30°, with right arm longer.
   let left=-Math.max(5,t*.38),right=w*.67,pivot=t/2,k=.55;
   add([[left,46+(pivot-left)*k],[right,46-(right-pivot)*k]],t*.78)
  }else if(c==='Ø'){
   // Native slash angle is taller than the Ł stroke and visibly traverses O.
   add([[w*.14,103],[w*.86,-3]],t*.78)
  }else{
   add([[-Math.max(5,t*.45),48],[w*.48,48]],t*.77)
  }
 }else if(c==='Æ'){
  let a=glyph('A',o,1,f),e=glyph('E',o,defaultAlt('E'),f),seam=a.w*.58;
  // Preserve A's cut left leg and crossbar, merge into actual E's left stem.
  use(a,0,0,[[-30,-5],[seam+t*.6,-5],[seam+t*.6,105],[-30,105]]);
  use(e,seam,0);w=seam+e.w;
 }else if(c==='Œ'){
  let a=glyph('O',o,defaultAlt('O'),f),e=glyph('E',o,defaultAlt('E'),f),seam=a.w-t*.88;
  use(a);use(e,seam);w=seam+e.w;
 }else if(c==='Þ'){
  let p=glyph('P',o,0,f),i=glyph('I',o,defaultAlt('I'),f);
  use(i);use(p,0,20,[[t*.62,-2],[p.w+8,-2],[p.w+8,64],[t*.62,64]]);
  w=p.w;
 }else if(c==='ẞ'){
  // Dedicated uppercase Eszett from the same centerline offset, radii and terminals.
  // Upper cap joins right on a diagonal, lower bowl remains distinct; not two stacked S.
  w=Math.max(73*o.width/100*(o.glyphWidth??100)/100,t*3.85);
  const st=t*.92,a=st/2,b=w-a,z=100-a,r=Math.min(20,(b-a)/3),k=Math.min(20,(z-47)/2);
  add([[a,100],...accentArc(a+r,a+r,r,r,180,270,12),[b-5,a],[b-5,20],[w*.56,47],[b-k,47],...accentArc(b-k,47+k,k,k,-90,0,12),...accentArc(b-k,z-k,k,k,0,90,12),[w*.40,z]],st);
 }else return null;
 let raw=accentClean(parts);return accentResult(raw,skeleton,w,o,t,tips,{baseCharacter:c,markNames:['special construction']});
}
function accentedGlyph(c,o=base,alt=defaultAlt(c),f=1){
 if(!accentChars.includes(c))return null;
 if(accentSpecial.includes(c))return accentSpecialGlyph(c,o,alt,f);
 const [b,...marks]=[...c.normalize('NFD')];
 if(!marks.length)return null;
 let g=accentSpecial.includes(b)?accentSpecialGlyph(b,o,alt,f):glyph(b,o,alt,f);
 if(!g?.contours?.length)return null;
 const t=effectiveStroke(o,f), ac=Math.max(1.15,Math.min(t*.75,14.4)), th=Math.max(1,Math.min(t*.69,13.0));
 let parts=[],skeleton=[],tips=[],w=g.w,merge=false;
 // Marks stand at one height. A round letter reaches past the cap line; its mark does not follow.
 let bb=getBounds(g.contours),cx=w/2,top=Math.round((bb.yMin+(g.rise||0))*100)/100-7-ac*.5;
 const add=(pts,weight=ac,closed=false)=>{
  parts.push(...accentContourStroke(pts,weight,closed));
  skeleton.push({points:pts,thickness:weight,closed});
  if(!closed)tips.push(pts[0],pts.at(-1));
 };
 const shape=(pts)=>{parts.push(accentRaw(pts));skeleton.push({points:pts,thickness:0,closed:true})};
 const dot=(x,y,diam)=>{
  // Dot accents use the same compact rectangular mark language, with subtly softened corners.
  let d=diam/2;shape([[x-d,y-d],[x+d,y-d],[x+d,y+d],[x-d,y+d]]);
 };
 for(const mark of marks){
  let name=accentMarkNames[mark],h=top,span=Math.max(9,Math.min(w*.22,20));
  if(name==='acute'||name==='grave'){
   const isPolish=name==='acute'&&'ĆŃÓŚŹ'.includes(c)&&(o.accentLanguage!=='general'||c!=='Ó');
   // Polish kreska rises more vertically and begins near the visual axis, rather than straddling it.
   let dx=isPolish?10.5:15.5,dy=isPolish?22:18,lowerX=isPolish?cx-1.2:cx-dx/2;
   if(name==='grave'){lowerX=cx+dx/2;dx=-dx}
   add([[lowerX,h],[lowerX+dx,h-dy]]);
  }else if(name==='circumflex'||name==='caron'){
   let rise=16;
   if(name==='circumflex')add([[cx-span,h],[cx,h-rise],[cx+span,h]]);
   else add([[cx-span,h-rise],[cx,h],[cx+span,h-rise]]);
  }else if(name==='tilde'){
   let p=[...accentQ([cx-span,h-3],[cx-span*.6,h-19],[cx,h-10]),...accentQ([cx,h-10],[cx+span*.6,h-1],[cx+span,h-15]).slice(1)];
   add(p,ac*.90)
  }else if(name==='macron'){
   let half=Math.max(11,span*.88);add([[cx-half,h-5],[cx+half,h-5]],ac*.88)
  }else if(name==='breve'){
   add(accentArc(cx,h-14,span,13,12,168,16),ac*.87)
  }else if(name==='dot'){
   dot(cx,h-6,Math.max(4.5,ac*1.13))
  }else if(name==='diaeresis'){
   let d=Math.max(4.5,ac*.95),off=Math.max(d*.96,Math.min(w*.19,14));
   dot(cx-off,h-6,d);dot(cx+off,h-6,d)
  }else if(name==='ring'){
   let r=Math.max(6.5,ac*.8),y=h-r-2;
   add(accentArc(cx,y,r,r,0,360,24).slice(0,-1),Math.min(ac*.7,r*.95),true)
  }else if(name==='doubleacute'){
   let offset=Math.max(9,ac*1.04),slope=12;
   for(let d of [-offset,offset])add([[cx+d-slope*.4,h],[cx+d+slope*.6,h-20]],ac*.86)
  }else if(name==='ogonek'){
   merge=true;
   // Select the right-hand ink at the baseline. Ą grows from the right stem,
   // Ę from the right end of the lower arm. A geometric hook ends inside the letter's width.
   // Obtain the actual ink interval inside the baseline, not a hardcoded anchor
   // on the advance width. Increase the start overlap as stroke expands.
   // Under a round foot that reaches past the baseline the tail starts as deep in the stroke as it did.
   let baseline=100+(g.fall||0)-Math.max(.65,Math.min(6,th*.42)),
       spans=accentSpan(g.contours,baseline),last=spans.at(-1)||[w*.70,w];
   let pad=Math.min((last[1]-last[0])*.43,th*.56),
       x=b==='E'?last[1]-pad:b==='A'?(last[0]+last[1])/2:
         b==='U'?last[1]-pad:(last[0]+last[1])/2;
   // The open, swept hook must never curl back into the stem at high weight.
   // Maintain a weight-dependent throat (at least one hook stroke) and reserve
   // a full stroke of depth below the baseline for the exit terminal.
   let depth=24+th*.95, bend=x-Math.max(8.5,th*.96),
       endX=b==='I'?x+Math.max(4,th*.40):Math.min(g.w-th*.50,x+Math.max(3.5,th*.39));
   let start=[x,baseline-th*.30],low=[bend,100+depth*.58],
       foot=[bend+Math.max(5.5,th*.51),100+depth*.91],
       finish=[endX,100+depth*.73];
   let pts=[...accentQ(start,[x+.4,106+(g.fall||0)],low,12),
      ...accentQ(low,[bend-1.8,100+depth*.94],foot,12).slice(1),
      ...accentQ(foot,[endX-1,100+depth*.91],finish,12).slice(1)];
   add(pts,th)
   // A's tail is a continuation of the right leg, not a separate mark
   // attached to a still-present full-width terminal. Bridge the actual
   // terminal width into the thinner swept hook, tapering just below the
   // baseline rather than leaving a spike/skirt at the joint.
   if(b==='A'||b==='I'){
    let root=accentSpan(g.contours,99.85).at(-1);
    if(root){
     let y=100+Math.max(.9,th*.36),
         q=pts.reduce((best,p)=>Math.abs(p[1]-y)<Math.abs(best[1]-y)?p:best,pts[0]),
         hw=th*.47;
     shape([[root[0],99.85],[root[1],99.85],[q[0]+hw,y],[q[0]-hw,y]]);
    }
   }
  }else if(name==='cedilla'){
   merge=true;
   let x=cx,depth=21+th*.68,start=[x,96+(g.fall||0)],k=Math.max(6,th*.6);
   add([...accentQ(start,[x+1,108+(g.fall||0)],[x-k,112]),...accentQ([x-k,112],[x+k+1,111],[x+k,100+depth*.70]).slice(1),...accentQ([x+k,100+depth*.70],[x+1,100+depth],[x-k,100+depth*.88]).slice(1)],th*.82)
  }else if(name==='commabelow'){
   let x=cx,y=109,d=Math.max(4.8,th*.85);
   add([[x+2,y],[x+1,y+d],[x-4,y+d+7]],d)
  }
  if(!['ogonek','cedilla','commabelow'].includes(name)){
   let a=parts.flat();if(a.length)top=Math.min(...a.map(p=>p.Y/100))-7-ac*.5
  }
 }
 if(!parts.length)return null;
 const markNames=marks.map(m=>accentMarkNames[m==='\u0301'?'\u0301':m]),info={baseCharacter:b,markNames};
 if(merge){
  const raw=accentClean([...g.contours.map(accentRaw),...parts]);
  return accentResult(raw,[...(g.skeleton||[]),...skeleton],w,o,t,[...(g.tips||[]),...tips],info)
 }
 // Independent accents are not merged or recreated: preserve exact original glyph path.
 let raw=accentClean(parts),accContours=raw.map(p=>p.map(q=>[q.X/100,q.Y/100])),contours=[...g.contours,...accContours];
 let next=getBounds(contours);
 if(next.xMin<0||next.xMax>w){
  // Expand narrow base glyphs (I/İ etc.) to avoid clipping/mark collisions.
  // For nonjoined parts this still leaves all original skeleton geometry intact.
  return accentResult([...g.contours.map(accentRaw),...raw],[...(g.skeleton||[]),...skeleton],w,o,t,[...(g.tips||[]),...tips],info);
 }
 let path=raw.map(p=>rounded(p,ac,o,tips)).join(' ');
 return {...g,path:g.path+' '+path,contours,skeleton:[...(g.skeleton||[]),...skeleton],bounds:next,tips:[...(g.tips||[]),...tips],cornerData:[...(g.cornerData||[]),...(typeof cornerInfo==='function'?raw.map(p=>p.map((_,i)=>cornerInfo(p,i,ac,o,tips))):[])],...info};
}
const accentGlyph=accentedGlyph;
Object.assign(WaltzGeometry,{accentChars,polishChars,polishProofs,accentedGlyph});
