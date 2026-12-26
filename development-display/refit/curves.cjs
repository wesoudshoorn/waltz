// Route C: keep the generator's own arcs through the polygon clipper.
//
// The generator samples each arc, offsets it into a stroke and merges the strokes with
// Clipper. Here every arc and every straight edge keeps its name. The merged polygon is a
// mask only: it says which named edges are exposed and in what order. Each edge is then
// written from its own definition, and each joint is solved from the two edges that meet.
// geometry.js is patched in memory only; no file in dist/ changes.
//
//   node curves.cjs weight width roundness lift quads-per-quarter > master.json
const vm=require('vm'),fs=require('fs'),path=require('path');
const dist=path.resolve(__dirname,'../../dist');
const ctx={WWMasterExport:true,ClipperLib:require(path.join(dist,'clipper.js')),console};ctx.window=ctx;
const [W,D,R='50',LIFT='0',Q='2']=process.argv.slice(2),perQuarter=+Q;

let nextId=0,strokes=0,lines=[],samples=[],indexed=-1,cells=new Map(),store=new Map();
const reset=()=>{nextId=0;strokes=0;lines=[];samples=[];indexed=-1;store=new Map()};
const cellKey=(x,y)=>x+','+y;
let letter='';// the one being drawn, and after it the one inside its ring or frame: ⑧8
function tagged(F,n,sweep){
 const a={id:nextId++,F,n,sweep,letter};
 return Array.from({length:n+1},(_,i)=>{const p=F(i/n);p.tags=[{a,i}];if(sweep===360&&i%n===0)p.tags.push({a,i:n-i});return p});
}
const arcF=(x,y,rx,ry,s,e)=>t=>{const q=(s+(e-s)*t)*Math.PI/180;return [x+rx*Math.cos(q),y+ry*Math.sin(q)]};
ctx.__arc=(x,y,rx,s,e,ry,n)=>tagged(arcF(x,y,rx,ry,s,e),n,Math.abs(e-s));
// A drawn curve is cut where it bends hardest: inside a heavy stroke that is where the edge folds. A
// quadratic has one such place, a cubic up to two; the search windows keep the count and order fixed.
// That place is found once, at the regular weight and width, and used at every master. Found again at
// each, it jumped along the tail of the @ from one width to the next and left a dent between them.
let regular=null,finding=false,turnOf=0;
function bent(F,n,sweep,windows){
 const h=1e-3,k=t=>{const a=F(t-h),b=F(t),c=F(t+h),x=[(c[0]-a[0])/2/h,(c[1]-a[1])/2/h],y=[(c[0]-2*b[0]+a[0])/h/h,(c[1]-2*b[1]+a[1])/h/h];return Math.abs(x[0]*y[1]-x[1]*y[0])/(Math.hypot(...x)**3||1)};
 const at=[0];for(const [u,v] of windows){let m=0,g=-1;for(let i=Math.ceil(n*u-.01);i<=Math.floor(n*v+.01);i++){const c=k(i/n);if(c>g*1.0001){g=c;m=i}}at.push(m)}at.push(n);
 if(finding)regular.push(at);else if(regular){const o=regular[turnOf++];if(!o||o.length!==at.length||o.at(-1)!==n)throw Error('this curve is not in the regular drawing');at.splice(0,at.length,...o)}
 const id=nextId++,parts=at.slice(1).map((b,j)=>{const a=at[j];return {a,b,arc:{id:id+'abc'[j],drawn:true,F:t=>F((a+t*(b-a))/n),n:b-a,sweep:sweep/(windows.length+1)}}});
 return Array.from({length:n+1},(_,i)=>{const p=F(i/n);p.tags=parts.filter(o=>i>=o.a&&i<=o.b).map(o=>({a:o.arc,i:i-o.a}));return p});
}
ctx.__curve=(p0,p1,p2,p3,n)=>bent(j=>{const k=1-j;return [0,1].map(z=>k*k*k*p0[z]+3*k*k*j*p1[z]+3*k*j*j*p2[z]+j*j*j*p3[z])},n,180,[[.15,.45],[.55,.85]]);
ctx.__quad=(a,b,c,n)=>bent(t=>{const u=1-t;return [0,1].map(z=>u*u*a[z]+2*u*t*b[z]+t*t*c[z])},n,180,[[.15,.85]]);
ctx.__map=(pts,fn)=>{const seen=new Map();return pts.map(p=>{const q=fn(p);if(p.tags)q.tags=p.tags.map(({a,i})=>{if(!seen.has(a))seen.set(a,{...a,F:t=>fn(a.F(t))});return {a:seen.get(a),i}});return q})};
// Two arcs that meet share a sample. Give the surviving point both tags.
ctx.__merge=(points,closed)=>{
 const n=points.length;points.forEach((p,i)=>{p.raw=i});
 for(let i=closed?0:1;i<n;i++){
  const p=points[(i+n-1)%n],q=points[i];
  // slice(1) drops a curve's first sample when it repeats the last one. Name the survivor for both.
  for(const [x,y] of [[p,q],[q,p]])for(const t of y.tags||[])for(const e of [t.i-1,t.i+1]){
   if(e!==0&&e!==t.a.n||x.tags?.some(o=>o.a===t.a))continue;
   const f=t.a.F(e/t.a.n);if(Math.hypot(f[0]-x[0],f[1]-x[1])<.02)x.tags=[...(x.tags||[]),{a:t.a,i:e}];
  }
  if(p===q||Math.hypot(p[0]-q[0],p[1]-q[1])>.0101)continue;
  const all=[...new Set([...(p.tags||[]),...(q.tags||[])])];
  if(all.length){p.tags=all;q.tags=all}
 }
};
const remember=(x,y,tag)=>samples.push({...tag,x,y});
function index(){
 if(indexed===samples.length)return;cells=new Map();indexed=samples.length;
 for(const t of samples){const k=cellKey(Math.floor(t.x*10),Math.floor(t.y*10));if(!cells.has(k))cells.set(k,[]);cells.get(k).push(t)}
}
const normal=(p,q)=>{const x=q[0]-p[0],y=q[1]-p[1],l=Math.hypot(x,y)||1;return [-y/l,x/l]};
ctx.__reg=(points,th,closed,limit)=>{
 let pts=points.filter((p,i)=>!i||Math.hypot(p[0]-points[i-1][0],p[1]-points[i-1][1])>.0101);
 if(closed&&pts.length>2&&Math.hypot(pts[0][0]-pts.at(-1)[0],pts[0][1]-pts.at(-1)[1])<=.0101)pts=pts.slice(0,-1);
 const n=pts.length,u=th/2,id=strokes++;
 const unit=(p,q)=>{const x=q[0]-p[0],y=q[1]-p[1],l=Math.hypot(x,y)||1;return [x/l,y/l]};
 const facet=(p,q)=>!!(p.tags&&q.tags&&p.tags.some(a=>q.tags.some(b=>a.a===b.a&&Math.abs(a.i-b.i)===1)));
 // Past the miter limit Clipper squares a corner off. Name that edge after its corner. A heavy
 // stroke can also pass the end of a short straight, which then folds back over the arc beside
 // it: the arc's own direction carries on, and the square stands where the straight's far end
 // was. Name both by the part they play, so they match the masters that do not fold.
 const folded=new Set();
 if(th)for(let i=closed?0:1;i<(closed?n:n-1);i++){
  const P=pts[(i+n-1)%n],V=pts[i],N=pts[(i+1)%n],d=unit(P,V),e=unit(V,N),long=u*4+Math.hypot(V[0]-P[0],V[1]-P[1])+Math.hypot(V[0]-N[0],V[1]-N[1]),c=d[0]*e[0]+d[1]*e[1];if(1+c>=(limit?2/limit**2:2/9))continue;
  const s=-Math.sign(d[0]*e[1]-d[1]*e[0])||1,x=u*Math.tan(Math.acos(Math.max(-1,c))/4),m=normal(P,V),k=normal(V,N),side=s>0?'+':'-';
  const A=[V[0]+s*u*m[0],V[1]+s*u*m[1]],B=[V[0]+s*u*k[0],V[1]+s*u*k[1]],A1=[A[0]+d[0]*x,A[1]+d[1]*x],B1=[B[0]-e[0]*x,B[1]-e[1]*x];
  // Only a short straight can fold; a long one makes a real corner. One fixed length, so that
  // the answer is the same at every weight.
  const short=(p,q)=>Math.hypot(q[0]-p[0],q[1]-p[1])<15,before=facet(P,V)&&short(V,N),after=facet(V,N)&&short(P,V);let name=(V.raw??i)+'^';
  if(before&&!after){folded.add(i);name=!closed&&i===n-2?'e':(N.raw??i+1)+'^';lines.push({name:id+':'+(V.raw??i)+side,a:A,b:A1,reach:long})}
  if(after&&!before){folded.add((i+n-1)%n);name=!closed&&i===1?'s':(P.raw??i-1)+'^';lines.push({name:id+':'+(P.raw??i-1)+side,a:B,b:B1,reach:long})}
  if(facet(P,V)&&!before)lines.push({name:id+':'+(V.raw??i)+'~',a:A,b:A1,reach:.3});
  if(facet(V,N)&&!after)lines.push({name:id+':'+(V.raw??i)+'~',a:B,b:B1,reach:.3});
  lines.push({name:id+':'+name,a:A1,b:B1,reach:.3});
 }
 // Straight edges get names too: stroke, place in the stroke's own point list, side.
 if(th)for(let i=0;i<(closed?n:n-1);i++){
  const p=pts[i],q=pts[(i+1)%n],flip=folded.has(i)?-1:1;if(facet(p,q))continue;
  const m=normal(p,q);for(const s of [1,-1])lines.push({name:id+':'+(p.raw??i)+(s*flip>0?'+':'-'),a:[p[0]+s*u*m[0],p[1]+s*u*m[1]],b:[q[0]+s*u*m[0],q[1]+s*u*m[1]],reach:u*4+1});
 }
 if(th&&!closed)for(const [e,p,q,k] of [['s',pts[0],pts[1],0],['e',pts[n-1],pts[n-2],n-2]]){if(folded.has(k))continue;const m=normal(p,q);lines.push({name:id+':'+e,a:[p[0]+u*m[0],p[1]+u*m[1]],b:[p[0]-u*m[0],p[1]-u*m[1]],reach:.5})}
 pts.forEach((p,i)=>{
  if(!p.tags)return;
  if(!th){for(const t of p.tags)t.a.dot=true;for(const t of p.tags)remember(p[0],p[1],{...t,s:0,u:0});return}
  const before=closed||i?normal(pts[(i+n-1)%n],p):null,after=closed||i<n-1?normal(p,pts[(i+1)%n]):null;
  const a=before||after,b=after||before,k=1+a[0]*b[0]+a[1]*b[1];if(k<.05)return;
  // A stroke may run along an arc backwards (C, G). The side is measured along the arc itself.
  const along=t=>{const nx=pts[(i+1)%n].tags?.find(o=>o.a.id===t.a.id&&o.i!==t.i),pv=pts[(i+n-1)%n].tags?.find(o=>o.a.id===t.a.id&&o.i!==t.i);
   const wrap=d=>Math.abs(d)>t.a.n/2?-d:d;return nx&&(closed||i<n-1)?Math.sign(wrap(nx.i-t.i)):pv?Math.sign(wrap(t.i-pv.i)):1};
  for(const s of [1,-1])for(const t of p.tags)remember(p[0]+s*u*(a[0]+b[0])/k,p[1]+s*u*(a[1]+b[1])/k,{...t,s:s*along(t),u});
 });
};
// The sides of a wedge are not a stroke's. They are named by their place in it.
ctx.__wedge=points=>{const id=strokes++;points.forEach((a,i)=>lines.push({name:id+':w'+i,a,b:points[(i+1)%points.length],reach:.5}))};
// Letters reused inside other glyphs are shifted or scaled after drawing. Their sources go with them.
const moved=(k,dx,dy)=>({sample:t=>({...t,x:t.x*k+dx,y:t.y*k+dy,u:t.u*k,a:{...t.a,F:v=>{const p=t.a.F(v);return [p[0]*k+dx,p[1]*k+dy]}}}),
 line:l=>({...l,a:[l.a[0]*k+dx,l.a[1]*k+dy],b:[l.b[0]*k+dx,l.b[1]*k+dy],reach:l.reach*k})});
