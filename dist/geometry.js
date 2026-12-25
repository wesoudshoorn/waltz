
const $=id=>document.getElementById(id),C=typeof ClipperLib!=='undefined'?ClipperLib:require('./clipper.js'),clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x)),round=x=>Math.round(x*100)/100;
const sets=[['Proportions',['weight','Stroke weight',2.5,24,10,.5,'%'],['width','Width',68,155,100,1,'%'],['space','Tracking',0,52,15,1,''],['gap','Line gap',12,100,42,1,'']],['Straight to round',['ends','Stroke ends',0,100,12],['join','Inside corners',0,100,30],['outer','Outer corners',0,100,14],['bowl','Bowl curvature',0,100,50]],['Cutter geometry',['cutterRadius','Cutter radius',0,12,3,.1,'u'],['insideAcute','Inside acute',0,200,100],['insideObtuse','Inside obtuse',0,200,100],['outsideAcute','Outside acute',0,200,100],['outsideObtuse','Outside obtuse',0,200,100],['terminalRadius','Terminal radius',0,6,.7,.1,'u']],['Signature shapes',['flat','A / V plateau',0,100,28],['bar','A crossbar height',18,55,31],['fork','Y fork height',15,65,40],['mid','M / W centre depth',38,88,72],['node','K junction height',35,72,57]],['Roll condition',['wear','Wear',0,100,0],['drift','Hand variation',0,100,4]]];
let defs=sets.flatMap(a=>a.slice(1)),base=Object.fromEntries(defs.map(a=>[a[0],a[4]])),s={...base},choices=[1,0,0,0,0,0,0],special='AYMWVNP',align=1,negative=false,showGuides=false,active=0,original=false;
const defaults=[1,0,0,0,0,0,0],names=[['Compact','Wide','Extended'],['Compact','Wide','Extended'],['Compact','Wide','Extended'],['Original','Classic','Wide','Extended'],['Compact','Wide','Extended'],['Flush','Projecting'],['Closed','Open']];
const presets=[['Mill name','HUTA KRÓL.'],['Beam','HUTA KRÓL. NP 28'],['Rail','P.K.P. ⑳ ⋮ 1937. S.\nHUTA KRÓL. ➳'],['Boxed 20','[20-37]'],['Letters','AYMWV NP 28'],['Spacing','HUTA VALLEY\nWAVE WAY ATLAS'],['Fox','THE QUICK BROWN FOX\nJUMPS OVER THE LAZY DOG'],['A-Z','ABCDEFGHIJKLM\nNOPQRSTUVWXYZ\n0123456789 ÓÖÜŁŚ'],['Digits','1234567890']];
const chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÓÖÜŁŚ.,-/:+%✕Ⓚ①⑳⋮→➳';
const coords=a=>a.map(([x,y])=>({X:Math.round(x*100),Y:Math.round(y*100)}));
function boolean(a,clip){
 let c=new C.Clipper(),out=[];c.AddPaths(a,C.PolyType.ptSubject,true);if(clip)c.AddPath(coords(clip),C.PolyType.ptClip,true);
 c.Execute(clip?C.ClipType.ctIntersection:C.ClipType.ctUnion,out,C.PolyFillType.pftNonZero,C.PolyFillType.pftNonZero);return out
}
// Cutter radius is measured directly in units per 100-unit cap height, independently
// of stroke weight. The angular construction is tangent to both adjacent segments.
function cornerInfo(poly,i,t,opt={},tips=[]){
 let pts=Array.isArray(poly[0])?poly:poly.map(q=>[q.X/100,q.Y/100]),n=pts.length;
 let [x,y]=pts[i],[a,b]=pts[(i+n-1)%n],[c,d]=pts[(i+1)%n],l=Math.hypot(a-x,b-y),r=Math.hypot(c-x,d-y);
 let inside=(x-a)*(d-y)-(y-b)*(c-x)<0,point=[x,y];
 if(l<.0001||r<.0001)return {point,pre:point,post:point,inside,terminal:false,angle:180,kind:'straight',requestedRadius:0,actualRadius:0,setback:0,limited:false};
 let dot=clamp(((a-x)*(c-x)+(b-y)*(d-y))/(l*r),-1,1),theta=Math.acos(dot),angle=theta*180/Math.PI;
 let terminal=!inside&&tips.some(([u,v])=>Math.hypot(u-x,v-y)<t*.79);
 let acute=inside?(opt.insideAcute??100):(opt.outsideAcute??100),obtuse=inside?(opt.insideObtuse??100):(opt.outsideObtuse??100);
 // Smooth across the right-angle transition, without moving joins or centerlines.
 let f=clamp((angle-77)/26),mult=(acute+(obtuse-acute)*f)/100;
 let radius=terminal?(opt.terminalRadius??(opt.ends??12)*.05):(opt.cutterRadius??(inside?(opt.join??30)*.15:(opt.outer??14)*.11))*mult;
 if(opt.wear&&!terminal){let contact=.32+.43*Math.exp(-(((y-47)/18)**2))+.57*Math.exp(-(((y-4)/10)**2))+.27*Math.exp(-(((y-95)/11)**2));radius+=opt.wear*.01*contact*(inside?1.6:1.25)}
 let tan=Math.tan(theta/2),desired=angle>177.5?0:radius/Math.max(.01,tan);
 let setback=Math.min(desired,l*.49,r*.49);
 let pre=[x+(a-x)*setback/l,y+(b-y)*setback/l],post=[x+(c-x)*setback/r,y+(d-y)*setback/r];
 return {point,pre,post,inside,terminal,angle,kind:terminal?'terminal':(inside?'inside':'outside')+' '+(angle<90?'acute':'obtuse'),requestedRadius:radius,actualRadius:setback*tan,setback,limited:setback<desired-.001};
}
function rounded(poly,t,opt,tips=[]){
 let pts=poly.map(q=>[q.X/100,q.Y/100]);
 return 'M'+pts.map((_,i)=>{
  let q=cornerInfo(pts,i,t,opt,tips);
  return q.pre.map(round).join(' ')+(q.setback>.02?' Q'+q.point.map(round).join(' ')+' '+q.post.map(round).join(' '):'')
 }).join(' L')+' Z';
}
// Keep the centre-line boxes through stroke expansion. Clipper supplies the
// exposed waist and its cutter limit, never the order or points of a curve.
// A segment contains [start,end] or [start,control,end] in drawing units.
function doubleBowlCurves(boxes,u,stem,mask,opt){
 const [upper,lower]=boxes, quarter=Math.PI/2;
 const reverse=run=>run.slice().reverse().map(s=>s.slice().reverse());
 const line=(a,b)=>[a,b];
 function join(...runs){
  // Straight slots (including zero length) are part of the variation model.
  const result=[];
  for(const run of runs){
   if(result.length)result.push(line(result.at(-1).at(-1),run[0][0]));
   result.push(...run);
  }
  result.push(line(result.at(-1).at(-1),result[0][0]));
  return result;
 }
 function arc(x,y,r,start,end){
  const point=(a,d=r)=>[x+d*Math.cos(a),y+d*Math.sin(a)];
  const step=(end-start)/3, d=r/Math.cos(step/2);
  return [0,1,2].map(i=>[point(start+i*step),point(start+(i+.5)*step,d),point(start+(i+1)*step)]);
 }
 function cutter(x,y,q,r,n){
  // Trim a single quadratic at equal parameter intervals by de Casteljau.
  const [dx,dy]=[[1,1],[-1,1],[-1,-1],[1,-1]][q];
  const a=q%2?[0,-dy*r]:[-dx*r,0], b=q%2?[dx*r,0]:[0,dy*r];
  const split=(t,v)=>[x,y].map((p,i)=>p+(1-t)*(1-v)*a[i]+t*v*b[i]);
  return Array.from({length:n},(_,i)=>{
   const t=i/n,v=(i+1)/n;
   return [split(t,t),split(t,v),split(v,v)];
  });
 }
 function hole({l,a,h,b,k}){
  const turns=[[h-u,a+u],[h-u,b-u],[l+u,b-u],[l+u,a+u]];
  const runs=turns.map(([x,y],q)=>{
   if(stem&&q>=2)return cutter(x,y,q,opt.cutterRadius,1);
   if(k<=u)return cutter(x,y,q,opt.cutterRadius,3);
   const r=k-u;
   return arc(x+(q<2?-r:r),y+(q===0||q===3?r:-r),r,(q-1)*quarter,q*quarter);
  });
  return reverse(join(...runs));
 }
 const s=upper.b, k=upper.k,j=lower.k, U=k+u,V=j+u;
 const A=upper.h-k,C=lower.h-j;
 // Intersect the two outer circles on the monotone part of both spans.
 const difference=y=>A+Math.sqrt(Math.max(0,U*U-(k+y)**2))-C-Math.sqrt(Math.max(0,V*V-(j-y)**2));
 let lo=Math.max(-u,-k),hi=Math.min(u,j);
 if(difference(lo)<0||difference(hi)>0)throw Error('Unbracketed bowl intersection');
 for(let i=0;i<52;i++){
  const y=(lo+hi)/2;
  if(difference(y)>0)lo=y;else hi=y;
 }
 const y=(lo+hi)/2, width=lower.l+lower.h;
 function side(left){
  const corners=mask.filter(c=>c.inside&&Math.abs(c.point[1]-s)<=u+.1&&(c.point[0]<width/2)===left);
  // Mask quantization can split the intersection across two neighbouring
  // vertices (Beam 8 at 600/80/25). Match the analytic intersection.
  if(!corners.length)throw Error('Missing exposed bowl waist');
  const hit=A+Math.sqrt(Math.max(0,U*U-(k+y)**2));
  const distance=({point:[x,v]})=>Math.hypot((left?width-x:x)-hit,v-s-y);
  const cut=corners.reduce((p,q)=>distance(p)<=distance(q)?p:q).setback;
  const a=Math.asin((k+y)/U)-cut/U, b=-Math.asin((j-y)/V)+cut/V;
  const top=arc(A,s-k,U,0,a),bottom=arc(C,s+j,V,b,0);
  const p=top.at(-1)[2],q=bottom[0][0];
  // Tangent directions are (-sin(angle),cos(angle)).
  const d=((q[0]-p[0])*Math.cos(b)+(q[1]-p[1])*Math.sin(b))/Math.sin(b-a);
  const waist=[p,[p[0]-d*Math.sin(a),p[1]+d*Math.cos(a)],q];
  const runs=[arc(A,upper.a+k,U,-quarter,0),[...top,waist,...bottom],arc(C,lower.b-j,V,0,quarter)];
  if(!left)return runs;
  return runs.reverse().map(run=>reverse(run).map(seg=>seg.map(([x,y])=>[width-x,y])));
 }
 const back=stem?[cutter(lower.l-u,lower.b+u,2,opt.terminalRadius,1),
                  cutter(upper.l-u,upper.a-u,3,opt.terminalRadius,1)]:side(true);
 return [join(...side(false),...back),hole(upper),hole(lower)];
}
function curvePath(rings){
 return rings.map(run=>'M'+run[0][0].join(' ')+run.map(seg=>
  seg.length===3?' Q'+seg[1].join(' ')+' '+seg[2].join(' '):' L'+seg[1].join(' ')).join('')+' Z').join(' ');
}
const weightMasters=[[100,2.5,100],[200,5,100],[300,7.5,100],[400,10,100],[500,11.25,100],[600,12.5,100],[700,13.75,100],[800,15,100],[900,19,105],[1000,23,119]];
function settings(weight=400,overrides={}){
 const w=clamp(+weight||400,100,1000);let i=Math.min(weightMasters.length-2,Math.floor((w-100)/100)),a=weightMasters[i],b=weightMasters[i+1],f=(w-a[0])/(b[0]-a[0]);
 let width=a[2]+(b[2]-a[2])*f,ratio=overrides.width??100;
 return {...base,weight:a[1]+(b[1]-a[1])*f,wear:0,drift:0,...overrides,width:width*clamp(+ratio,68,180)/100,axisWidth:ratio};
}
function effectiveStroke(o,f=1){return Math.min(o.weight*(1+.085*(o.wear||0)/100),24)*f}
function defaultAlt(ch){let b=ch.normalize('NFD')[0];return defaults[special.indexOf(b)]??1}
const glyphControls={
 A:['Crown plateau and crossbar'],V:['Vertex plateau'],Y:['Fork height and plateau'],M:['Centre depth'],W:['Centre depth'],K:['Arm junction'],B:['Bowl split'],P:['Bowl depth'],R:['Bowl and leg split'],E:['Middle arm height'],F:['Middle arm height'],H:['Crossbar height'],C:['Terminal aperture'],G:['Crossbar and terminal aperture'],S:['Bowl split and aperture'],'5':['Bowl split and aperture'],'8':['Bowl split'],'3':['Bowl split'],'2':['Upper arc depth'],'6':['Bowl entry'],'9':['Bowl entry'],O:['Bowl curvature'],'0':['Bowl curvature'],D:['Bowl curvature'],Q:['Bowl curvature'],U:['Bowl curvature'],J:['Bowl curvature'],N:['Diagonal terminal position']
};
function baseCharacter(ch){return ({Ł:'L',Đ:'D','Ø':'O','Ŧ':'T','Ħ':'H'})[ch]||ch.normalize('NFD')[0]||ch}
function resolveAlt(ch,o,alt){
 let key=baseCharacter(ch),ix=special.indexOf(key),max=ix<0?0:names[ix].length-1;
 let v=alt??o.glyphVariants?.[ch]??o.glyphVariants?.[key]??defaultAlt(ch);
 return ix<0?defaultAlt(ch):clamp(Math.round(+v||0),0,max);
}
function localOptions(ch,o){
 if(o._glyphLocal)return o;
 let key=baseCharacter(ch),width=o.glyphWidths?.[ch]??o.glyphWidths?.[key]??o.glyphWidth??100,
 ecc=o.glyphEccentricities?.[ch]??o.glyphEccentricities?.[key]??o.eccentricity??0;
 return {...o,_glyphLocal:true,glyphWidth:clamp(+width||100,65,180),eccentricity:clamp(+ecc||0,-100,100)};
}
function glyph(ch,o,alt,factor=1){
 o=localOptions(ch,o);alt=resolveAlt(ch,o,alt);
 let wear=o.wear/100,fade=(lo,hi)=>1-.19*clamp((wear-lo)/(hi-lo)),t=effectiveStroke(o,factor),u=t/2;
 let e=o.variantLock?0:o.eccentricity/100;
 // The open S/5 transitions need their available space at the heaviest cuts.
 if(ch==='S'||ch==='5')e*=1-clamp((t-12)/7);
 let opt={...o,ends:o.ends+(75-o.ends)*wear*.65};
 // Eccentricity edits the actual construction parameters, not an affine transform.
 o={...o,flat:clamp(o.flat+e*45,0,100),bar:clamp(o.bar+e*12,18,55),fork:clamp(o.fork+e*21,18,63),mid:clamp(o.mid+e*14,42,88),node:clamp(o.node+e*14,35,72),bowl:clamp(o.bowl+('O0DQUJCGS523689BPR'.includes(baseCharacter(ch))?e*30:0),0,100)};
 let c=({Ó:'O',Ö:'O',Ü:'U',Ł:'L',Ś:'S'})[ch]||ch;
 let w=({A:[78,105,128][alt],V:[78,105,128][alt],Y:[67,103,126][alt],M:o.classicM?97:[86,126,150][alt],W:[90,97,126,150][alt],I:t,J:53,K:55,L:55,T:74,O:65,Q:65,U:65,H:64,N:67,X:74,'1':39,'✕':102,'➳':570,'→':490,'⑳':221,'①':119,'Ⓚ':102,'.':t,',':t,'-':24,':':t,'⋮':32,'/':51,'%':85})[c]||61;
 // Signature eccentricity is a controlled move toward narrower balanced proportions
 // (negative) or a more emphatic industrial construction (positive). Explicit
 // forms retain their nominal families and the width axis remains independent.
 const widthSlope=({A:[.17,.10],V:[.09,.08],Y:[.06,.08],M:[.05,.07],W:[.05,.07]})[c];
 let eccWidth=widthSlope?1+e*widthSlope[e<0?0:1]:1;
 // The display set has a separate barred I. Width never fattens the normal I.
 if(c==='I'&&o.barredI)w=Math.max(t*2.45,63*o.width/100);
 if(c!='I')w=Math.max(t*1.15,w*o.width/100*o.glyphWidth/100*eccWidth);
 if(c==='M'||c==='W')w=Math.max(w,t*4.9);
 if(c==='4')w=Math.max(w,t*(3.55+clamp((t-15)/8)*.55));
 // Protect narrow counters and compressed proportions before weighting thick strokes.
 if('BDOPQR0689'.includes(c))w=Math.max(w,t*2.65+7);
 if('CGS235'.includes(c))w=Math.max(w,t*2.9+7);
 if(c==='A'||c==='V'||c==='Y')w=Math.max(w,t*3.3);
 if(c==='N')w=Math.max(w,t*3.05+8);
 if(c==='P'&&alt)w=Math.max(w,t*3.7);
 if(c==='1'&&o.studyK)w=Math.max(w,t*2.22);
 if(c==='K'&&o.studyK)w=Math.max(w*1.18,49,t*2.9);
 if(ch==' ')return {w:29+o.space,path:'',contours:[],skeleton:[],bounds:{xMin:0,xMax:0,yMin:0,yMax:0},profile:[]};
 let paths=[],tips=[],skeleton=[],a=u,b=w-u,h=w/2,z=100-u,m=50,rr=Math.min((b-a)*.5,6+o.bowl*.36),flat=Math.min((w-t)*.28,t*.25+o.flat*.19+alt*2.6)*(1-.16*wear);
 // RNDS interpolates about each cut’s actual, width-limited bowl.
 // Extend the vertical radius as the horizontal arc reaches the uprights.
 const blend=clamp(o.bowlBlend||0,-1,.2);
 // A heavier stroke needs more clearance in the two counters.
 const lift=clamp((o.barLift||0)/100,-1,1)*(7-3.5*clamp((t-15)/8));
 if(blend)rr+=((blend<0?Math.min(rr,6):(b-a)*.5)-rr)*Math.abs(blend);
 const taller=(r,limit)=>r+Math.max(0,Math.min(limit,r*r/u)-r)*Math.max(0,blend);
 function add(points,th=t,closed=false,trim=false){
 if(th<.15)return;
 points=points.filter((p,i)=>!i||Math.hypot(p[0]-points[i-1][0],p[1]-points[i-1][1])>.01);
 if(points.length<2)return;
 skeleton.push({points:points.map(p=>p.slice()),thickness:th,closed});
 let co=new C.ClipperOffset(3,.1),result=[];
 co.AddPath(coords(points),C.JoinType.jtMiter,closed?C.EndType.etClosedLine:C.EndType.etOpenButt);co.Execute(result,th*50);
 if(trim)result=boolean(result,[[-100,0],[w+100,0],[w+100,100],[-100,100]]);
 if(!closed)for(let [x,y] of [points[0],points.at(-1)])tips.push([x,trim?clamp(y,0,100):y]);
 paths.push(...result)}
 function line(...v){let p=[];for(let i=0;i<v.length;i+=2)p.push([v[i],v[i+1]]);add(p)}
 function arc(x,y,r,start,end,ry=r){return Array.from({length:11},(_,i)=>{let q=(start+(end-start)*i/10)*Math.PI/180;return [x+r*Math.cos(q),y+ry*Math.sin(q)]})}
 const bowls=o.nativeCurves&&(ch==='8'||ch==='B')?[]:null;
 function rect(l,top,r,bot,rad,th=t){let k=Math.max(.2,Math.min((r-l)/2,(bot-top)/2,rad)),ry='OQ0'.includes(c)?taller(k,(bot-top)/2):k;if(bowls)bowls.push({l,a:top,h:r,b:bot,k});add([...arc(r-k,top+ry,k,-90,0,ry),...arc(r-k,bot-ry,k,0,90,ry),...arc(l+k,bot-ry,k,90,180,ry),...arc(l+k,top+ry,k,180,270,ry)],th,true)}
 function dot(x,y,d=t){if(d>.2){let pts=arc(x,y,d/2,0,360);paths.push(coords(pts));skeleton.push({points:[[x,y]],thickness:d,closed:false})}}
 function bowl(y1,y2,right=b,open=0){let k=Math.min(rr,(y2-y1)/2,(right-a)*.7),ry=c==='D'?taller(k,(y2-y1)/2):k;if(bowls)bowls.push({l:a,a:y1,h:right,b:y2,k});add([[a,y1],...arc(right-k,y1+ry,k,-90,0,ry),...arc(right-k,y2-ry,k,0,90,ry),[a+open,y2]])}
 let stem=()=>line(a,100,a,0),top=()=>line(0,u,w,u),bottom=()=>line(0,z,w,z);
 switch(c){
 case '[':case ']':w=32;if(c==='[')line(w,u,u,u,u,z,w,z);else line(0,u,w-u,u,w-u,z,0,z);break;case 'A':case 'V':{
 if(c=='V'&&alt===0){
 let f=clamp(t*.12+e*4,t*.08,Math.min(h*.22,t*.62)),r=(h-f)/100,d=t*Math.hypot(1,r);
 paths.push(coords([[0,0],[Math.min(h-1,d),0],[h,Math.max(10,(h-d)/r)],[Math.max(h+1,w-d),0],[w,0],[h+f,100],[h-f,100]]));skeleton.push({points:[[d/2,0],[h,100-u],[w-d/2,0]],thickness:t,closed:false});tips.push([u,0],[w-u,0]);break}
 let dx=12*(h-flat-a)/z;let pts=[[a-dx,112],[h-flat,u],[h+flat,u],[b+dx,112]];
 add(c=='A'?pts:pts.map(([x,y])=>[x,100-y]),t,false,true);
 if(c=='A'){let y=100-o.bar-lift,x=a+(h-flat-a)*(o.bar+lift)/z;line(x,y,w-x,y)}break}
 case 'Y':{let y=100-o.fork,f=flat*[0,.7,1.4][alt],dx=12*(h-f-a)/y;add([[a-dx,-12],[h-f,y],[h+f,y],[b+dx,-12]],t,false,true);line(h,y,h,100);break}
 case 'M':case 'W':{
 if(c=='M'&&alt===0&&!o.classicM){stem();line(b,0,b,100);let y=Math.min(100-u*1.35,o.mid),f=Math.min(t*.08,1);let dx=12*(h-a-f)/(y-u);
 add([[a-dx,-12],[h-f,y],[h+f,y],[b+dx,-12]],t,false,true);break}
 if(c=='W'&&alt===0){let k=Math.min(t*.28,w*.035),y=100-o.mid;
 add([[a,-10],[a+1,z],[a+1+k,z],[h-k*.55,y],[h+k*.55,y],[b-1-k,z],[b-1,z],[b,-10]],t,false,true);break}
 if((c=='W'&&alt===1)||(c=='M'&&o.classicM)){
 // The same centreline in both orientations, including its plateau and
 // sloping feet. Reflect before offsetting and rounding each join.
 const k=w*.26,v=t*.16;
 const classic=[[a-(k-a)*.12,-11],[k-v,z],[k+v,z],[h-v,100-o.mid],[h+v,100-o.mid],[w-k-v,z],[w-k+v,z],[b+(k-a)*.12,-11]];
 add(c=='W'?classic:classic.map(([x,y])=>[x,100-y]),t,false,true);break}
 if(c=='W')alt--;
 let p=a+w*[.015,.115,.16][alt],k=Math.min(flat*.58,(h-p)*.32),y=clamp(o.mid+(alt===2?-13:0),30,90),dx=(p-a)*12/z;
 let pts=[[a-dx,112],[p,u],[p+k,u],[h-k,y],[h+k,y],[w-p-k,u],[w-p,u],[b+dx,112]];add(c=='M'?pts:pts.map(([x,y])=>[x,100-y]),t,false,true);break}
 case 'B':{let mid=clamp(48+e*8,u+t+6,z-t-6);stem();bowl(u,mid,b-1.7);bowl(mid,z);break}
 case 'S':case '5':{
 const split=49+e*4,r=Math.min((b-a)/2,(split-u)/2,(z-split)/2,Math.max(u+3,rr)),end=Math.max(u+r+1,Math.min(29,split-u-7));
 add([...(c==='S'?[[b,end],...arc(b-r,u+r,r,0,-90),...arc(a+r,u+r,r,-90,-180),...arc(a+r,split-r,r,180,90)]:[[w,u],[a,u],[a,split]]),...arc(b-r,split+r,r,-90,0),...arc(b-r,z-r,r,0,90),...arc(a+r,z-r,r,90,180),[a,100-end]]);break}
 case 'C':case 'G':{let k=Math.min(rr,(49-u)/2,21),v=[...arc(b-k,u+k,k,-90,0).reverse(),...arc(a+k,u+k,k,-90,-180)];
 {
   // A full butt end stops at upper, not another half-stroke beyond it.
   // Keep G's bar at 54% of the cap. A short tangent after the upper arc
   // prevents the stem from doubling back as the stroke grows.
   const upper=c==='G'?Math.max(u+k+1.5,Math.min(28+e*8,54-u-8)):Math.max(u+k+1.5,Math.min(28+e*8,70-t-8));
   const lower=c==='G'?54:Math.min(z-k-1.5,Math.max(72,Math.min(28+e*8,70-t-8)+t+7));
   add([[b,upper],...v,...arc(a+k,z-k,k,180,90),...arc(b-k,z-k,k,90,0),...(c==='G'?[[b,lower],[Math.max(a+t*.6,h),lower]]:[[b,lower]])]);
 }break}
 case 'D':stem();bowl(u,z);break
 case 'E':case 'F':{const bar=(o.shortE?44:48+e*10)-lift;stem();top();line(a,bar,w*(o.shortE?.60:.77),bar);if(c=='E')bottom();break}
 case 'H':{const bar=(o.highH?39:m+e*10)-lift;stem();line(a,bar,b,bar);line(b,0,b,100);break}
 case 'I':line(h,0,h,100);if(o.barredI){top();bottom()}break
 case 'J':case 'U':{
  const ry=taller(rr,(z-u)*.5);
  // Let the short return follow the lifted arc, avoiding a reversed segment.
  const start=c==='J'?Math.min(74,z-ry):0;
  add([[a,start],...arc(a+rr,z-ry,rr,180,90,ry),...arc(b-rr,z-ry,rr,90,0,ry),[b,0]]);break}
 case 'K':stem();
 if(o.studyK){
  const junction=100-o.node;
  // Keep perpendicular ends inside the cap and baseline without clipping.
  for(const edge of [0,100]){
   const dx=b-t*.86, span=Math.abs(edge-junction);
   let inset=0;
   for(let j=0;j<12;j++) inset=u*dx/Math.hypot(dx,span-inset);
   add([[t*.86,junction],[b,edge===0?inset:100-inset]]);
  }
  break
 }
 for(let y of [-8,108])add([[a,100-o.node],[b+8,y]],t,false,true);break
 case 'L':{
 if(o.beamReturns){
  // NP 28 and the 1936 rail show a short head and a return at the toe.
  // Measure the two head returns outwards from the stem, keeping their
  // projections equal. The toe grows with the span, with room for the
  // bottom notch in narrow black cuts. NP 28 has 7 and 12.49 units at 71.
  const inset=Math.max(4,Math.min(w*7/71,w-2*t-6.5,9.5)),head=t+2*inset;
  const toe=t+Math.max(6,Math.min(w*12.49/71,36-t,w-2*t-inset+3));
  line(inset+a,0,inset+a,z,w,z);line(0,u,head,u);line(b,100-toe,b,100);
 }else{stem();bottom()}
 break}
 case 'N':stem();if(alt){const inset=o.longN?7+t*.35:clamp(t+e*4,0,26);line(a,inset,b,100-inset)}else{let d=t*Math.hypot(1,(w-t)/100);let off=clamp(e*4,-4,4);let pts=coords([[0,Math.max(0,off)],[d,0],[w,100-Math.max(0,off)],[w-d,100]]);paths.push(pts);skeleton.push({points:[[a,0],[b,100]],thickness:t,closed:false})}line(b,0,b,100);break
 case 'O':case 'Q':case '0':rect(a,u,b,z,rr);if(c=='Q'){let inset=1-Math.SQRT1_2;line(b-rr*inset,z-taller(rr,(z-u)*.5)*inset,w+5,105)};break
 case 'P':case 'R':{let split=clamp(48+e*10,u+t+7,z-10);stem();bowl(u,split,b,c=='P'&&alt?Math.min(t*1.26,(b-a)*.44):0);if(c=='R')add([[h,split],[b+6,112]],t,false,true);break}
 case 'T':top();line(h,u,h,100);
 if(o.returnT){const end=Math.max(18,t+8);line(a,0,a,end);line(b,0,b,end)}
 break
 case 'X':case '✕':{
 if(c==='X'&&o.studyK){
  // Inset the centreline until the entire perpendicular end fits.
  let inset=0;
  for(let j=0;j<10;j++)inset=u*(b-a)/Math.hypot(b-a,100-2*inset);
  for(const x of [a,b])add([[x,inset],[w-x,100-inset]]);
  break
 }
 let y=c=='X'?49:46;for(let x of [a,b])add([[x,0],[h,y],[w-x,100]],t,false,c=='X');break}
 case 'Z':line(0,u,b,u,a,z,w,z);break
 case '1':
 if(o.studyK){
  // A single outline avoids the long offset miter at the flag/stem join.
  const shoulder=w-t*.78, rise=Math.min(24,shoulder*.77);
  const angle=Math.atan2(rise,shoulder),dx=t*Math.sin(angle),dy=t*Math.cos(angle);
  const inner=dy+(shoulder+dx-(w-t))*Math.tan(angle);
  paths.push(coords([[0,rise],[shoulder,0],[w,0],[w,100],[w-t,100],[w-t,inner],[dx,rise+dy]]));
  skeleton.push({points:[[dx/2,rise+dy/2],[b,u],[b,100]],thickness:t,closed:false});
  break
 }
 add([[a,24],[b,u],[b,100]],t,false,true);break
 case '2':{let y=clamp(28+e*8,u+4,38),k=Math.max(.5,Math.min(rr,y-u));add([[a,y],...arc(a+k,u+k,k,180,270),...arc(b-k,u+k,k,-90,0),...arc(b-k,29,k,0,50),[a,85],[a,z],[w,z]]);break}
 case '3':{
 const split=48+e*3,r=Math.min((b-a)/2,(split-u)/2,Math.max(u+4,rr)),end=Math.max(u+r+1,27),waist=w*.36;
 add([[a,end],...arc(a+r,u+r,r,180,270),...arc(b-r,u+r,r,-90,0),...arc(b-r,split-r,r,0,90),[waist,split]]);
 add([[waist,split],...arc(b-r,split+r,r,-90,0),...arc(b-r,z-r,r,0,90),...arc(a+r,z-r,r,90,180),[a,100-end]]);break}
 case '4':{
 const d=w*.714,bar=66;
 add([[a+w*.45,-10],[a,bar-6],[a,bar],[w,bar]],t,false,true);
 line(d,21,d,100);break}
 case '6':case '9':{
 const entry=46+e*3, k=Math.min((b-a)/2,(z-entry)/2,Math.max(u+4,rr)),r=Math.min(k,Math.max(10,entry-u-18)),end=Math.max(u+r+1,Math.min(24,entry-u-8));
 const pts=[[b,end],...arc(b-r,u+r,r,0,-90),...arc(a+k,u+k,k,-90,-180),[a,entry+k]];
 add(c==='6'?pts:pts.map(([x,y])=>[w-x,100-y]));rect(a,c==='6'?entry:u,b,c==='6'?z:100-entry,k);break}
 case '7':add([[0,u],[b,u],[w*.31-(b-w*.31)*12/z,112]],t,false,true);break
 case '8':{
 // Lower bowl remains slightly more generous, but cap/baseline strokes are equal.
 const split=clamp(48.5+e*9,u+t+5,z-t-5), inset=Math.min(1.5,t*.13);
 rect(a+inset,u,b-inset,split,rr,t);rect(a,split,b,z,rr,t);break
 }
 case '.':case ',':case ':':dot(h,z,t*(.55+.45*fade(.6,1)));if(c==',')line(h,z,0,112);if(c==':')dot(h,33);break
 case '-':line(0,m,w,m);break
 case '+':line(h,19,h,81);line(0,m,w,m);break
 case '/':line(a,100,b,0);break
 case '%':line(10,100,w-10,0);rect(3,3,w*.35,38,12,t*.66);rect(w*.65,62,w-3,97,12,t*.66);break
 case '⋮':for(let i=0;i<6;i++)dot(8+i%2*16,25+Math.floor(i/2)*22+i%2*6,t*.84*fade(.38,.62));break
 case '➳':case '→':{let q=t*.42;add([[0,50],[w,50]],q*fade(.33,.52));add([[w-108,28],[w,50],[w-108,72]],q*fade(.26,.42));if(c=='➳')for(let x of [0,33,66])add([[x,15],[x+43,50],[x,85]],q*fade(.19,.36));break}
 case '①':case '⑳':{
 let ring=c=='①',divider=ring?w:w*.475,th=Math.min(t*.72,divider*.098,10.5),border=th*.70,fw=border*fade(.2,.38);
 if(ring)rect(border/2,border/2,w-border/2,100-border/2,37,fw);
 else {rect(border/2,border/2,w-border/2,100-border/2,18,fw);add([[divider,border/2],[divider,100-border/2]],border*fade(.15,.29))}
 let clearance=(divider-border*1.5)*.109,left=border+clearance+th/2,right=divider-border*.5-clearance-th/2,
 span=(right-left-clearance-th)/2,top=border+10+th/2,bot=100-top,rad=Math.min(span/2,12),edge=left+span;
 let P=[[left,top+rad+4],...arc(left+rad,top+rad,rad,180,270),...arc(edge-rad,top+rad,rad,270,360),[edge,top+rad+2]];
 function bend(x1,y1,x2,y2){let [x,y]=P.at(-1);for(let i=1;i<=10;i++){let j=i/10,k=1-j;P.push([x*k*k+2*x1*k*j+x2*j*j,y*k*k+2*y1*k*j+y2*j*j])}}
 bend(edge,42,edge-span*.23,47);P.push([left+span*.22,bot-17]);bend(left,bot-11,left,bot-5);P.push([left,bot],[edge+th*.4,bot]);add(P,th);
 rect(right-span,top,right,bot,rad,th);break}
 case 'Ⓚ':add(arc(h,50,46,0,360),t*.75,true);line(h-15,21,h-15,79);line(h+17,21,h-15,48,h+17,79);break
 }
 let ac=t*.88*(.55+.45*fade(.47,.78));
 if(ch=='Ó'||ch=='Ś')add([[h-5,-9],[h+10,-24]],ac);
 if(ch=='Ö'||ch=='Ü')for(let x of [h-12,h+12])add([[x,-8],[x,-23]],ac);
 if(ch=='Ł')add([[-9,56],[35,34]],ac);
 let shape=boolean(paths).map(p=>C.Clipper.CleanPolygon(p,0.35)).filter(p=>p.length>=3&&Math.abs(C.Clipper.Area(p))>25),profile=[];
 if((c==='M'&&alt===0&&!o.classicM)||'KZ17'.includes(c))shape=boolean(shape,[[0,0],[w,0],[w,100],[0,100]]);
 if(shape.length)for(let y=1;y<100;y+=3){
 let l=w,r=0;
 for(let poly of shape){let last=poly.at(-1);for(let q of poly){if((q.Y>100*y)!=(last.Y>100*y)){let x=(last.X+(q.X-last.X)*(100*y-last.Y)/(q.Y-last.Y))/100;l=Math.min(l,x);r=Math.max(r,x)}last=q}}
 profile.push([l>w?0:l,r===0?0:w-r])}
 // Include extrema between scan lines, especially the 2.5-unit foot of L.
 if(o.studyK&&profile.length)for(const poly of shape)for(const p of poly){
  let band=profile[clamp(Math.round((p.Y/100-1)/3),0,profile.length-1)];
  band[0]=Math.min(band[0],p.X/100);band[1]=Math.min(band[1],w-p.X/100)
 }
 let contours=shape.map(p=>p.map(q=>[q.X/100,q.Y/100])),bounds=getBounds(contours);
 const cornerData=shape.map(p=>p.map((_,i)=>cornerInfo(p,i,t,opt,tips)));
 let curves,path;
 if(bowls){
  const exterior=shape.findIndex(p=>C.Clipper.Area(p)>0);
  curves=doubleBowlCurves(bowls,u,ch==='B',cornerData[exterior],opt);
  path=curvePath(curves);
  contours=samplePathContours(path,8);
  bounds=getBounds(contours);
 }
 else path=shape.map(p=>rounded(p,t,opt,tips)).join(' ');
 return {w,profile,path,contours,skeleton,bounds,tips,stroke:t,cornerData,curves};

}
let cache=new Map(),pending=0,timer,prev,altPending;

