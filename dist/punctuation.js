/*
 * WALTZ WORKS — tooling-based punctuation & marks.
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
const punctuationProof = '„WALTZ WORKS” — HUTA KRÓLEWSKA, 1936. P.K.P. [20-37] / (NP 28) !? 50% + 20 zł • € £ ¥ $';
function punctuationGlyph(c,o,alt=0,f=1){
 if(!punctuationInventory.includes(c)&&c!=='O/S') return null;
 // The existing original arrow and framed number glyphs remain with their authentic
 // proportions; Unicode circled digits are distinct from the historical boxed forms.
 let t=typeof effectiveStroke==='function'?effectiveStroke(o,f):Math.min(o.weight*Math.max(.1,f)*(1+.085*(o.wear||0)/100),25,o.width*.255);
 if(!Number.isFinite(t)||t<.3)t=.3;
 const widthScale=(o.width||100)/100;
 let w=({ '!':24,'"':36,'#':74,'$':65,'&':74,"'":20,'(':31,')':31,'*':48,'+':62,',':24,'-':40,'.':24,'/':49,':':24,';':24,'<':56,'=':61,'>':56,'?':60,'@':95,'[':31,'\\':49,']':31,'^':57,'_':58,'`':26,'{':39,'|':23,'}':39,'~':66,'¡':24,'¿':60,'«':57,'»':57,'‹':31,'›':31,'‘':20,'’':20,'“':40,'”':40,'‚':20,'„':40,'‛':20,'′':23,'″':41,'…':68,'‐':40,'‑':40,'–':65,'—':99,'−':66,'×':62,'÷':63,'±':64,'≠':65,'≤':63,'≥':63,'≈':65,'∞':100,'·':24,'•':33,'°':36,'§':64,'¶':64,'©':103,'®':103,'™':106,'€':71,'£':65,'¥':67,'¢':56,'ƒ':48,'₽':70,'₴':68,'₩':112,'₺':69,'₹':70,'₿':68,'†':48,'‡':48,'№':120,'℅':112,'¼':86,'½':86,'¾':86,'⅓':86,'⅔':86,'¹':36,'²':41,'³':41,'←':83,'↑':64,'↓':64,'↔':100,'↗':79,'↘':79,'↙':79,'↖':79})[c]||105;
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
 // Level and upright runs with a quarter turn at each corner. A turn takes half of a run it shares, all of one at an end.
 function turns(P,R){
   const out=[P[0]],last=P.length-2,deg=180/Math.PI;
   for(let i=1;i<=last;i++){
     const [x,y]=P[i],[p,q]=P[i-1],[m,n]=P[i+1],l=Math.hypot(p-x,q-y),r=Math.hypot(m-x,n-y);
     const k=Math.min(R[i],l*(i===1?1:.5),r*(i===last?1:.5));
     if(k<.01){out.push([x,y]);continue}
     const ux=(p-x)/l,uy=(q-y)/l,vx=(m-x)/r,vy=(n-y)/r,from=Math.atan2(-vy,-vx)*deg;
     out.push(...arc(x+(ux+vx)*k,y+(uy+vy)*k,k,from,from+(ux*vy-uy*vx>0?-90:90)));
   }
   out.push(P.at(-1));return out;
 }
 function dot(x,y,d=Math.max(2,sh*.94)){paths.push(coords(arc(x,y,d/2,0,360,d/2,24).slice(0,-1)));skeleton.push({points:[[x,y]],thickness:d,closed:false})}
 // Interpolate the narrow master corrections in stroke space. Display
 // weights 200, 400, 600, 800, 900, 950 and 1000 have these strokes.
 const narrow=clamp((100-o.width)/20);
 function adjust(values,identity=1){
   const stops=[5,10,12.5,15,19,21,23];
   let i=1;
   while(i<stops.length-1 && t>stops[i])i++;
   const u=clamp((t-stops[i-1])/(stops[i]-stops[i-1]));
   return identity+narrow*(values[i-1]*(1-u)+values[i]*u-identity);
 }
 function baseChar(ch,x=0,y=0,scale=1,st=1,ww=100,at=0,fit=null){
   // Reuse actual core contours. The reduced-height trademark/fraction letters
   // receive optical stroke compensation through their instance weight.
   const g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);
   if(!g.contours)return;
   // Fit the entire ink (including counters) before union. Keep the
   // skeleton in register for the browser drawing tools.
   const [sx,sy,ax,ay]=fit?fit(x+scale*g.bounds.xMax):[1,1,0,0];
   const place=([xx,yy])=>[ax+(xx*scale+x-ax)*sx,ay+(yy*scale+y-ay)*sy];
   for(const p of g.contours){
     const a=p.map(q=>Array.isArray(q)?q:[q.X/100,q.Y/100]);
     paths.push(coords(a.map(place)));
   }
   if(g.skeleton) for(const sk of g.skeleton)
     skeleton.push({...sk,thickness:sk.thickness*scale*sy,points:sk.points.map(place)});
 }
 function chev(cx,cy,s=1,d=1,th=sh){add([[cx+d*10*s,cy-15*s],[cx-d*8*s,cy],[cx+d*10*s,cy+15*s]],th)}
 // A straight-sided piece that runs from width a at one end to width b at the other.
 function wedge(x,y,a,z,k,b){
   const l=Math.hypot(z-x,k-y),nx=-(k-y)/l/2,ny=(z-x)/l/2;
   paths.push(coords([[x-nx*a,y-ny*a],[z-nx*b,k-ny*b],[z+nx*b,k+ny*b],[x+nx*a,y+ny*a]]));
   skeleton.push({points:[[x,y],[z,k]],thickness:(a+b)/2,closed:false});tips.push([x,y],[z,k])
 }
 // Above weight 800 the letters grow three times as fast. ~ ≈ ₺ ƒ take half to three quarters of that and widen with it.
 const black=Math.max(0,t-15);
 // A dot whose tail leaves it along its own edge, so there is no step. Comma and semicolon.
 function drop(x,y,d,z,k){
   const e=Math.max(2,d*.45),l=Math.hypot(z-x,k-y),q=Math.asin((d-e)/2/l),s=d/2*Math.sin(q);
   // Both sides touch the dot: start the wedge where they do.
   dot(x,y,d);wedge(x+(z-x)/l*s,y+(k-y)/l*s,d*Math.cos(q),z,k,e)
 }
 function quote(x,top,dir=1,th=sh){let len=Math.max(14,th*1.42);line(x,top,x+dir*3,top+len,Math.max(th*.92,1.2))}
 function question(){
   const st=Math.min(sh,18,w*.29),v=st/2,l=v,r=w-v,k=Math.min(22,(r-l)/2);
   add([[l,29],...arc(l+k,v+k,k,180,270),...arc(r-k,v+k,k,-90,0),...curve([r,v+k],[r,49],[h,44],[h,61]).slice(1),[h,68]],st);
   line(h,100-Math.max(8,st),h,100,Math.max(st,5))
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
    // A thin comma needs a head, or it reads as a slash. So its dot, and both dots of ;, never get thinner than this.
    const d=Math.max(Math.min(sh,w*.77),c===','||c===';'?4.4:0);
    if(c==='.'&&o.squareDot){
     paths.push(coords([[h-d/2,100-d],[h+d/2,100-d],[h+d/2,100],[h-d/2,100]]));
     skeleton.push({points:[[h,100-d/2]],thickness:d,closed:false});
     break
    }
    if(c==='.'||c===':')dot(h,100-d/2,d);if(c===':'||c===';')dot(h,34,d);
    if(c===','||c===';')drop(h,100-d/2,d,h-4-d*.1,114);break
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
  case '×':{
    // The box is fixed and so is the direction of the arms. Only their thickness follows the weight.
    const W=62*widthScale,H=62,y=(H-sh*W/Math.hypot(W,H))/2,x=y*W/H;
    // A narrow heavy one is wider than its box. Give it that room, so its sides keep their distance.
    w=Math.max(w,2*x+sh*H/Math.hypot(W,H));const m=w/2;
    line(m-x,50-y,m+x,50+y,sh);line(m-x,50+y,m+x,50-y,sh);break
  }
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
    // A crest and a trough, each the same part of one ellipse, with a short straight between them.
    // The sign widens when the stroke gets thick for its width, so every turn is wider than the stroke
    // and its inside stays round at every weight and width. ≈ is the same wave twice, a little flatter.
    const st=Math.min(sh,14)+black*.55;w=66*widthScale;w+=Math.max(0,st-w*.2)*2;
    const m=w/2,dx=w*.035,rx=(m-dx-st*.38)/1.532,ry=(c==='~'?22:17)*Math.min(1,widthScale),dy=dx*ry/rx*1.19;
    const wave=y=>add([...arc(m-dx-.766*rx,y-dy+.643*ry,rx,-140,-40,ry),...arc(m+dx+.766*rx,y+dy-.643*ry,rx,140,40,ry)],st);
    if(c==='~')wave(47);else {const apart=18+black*.3;wave(50-apart);wave(50+apart)}break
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
   // Et: an E whose arms close into two bowls, and a bar that runs on to the right as the top of the T. Level and upright
   // strokes of full weight with quarter turns, the bar at the height of the arm of E. The top bowl stands in from the lower.
   const st=sh,v=st/2,ws=clamp(widthScale,.8,1.25),z=100-v,mid=48;
   const k=Math.min(10+6.5*Math.min(ws,1),(z-mid)/2),kt=Math.min(k,(mid-v)/2),inset=Math.max(2.5,3.6*ws),ear=Math.max(9*ws,st*.55);
   if(o.tickAmpersand){
    // The alternate. The top bowl stops short of the right side, which runs up past the bar as a tick.
    // The least it can be: side, corner, a run of top stroke, the channel, the side with its tick, the bar beyond it.
    const run=Math.max(3,st*.3),chan=Math.max(5,st*.5),least=v+inset+kt+run+chan+v+v+ear;
    w=Math.max(74*widthScale,least);
    const slack=w-least,R=w-ear-slack*.25-v,xl=v+inset,xe=R-v-chan-Math.min(slack*.12,4);
    const tick=Math.max(9,Math.min(st*.8,mid-v-st-Math.max(3,st*.2)));
    add(turns([[xe,v],[xl,v],[xl,mid],[xl+kt+2,mid]],[0,kt,kt,0]),st);
    add(turns([[R,mid-v-tick],[R,z],[v,z],[v,mid],[w,mid]],[0,k,k,k,0]),st);
   }else{
    // The bar is open in the middle, so the two bowls are one space at every weight.
    // The least it can be: side, corner, gap, corner, side, the bar beyond it.
    const gap0=Math.max(6,st*.5),least=v+inset+kt+1+gap0+k+1+v+ear;
    w=Math.max(74*widthScale,least);
    // Spare width goes to the bowls and the bar beyond them, three parts to one; the gap takes a little of it.
    const slack=w-least,gap=gap0+Math.min(slack*.08,2),R=w-ear-slack*.25-v,xl=v+inset,xr=R-inset;
    const from=xl+kt+1,to=R-k-1,xc=from+(to-from-gap)*.5,xg=xc+gap,hook=Math.max(v+kt+1,Math.min(v+kt+6,mid-v-st*.5-5));
    add(turns([[xr,hook],[xr,v],[xl,v],[xl,mid],[xc,mid]],[0,kt,kt,kt,0]),st);
    add(turns([[xc,mid],[v,mid],[v,z],[R,z],[R,mid],[xg,mid]],[0,k,k,k,k,0]),st);
    line(xg,mid,w,mid,st);
   }
   break}
  case '@':{
   const st=Math.min(sh*.8,w*.105,11.5),v=st/2,r=w-v,rx=w*.184,cx=w*.48,stem=cx+rx;
   add([...arc(h,50,h-v,66,360,50-v,50),...curve([r,50],[r,76],[stem,78],[stem,60]).slice(1),[stem,28]],st);
   ellipse(cx,50,rx,21,st);break}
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
  case '$':{
   // The S stands in the middle of its own width and the bar in the middle of the S, so both holes are
   // equally wide. From weight 850 the strokes grow slower than the letters do and the S widens with them.
   const more=Math.max(0,t-17);w+=more*.9;const m=w/2;
   const heft=Math.min(1,(17-1.5*narrow+more*(.4-.15*narrow))/t),bar=Math.min(sh*.64,9-narrow+more*.15),wide=106*widthScale+more*1.5;
   const across=.9*glyph('S',{...o,weight:o.weight*heft,width:wide,wear:0},0,f).w;
   baseChar('S',m-across/2,5,.9,heft,wide,0);line(m,-8,m,108,bar);break
  }
  case '₿':{
   const st=Math.min(sh*.64,13),bar=Math.min(st*.7,7);
   baseChar('B',2,5,.90,1,Math.max(75,100*widthScale),0);
   for(let x of [w*.23,w*.47]){line(x,-7,x,15,bar);line(x,85,x,107,bar)}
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
   // A straight stem with the same quarter turn at the head and, the other way round, at the foot.
   // The foot stands below the baseline, so the sign does not read as a plain f.
   const st=Math.min(sh,w*.27,14)+black*.75;w+=black*1.2;const m=w/2,v=st/2,k=w*.36,foot=112;
   add([[w,v],...arc(m+k,v+k,k,-90,-180),...arc(m-k,foot-v-k,k,0,90),[0,foot-v]],st);const y=43+black*.3;line(w*.08,y,w*.92,y,st*.75);break
  }
  case '₽':case '₹':case '₺':{
   let st=Math.min(sh,w*.23),l=st*.6,r=w-st*.5;
   if(c==='₽'){line(l,0,l,100,st);add([[l,st*.5],[w*.56,st*.5],...curve([w*.56,st*.5],[r,st*.5],[r,49],[w*.56,49]).slice(1),[l,49]],st);line(0,74,w*.80,74,st*.75)}
   if(c==='₹'){line(0,st/2,w,st/2,st);line(0,28,w,28,st*.78);add([...curve([w*.60,st/2],[r,17],[r,56],[l,56]),[r,100]],st)}
   if(c==='₺'){
     // Stem and bowl are one stroke. Both bars cross the stem and stand out on the left by the same length.
     const st=Math.min(sh,w*.23,14)+black*.75;w+=black*1.2;
     const s=w*.13+st/2,r=w-st/2,z=100-st/2,rx=(r-s)*.78,ry=(z-54)*.86,bar=st*.62;
     add([[s,0],[s,z],...arc(r-rx,z-ry,rx,90,0,ry),[r,54]],st);
     for(const y of [46-black*.1,66+black*.1])line(0,y,w*.74,y-25,bar)
   }
   break
  }
  case '₩':{
   // Flat feet and a flat top, as on the W. Above weight 400 the outer stems take most of the new weight and
   // the sign widens with them, so the ink grows outwards and the six holes stay open.
   const more=Math.max(0,t-10),thin=Math.min(sh,9.3);w+=more*1.65;const m=w/2;
   const outer=(thin+more*.68)*1.025,inner=(thin+more*.26)*1.03,bar=thin*.54+more*.16;
   const foot=outer+inner*.5,top=inner*1.5,left=w*.262-foot/2;
   const bend=[[0,outer,left,left+outer],[m-top/2,m-top/2+inner,left+foot-inner,left+foot]];
   for(const [a,b,c,d] of bend)for(const flip of [false,true]){
     const p=[[a,0],[b,0],[d,100],[c,100]].map(([x,y])=>[flip?w-x:x,y]);if(flip)p.reverse();
     paths.push(coords(p));skeleton.push({points:[[(p[0][0]+p[1][0])/2,p[0][1]],[(p[2][0]+p[3][0])/2,p[2][1]]],thickness:b-a,closed:false});
   }
   line(0,41,w,41,bar);line(0,59,w,59,bar);break;
  }
  case '†':case '‡':{
   let st=Math.min(sh,w*.27);line(h,0,h,100,st);line(0,32,w,32,st);
   if(c==='‡')line(0,66,w,66,st);break
  }
  case '©':case '®':case 'Ⓚ':case '⓪':case '①':case '②':case '③':case '④':case '⑤':case '⑥':case '⑦':case '⑧':case '⑨':case '⑩':case '⑪':case '⑫':case '⑬':case '⑭':case '⑮':case '⑯':case '⑰':case '⑱':case '⑲':case '⑳':{
   let text=c==='©'?'C':c==='®'?'R':c==='Ⓚ'?'K':c==='⓪'?'0':String(c.codePointAt(0)-9311);
   let ring=Math.min(sh*.7,11);
   // The cap kicks in near 847. Match the font between masters so
   // the live preview never pinches the digits at that breakpoint.
   if(/^\d+$/.test(text)&&t>15&&t<19){
     const start=15*.93*.7;
     ring+=narrow*(start+(11-start)*(t-15)/4-ring);
   }
   ellipse(h,50,(w-ring)*.5-1,50-ring/2-1,ring);
   let size=text.length>1?.46:.52;
   let pair=1,dx=0,heft=1;
   if(c==='⑳'){
     // Keep the full digit height and horizontal strokes of the family.
     // Condense both digits and their gap together inside the native ring.
     pair=adjust([1,1,.950,.890,.845,.800,.780]);
     dx=adjust([0,1.8,2.3,2.4,2.4,2,2],0);
   }else if('⑫⑭⑮⑰'.includes(c)){
     // In the narrow ring these digits stop growing just before weight 950.
     // Heavier, they run into the ring. Smaller, they stand below ⑬ and ⑯.
     heft=adjust([1,1,1,1,1,20.7/21,20.7/23]);
     if(c!=='⑭')dx=adjust([0,0,0,0,-2,-2,-2],0);
   }
   let letters=Array.from(text).map(ch=>glyph(ch,{...o,wear:0,width:100,weight:o.weight*.9*heft},0,f));
   let len=letters.reduce((s,g)=>s+g.w*size,0)+(letters.length-1)*3,xx=h-len/2;
   for(let j=0;j<text.length;j++){
     const x=h+(xx-h)*pair+dx;
     if(c==='⑳')baseChar(text[j],x,50-50*size,size,.9,100,0,()=>[pair,1,x,0]);
     else baseChar(text[j],x,50-50*size,size,.9*heft,100,0);
     xx+=letters[j].w*size+3;
   }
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
   const numerator=c==='⅔'?adjust([1,1,1,1,1,1,.95]):1;
   baseChar(num,0,0,.44*numerator,.98,100,0);baseChar(den,w-29*widthScale,56,.44,.98,100,0);line(w*.21,100,w*.79,0,Math.min(sh*.67,12));break
  }
  case '¹':case '²':case '³':{let n={'¹':'1','²':'2','³':'3'}[c];baseChar(n,0,0,.57,.93,100,0);break}
  case 'O/S':{
   w=110*widthScale;
   // Keep both outside edges anchored. Leave visible white space on
   // both sides of the slash, even at the narrowest width.
   const room=1-.08*narrow;
   const left=room*adjust([1,.975,.960,.950,.930,.930,.930]);
   const right=room*adjust([1,1,.985,.970,.950,.950,.955]);
   baseChar('O',1,0,.63*left,.9,100,0);
   baseChar('S',w-40,37,.63,.9,100,0,xmax=>[right,right,xmax,100]);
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