ctx.__shift=(dx,dy)=>{if(!dx&&!dy)return;const m=moved(1,dx,dy);samples.push(...samples.map(m.sample));lines.push(...lines.map(m.line))};
// An alternate is drawn after its standard form. Forget the first drawing.
let nested=0;
ctx.__restart=()=>{if(nested)return;nextId=0;strokes=0;lines=[];samples=[];indexed=-1};
// Letters trimmed to the cap height get their flat ends from the trim, not from a stroke.
ctx.__clip=w=>{for(const y of [0,100])lines.push({name:strokes+':'+(y?'foot':'head'),a:[-100,y],b:[w+100,y],reach:0,trim:true})};
ctx.__sides=w=>{for(const x of [0,w])lines.push({name:strokes+':'+(x?'right':'left'),a:[x,-100],b:[x,200],reach:0,trim:true});ctx.__clip(w)};
ctx.__mark=ch=>{nested++;const m=[samples.length,lines.length,letter];letter+=ch;return m};
ctx.__move=([a,b,outer],k,dx,dy)=>{nested--;letter=outer;const m=moved(k,dx,dy);samples=samples.slice(0,a).concat(samples.slice(a).map(m.sample));lines=lines.slice(0,b).concat(lines.slice(b).map(m.line));indexed=-1};
// Clipper rounds to 0.01 and re-intersects inner edges, which slides a shallow corner by up to about 0.1.
function lookup(x,y,tol=.15){
 index();
 const X=Math.floor(x*10),Y=Math.floor(y*10),out=[];
 for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)for(const t of cells.get(cellKey(X+i,Y+j))||[]){
  const off=Math.hypot(t.x-x,t.y-y);if(off<tol)out.push({...t,off})}
 return out;
}
const chord=(t,step)=>samples.find(o=>o.a.id===t.a.id&&o.s===t.s&&o.i===t.i+step);
function patch(src,pairs){for(const [a,b] of pairs){if(!src.includes(a))throw Error('patch target moved: '+a.slice(0,60));src=src.split(a).join(b)}return src}
const patches={
 'specimen/display-forms.js':[["    return G.get(c,s,alt);\n","    __restart();vm_cache_clear();return G.get(c,s,alt);\n"]],
 'geometry.js':[
  ["{return Array.from({length:11},(_,i)=>{let q=(start+(end-start)*i/10)*Math.PI/180;return [x+r*Math.cos(q),y+ry*Math.sin(q)]})}","{return __arc(x,y,r,start,end,ry,10)}"],
  [" if(th<.15)return;\n"," if(th<.15)return;__merge(points,closed);\n"],
  [" let co=new C.ClipperOffset(3,.1),result=[];"," __reg(points,th,closed);let co=new C.ClipperOffset(3,.1),result=[];"],
  [" if(trim)result=boolean("," if(trim)__clip(w);if(trim)result=boolean("],
  ["||'KZ17'.includes(c))shape=boolean(shape,","||'KZ17'.includes(c))__sides(w),shape=boolean(shape,"],
  ["let pts=arc(x,y,d/2,0,360);","let pts=arc(x,y,d/2,0,360);__merge(pts,true);__reg(pts,0,true);"],
  ["add(c==='6'?pts:pts.map(([x,y])=>[w-x,100-y]))","add(c==='6'?pts:__map(pts,([x,y])=>[w-x,100-y]))"]],
 'accents.js':[
  ["{return Array.from({length:count+1},(_,i)=>{let t=i/count,u=1-t;return [u*u*a[0]+2*u*t*b[0]+t*t*c[0],u*u*a[1]+2*u*t*b[1]+t*t*c[1]]})}","{return __quad(a,b,c,count)}"],
  ["{return Array.from({length:n+1},(_,i)=>{let theta=(a+(b-a)*i/n)*Math.PI/180;return [x+rx*Math.cos(theta),y+ry*Math.sin(theta)]})}","{return __arc(x,y,rx,a,b,ry,n)}"],
  [" const co=new C.ClipperOffset(3,.1),out=[];"," __merge(points,closed);__reg(points,th,closed);const co=new C.ClipperOffset(3,.1),out=[];"],
  ["{return contours.map(p=>p.map(([x,y])=>[round(x+dx),round(y+dy)]))}","{__shift(dx,dy);return contours.map(p=>p.map(([x,y])=>[round(x+dx),round(y+dy)]))}"]],
 'punctuation.js':[
  ["   const g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);","   const mark=__mark(ch),g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);__move(mark,scale,x,y);"],
  ["return Array.from({length:n+1},(_,i)=>{let q=(start+(end-start)*i/n)*Math.PI/180;return [x+rx*Math.cos(q),y+ry*Math.sin(q)]})","return __arc(x,y,rx,start,end,ry,n)"],
  ["return Array.from({length:n+1},(_,i)=>{let j=i/n,k=1-j; return [k*k*k*p0[0]+3*k*k*j*p1[0]+3*k*j*j*p2[0]+j*j*j*p3[0],k*k*k*p0[1]+3*k*k*j*p1[1]+3*k*j*j*p2[1]+j*j*j*p3[1]]})","return __curve(p0,p1,p2,p3,n)"],
  ["   points=points.filter((p,i)=>!i||","   __merge(points,closed);points=points.filter((p,i)=>!i||"],
  ["   let co=new C.ClipperOffset(2.7,.09),out=[];","   __reg(points,th,closed,2.7);let co=new C.ClipperOffset(2.7,.09),out=[];"],
  ["{paths.push(coords(arc(x,y,d/2,0,360,d/2,24).slice(0,-1)));","{const ring=arc(x,y,d/2,0,360,d/2,24);__merge(ring,true);__reg(ring,0,true);paths.push(coords(ring.slice(0,-1)));"],
  ["   paths.push(coords([[x-nx*a,y-ny*a],[z-nx*b,k-ny*b],[z+nx*b,k+ny*b],[x+nx*a,y+ny*a]]));","   const side=[[x-nx*a,y-ny*a],[z-nx*b,k-ny*b],[z+nx*b,k+ny*b],[x+nx*a,y+ny*a]];__wedge(side);paths.push(coords(side));"]]
};
for(const f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/display-forms.js']){
 let src=fs.readFileSync(path.join(dist,f),'utf8');if(patches[f])src=patch(src,patches[f]);
 vm.runInNewContext(src,ctx);
}
ctx.vm_cache_clear=()=>vm.runInNewContext('cache.clear()',ctx);
const NOTCH=+(process.env.NOTCH||Math.max(.5,1.5-W/200));
const Disp=ctx.WWDisplay,info=ctx.cornerInfo;

