
const $=id=>document.getElementById(id),C=ClipperLib,clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x)),round=x=>Math.round(x*100)/100;
const sets=[['Proportions',['weight','Stroke weight',4,19,10,.5,'%'],['width','Width',68,155,100,1,'%'],['space','Tracking',0,52,15,1,''],['gap','Line gap',12,100,42,1,'']],['Straight to round',['ends','Stroke ends',0,100,12],['join','Inside corners',0,100,30],['outer','Outer corners',0,100,14],['bowl','Bowl curvature',0,100,50]],['Signature shapes',['flat','A / V plateau',0,100,28],['bar','A crossbar height',18,55,31],['fork','Y fork height',15,65,40],['mid','M / W centre depth',38,88,72],['node','K junction height',35,72,57]],['Roll condition',['wear','Wear',0,100,0],['drift','Hand variation',0,100,4]]];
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
function glyph(ch,o,alt=1,factor=1){
 let wear=o.wear/100,fade=(lo,hi)=>1-.19*clamp((wear-lo)/(hi-lo)),t=Math.min(o.weight*(1+.085*wear),19,o.width*.205)*factor,u=t/2;
 let opt={...o,ends:o.ends+(75-o.ends)*wear*.65};
 let c=({Ó:'O',Ö:'O',Ü:'U',Ł:'L',Ś:'S'})[ch]||ch;
 let w=({A:[78,105,128][alt],V:[78,105,128][alt],Y:[67,103,126][alt],M:[86,126,150][alt],W:[90,97,126,150][alt],I:t,J:53,K:55,L:55,T:74,O:65,Q:65,U:65,H:64,N:67,X:74,'1':39,'✕':102,'➳':570,'→':490,'⑳':221,'①':119,'Ⓚ':102,'.':t,',':t,'-':24,':':t,'⋮':32,'/':51,'%':85})[c]||61;
 if(c!='I')w=Math.max(t*1.15,w*o.width/100);
 if(c==='M'||c==='W')w=Math.max(w,t*4.9);
 if(c==='4')w=Math.max(w,t*3.55);
 if(ch==' ')return {w:29+o.space,path:''};
 let paths=[],tips=[],a=u,b=w-u,h=w/2,z=100-u,m=50,rr=Math.min((b-a)*.5,6+o.bowl*.36),flat=Math.min((w-t)*.28,t*.25+o.flat*.19+alt*2.6)*(1-.16*wear);
 function add(points,th=t,closed=false,trim=false){
 if(th<.15)return;
 let co=new C.ClipperOffset(3,.1),result=[];
 co.AddPath(coords(points),C.JoinType.jtMiter,closed?C.EndType.etClosedLine:C.EndType.etOpenButt);co.Execute(result,th*50);
 if(trim)result=boolean(result,[[-100,0],[w+100,0],[w+100,100],[-100,100]]);
 if(!closed)for(let [x,y] of [points[0],points.at(-1)])tips.push([x,trim?clamp(y,0,100):y]);
 paths.push(...result)}
 function line(...v){let p=[];for(let i=0;i<v.length;i+=2)p.push([v[i],v[i+1]]);add(p)}
 function arc(x,y,r,start,end,ry=r){return Array.from({length:11},(_,i)=>{let q=(start+(end-start)*i/10)*Math.PI/180;return [x+r*Math.cos(q),y+ry*Math.sin(q)]})}
 function rect(l,top,r,bot,rad,th=t){let k=Math.min((r-l)/2,(bot-top)/2,rad);add([...arc(r-k,top+k,k,-90,0),...arc(r-k,bot-k,k,0,90),...arc(l+k,bot-k,k,90,180),...arc(l+k,top+k,k,180,270)],th,true)}
 function dot(x,y,d=t){if(d>.2)paths.push(coords(arc(x,y,d/2,0,360)))}
 function bowl(y1,y2,right=b,open=0){let k=Math.min(rr,(y2-y1)/2,(right-a)*.7);add([[a,y1],...arc(right-k,y1+k,k,-90,0),...arc(right-k,y2-k,k,0,90),[a+open,y2]])}
 let stem=()=>line(a,100,a,0),top=()=>line(0,u,w,u),bottom=()=>line(0,z,w,z);
 switch(c){
 case '[':case ']':w=32;if(c==='[')line(w,u,u,u,u,z,w,z);else line(0,u,w-u,u,w-u,z,0,z);break;case 'A':case 'V':{
 if(c=='V'&&alt===0){
 let f=t*.12,r=(h-f)/100,d=t*Math.hypot(1,r);
 paths.push(coords([[0,0],[Math.min(h-1,d),0],[h,Math.max(10,(h-d)/r)],[Math.max(h+1,w-d),0],[w,0],[h+f,100],[h-f,100]]));tips.push([u,0],[w-u,0]);break}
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
 case 'B':stem();bowl(u,48,b-1.7);bowl(48,z);break
 case 'C':case 'G':case 'S':case '5':{let k=Math.min(rr,(49-u)/2,21),v=[...arc(b-k,u+k,k,-90,0).reverse(),...arc(a+k,u+k,k,-90,-180)];
 if(c=='S'||c=='5'){let j=Math.min(k,17,(49-u-k));add([...(c=='S'?[[b,25],...v,...arc(a+j,49-j,j,180,90)]:[[w,u],[a,u],[a,49]]),...arc(b-j,49+j,j,-90,0),...arc(b-k,z-k,k,0,90),...arc(a+k,z-k,k,90,180),[a,75]])}
 else add([[b,28],...v,...arc(a+k,z-k,k,180,90),...arc(b-k,z-k,k,90,0),...(c=='G'?[[b,54],[h,54]]:[[b,72]])]);break}
 case 'D':stem();bowl(u,z);break
 case 'E':case 'F':stem();top();line(a,48,w*.77,48);if(c=='E')bottom();break
 case 'H':stem();line(a,m,b,m);line(b,0,b,100);break
 case 'I':line(h,0,h,100);break
 case 'J':case 'U':add([[a,c=='J'?74:0],...arc(a+rr,z-rr,rr,180,90),...arc(b-rr,z-rr,rr,90,0),[b,0]]);break
 case 'K':stem();for(let y of [-8,108])add([[a,100-o.node],[b+8,y]],t,false,true);break
 case 'L':stem();bottom();break
 case 'N':stem();if(alt)line(a,t,b,100-t);else{let d=t*Math.hypot(1,(w-t)/100);let pts=coords([[0,0],[d,0],[w,100],[w-d,100]]);paths.push(pts)}line(b,0,b,100);break
 case 'O':case 'Q':case '0':rect(a,u,b,z,rr);if(c=='Q'){let inset=rr*(1-Math.SQRT1_2);line(b-inset,z-inset,w+5,105)};break
 case 'P':case 'R':stem();bowl(u,48,b,c=='P'&&alt?Math.min(t*1.35,(b-a)*.51):0);if(c=='R')add([[h,48],[b+6,112]],t,false,true);break
 case 'T':top();line(h,u,h,100);break
 case 'X':case '✕':{let y=c=='X'?49:46;for(let x of [a,b])add([[x,0],[h,y],[w-x,100]],t,false,c=='X');break}
 case 'Z':line(0,u,b,u,a,z,w,z);break
 case '1':line(a,24,b,u,b,100);break
 case '2':{let k=Math.min(rr,28-u);add([[a,28],...arc(a+k,u+k,k,180,270),...arc(b-k,u+k,k,-90,0),...arc(b-k,29,k,0,50),[a,85],[a,z],[w,z]]);break}
 case '3':{let k=Math.min(rr,22-u);add([[a,22],...arc(a+k,u+k,k,180,270),...arc(b-k,u+k,k,-90,0),...arc(b-k,48-k,k,0,90),[h-6,48]]);add([[h-6,48],...arc(b-k,48+k,k,-90,0),...arc(b-k,z-k,k,0,90),...arc(a+k,z-k,k,90,180),[a,76]]);break}
 case '4':{let d=Math.min(w*.79,w-u);line(d,100,d,0);line(d,u,a,62,a,67,w,67);break}
 case '6':case '9':{let k=Math.min(rr,23-u),pts=[[b,23],...arc(b-k,u+k,k,0,-90),...arc(a+k,u+k,k,-90,-180),[a,45+k]];add(c=='6'?pts:pts.map(([x,y])=>[w-x,100-y]));rect(a,c=='6'?45:u,b,c=='6'?z:55,k);break}
 case '7':line(0,u,b,u,w*.31,100);break
 case '8':rect(a+1,u,b-1,47,rr,t);rect(a,47,b,z,rr,t);break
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
 let shape=boolean(paths).filter(p=>Math.abs(C.Clipper.Area(p))>300),profile=[];
 if(c==='M'&&alt===0)shape=boolean(shape,[[0,0],[w,0],[w,100],[0,100]]);
 if(/[A-ZÓÖÜŁŚ]/.test(ch))for(let y=1;y<100;y+=3){
 let l=w,r=0;
 for(let poly of shape){let last=poly.at(-1);for(let q of poly){if((q.Y>100*y)!=(last.Y>100*y)){let x=(last.X+(q.X-last.X)*(100*y-last.Y)/(q.Y-last.Y))/100;l=Math.min(l,x);r=Math.max(r,x)}last=q}}
 profile.push([l,w-r])}
 return {w,profile,path:shape.map(p=>rounded(p,t,opt,tips)).join(' ')}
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
 return {path,w,profile:[]}
}
function get(c,o,alt,f=1){if(c.startsWith('[')&&c.length>1)return boxNumber(c,o);
let key=[c,alt,f,...Object.values(o)].join('|');if(!cache.has(key))cache.set(key,glyph(c,o,alt,f));return cache.get(key)}
function icon(c,alt){let g=get(c,s,alt);return '<svg viewBox="-9 -28 '+(g.w+18)+' 142"><path fill="currentColor" fill-rule="evenodd" d="'+g.path+'"/></svg>'}
function pair(prev,g,o){
 if(!prev?.profile?.length||!g.profile?.length)return 0;
 let min=Infinity,avg=0;
 prev.profile.forEach((p,i)=>{let d=p[1]+g.profile[i][0];avg+=Math.min(d,42)/33;
 for(let j=Math.max(0,i-4);j<=Math.min(32,i+4);j++){min=Math.min(min,p[1]+g.profile[j][0]+.3*(i-j)**2)}});
 let amount=.39*avg+.51*min,limit=min+o.space*.43;
 return Math.max(0,Math.min(amount,limit,36*o.width/100))*(1-o.drift*.003)
}