function boxNumber(raw,o){
 let parts=raw.slice(1).replace(']','').split('-'),gap=8,stroke=Math.min(8,o.weight*.49),pad=11,inner=78-stroke,sep=stroke+2*pad;
 let small={...o,wear:0,weight:Math.min(15,o.weight*.95),width:87,drift:0},scale=inner/100;
 let cells=parts.map(word=>{let x=0,d='';
 for(let c of word){let g=get(c,small,0);d+=g.path.replace(/(-?[\d.]+) (-?[\d.]+)/g,(_,a,b)=>round(x+a*scale)+' '+round((100-inner)/2+b*scale));x+=g.w*scale+gap}
 return {d,w:Math.max(x-gap,0)}});
 let widths=cells.map((c,i)=>c.w?c.w+sep:Math.max(94,(cells[0].w+sep)*1.1)),w=widths.reduce((a,b)=>a+b,0)+stroke;
 function rect(x,y,r,b,k){return 'M'+(x+k)+' '+y+' H'+(r-k)+' Q'+r+' '+y+' '+r+' '+(y+k)+' V'+(b-k)+' Q'+r+' '+b+' '+(r-k)+' '+b+' H'+(x+k)+' Q'+x+' '+b+' '+x+' '+(b-k)+' V'+(y+k)+' Q'+x+' '+y+' '+(x+k)+' '+y+' Z'}
 let path=rect(0,0,w,100,22),cursor=stroke/2;
 cells.forEach((g,i)=>{let l=cursor+stroke/2,r=cursor+widths[i]-stroke/2,rad=22-stroke;
 let a=i?3:rad,b=i===cells.length-1?rad:3;
 path+='M'+(l+a)+' '+stroke+' H'+(r-b)+' Q'+r+' '+stroke+' '+r+' '+(stroke+b)+' V'+(100-stroke-b)+' Q'+r+' '+(100-stroke)+' '+(r-b)+' '+(100-stroke)+' H'+(l+a)+' Q'+l+' '+(100-stroke)+' '+l+' '+(100-stroke-a)+' V'+(stroke+a)+' Q'+l+' '+stroke+' '+(l+a)+' '+stroke+' Z';
 path+=g.d.replace(/(-?[\d.]+) (-?[\d.]+)/g,(_,x,y)=>round(+x+l+pad)+' '+y);cursor+=widths[i]});
 let contours=samplePathContours(path);
 return {path,w,profile:[],contours,bounds:getBounds(contours),skeleton:[],stroke}
}
function samplePathContours(path,steps=5){
 // SVG contours generated by this engine are absolute M/L/H/V/Q/C/Z.
 const tok=path.match(/[MLHVQCZmlhvqcz]|-?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/g)||[];
 let out=[],ring=[],i=0,cmd='',x=0,y=0;
 const push=(u,v)=>{x=u;y=v;ring.push([x,y])};
 const close=()=>{if(ring.length>1)out.push(ring);ring=[]};
 while(i<tok.length){
  if(/[A-Za-z]/.test(tok[i])){
   cmd=tok[i++];if(cmd==='Z'||cmd==='z'){close();continue;}
  }
  if(i>=tok.length)break;
  const abs=cmd===cmd.toUpperCase(),cx=x,cy=y;
  const n=()=>+tok[i++],point=()=>{let u=n(),v=n();return [u+(abs?0:cx),v+(abs?0:cy)]};
  switch(cmd.toUpperCase()){
   case 'M':close();push(...point());cmd=abs?'L':'l';break;
   case 'L':push(...point());break;
   case 'H':{let u=n();push(u+(abs?0:cx),cy);break}
   case 'V':{let v=n();push(cx,v+(abs?0:cy));break}
   case 'Q':{let [a,b]=point(),[u,v]=point();for(let j=1;j<=steps;j++){let t=j/steps,k=1-t;push(k*k*cx+2*k*t*a+t*t*u,k*k*cy+2*k*t*b+t*t*v)}break}
   case 'C':{let [a,b]=point(),[c,d]=point(),[u,v]=point();for(let j=1;j<=steps;j++){let t=j/steps,k=1-t;push(k*k*k*cx+3*k*k*t*a+3*k*t*t*c+t*t*t*u,k*k*k*cy+3*k*k*t*b+3*k*t*t*d+t*t*t*v)}break}
   default:i++;
  }
 }
 close();return out
}
function getBounds(contours){
 let xs=[],ys=[];for(const p of contours||[])for(const q of p){xs.push(q[0]);ys.push(q[1])}
 return xs.length?{xMin:Math.min(...xs),xMax:Math.max(...xs),yMin:Math.min(...ys),yMax:Math.max(...ys)}:{xMin:0,xMax:0,yMin:0,yMax:0};
}
function get(c,o=base,alt,f=1){
 o=localOptions(c,o);alt=resolveAlt(c,o,alt);
 if(c.startsWith('[')&&c.length>1)return boxNumber(c,o);
 let key=JSON.stringify([c,alt,f,o]);
 if(!cache.has(key)){
  let g=null;
  if(typeof punctuationGlyph==='function')g=punctuationGlyph(c,o,alt,f);
  if(!g&&typeof accentedGlyph==='function')g=accentedGlyph(c,o,alt,f);
  if(!g&&typeof accentGlyph==='function')g=accentGlyph(c,o,alt,f);
  if(!g)g=glyph(c,o,alt,f);
  if(!g.contours)g.contours=samplePathContours(g.path||'');
  if(!g.skeleton)g.skeleton=[];
  if(!g.bounds)g.bounds=getBounds(g.contours);
  if(!g.profile)g.profile=[];
  if(!g.stroke)g.stroke=effectiveStroke(o,f);
  if(cache.size>(globalThis.WWPlayDrawing?480:6000))cache.clear();
  cache.set(key,g);
 }
 return cache.get(key);
}
function icon(c,alt){let g=get(c,s,alt);return '<svg viewBox="-9 -28 '+(g.w+18)+' 142"><path fill="currentColor" fill-rule="evenodd" d="'+g.path+'"/></svg>'}
function pair(prev,g,o){
 if(!prev?.profile?.length||!g.profile?.length)return 0;
 let min=Infinity,avg=0;
 prev.profile.forEach((p,i)=>{let d=p[1]+g.profile[i][0];avg+=Math.min(d,42)/33;
 for(let j=Math.max(0,i-4);j<=Math.min(32,i+4);j++){min=Math.min(min,p[1]+g.profile[j][0]+.3*(i-j)**2)}});
 let amount=.39*avg+.51*min,limit=min+Math.max(0,o.space*.43);
 return Math.max(0,Math.min(amount,limit,36*o.width/100))*(1-o.drift*.003)
}

const WaltzGeometry={
 base,defs,sets,settings,weightMasters,effectiveStroke,defaultAlt,glyph,get,pair,chars,special,names,defaults,coords,boolean,rounded,round,clamp,getBounds,samplePathContours,cornerInfo,glyphControls,resolveAlt,localOptions,variantInfo:Object.fromEntries([...special].map((c,i)=>[c,names[i]])),
 render(ch,weight=400,overrides={},alt){return get(ch,settings(weight,overrides),alt)}
};
globalThis.WaltzGeometry=WaltzGeometry;
if(typeof module!=='undefined'&&module.exports)module.exports=WaltzGeometry;