const span=a=>{if(a.span)return a.span;let l=0;for(let i=0;i<24;i++){const p=a.F(i/24),q=a.F((i+1)/24);l+=Math.hypot(p[0]-q[0],p[1]-q[1])}return a.span=l};
function offsetAt(tag,t){
 // Past its own end a curve carries on straight, as the outside of a sharp corner does.
 if(tag.a.sweep<360&&(t<0||t>1)){const e=t<0?0:1,q=offsetAt(tag,e),l=span(tag.a)*(t-e);return {p:[q.p[0]+q.d[0]*l,q.p[1]+q.d[1]*l],d:q.d}}
 const F=tag.a.F,h=1e-4,n=normal(F(t-h),F(t+h)),p=F(t);
 return {p:[p[0]+tag.s*tag.u*n[0],p[1]+tag.s*tag.u*n[1]],d:[n[1],-n[0]]};
}
const dist2=(a,b)=>(a[0]-b[0])**2+(a[1]-b[1])**2,cross=(a,b)=>a[0]*b[1]-a[1]*b[0],dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
const bend=(a,b)=>Math.abs(Math.atan2(cross(a,b),dot(a,b)))*180/Math.PI;
// A primitive runs in the direction of the outline. A line's parameter is distance; an arc's is 0..1.
function linePrimitive(names,a,b){const l=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/l,(b[1]-a[1])/l];return {line:true,names,at:t=>({p:[a[0]+d[0]*t,a[1]+d[1]*t],d}),near:p=>(p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]}}
function arcPrimitive(e,first,last){
 const tip=[null,null],f=e.dir>0?t=>t:t=>1-t,at=t=>{
  if(t>1&&tip[1]||t<0&&tip[0]){const k=t>1?1:0,o=at(k),v=tip[k],x=k?v[0]-o.p[0]:o.p[0]-v[0],y=k?v[1]-o.p[1]:o.p[1]-v[1],l=Math.hypot(x,y),d=[x/l,y/l],g=(t-k)*span(e.tag.a);return {p:[o.p[0]+d[0]*g,o.p[1]+d[1]*g],d}}
  const q=offsetAt(e.tag,f(t));return e.dir>0?q:{p:q.p,d:[-q.d[0],-q.d[1]]}};
 // Which way the offset curve really runs: past its centre an inside offset turns back.
 // Where the stroke is wider than the bend, the inside edge turns back on itself. Only the longest
 // stretch that runs forward and that the mask showed is part of the letter.
 let lo=-9,hi=9,loops=false;{
  const N=48,ahead=[],q=Array.from({length:N+1},(_,i)=>at(i/N));for(let i=0;i<N;i++){const v=[q[i+1].p[0]-q[i].p[0],q[i+1].p[1]-q[i].p[1]];ahead.push(dot(v,q[i].d)>-1e-4?Math.hypot(...v):-1)}
  // A tiny turn-back in the middle (the inside of a tight breve) is only a pinch: the edge runs through it.
  {const step=q.slice(1).map((p,i)=>Math.sqrt(dist2(p.p,q[i].p))),all=step.reduce((a,b)=>a+b,0);for(let i=1;i<N;i++)if(ahead[i]<0&&ahead[i-1]>=0){let k=i,back=0;while(k<N&&ahead[k]<0)back+=step[k++];if(k<N&&back<all*.08)for(let j=i;j<k;j++)ahead[j]=0;i=k}}
  if(ahead.includes(-1)&&first!==last){loops=true;const x=Math.min(f(first/e.tag.a.n),f(last/e.tag.a.n)),y=Math.max(f(first/e.tag.a.n),f(last/e.tag.a.n));let best=-1;
   for(let i=0;i<N;){if(ahead[i]<0){i++;continue}let k=i,sum=0;while(k<N&&ahead[k]>=0){if((k+1)/N>x&&k/N<y)sum+=ahead[k];k++}
    if(sum>best){best=sum;lo=i?i/N:-9;hi=k<N?k/N:9}i=k}}}
 let len=0;for(let i=0;i<24;i++)len+=Math.sqrt(dist2(at(i/24).p,at((i+1)/24).p));
 return {arc:e.tag.a,tip,lo,hi,names:[e.label],first:f(first/e.tag.a.n),last:f(last/e.tag.a.n),facet:len/e.tag.a.n,len,at,near:p=>{
  let t=0,g=1e9;for(let i=-3;i<=43;i++){if(i/40<lo||i/40>hi)continue;const q=dist2(at(i/40).p,p);if(q<g){g=q;t=i/40}}
  let step=1/40;for(let k=0;k<26;k++){for(const c of [t-step,t+step]){if(c<lo||c>hi)continue;const q=dist2(at(c).p,p);if(q<g){g=q;t=c}}step/=1.6}
  if(e.tag.a.sweep<360)for(const [end,on] of [[0,lo<0],[1,hi>1]]){if(!on)continue;const q={p:at(end).p,d:at(end?1+1e-9:-1e-9).d},k=dot([p[0]-q.p[0],p[1]-q.p[1]],q.d)/span(e.tag.a),c=end+Math.max(-1.5,Math.min(1.5,k));if((end?k>0:k<0)&&dist2(at(c).p,p)<g){g=dist2(at(c).p,p);t=c}}
  return t}};
}
function meet(X,Y,guess){
 let s=X.near(guess),t=Y.near(guess),p,q;
 for(let k=0;k<30;k++){
  p=X.at(s);q=Y.at(t);const g=[q.p[0]-p.p[0],q.p[1]-p.p[1]];if(g[0]**2+g[1]**2<1e-12)break;
  const det=cross(p.d,q.d);if(Math.abs(det)<1e-3)return null;
  const a=cross(g,q.d)/det,b=cross(g,p.d)/det;   // steps along each tangent, as distances
  s=X.near([p.p[0]+p.d[0]*a,p.p[1]+p.d[1]*a]);t=Y.near([q.p[0]+q.d[0]*b,q.p[1]+q.d[1]*b]);
 }
 p=X.at(s);q=Y.at(t);return dist2(p.p,q.p)<1e-3&&dist2(p.p,guess)<4?{s,t,p:p.p}:null;
}
// Large full rings get 30-degree pieces: at their radius 45 degrees would be 1.5 units off.
// A stroke can start inside a dot (comma). Where its flat end is hidden, the dot's edge is cut at
// the point straight above it, so the masters where the end pokes out have somewhere to go.
const headOf=a=>{if(a.sweep!==360||!a.dot)return null;if(a.head!==undefined)return a.head;
 const p=a.F(0),q=a.F(.5),c=[(p[0]+q[0])/2,(p[1]+q[1])/2],r=Math.sqrt(dist2(p,q))/2;a.head=null;
 for(const l of lines){
  if(!/:s$/.test(l.name))continue;const id=l.name.split(':')[0],e=lines.find(o=>o.name===id+':e');if(!e||lines.some(o=>o.name===id+':1+'))continue;
  const f=[(l.a[0]+l.b[0])/2,(l.a[1]+l.b[1])/2],g=[(e.a[0]+e.b[0])/2,(e.a[1]+e.b[1])/2],k=Math.sqrt(dist2(f,g)),x=(f[0]-g[0])/k,y=(f[1]-g[1])/k,v=[c[0]-f[0],c[1]-f[1]];
  // the dot sits on the first part of the stroke
  if(-dot(v,[x,y])<-r||-dot(v,[x,y])>k*.6||Math.abs(cross(v,[x,y]))>r*1.2+1.5)continue;
  a.head=[[c[0]+r*x,c[1]+r*y]];a.stroke=id}
 return a.head};
