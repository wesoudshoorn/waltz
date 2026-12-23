(function(){

const $=id=>document.getElementById(id),C=typeof ClipperLib!=='undefined'?ClipperLib:require('./clipper.js'),clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x)),round=x=>Math.round(x*100)/100;
const sets=[['Proportions',['weight','Stroke weight',2.5,24,10,.5,'%'],['width','Width',68,155,100,1,'%'],['space','Tracking',0,52,15,1,''],['gap','Line gap',12,100,42,1,'']],['Straight to round',['ends','Stroke ends',0,100,12],['join','Inside corners',0,100,30],['outer','Outer corners',0,100,14],['bowl','Bowl curvature',0,100,50]],['Signature shapes',['flat','A / V plateau',0,100,28],['bar','A crossbar height',18,55,31],['fork','Y fork height',15,65,40],['mid','M / W centre depth',38,88,72],['node','K junction height',35,72,57]],['Roll condition',['wear','Wear',0,100,0],['drift','Hand variation',0,100,4]]];
let defs=sets.flatMap(a=>a.slice(1)),base=Object.fromEntries(defs.map(a=>[a[0],a[4]])),s={...base},choices=[1,0,0,0,0,0,0],special='AYMWVNP',align=1,negative=false,showGuides=false,active=0,original=false;
const defaults=[1,0,0,0,0,0,0],names=[['Compact','Wide','Extended'],['Compact','Wide','Extended'],['Compact','Wide','Extended'],['Original','Classic','Wide','Extended'],['Compact','Wide','Extended'],['Flush','Projecting'],['Closed','Open']];
const presets=[['Mill name','HUTA KRÓL.'],['Beam','HUTA KRÓL. NP 28'],['Rail','P.K.P. ⑳ ⋮ 1937. S.\nHUTA KRÓL. ➳'],['Boxed 20','[20-37]'],['Letters','AYMWV NP 28'],['Spacing','HUTA VALLEY\nWAVE WAY ATLAS'],['Fox','THE QUICK BROWN FOX\nJUMPS OVER THE LAZY DOG'],['A-Z','ABCDEFGHIJKLM\nNOPQRSTUVWXYZ\n0123456789 ÓÖÜŁŚ'],['Digits','1234567890']];
const chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÓÖÜŁŚ.,-/:+%✕Ⓚ①⑳⋮→➳';
const coords=a=>a.map(([x,y])=>({X:Math.round(x*100),Y:Math.round(y*100)}));
function boolean(a,clip){
 let c=new C.Clipper(),out=[];c.AddPaths(a,C.PolyType.ptSubject,true);if(clip)c.AddPath(coords(clip),C.PolyType.ptClip,true);
 c.Execute(clip?C.ClipType.ctIntersection:C.ClipType.ctUnion,out,C.PolyFillType.pftNonZero,C.PolyFillType.pftNonZero);return out
}
function rounded(poly,t,opt,tips){
 let pts=poly.map(q=>[q.X/100,q.Y/100]),n=pts.length;
 let corners=pts.map(([x,y],i)=>{
 let [a,b]=pts[(i+n-1)%n],[c,d]=pts[(i+1)%n],l=Math.hypot(a-x,b-y),r=Math.hypot(c-x,d-y),inside=(x-a)*(d-y)-(y-b)*(c-x)<0;
 if(l<.0001||r<.0001)return round(x)+' '+round(y);
 let end=!inside&&tips.some(([u,v])=>Math.hypot(u-x,v-y)<t*.79);
 let rad=inside?opt.join*.015*t:end?opt.ends*.005*t:opt.outer*.011*t;
 if(opt.wear&&!end){
 let contact=.32+.43*Math.exp(-(((y-47)/18)**2))+.57*Math.exp(-(((y-4)/10)**2))+.27*Math.exp(-(((y-95)/11)**2));
 let ax=(a-x)/l,ay=(b-y)/l,bx=(c-x)/r,by=(d-y)/r;
 let corner=Math.sqrt(Math.max(0,(1+ax*bx+ay*by)/2));
 let setback=Math.min(1.85,corner/Math.sqrt(Math.max(.06,1-corner*corner)));
 rad+=opt.wear*.01*contact*t*(inside?1.05:.83)*setback;
 }
 let dist=Math.min(rad,l*.4999,r*.4999);if(end)dist=Math.min(rad,l*.5,r*.5)
 let pre=[x+(a-x)*dist/l,y+(b-y)*dist/l],post=[x+(c-x)*dist/r,y+(d-y)*dist/r];
 return pre.map(round).join(' ')+(dist>.02?' Q'+round(x)+' '+round(y)+' '+post.map(round).join(' '):'')
 });return 'M'+corners.join(' L')+' Z'
}
const weightMasters=[[100,2.5,100],[200,5,100],[300,7.5,100],[400,10,100],[500,11.25,100],[600,12.5,100],[700,13.75,100],[800,15,100],[900,19,105],[1000,23,119]];
function settings(weight=400,overrides={}){
 const w=clamp(+weight||400,100,1000);let i=Math.min(weightMasters.length-2,Math.floor((w-100)/100)),a=weightMasters[i],b=weightMasters[i+1],f=(w-a[0])/(b[0]-a[0]);
 return {...base,weight:a[1]+(b[1]-a[1])*f,width:a[2]+(b[2]-a[2])*f,wear:0,drift:0,...overrides};
}
function effectiveStroke(o,f=1){return Math.min(o.weight*(1+.085*(o.wear||0)/100),24,o.width*.255)*f}
function defaultAlt(ch){let b=ch.normalize('NFD')[0];return defaults[special.indexOf(b)]??1}
function glyph(ch,o,alt=defaultAlt(ch),factor=1){
 let wear=o.wear/100,fade=(lo,hi)=>1-.19*clamp((wear-lo)/(hi-lo)),t=effectiveStroke(o,factor),u=t/2;
 let opt={...o,ends:o.ends+(75-o.ends)*wear*.65};
 let c=({Ó:'O',Ö:'O',Ü:'U',Ł:'L',Ś:'S'})[ch]||ch;
 let w=({A:[78,105,128][alt],V:[78,105,128][alt],Y:[67,103,126][alt],M:[86,126,150][alt],W:[90,97,126,150][alt],I:t,J:53,K:55,L:55,T:74,O:65,Q:65,U:65,H:64,N:67,X:74,'1':39,'✕':102,'➳':570,'→':490,'⑳':221,'①':119,'Ⓚ':102,'.':t,',':t,'-':24,':':t,'⋮':32,'/':51,'%':85})[c]||61;
 if(c!='I')w=Math.max(t*1.15,w*o.width/100);
 if(c==='M'||c==='W')w=Math.max(w,t*4.9);
 if(c==='4')w=Math.max(w,t*(3.55+clamp((t-15)/8)*.55));
 // Protect narrow counters and compressed proportions before weighting thick strokes.
 if('BDOPQR0689'.includes(c))w=Math.max(w,t*2.65+7);
 if(c==='A'||c==='V'||c==='Y')w=Math.max(w,t*3.3);
 if(ch==' ')return {w:29+o.space,path:'',contours:[],skeleton:[],bounds:{xMin:0,xMax:0,yMin:0,yMax:0},profile:[]};
 let paths=[],tips=[],skeleton=[],a=u,b=w-u,h=w/2,z=100-u,m=50,rr=Math.min((b-a)*.5,6+o.bowl*.36),flat=Math.min((w-t)*.28,t*.25+o.flat*.19+alt*2.6)*(1-.16*wear);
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
 function rect(l,top,r,bot,rad,th=t){let k=Math.max(.2,Math.min((r-l)/2,(bot-top)/2,rad));add([...arc(r-k,top+k,k,-90,0),...arc(r-k,bot-k,k,0,90),...arc(l+k,bot-k,k,90,180),...arc(l+k,top+k,k,180,270)],th,true)}
 function dot(x,y,d=t){if(d>.2){let pts=arc(x,y,d/2,0,360);paths.push(coords(pts));skeleton.push({points:[[x,y]],thickness:d,closed:false})}}
 function bowl(y1,y2,right=b,open=0){let k=Math.min(rr,(y2-y1)/2,(right-a)*.7);add([[a,y1],...arc(right-k,y1+k,k,-90,0),...arc(right-k,y2-k,k,0,90),[a+open,y2]])}
 let stem=()=>line(a,100,a,0),top=()=>line(0,u,w,u),bottom=()=>line(0,z,w,z);
 switch(c){
 case '[':case ']':w=32;if(c==='[')line(w,u,u,u,u,z,w,z);else line(0,u,w-u,u,w-u,z,0,z);break;case 'A':case 'V':{
 if(c=='V'&&alt===0){
 let f=t*.12,r=(h-f)/100,d=t*Math.hypot(1,r);
 paths.push(coords([[0,0],[Math.min(h-1,d),0],[h,Math.max(10,(h-d)/r)],[Math.max(h+1,w-d),0],[w,0],[h+f,100],[h-f,100]]));skeleton.push({points:[[d/2,0],[h,100-u],[w-d/2,0]],thickness:t,closed:false});tips.push([u,0],[w-u,0]);break}
 let dx=12*(h-flat-a)/z;let pts=[[a-dx,112],[h-flat,u],[h+flat,u],[b+dx,112]];
 add(c=='A'?pts:pts.map(([x,y])=>[x,100-y]),t,false,true);
 if(c=='A'){let y=100-o.bar,x=a+(h-flat-a)*o.bar/z;line(x,y,w-x,y)}break}
 case 'Y':{let y=100-o.fork,f=flat*[0,.7,1.4][alt],dx=12*(h-f-a)/y;add([[a-dx,-12],[h-f,y],[h+f,y],[b+dx,-12]],t,false,true);line(h,y,h,100);break}
 case 'M':case 'W':{
 if(c=='M'&&alt===0){stem();line(b,0,b,100);let y=Math.min(100-u*1.35,o.mid),f=Math.min(t*.08,1);let dx=12*(h-a-f)/(y-u);
 add([[a-dx,-12],[h-f,y],[h+f,y],[b+dx,-12]],t,false,true);break}
 if(c=='W'&&alt===0){let k=Math.min(t*.28,w*.035),y=100-o.mid;
 add([[a,-10],[a+1,z],[a+1+k,z],[h-k*.55,y],[h+k*.55,y],[b-1-k,z],[b-1,z],[b,-10]],t,false,true);break}
 if(c=='W'&&alt===1){let k=w*.26,v=t*.16;
 add([[a-(k-a)*.12,-11],[k-v,z],[k+v,z],[h-v,100-o.mid],[h+v,100-o.mid],[w-k-v,z],[w-k+v,z],[b+(k-a)*.12,-11]],t,false,true);break}
 if(c=='W')alt--;
 let p=a+w*[.015,.115,.16][alt],k=Math.min(flat*.58,(h-p)*.32),y=clamp(o.mid+(alt===2?-13:0),30,90),dx=(p-a)*12/z;
 let pts=[[a-dx,112],[p,u],[p+k,u],[h-k,y],[h+k,y],[w-p-k,u],[w-p,u],[b+dx,112]];add(c=='M'?pts:pts.map(([x,y])=>[x,100-y]),t,false,true);break}
 case 'B':{let mid=48;stem();bowl(u,mid,b-1.7);bowl(mid,z);break}
 case 'C':case 'G':case 'S':case '5':{let k=Math.min(rr,(49-u)/2,21,...(c==='S'||c==='5'?[Math.max(7.5,49-u-t-7)]:[])),v=[...arc(b-k,u+k,k,-90,0).reverse(),...arc(a+k,u+k,k,-90,-180)];
 if(c=='S'||c=='5'){
 let j=Math.max(.5,Math.min(k,17,(49-u-k))),upper=Math.min(25,49-t-7),lower=Math.max(75,49+t+7);
 add([...(c=='S'?[[b,upper],...v,...arc(a+j,49-j,j,180,90)]:[[w,u],[a,u],[a,49]]),...arc(b-j,49+j,j,-90,0),...arc(b-k,z-k,k,0,90),...arc(a+k,z-k,k,90,180),[a,lower]])
 }
 else {
   let upper=c==='G'?Math.min(28,54-t-6):Math.min(28,70-t-8),lower=c==='G'?Math.max(54,upper+t+7):Math.max(72,upper+t+7);
   // Top cap moves up as the stroke thickens, preserving a real open aperture.
   upper=Math.max(u+k*.56,upper);
   if(c==='G')lower=Math.max(lower,upper+t+7,u+k+t+8);
   lower=Math.min(z-k*.5,lower);
   add([[b,upper],...v,...arc(a+k,z-k,k,180,90),...arc(b-k,z-k,k,90,0),...(c==='G'?[[b,lower],[Math.max(a+t*.6,h),lower]]:[[b,lower]])]);
 }break}
 case 'D':stem();bowl(u,z);break
 case 'E':case 'F':stem();top();line(a,48,w*.77,48);if(c=='E')bottom();break
 case 'H':stem();line(a,m,b,m);line(b,0,b,100);break
 case 'I':line(h,0,h,100);break
 case 'J':case 'U':add([[a,c=='J'?74:0],...arc(a+rr,z-rr,rr,180,90),...arc(b-rr,z-rr,rr,90,0),[b,0]]);break
 case 'K':stem();for(let y of [-8,108])add([[a,100-o.node],[b+8,y]],t,false,true);break
 case 'L':stem();bottom();break
 case 'N':stem();if(alt)line(a,t,b,100-t);else{let d=t*Math.hypot(1,(w-t)/100);let pts=coords([[0,0],[d,0],[w,100],[w-d,100]]);paths.push(pts);skeleton.push({points:[[a,0],[b,100]],thickness:t,closed:false})}line(b,0,b,100);break
 case 'O':case 'Q':case '0':rect(a,u,b,z,rr);if(c=='Q'){let inset=rr*(1-Math.SQRT1_2);line(b-inset,z-inset,w+5,105)};break
 case 'P':case 'R':stem();bowl(u,48,b,c=='P'&&alt?Math.min(t*1.35,(b-a)*.51):0);if(c=='R')add([[h,48],[b+6,112]],t,false,true);break
 case 'T':top();line(h,u,h,100);break
 case 'X':case '✕':{let y=c=='X'?49:46;for(let x of [a,b])add([[x,0],[h,y],[w-x,100]],t,false,c=='X');break}
 case 'Z':line(0,u,b,u,a,z,w,z);break
 case '1':add([[a,24],[b,u],[b,100]],t,false,true);break
 case '2':{let k=Math.max(.5,Math.min(rr,28-u));add([[a,28],...arc(a+k,u+k,k,180,270),...arc(b-k,u+k,k,-90,0),...arc(b-k,29,k,0,50),[a,85],[a,z],[w,z]]);break}
 case '3':{
 let upper=Math.min(22,48-t-7),lower=Math.max(76,48+t+7),k=Math.max(.5,Math.min(rr,upper-u)),waist=h-6+Math.max(0,t-16)*.65;
 add([[a,upper],...arc(a+k,u+k,k,180,270),...arc(b-k,u+k,k,-90,0),...arc(b-k,48-k,k,0,90),[waist,48]]);
 add([[waist,48],...arc(b-k,48+k,k,-90,0),...arc(b-k,z-k,k,0,90),...arc(a+k,z-k,k,90,180),[a,lower]]);break}
 case '4':{let d=Math.min(w*.79,w-u);line(d,100,d,0);line(d,u,a,62,a,67,w,67);break}
 case '6':case '9':{
 let k=Math.max(.5,Math.min(rr,23-u)),entry=Math.max(45,u+k+t+7),pts=[[b,23],...arc(b-k,u+k,k,0,-90),...arc(a+k,u+k,k,-90,-180),[a,entry+k]];
 add(c=='6'?pts:pts.map(([x,y])=>[w-x,100-y]));rect(a,c=='6'?entry:u,b,c=='6'?z:100-entry,k);break}
 case '7':add([[0,u],[b,u],[w*.31-(b-w*.31)*12/z,112]],t,false,true);break
 case '8':{
 // Lower bowl remains slightly more generous, but cap/baseline strokes are equal.
 const split=48.5, inset=Math.min(1.5,t*.13);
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
 if((c==='M'&&alt===0)||'KZ17'.includes(c))shape=boolean(shape,[[0,0],[w,0],[w,100],[0,100]]);
 if(shape.length)for(let y=1;y<100;y+=3){
 let l=w,r=0;
 for(let poly of shape){let last=poly.at(-1);for(let q of poly){if((q.Y>100*y)!=(last.Y>100*y)){let x=(last.X+(q.X-last.X)*(100*y-last.Y)/(q.Y-last.Y))/100;l=Math.min(l,x);r=Math.max(r,x)}last=q}}
 profile.push([l>w?0:l,r===0?0:w-r])}
 let contours=shape.map(p=>p.map(q=>[q.X/100,q.Y/100])),bounds=getBounds(contours);
 return {w,profile,path:shape.map(p=>rounded(p,t,opt,tips)).join(' '),contours,skeleton,bounds,stroke:t};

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
function get(c,o=base,alt=defaultAlt(c),f=1){
 if(c.startsWith('[')&&c.length>1)return boxNumber(c,o);
 let key=[c,alt,f,...Object.values(o)].join('|');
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
  if(cache.size>6000)cache.clear();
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
 base,defs,sets,settings,weightMasters,effectiveStroke,defaultAlt,glyph,get,pair,chars,special,names,defaults,coords,boolean,rounded,round,clamp,getBounds,samplePathContours,
 render(ch,weight=400,overrides={},alt=defaultAlt(ch)){return get(ch,settings(weight,overrides),alt)}
};



/* Waltz Work — Latin extension / Polish-first.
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
 return {w,path:raw.map(p=>rounded(p,t,o,tips)).join(' '),contours,skeleton,bounds:bb,profile:accentProfile(contours,w),stroke:t,...extra};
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
 };
 if(c==='Ł'||c==='Đ'||c==='Ð'||c==='Ø'){
  const b=c==='Ł'?'L':c==='Ø'?'O':'D',g=glyph(b,o,defaultAlt(b),f);w=g.w;use(g);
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
  w=Math.max(70*o.width/100,t*3.6);
  let a=t/2,b=w-a,z=100-a,k=Math.min((b-a)*.25,14),mid=47;
  add([[a,100],[a,a],[b-k,a],[b,a+k],[w*.48,38],[b-k,mid],
    ...accentArc(b-k,mid+k,k,k,-90,0,8).slice(1),
    ...accentArc(b-k,z-k,k,k,0,90,8).slice(1),[w*.42,z],[w*.42,79]]);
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
 let bb=getBounds(g.contours),cx=w/2,top=bb.yMin-7-ac*.5;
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
   let baseline=99-Math.min(4,th*.21),spans=accentSpan(g.contours,baseline),last=spans.at(-1)||[w*.70,w];
   let x=b==='E'?Math.min(last[1]-th*.48,w*.84):(b==='A'?(last[0]+last[1])/2:Math.min(last[1]-th*.48,w*.77));
   if(b==='I')x=Math.max(g.w/2,g.w-th*.55);
   let depth=22+th*.75, bend=x-Math.max(9,th*.83), endX=b==='I'?x+Math.max(5,th*.45):Math.min(g.w-th*.54,x+Math.max(2,th*.25));
   let start=[x,baseline-th*.24],low=[bend,100+depth*.66],foot=[bend+Math.max(5,th*.38),100+depth*.87],finish=[endX,100+depth*.57];
   let pts=[...accentQ(start,[x-1,106],low),...accentQ(low,[bend-1,100+depth*.93],foot).slice(1),...accentQ(foot,[endX,100+depth*.9],finish).slice(1)];
   add(pts,th)
  }else if(name==='cedilla'){
   merge=true;
   let x=cx,depth=21+th*.68,start=[x,96],k=Math.max(6,th*.6);
   add([...accentQ(start,[x+1,108],[x-k,112]),...accentQ([x-k,112],[x+k+1,111],[x+k,100+depth*.70]).slice(1),...accentQ([x+k,100+depth*.70],[x+1,100+depth],[x-k,100+depth*.88]).slice(1)],th*.82)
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
  return accentResult(raw,[...(g.skeleton||[]),...skeleton],w,o,t,tips,info)
 }
 // Independent accents are not merged or recreated: preserve exact original glyph path.
 let raw=accentClean(parts),accContours=raw.map(p=>p.map(q=>[q.X/100,q.Y/100])),contours=[...g.contours,...accContours];
 let next=getBounds(contours);
 if(next.xMin<0||next.xMax>w){
  // Expand narrow base glyphs (I/İ etc.) to avoid clipping/mark collisions.
  // For nonjoined parts this still leaves all original skeleton geometry intact.
  return accentResult([...g.contours.map(accentRaw),...raw],[...(g.skeleton||[]),...skeleton],w,o,t,tips,info);
 }
 let path=raw.map(p=>rounded(p,ac,o,tips)).join(' ');
 return {...g,path:g.path+' '+path,contours,skeleton:[...(g.skeleton||[]),...skeleton],bounds:next,...info};
}
const accentGlyph=accentedGlyph;
Object.assign(WaltzGeometry,{accentChars,polishChars,polishProofs,accentedGlyph});

/*
 * WALTZ WORK — tooling-based punctuation & marks.
 * The outlines are derived from the same cap-height 100 monoline/offset/boolean
 * construction as the original Huta glyphs. No imported or fallback font paths.
 * Positive y points down. The profile is intentionally omitted for punctuation
 * as optical spacing is controlled by its sidebearings, not automatic cap pairing.
 */
const punctuationInventory = [...new Set(Array.from(
  '!"#$&\'()*+,-./:;<=>?@[\\]^_`{|}~' +
  '¡¿«»‹›‘’“”‚„‛′″…‐‑–—−×÷±≠≤≥≈∞·•°§¶©®™€£¥¢ƒ₽₴₩₺₹₿†‡№℅¼½¾⅓⅔¹²³' +
  '←↑↓↔↗↘↙↖Ⓚ①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳⓪'
))];
const punctuationSequenceInventory = ['O/S','[20]','[20-37]'];
const punctuationProof = '„WALTZ WORK” — HUTA KRÓLEWSKA, 1936. P.K.P. [20-37] / (NP 28) !? 50% + 20 zł • € £ ¥ $';
function punctuationGlyph(c,o,alt=0,f=1){
 if(!punctuationInventory.includes(c)&&c!=='O/S') return null;
 // The existing original arrow and framed number glyphs remain with their authentic
 // proportions; Unicode circled digits are distinct from the historical boxed forms.
 let t=typeof effectiveStroke==='function'?effectiveStroke(o,f):Math.min(o.weight*Math.max(.1,f)*(1+.085*(o.wear||0)/100),25,o.width*.255);
 if(!Number.isFinite(t)||t<.3)t=.3;
 const widthScale=(o.width||100)/100;
 let w=({ '!':24,'"':36,'#':74,'$':65,'&':75,"'":20,'(':31,')':31,'*':48,'+':62,',':24,'-':40,'.':24,'/':49,':':24,';':24,'<':56,'=':61,'>':56,'?':60,'@':95,'[':31,'\\':49,']':31,'^':57,'_':58,'`':26,'{':39,'|':23,'}':39,'~':66,'¡':24,'¿':60,'«':57,'»':57,'‹':31,'›':31,'‘':20,'’':20,'“':40,'”':40,'‚':20,'„':40,'‛':20,'′':23,'″':41,'…':68,'‐':40,'‑':40,'–':65,'—':99,'−':66,'×':62,'÷':63,'±':64,'≠':65,'≤':63,'≥':63,'≈':65,'∞':100,'·':24,'•':33,'°':36,'§':64,'¶':64,'©':103,'®':103,'™':106,'€':71,'£':65,'¥':67,'¢':56,'ƒ':48,'₽':70,'₴':68,'₩':102,'₺':69,'₹':70,'₿':68,'†':48,'‡':48,'№':120,'℅':112,'¼':86,'½':86,'¾':86,'⅓':86,'⅔':86,'¹':36,'²':41,'³':41,'←':83,'↑':64,'↓':64,'↔':100,'↗':79,'↘':79,'↙':79,'↖':79})[c]||105;
 w*=widthScale;
 // Prevent counter closure in the heaviest designs without shrinking to an
 // inappropriate hairline. The small punctuation uses size-specific optics.
 const slim=/^[!¡'"‘-‟′″.,:;|]$/u.test(c);
 if(slim)w=Math.max(w,t*1.22);
 else w=Math.max(w,t*2.16);
 let a=t/2,b=w-a,h=w/2, sh=Math.min(t*.93,20.4), u=sh/2;
 let paths=[],tips=[],skeleton=[];
 const opt={...o,ends:(o.ends||0)+(75-(o.ends||0))*((o.wear||0)/100)*.65};
 function arc(x,y,rx,start,end,ry=rx,n=12) {
   return Array.from({length:n+1},(_,i)=>{let q=(start+(end-start)*i/n)*Math.PI/180;return [x+rx*Math.cos(q),y+ry*Math.sin(q)]})
 }
 function curve(p0,p1,p2,p3,n=16){
   return Array.from({length:n+1},(_,i)=>{let j=i/n,k=1-j; return [k*k*k*p0[0]+3*k*k*j*p1[0]+3*k*j*j*p2[0]+j*j*j*p3[0],k*k*k*p0[1]+3*k*k*j*p1[1]+3*k*j*j*p2[1]+j*j*j*p3[1]]})
 }
 function add(points,th=sh,closed=false){
   points=points.filter((p,i)=>!i||Math.hypot(p[0]-points[i-1][0],p[1]-points[i-1][1])>.001);
   if(points.length<2||th<.15)return;
   let co=new C.ClipperOffset(2.7,.09),out=[];
   co.AddPath(coords(points),C.JoinType.jtMiter,closed?C.EndType.etClosedLine:C.EndType.etOpenButt);co.Execute(out,th*50);
   paths.push(...out);skeleton.push({points,thickness:th,closed});
   if(!closed)tips.push(points[0],points.at(-1));
 }
 function line(x,y,z,k,th=sh){add([[x,y],[z,k]],th)}
 function ellipse(x,y,rx,ry,th=sh){if(rx>0&&ry>0)add(arc(x,y,rx,0,360,ry,40).slice(0,-1),th,true)}
 function rect(l,top,r,bot,radius,th=sh){let k=Math.min((r-l)/2,(bot-top)/2,radius);if(k<0||r<=l||bot<=top)return;add([...arc(r-k,top+k,k,-90,0),...arc(r-k,bot-k,k,0,90),...arc(l+k,bot-k,k,90,180),...arc(l+k,top+k,k,180,270)],th,true)}
 function dot(x,y,d=Math.max(2,sh*.94)){paths.push(coords(arc(x,y,d/2,0,360,d/2,24).slice(0,-1)));skeleton.push({points:[[x,y]],thickness:d,closed:false})}
 function baseChar(ch,x=0,y=0,scale=1,st=1,ww=100,at=0){
   // Reuse actual core contours. The reduced-height trademark/fraction letters
   // receive optical stroke compensation through their instance weight.
   const g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);
   if(!g.contours)return;
   for(const p of g.contours){
     const a=p.map(q=>Array.isArray(q)?q:[q.X/100,q.Y/100]);
     paths.push(coords(a.map(([xx,yy])=>[xx*scale+x,yy*scale+y])));
   }
   if(g.skeleton) for(const sk of g.skeleton)
     skeleton.push({...sk,thickness:sk.thickness*scale,points:sk.points.map(([xx,yy])=>[xx*scale+x,yy*scale+y])});
 }
 function chev(cx,cy,s=1,d=1,th=sh){add([[cx+d*10*s,cy-15*s],[cx-d*8*s,cy],[cx+d*10*s,cy+15*s]],th)}
 function quote(x,top,dir=1,th=sh){let len=Math.max(14,th*1.42);line(x,top,x+dir*3,top+len,Math.max(th*.92,1.2))}
 function question(){
   let qth=Math.min(sh,w*.32),qr=qth/2,ax=qr+1,bx=w-qr-1;
   add([...curve([ax,29],[ax,9],[ax+8,qr],[h,qr]),...curve([h,qr],[bx,qr],[bx,10],[bx,28]).slice(1),...curve([bx,28],[bx,43],[h,45],[h,59]).slice(1),[h,65]],qth);
   dot(h,100-qth*.48,qth*.96)
 }
 function arrow(dx,dy,other=false){
  const q=Math.min(sh,11),left=q/2+1,right=w-q/2-1,top=12,bottom=88;
  let x=dx<0?left:dx>0?right:h,y=dy<0?top:dy>0?bottom:50;
  let px=dx<0?right:dx>0?left:h,py=dy<0?bottom:dy>0?top:50;
  if(!dx)px=h;if(!dy)py=50;
  line(px,py,x,y,q);
  let n=Math.hypot(dx,dy),vx=dx/n,vy=dy/n,L=Math.min(w*.26,23),side=L*.64;
  add([[x-vx*L-vy*side,y-vy*L+vx*side],[x,y],[x-vx*L+vy*side,y-vy*L-vx*side]],q);
  if(other)add([[px+vx*L-vy*side,py+vy*L+vx*side],[px,py],[px+vx*L+vy*side,py+vy*L-vx*side]],q)
 }
 switch(c){
  case '!':case '¡': {
   if(c==='!'){line(h,0,h,64,sh);dot(h,100-sh*.5,sh)}
   else {dot(h,sh*.5,sh);line(h,36,h,100,sh)}
   break
  }
  case '?':case '¿':question();if(c==='¿'){
    paths=paths.map(p=>p.map(q=>({X:Math.round(w*100-q.X),Y:10000-q.Y})));
    tips=tips.map(([x,y])=>[w-x,100-y]); skeleton=skeleton.map(k=>({...k,points:k.points.map(([x,y])=>[w-x,100-y])}));
   }break;
  case '"':case "'":case '‘':case '’':case '“':case '”':case '‚':case '„':case '‛':case '′':case '″':{
    const double='"“”„″'.includes(c),low='‚„'.includes(c);
    const q=Math.min(sh,w/(double?3.7:1.65),17),top=low?84:0;
    const dir='‘“‛′″'.includes(c)?-1:1;
    if(double){quote(w*.25,top,dir,q);quote(w*.75,top,dir,q)}
    else quote(h,top,dir,q);break
  }
  case '.':case ',':case ':':case ';':{
    const d=Math.min(sh,w*.77);
    dot(h,100-d/2,d);if(c===':'||c===';')dot(h,34,d);
    if(c===','||c===';')line(h,94,h-Math.min(6,w*.24),113,d*.78);break
  }
  case '…':for(let x of [w*.17,w*.5,w*.83])dot(x,100-sh*.43,Math.min(sh,w*.23));break;
  case '·':dot(h,50,Math.min(sh,w*.78));break;
  case '•':dot(h,50,Math.min(Math.max(sh*1.4,5),w*.8));break;
  case '-':case '‐':case '‑':case '–':case '—':case '−':line(0,51,w,51,Math.min(sh,17));break;
  case '_':line(0,100+u,w,100+u,sh);break;
  case '|':line(h,-9,h,111,sh);break;
  case '/':case '\\':line(c==='/'?u:w-u,100,c==='/'?w-u:u,0,sh);break;
  case '+':case '±':
    line(0,c==='±'?38:50,w,c==='±'?38:50,sh);line(h,c==='±'?10:18,h,c==='±'?68:82,sh);if(c==='±')line(0,87,w,87,sh);break;
  case '=':case '≠':line(0,35,w,35,Math.min(sh,17));line(0,65,w,65,Math.min(sh,17));if(c==='≠')line(w*.16,93,w*.84,8,Math.min(sh,15));break;
  case '×':line(u,20,w-u,80,sh);line(u,80,w-u,20,sh);break;
  case '÷':line(0,50,w,50,Math.min(sh,15));dot(h,18,Math.min(sh*.85,13));dot(h,82,Math.min(sh*.85,13));break;
  case '<':case '>':case '≤':case '≥':{
   const dir='<>'.includes(c)?(c==='<'?1:-1):c==='≤'?1:-1;
   let inset=Math.min(sh,w*.28)*.96,lo=dir>0?inset:w-inset,hi=dir>0?w-u:u;
   add([[hi,c==='≤'||c==='≥'?10:17],[lo,c==='≤'||c==='≥'?38:50],[hi,c==='≤'||c==='≥'?66:83]],Math.min(sh,18));
   if(c==='≤'||c==='≥')line(0,89,w,89,Math.min(sh,16));break
  }
  case '^':add([[u,35],[h,0],[w-u,35]],sh);break;
  case '`':line(w*.3,0,w*.68,21,Math.min(sh,15));break;
  case '~':case '≈':{
    let st=Math.min(sh,14),wave=y=>add([...curve([u,y+3],[w*.19,y-18],[w*.35,y-18],[h,y]),...curve([h,y],[w*.65,y+18],[w*.81,y+18],[w-u,y-3]).slice(1)],st);
    if(c==='~')wave(46);else {wave(30);wave(69)}break
  }
  case '*':{let st=Math.min(sh*.8,w*.18);for(let theta of [90,210,330]){let r=Math.PI*theta/180;line(h-Math.cos(r)*w*.36,26-Math.sin(r)*w*.36,h+Math.cos(r)*w*.36,26+Math.sin(r)*w*.36,st)}break}
  case '#':{
    let st=Math.min(sh,w*.16),sl=w*.12;
    line(w*.28+sl,6,w*.28-sl,94,st);line(w*.72+sl,6,w*.72-sl,94,st);line(0,34,w,34,st);line(0,66,w,66,st);break
  }
  case '(':case ')':{
    let st=Math.min(sh,w*.40),sign=c==='('?1:-1,cx=sign>0?st/2:w-st/2,end=c==='('?w-u:u;
    add([...curve([end,-8],[cx,-1],[cx,29],[cx,50]),...curve([cx,50],[cx,71],[cx,101],[end,108]).slice(1)],st);break
  }
  case '[':case ']':{
    let st=Math.min(sh,w*.40),x=c==='['?st/2:w-st/2,e=c==='['?w:0;
    add([[e,-6],[x,-6],[x,106],[e,106]],st);break
  }
  case '{':case '}':{
   let st=Math.min(sh,w*.33),sg=c==='{'?1:-1,e=sg>0?w-u:u,x=sg>0?w*.49:w*.51,m=sg>0?u:w-u;
   add([...curve([e,-6],[x,-6],[x,7],[x,19]),...curve([x,19],[x,40],[x,43],[m,50]).slice(1),...curve([m,50],[x,57],[x,60],[x,81]).slice(1),...curve([x,81],[x,93],[x,106],[e,106]).slice(1)],st);break
  }
  case '‹':case '›':case '«':case '»':{
    let d='‹«'.includes(c)?1:-1,st=Math.min(sh,w*(c==='«'||c==='»'?.18:.28)),scale=Math.min(w*.028,1.05);
    if(c==='«'||c==='»'){chev(w*.26,50,scale,d,st);chev(w*.74,50,scale,d,st)}
    else chev(h,50,scale,d,st);break
  }
  case '°':ellipse(h,17,Math.max(5,(w-sh)*.39),Math.max(6,16-sh*.19),Math.min(sh*.69,8));break;
  case '∞':{
    let st=Math.min(sh,w*.14);add([...curve([h,50],[w*.32,17],[u,15],[u,50]),...curve([u,50],[u,85],[w*.32,83],[h,50]).slice(1),...curve([h,50],[w*.68,17],[w-u,15],[w-u,50]).slice(1),...curve([w-u,50],[w-u,85],[w*.68,83],[h,50]).slice(1)],st,true);break
  }
  case '&':{
   // Upper bowl narrower than the lower loop, and open leg on the right.
   let st=Math.min(sh,w*.225),l=st/2+2,r=w-st/2-1,ux=w*.51;
   let p=[...curve([r,100-st/2],[w*.67,82],[l+4,40],[l+4,23]),...curve([l+4,23],[l+4,st/2],[ux+6,st/2],[ux+6,24]).slice(1),...curve([ux+6,24],[ux+6,44],[l,52],[l,74]).slice(1),...curve([l,74],[l,91],[w*.25,100-st/2],[w*.46,100-st/2]).slice(1),...curve([w*.46,100-st/2],[w*.69,100-st/2],[r,76],[r,52]).slice(1)];
   add(p,st);break;
  }
  case '@':{
   let st=Math.min(sh,w*.126),l=st/2,r=w-st/2;
   let q=[...arc(h,50,r-h,43,-320,50-st/2,44)];
   add(q,st);
   let cx=w*.52;ellipse(cx,48,w*.20,20,st*.91);
   add([[w*.72,27],[w*.72,64],[w*.83,64],[r-1,52]],st*.88);break
  }
  case '§':{
   let st=Math.min(sh,w*.16,11.5),l=st/2,r=w-st/2;
   add([...curve([r,19],[r,st/2],[l,st/2],[l,25]),...curve([l,25],[l,46],[r,36],[r,58]).slice(1),...curve([r,58],[r,83],[l,75],[l,61]).slice(1)],st);
   add([...curve([r,39],[r,21],[l,20],[l,41]),...curve([l,41],[l,65],[r,55],[r,77]).slice(1),...curve([r,77],[r,100-st/2],[l,100-st/2],[l,84]).slice(1)],st);break
  }
  case '¶':{
   let st=Math.min(sh,w*.22),p=w*.53; line(p,0,p,100,st);line(w-st*.5,0,w-st*.5,100,st);line(p,st*.5,w,st*.5,st);
   // solid quadrangular rounded bowl left of the stem
   let pp=[[p,0],[w*.22,0],...arc(w*.22,26,w*.18,-90,-270,26,25),[p,52]];
   paths.push(coords(pp.reverse())); break
  }
  case '₴':{
   let st=Math.min(sh,w*.20,17),l=st*.5,r=w-st*.5;
   add([...curve([r,22],[r,st/2],[l,st/2],[l,24]),...curve([l,24],[l,43],[r,57],[r,76]).slice(1),...curve([r,76],[r,100-st/2],[l,100-st/2],[l,78]).slice(1)],st);
   line(0,40,w,40,Math.min(st*.62,8));line(0,60,w,60,Math.min(st*.62,8));break
  }
  case '$':case '₿':{
   const ch=c==='₿'?'B':'S';
   baseChar(ch,2,5,.90,1,Math.max(75,100*widthScale),0);
   let st=Math.min(sh*.64,13); 
   if(c==='$')line(h,-8,h,108,st);
   else if(c==='₿'){let bar=Math.min(st*.7,7);for(let x of [w*.23,w*.47]){line(x,-7,x,15,bar);line(x,85,x,107,bar)}}
   break
  }
  case '€':case '¢':{
   let st=Math.min(sh,w*.21),left=st*.5+(c==='€'?w*.11:0),right=w-st*.5,top=c==='¢'?17:st*.5,bot=c==='¢'?83:100-st*.5;
   add([...curve([right,top+20],[right,top-1],[left,top-1],[left,top+23]),[left,bot-23],...curve([left,bot-23],[left,bot+1],[right,bot+1],[right,bot-20]).slice(1)],st);
   if(c==='€'){line(0,41,w*.77,41,st*.79);line(0,58,w*.69,58,st*.79)}
   else line(h,0,h,100,st*.69);break
  }
  case '£':{
   let st=Math.min(sh,w*.23),l=w*.24,r=w-st/2,bot=100-st/2;
   add([...curve([r,24],[r,st/2],[l,st/2],[l,26]),[l,bot-17],[l*.86,bot-5],[st*.80,bot],[w,bot]],st);line(st*.5,56,w*.80,56,st*.78);break
  }
  case '¥':{
   let st=Math.min(sh,w*.24);
   add([[st/2,0],[h,50],[w-st/2,0]],st);line(h,50,h,100,st);line(w*.15,62,w*.85,62,st*.76);line(w*.15,82,w*.85,82,st*.76);break
  }
  case 'ƒ':{
   let st=Math.min(sh,w*.24);add([...curve([w-st*.5,0],[w*.2,-4],[w*.38,16],[w*.38,31]),[w*.38,84],...curve([w*.38,84],[w*.38,103],[st*.5,105],[st*.5,97]).slice(1)],st);line(0,54,w,54,st*.75);break
  }
  case '₽':case '₹':case '₺':{
   let st=Math.min(sh,w*.23),l=st*.6,r=w-st*.5;
   if(c==='₽'){line(l,0,l,100,st);add([[l,st*.5],[w*.56,st*.5],...curve([w*.56,st*.5],[r,st*.5],[r,49],[w*.56,49]).slice(1),[l,49]],st);line(0,74,w*.80,74,st*.75)}
   if(c==='₹'){line(0,st/2,w,st/2,st);line(0,28,w,28,st*.78);add([...curve([w*.60,st/2],[r,17],[r,56],[l,56]),[r,100]],st)}
   if(c==='₺'){line(l,0,l,100-st*.5,st);add([...curve([l,100-st*.5],[r,100],[r,64],[r,56])],st);line(0,41,w*.7,17,st*.68);line(0,62,w*.7,38,st*.68)}break
  }
  case '₩':{
   let st=Math.min(sh,w*.13,12);add([[st*.5,0],[w*.25,100],[h,0],[w*.75,100],[w-st*.5,0]],st);line(0,36,w,36,Math.min(st*.63,8));line(0,64,w,64,Math.min(st*.63,8));break;
  }
  case '†':case '‡':{
   let st=Math.min(sh,w*.27);line(h,0,h,100,st);line(0,32,w,32,st);
   if(c==='‡')line(0,66,w,66,st);break
  }
  case '©':case '®':case 'Ⓚ':case '⓪':case '①':case '②':case '③':case '④':case '⑤':case '⑥':case '⑦':case '⑧':case '⑨':case '⑩':case '⑪':case '⑫':case '⑬':case '⑭':case '⑮':case '⑯':case '⑰':case '⑱':case '⑲':case '⑳':{
   let text=c==='©'?'C':c==='®'?'R':c==='Ⓚ'?'K':c==='⓪'?'0':String(c.codePointAt(0)-9311);
   let ring=Math.min(sh*.7,11);ellipse(h,50,(w-ring)*.5-1,50-ring/2-1,ring);
   let size=text.length>1?.46:.52;
   let letters=Array.from(text).map(ch=>glyph(ch,{...o,wear:0,width:100,weight:o.weight*.9},0,f));
   let len=letters.reduce((s,g)=>s+g.w*size,0)+(letters.length-1)*3,xx=h-len/2;
   for(let j=0;j<text.length;j++){baseChar(text[j],xx,50-50*size,size,.9,100,0);xx+=letters[j].w*size+3}
   break
  }
  case '℅':{baseChar('C',0,0,.60,.9,100,0);baseChar('O',w-40*widthScale,40,.60,.9,100,0);line(w*.32,100,w*.68,0,Math.min(sh*.55,12));break}
  case '№':{baseChar('N',0,5,.82,.9,100,0);let x=w-39*widthScale;baseChar('O',x,6,.54,.9,100,0);line(x,73,w,73,Math.min(sh*.55,10));break}
  case '™':{
    let text='TM',sc=.48,y=1;
    let gg=Array.from(text).map(ch=>glyph(ch,{...o,wear:0,width:100,weight:o.weight*1.0},0,f));
    let xx=3;
    for(let j=0;j<text.length;j++){baseChar(text[j],xx,y,sc,1,100,0);xx+=gg[j].w*sc+4;}
    break
  }
  case '¼':case '½':case '¾':case '⅓':case '⅔':{
   let [num,den]=({'¼':'14','½':'12','¾':'34','⅓':'13','⅔':'23'})[c];
   baseChar(num,0,0,.44,.98,100,0);baseChar(den,w-29*widthScale,56,.44,.98,100,0);line(w*.21,100,w*.79,0,Math.min(sh*.67,12));break
  }
  case '¹':case '²':case '³':{let n={'¹':'1','²':'2','³':'3'}[c];baseChar(n,0,0,.57,.93,100,0);break}
  case 'O/S':{
   w=110*widthScale;
   baseChar('O',1,0,.63,.9,100,0);baseChar('S',w-40,37,.63,.9,100,0);
   line(w*.40,96,w*.61,5,Math.min(sh*.63,11));break
  }
  case '←':arrow(-1,0);break;case '↑':arrow(0,-1);break;case '↓':arrow(0,1);break;case '↔':arrow(1,0,true);break;
  case '↗':arrow(1,-1);break;case '↘':arrow(1,1);break;case '↙':arrow(-1,1);break;case '↖':arrow(-1,-1);break;
 }
 let shape=boolean(paths).filter(poly=>Math.abs(C.Clipper.Area(poly))>Math.max(1,t*t*3));
 let contours=shape.map(p=>p.map(({X,Y})=>[X/100,Y/100]));
 let pts=contours.flat();
 let bounds=pts.length?{xMin:Math.min(...pts.map(p=>p[0])),xMax:Math.max(...pts.map(p=>p[0])),yMin:Math.min(...pts.map(p=>p[1])),yMax:Math.max(...pts.map(p=>p[1]))}:{xMin:0,xMax:0,yMin:0,yMax:0};
 return {w,path:shape.map(p=>rounded(p,t,opt,tips)).join(' '),contours,skeleton,profile:[],bounds};
}

window.WaltzBaselineV06=WaltzGeometry;
})();