const pieces=a=>headOf(a)?6:a.n===40?12:Math.max(1,Math.ceil(a.sweep/(90/perQuarter)-.01));
function arcPoints(X,t0,t1){
 // Cut into pieces that turn equally. On a circle that is equal lengths.
 const k=pieces(X.arc),N=96,run=[0];let last=null;
 for(let i=0;i<=N;i++){const d=X.at(t0+(t1-t0)*i/N).d;if(last)run.push(run.at(-1)+Math.min(bend(last,d)*Math.PI/180,.5)+.002);last=d}
 let turn=0;{let sign=0;for(let i=1;i<=N;i++){const c=cross(X.at(t0+(t1-t0)*(i-1)/N).d,X.at(t0+(t1-t0)*i/N).d);if(Math.abs(c)<1e-5)continue;if(sign&&Math.sign(c)!==sign&&i>N*.08&&i<N*.92){turn=i/N;break}sign=Math.sign(c)}}
 // A bend back of a few degrees is not an S. Cutting there leaves one long piece that cannot follow.
 if(turn){const side=(u,v)=>{let l=0;for(let i=u+1;i<=v;i++)l+=bend(X.at(t0+(t1-t0)*(i-1)/N).d,X.at(t0+(t1-t0)*i/N).d);return l},i=Math.round(turn*N);if(Math.min(side(0,i),side(i,N))<5)turn=0}
 const cut=q=>{const g=q*run[N];let i=1;while(i<N&&run[i]<g)i++;return t0+(t1-t0)*(i-1+(g-run[i-1])/(run[i]-run[i-1]))/N};
 const ts=Array.from({length:k+1},(_,j)=>j===0?t0:j===k?t1:turn&&j===Math.floor(k/2)?t0+(t1-t0)*turn:cut(j/k));
 // The font keeps only the handles: two pieces meet halfway between theirs. On a circle that is the
 // cut itself. On an uneven curve, move each cut to where its two handles are equally long.
 const reach=(u,v,w)=>{const A=X.at(u),B=X.at(v),C=X.at(w);return [Math.sqrt(dist2(control(A,B),B.p)),Math.sqrt(dist2(control(B,C),B.p))]};
 if(!turn)for(let pass=0;pass<(k>2?12:1);pass++)for(let j=1;j<k;j++){
  const [l,r]=reach(ts[j-1],ts[j],ts[j+1]);if(Math.abs(l-r)<=.1*Math.max(l,r))continue;
  let lo=ts[j-1],hi=ts[j+1];for(let i=0;i<30;i++){const m=(lo+hi)/2,[x,y]=reach(ts[j-1],m,ts[j+1]);if(x<y)lo=m;else hi=m}
  ts[j]=(lo+hi)/2;
 }
 const at=ts.map(t=>X.at(t)),out=[at[0].p];
 for(let j=0;j<k;j++)out.push(control(at[j],at[j+1]));
 out.push(at[k].p);return out;
}
function control({p,d},{p:q,d:e}){
 const det=cross(d,e),mid=[(p[0]+q[0])/2,(p[1]+q[1])/2];if(Math.abs(det)<1e-4)return mid;
 const s=cross([q[0]-p[0],q[1]-p[1]],e)/det,x=[p[0]+s*d[0],p[1]+s*d[1]];return dist2(x,mid)<4*dist2(p,q)+1e-9?x:mid;
}
function edgeNames(p,q){
 const out=[],lap=new Map(),len=Math.hypot(p[0]-q[0],p[1]-q[1]);if(len<.02)return out;
 for(const l of lines){
  const x=l.b[0]-l.a[0],y=l.b[1]-l.a[1],n=Math.hypot(x,y);if(n<.02)continue;
  const off=v=>Math.abs((v[0]-l.a[0])*y-(v[1]-l.a[1])*x)/n,at=v=>((v[0]-l.a[0])*x+(v[1]-l.a[1])*y)/n;
  const over=(Math.min(n,Math.max(at(p),at(q)))-Math.max(0,Math.min(at(p),at(q))))/len;
  if(off(p)<.06&&off(q)<.06&&(over>.1&&len>.4||Math.min(at(p),at(q))>-l.reach&&Math.max(at(p),at(q))<n+l.reach)&&(len>.4||bend([x,y],[q[0]-p[0],q[1]-p[1]])%180<12)){out.push(l);lap.set(l,over)}
 }
 if(out.some(l=>!l.trim))for(let i=out.length-1;i>=0;i--)if(out[i].trim)out.splice(i,1);
 // Two strokes can lie on one line. The edge belongs to the one that is really there.
 return out.some(l=>lap.get(l)>.5)?out.filter(l=>lap.get(l)>.1):out;
}
// Does this arc carry on smoothly from the straight before it (end 0) or into the one after it (end 1)?
function flows(e,o,end){if(o.arc||!o.on.length)return false;const l=Math.sqrt(dist2(o.a,o.b)),q=arcPrimitive(e.arc,0,0).at(end),z=end?o.a:o.b;
 return l>.5&&dist2(q.p,z)<.3&&bend(q.d,[(o.b[0]-o.a[0])/l,(o.b[1]-o.a[1])/l])<5}
// The merged polygon is only a mask: which source edges are exposed, in what order.
function structure(poly,t,opt,tips){
 const v=poly.map(q=>[q.X/100,q.Y/100]),n=v.length,tags=v.map(p=>lookup(p[0],p[1]));
 let list=v.map((a,j)=>{
  const b=v[(j+1)%n];let best=null;
  for(const p of tags[j])for(const q of tags[(j+1)%n]){
   if(p.a.id!==q.a.id||p.s!==q.s||p.i===q.i)continue;
   const gap=Math.abs(p.i-q.i)+p.off+q.off;if(gap>3)continue;
   if(!best||gap<best.gap)best={gap,tag:p,label:p.a.id+'/'+p.s,dir:Math.sign(q.i-p.i),from:p.i,to:q.i};
  }
  return {a,b,arc:best,len:Math.sqrt(dist2(a,b))};
 });
 for(const e of list)if(!e.arc){e.on=edgeNames(e.a,e.b);if(!e.on.length&&e.len<.45)e.drop=true;if(e.len<.015)e.drop=true}
 // The first bit of an arc is nearly in line with the straight before it. Its angle says which it is.
 list.forEach((e,j)=>{
  if(e.arc)return;
  if(e.len>.03&&e.len<.2){ // too short for an angle: an arc's first sample, then a sharp corner
   const p=list[(j+n-1)%n],q=list[(j+1)%n],v=o=>[o.b[0]-o.a[0],o.b[1]-o.a[1]];
   for(const [at,o,z,way] of [[j,p,q,1],[(j+1)%n,q,p,-1]]){if(o.arc||!o.on?.length||o.len<1||z.len<1||bend(v(o),v(z))<95)continue;
    const t=tags[at].find(t=>t.off<.05&&(!t.i||t.i===t.a.n)&&chord(t,t.i?-1:1));if(!t)continue;
    e.arc={tag:t,label:t.a.id+'/'+t.s,dir:(t.i?-1:1)*way,from:t.i,to:t.i};e.tail=true;e.drop=false;return}}
  if(!e.on.length||e.len<.2)return;const d=[e.b[0]-e.a[0],e.b[1]-e.a[1]],lean=v=>{const x=bend(v,d);return Math.min(x,180-x)},off=Math.min(...e.on.map(l=>lean([l.b[0]-l.a[0],l.b[1]-l.a[1]])));if(off<2.5)return;
  for(const [at,far,way] of [[j,e.b,1],[(j+1)%n,e.a,-1]])for(const t of tags[at]){
   if(t.off>.06||t.i&&t.i!==t.a.n)continue;const step=t.i?-1:1,o=chord(t,step);if(!o)continue;
   const v=[o.x-t.x,o.y-t.y],w=[far[0]-t.x,far[1]-t.y];if(dot(v,w)<=0||lean(v)>off/3)continue;
   e.arc={tag:t,label:t.a.id+'/'+t.s,dir:step*way,from:t.i,to:t.i};e.tail=true;return}
 });
 // A stretch from an arc's sample to a cut lies on that arc even when no whole facet survives.
 list.forEach((e,j)=>{
  if(e.arc||e.on.length)return;
  for(const [at,far,way] of [[j,e.b,1],[(j+1)%n,e.a,-1]])for(const t of tags[at]){
   const X=arcPrimitive({tag:t,dir:1,label:''},0,0),here=t.i/t.a.n,g=X.near(far);if(Math.abs(g-here)*t.a.n>1.3||Math.abs(g-here)<1e-3||dist2(X.at(g).p,far)>.02)continue;
   e.arc={tag:t,label:t.a.id+'/'+t.s,dir:Math.sign(g-here)*way,from:t.i,to:t.i};e.tail=true;e.drop=false;return;
  }
 });
 // Clipper cuts the chord, which on a tight bend is well inside the curve itself.
 list.forEach((e,j)=>{
  if(e.arc||e.on.length)return;
  for(const [at,far,way] of [[j,e.b,1],[(j+1)%n,e.a,-1]])for(const t of tags[at]){
   if(t.off>.1)continue;
   for(const step of [1,-1]){const o=chord(t,step);if(!o)continue;const x=o.x-t.x,y=o.y-t.y,l=Math.hypot(x,y),k=((far[0]-t.x)*x+(far[1]-t.y)*y)/l;
    if(l<.02||k<=0||k>l+.05||Math.abs((far[0]-t.x)*y-(far[1]-t.y)*x)/l>.06)continue;
    e.arc={tag:t,label:t.a.id+'/'+t.s,dir:step*way,from:t.i,to:t.i};e.tail=true;e.drop=false;return}
  }
 });
 // The last stretch of a trimmed arc runs from a sample to the cut: it lies on the arc, not on a line.
 for(const [k,side] of [[1,'a'],[-1,'b']])for(let j=0;j<n;j++){
  const e=list[j],f=list[(j-k+n)%n];if(e.arc||e.on?.length||!f.arc)continue;
  const X=arcPrimitive(f.arc,0,0),far=k>0?e.b:e.a,g=X.near(far);
  if(g>-.02&&g<1.02&&dist2(X.at(g).p,far)<.03){e.arc={...f.arc};e.tail=true;e.drop=false}
 }
 if(list.every(e=>e.drop))return null;
 let c=list.findIndex((e,j)=>!e.drop&&!(e.arc&&list[(j+n-1)%n].arc?.label===e.arc.label&&list[(j+n-1)%n].arc.dir===e.arc.dir));if(c<0)c=0;
 list=list.slice(c).concat(list.slice(0,c));
 let run=[];
 for(const e of list){
  const l=run.at(-1);if(e.drop){if(l)l.loose.push(e.a,e.b);continue}
  if(e.arc&&l?.arc&&l.arc.label===e.arc.label&&l.arc.dir===e.arc.dir){if(!e.tail)l.to=e.arc.to;l.b=e.b;l.cut1=!!e.tail;continue}
  if(!e.arc&&l&&!l.arc&&bend([l.b[0]-l.a[0],l.b[1]-l.a[1]],[e.b[0]-e.a[0],e.b[1]-e.a[1]])<.6&&Math.min(l.len,e.len)>.02&&(!l.loose.length||l.on.some(o=>e.on.includes(o)))){l.b=e.b;l.len+=e.len;for(const o of e.on)if(!l.on.includes(o))l.on.push(o);continue}
  if(!e.arc&&l&&!l.arc&&l.on.some(o=>e.on.includes(o))&&dot([l.b[0]-l.a[0],l.b[1]-l.a[1]],[e.b[0]-e.a[0],e.b[1]-e.a[1]])>0){l.b=e.b;l.len+=e.len;continue}
  run.push({...e,on:[...(e.on||[])],from:e.arc?.from,to:e.arc?.to,cut0:!!e.tail,cut1:!!e.tail,loose:[]});
 }
 // Near its ends a tight offset curve folds back and is reported in pieces. It is one edge.
 for(let i=run.length-1;i>0;i--){const l=run[i-1],e=run[i];if(l.arc&&e.arc&&l.arc.label===e.arc.label){
  const big=Math.abs(l.to-l.from)>=Math.abs(e.to-e.from)?l:e;run.splice(i-1,2,{...big,a:l.a,b:e.b,cut0:l.cut0,cut1:e.cut1,loose:[],from:big.from,to:big.to})}}
 // A nameless link between two arcs that follow on from each other is not an edge of the design.
 for(let i=run.length-1;i>=0&&run.length>3;i--){const n=run.length,e=run[i],p=run[(i+n-1)%n],q=run[(i+1)%n];
  if(e.arc||e.on.length||!p.arc||!q.arc)continue;
  const X=arcPrimitive(p.arc,0,0).at(1),Y=arcPrimitive(q.arc,0,0).at(0);if(dist2(X.p,Y.p)<.25&&bend(X.d,Y.d)<12){p.b=X.p;q.a=Y.p;p.cut1=q.cut0=false;p.to=p.arc.dir>0?p.arc.tag.a.n:0;q.from=q.arc.dir>0?0:q.arc.tag.a.n;run.splice(i,1)}}
 // Two flat ends that nearly touch can leave a speck of another stroke's arc between them.
 for(let i=run.length-1;i>=0&&run.length>3;i--){const n=run.length,e=run[i],p=run[(i+n-1)%n],q=run[(i+1)%n];
  if(e.arc&&p!==q&&p.arc&&q.arc&&p.arc.label===q.arc.label&&dist2(e.a,e.b)<.04){const big=dist2(p.a,p.b)>=dist2(q.a,q.b)?p:q,same=p.arc.dir===q.arc.dir;Object.assign(p,same?{b:q.b,to:q.to,cut1:q.cut1}:{arc:big.arc,from:big.from,to:big.to,cut0:big.cut0,cut1:big.cut1,b:q.b});p.loose.push(e.a,...q.loose);run.splice(run.indexOf(q),1);run.splice(run.indexOf(e),1);continue}
  if(!e.arc||dist2(e.a,e.b)>.04||p.arc&&q.arc&&p.arc.label===q.arc.label||[[p,0],[q,1]].some(([o,end])=>flows(e,o,end)))continue;
  const z=[(e.a[0]+e.b[0])/2,(e.a[1]+e.b[1])/2];p.b=z;q.a=z;run.splice(i,1)}
 // Two strokes that run together can cross back and forth: a speck of each, ten units at most, before the outline goes
 // on along the other. That is one crossing, and there they flow into each other. The specks put a nib on the &.
 for(let i=0;i<run.length&&run.length>4;i++){const n=run.length,far=e=>Math.sqrt(dist2(e.a,e.b)),arcs=[];let k=i;
  while(arcs.length<4&&k<i+n){const e=run[k%n];if(e.arc)arcs.push([e,k]);else if(far(e)>.25)break;k++}
  if(arcs.length<4||arcs[0][1]!==i||arcs[3][1]>=n)continue;const [[p],[b],[a],[q]]=arcs,l=e=>e.arc.label;
  if(l(p)===l(b)||l(p)!==l(a)||l(b)!==l(q)||far(b)>1.1||far(a)>1.1||far(p)<2||far(q)<2)continue;
  p.b=q.a=[(b.b[0]+a.a[0])/2,(b.b[1]+a.a[1])/2];p.cut1=q.cut0=p.flows=true;run.splice(i+1,arcs[3][1]-i-1)}
 // Clipper's rounding can tilt part of a flat end by a degree or two. It is still that flat end,
 // unless it leaves the line by 5 units: then the slope is drawn (the foot of the barred I with ogonek).
 // The side of a stroke has less room, 2 units: there it is where Į and Ą meet their tail.
 for(let i=run.length-1;i>=0&&run.length>3;i--){const n=run.length,e=run[i];if(e.arc||e.on.length)continue;
  const v=o=>[o.b[0]-o.a[0],o.b[1]-o.a[1]],p=run[(i+n-1)%n],q=run[(i+1)%n],same=o=>!o.arc&&o.on.length&&bend(v(o),v(e))<6&&Math.abs(cross(v(o),v(e)))<(o.on.some(l=>/:[es]$/.test(l.name))?.5:.2)*Math.hypot(...v(o));
  if(same(q)){q.a=e.a;run.splice(i,1)}else if(same(p)){p.b=e.b;run.splice(i,1)}}
 // A short nameless edge whose neighbours meet beside it is a leftover of the offset.
 for(let i=run.length-1;i>=0&&run.length>3;i--){const n=run.length,e=run[i],p=run[(i+n-1)%n],q=run[(i+1)%n],len=Math.sqrt(dist2(e.a,e.b));
  // Outlines drawn point by point (the 1) carry no names and have no leftovers.
  if(e.arc||e.on.length||len>1.6||run.every(o=>!o.arc&&!o.on.length))continue;
  const prim=o=>o.arc?arcPrimitive(o.arc,0,0):Math.sqrt(dist2(o.a,o.b))>.02?linePrimitive([],o.a,o.b):null,X=prim(p),Y=prim(q),z=[(e.a[0]+e.b[0])/2,(e.a[1]+e.b[1])/2],m=X&&Y&&meet(X,Y,z);
  if(!m||dist2(m.p,z)>Math.max(.04,len*len))continue;
  // Unless the corner it would make stands clear of it: then the slope is drawn (where a thin Į meets its tail).
  if(len>.5&&Math.abs(cross([e.b[0]-e.a[0],e.b[1]-e.a[1]],[m.p[0]-e.a[0],m.p[1]-e.a[1]]))/len>.3)continue;
  p.b=m.p;q.a=m.p;p.loose.push(e.a,e.b);run.splice(i,1)}
 // What lay between two pieces of one straight edge may be gone by now: then it is one edge again. Left in two at the
 // crossbar masters alone, the leg of Ą folded over itself at Crossbar -100 and a white crack ran through its tail.
 for(let i=run.length-1;i>0&&run.length>3;i--){const l=run[i-1],e=run[i];
  if(l.arc||e.arc||!l.on.some(o=>e.on.some(q=>q.name===o.name))||dot([l.b[0]-l.a[0],l.b[1]-l.a[1]],[e.b[0]-e.a[0],e.b[1]-e.a[1]])<=0)continue;
  l.b=e.b;l.loose.push(...e.loose);for(const o of e.on)if(!l.on.includes(o))l.on.push(o);run.splice(i,1)}
 // The list was cut open somewhere: its two ends may be one edge too.
 if(run.length>2){const f=run[0],l=run.at(-1);if(f.arc?l.arc?.label===f.arc.label&&l.arc.dir===f.arc.dir:!l.arc&&l.on.some(o=>f.on.includes(o))&&dot([l.b[0]-l.a[0],l.b[1]-l.a[1]],[f.b[0]-f.a[0],f.b[1]-f.a[1]])>0){f.a=l.a;f.from=l.from;f.cut0=l.cut0;run.pop()}}
 const m=run.length;
 for(const e of run){
  if(e.arc)e.X=arcPrimitive(e.arc,e.from,e.to);
  else{
   const o=e.on.length?e.on.reduce((x,y)=>x.name<y.name?x:y):null;let a=e.a,b=e.b;
   if(o){const flip=dot([o.b[0]-o.a[0],o.b[1]-o.a[1]],[b[0]-a[0],b[1]-a[1]])<0;a=flip?o.b:o.a;b=flip?o.a:o.b}
   e.X=linePrimitive(o?e.on.map(z=>z.name).sort():['?'],a,b);
  }
 }
 if(m===1&&run[0].arc)return [['a',run[0].X.names,arcPoints(run[0].X,0,1),null]];
 // Joints: an arc that reaches its own end and touches the next edge there runs on smoothly.
 run.forEach((e,i)=>{
  const f=run[(i+1)%m],X=e.X,Y=f.X,guess=[(e.b[0]+f.a[0])/2,(e.b[1]+f.a[1])/2];
  const endX=X.arc?X.at(1):null,startY=Y.arc?Y.at(0):null,reach=1.6/10;
  const closeX=X.arc&&X.arc.sweep<360&&!e.cut1&&X.hi>1&&X.last>1-reach,closeY=Y.arc&&Y.arc.sweep<360&&!f.cut0&&Y.lo<0&&Y.first<reach;
  if(e.flows){e.end=X.near(guess);f.start=Y.near(guess);e.joint=null;return}
  if(closeX&&closeY&&dist2(endX.p,startY.p)<.12&&bend(endX.d,startY.d)<7){e.end=1;f.start=0;e.joint=null;return}
  if(closeX&&!Y.arc){const k=Y.near(endX.p),q=Y.at(k);if(dist2(q.p,endX.p)<.03&&bend(endX.d,q.d)<7){e.end=1;f.start=k;e.joint=null;return}}
  if(closeY&&!X.arc){const k=X.near(startY.p),q=X.at(k);if(dist2(q.p,startY.p)<.03&&bend(startY.d,q.d)<7){f.start=0;e.end=k;e.joint=null;return}}
  // A curve that ends at a sharp corner runs on straight to it. The corner is where the mask has it.
  const past=(Z,end,g)=>{if(!Z.arc||dist2(g.a,g.b)<4||Z.arc.sweep===360||!(end?Z.hi>1:Z.lo<0))return false;const o=Z.at(end),v=[guess[0]-o.p[0],guess[1]-o.p[1]];return Math.hypot(...v)>.3&&dot(v,o.d)*(end?1:-1)>.8*Math.hypot(...v)};
  const beyond=[past(X,1,e),past(Y,0,f)];if(beyond[0])X.tip[1]=guess;if(beyond[1])Y.tip[0]=guess;
  const z=beyond[0]&&beyond[1]?{s:X.near(guess),t:Y.near(guess),p:guess}:meet(X,Y,guess);
  if(z){e.end=z.s;f.start=z.t;e.joint={p:z.p}}else{e.end=X.near(guess);f.start=Y.near(guess);e.joint={p:guess}}
 });
 for(const e of run)if(e.X.arc?.sweep===360)while(e.end<=e.start)e.end+=1;
 // Cutter radius at each true corner. The free length is the exposed edge. On an arc 0.88 used
 // whatever part of a facet the merge left, anything from none to a whole one, so the rounding
 // jumped from master to master. Half a nominal facet is its average, and continuous.
 // At the thinnest weight 0.88 did have whole ones in the 8 and 3. Half pinched their waist to a point, so there they get
 // a whole facet. So do Ø and Ǿ, where half left a corner beside the slash, and the bars of ₿. No other letter: it blunted the thin B, 6, 9,
 // Œ, @, R and Q by up to 9 units. From weight 200 up it is half everywhere.
 // Where a curve runs on to a sharp corner nothing cuts the last facet, so 0.88 always had all of it.
 // That average is for bowls. A drawn curve crossing another (& ∞) keeps the length the mask left it.
 // Even a crumb: next to one the drawing leaves the corner sharp.
 const left=(e,end)=>{const V=(end?e:run[(run.indexOf(e)+m-1)%m]).joint.p,i=v.reduce((a,p,j)=>dist2(p,V)<dist2(v[a],V)?j:a,0);return Math.sqrt(dist2(v[(i+(end?-1:1)+n)%n],v[i]))};
 // The 8 at roundness 60 is half from width 100 up: there 0.89 has a sharp waist too. Where the tail leaves a thin Q it is halfway.
 const share=(X,next)=>/8$/.test(X.arc.letter)&&+R>50&&+D>=100?.5:/[38ØǾ]$/.test(X.arc.letter)||X.arc.letter[0]==='₿'&&!next.arc?NOTCH:/Q$/.test(X.arc.letter)&&!next.arc?(NOTCH+.5)/2:.5;
 const room=(e,end,next)=>{const X=e.X;if(X.arc?.drawn&&!X.tip[end])return Math.max(.01,Math.min(left(e,end),Math.abs(e.end-e.start)*X.len));if(X.arc&&X.tip[end]){const v=X.tip[end],q=X.at(end?1-1/X.arc.n:1/X.arc.n).p;return Math.sqrt(dist2(v,q))}if(X.arc)return Math.max(.01,Math.min(X.facet*share(X,next),Math.abs(e.end-e.start)*X.len));return Math.max(.01,e.end-e.start)};
 run.forEach((e,i)=>{
  if(!e.joint)return;const f=run[(i+1)%m],V=e.joint.p,x=e.X.at(e.end).d,y=f.X.at(f.start).d,l=room(e,1,f.X),q=room(f,0,e.X);
  const c=info([[V[0]-x[0]*l,V[1]-x[1]*l],V,[V[0]+y[0]*q,V[1]+y[1]*q]],1,t,opt,tips);
  // Two bars that all but touch leave a slot with no height. Its end is a fold, not a corner to round.
  if(!e.X.arc&&!f.X.arc&&dot(x,y)<-.996)c.setback=0;
  e.joint.c=c;e.joint.back=c.setback;
 });
 run.forEach((e,i)=>{
  if(!e.joint)return;const f=run[(i+1)%m],{p:V,c}=e.joint;
  if(c.setback<=.02){e.joint.pts=[V,V,V];return}
  const s=e.X.near(c.pre),k=f.X.near(c.post);e.joint.s=s;e.joint.k=k;
  const A=e.X.at(s),B=f.X.at(k);const q=control(A,B);e.joint.pts=[A.p,dist2(q,V)<.25*c.setback**2?q:V,B.p];
 });
 return run.map((e,i)=>{
  const g=run[(i+m-1)%m],ring=e.X.arc?.sweep===360,t0=g.joint?.k??e.start;let t1=e.joint?.s??e.end;if(ring){t1-=Math.floor(t1-t0);if(t1-t0<1e-6)t1+=1}
  const head=e.X.arc&&headOf(e.X.arc);
  if(head&&!run.some(o=>o.X.names.includes(e.X.arc.stroke+':s'))){
   for(const h of head){let t=e.X.near(h);while(t<t0)t+=1;if(t>t0+.02&&t<t1-.02&&dist2(e.X.at(t).p,h)<.05)
    return [['a',[e.X.names[0]+'<'],arcPoints(e.X,t0,t),null],['a',e.X.names,arcPoints(e.X,t,t1),e.joint?.pts??null]]}
  }
  return [[e.X.arc?'a':'l',e.X.names,e.X.arc?arcPoints(e.X,t0,t1):[e.X.at(t0).p,e.X.at(t1).p],e.joint?.pts??null]];
 }).flat();
}
const plain=ctx.rounded;
ctx.rounded=(poly,t,opt,tips=[])=>{const str=plain(poly,t,opt,tips);store.set(str.replace(/\s*Z\s*$/,'').trim(),structure(poly,t,opt,tips));return str};

const near=q=>q.map(z=>Math.round(z*1000)/1000);
const out={};
const wanted=process.env.GLYPHS;
const glyphs=wanted?wanted.split(' '):vm.runInNewContext("[...new Set([...chars,...accentChars,...punctuationInventory,'[',']','O/S'])]",ctx);
const opts={bowlBlend:(Number(R)-50)/50,barLift:+LIFT};
for(const c of glyphs){
 letter=c;
 const k=ctx.WWProportions.root(c);if(+LIFT&&!'AEFH'.includes(k))continue;
 const count=c==='Ł'?0:Disp.forms[k]||0;
 for(const cut of 'HUTAKROLNP28'.includes(k)&&c!=='O/S'?['poster','beam']:['poster'])for(let v=0;v<=count;v++){
  const draw=(...a)=>{reset();vm.runInNewContext('cache.clear()',ctx);turnOf=0;return Disp.glyph(c,...a)};
  regular=[];finding=true;draw(400,100,cut,v,{bowlBlend:0,barLift:0});finding=false;
  const g=draw(+W,+D,cut,v,opts),rings=g.path.trim().split(/\s*Z\s*/).filter(Boolean).map(s=>store.get(s.trim()));
  out[[c,cut,v].join('|')]={w:g.w,path:g.path,c:rings.some(r=>!r)?null:rings.map(r=>r.map(([k,n,p,c])=>[k,n,p.map(near),c&&c.map(near)]))};
 }
}
process.stdout.write(JSON.stringify(out));
