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
function tagged(F,n,sweep){
 const a={id:nextId++,F,n,sweep};
 return Array.from({length:n+1},(_,i)=>{const p=F(i/n);p.tags=[{a,i}];if(sweep===360&&i%n===0)p.tags.push({a,i:n-i});return p});
}
const arcF=(x,y,rx,ry,s,e)=>t=>{const q=(s+(e-s)*t)*Math.PI/180;return [x+rx*Math.cos(q),y+ry*Math.sin(q)]};
ctx.__arc=(x,y,rx,s,e,ry,n)=>tagged(arcF(x,y,rx,ry,s,e),n,Math.abs(e-s));
ctx.__curve=(p0,p1,p2,p3,n)=>tagged(j=>{const k=1-j;return [0,1].map(z=>k*k*k*p0[z]+3*k*k*j*p1[z]+3*k*j*j*p2[z]+j*j*j*p3[z])},n,180);
ctx.__quad=(a,b,c,n)=>tagged(t=>{const u=1-t;return [0,1].map(z=>u*u*a[z]+2*u*t*b[z]+t*t*c[z])},n,150);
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
ctx.__reg=(points,th,closed)=>{
 let pts=points.filter((p,i)=>!i||Math.hypot(p[0]-points[i-1][0],p[1]-points[i-1][1])>.0101);
 if(closed&&pts.length>2&&Math.hypot(pts[0][0]-pts.at(-1)[0],pts[0][1]-pts.at(-1)[1])<=.0101)pts=pts.slice(0,-1);
 const n=pts.length,u=th/2,id=strokes++;
 // Straight edges get names too: stroke, place in the stroke's own point list, side.
 if(th)for(let i=0;i<(closed?n:n-1);i++){
  const p=pts[i],q=pts[(i+1)%n];if(p.tags&&q.tags&&p.tags.some(a=>q.tags.some(b=>a.a===b.a&&Math.abs(a.i-b.i)===1)))continue;
  const m=normal(p,q);for(const s of [1,-1])lines.push({name:id+':'+(p.raw??i)+(s>0?'+':'-'),a:[p[0]+s*u*m[0],p[1]+s*u*m[1]],b:[q[0]+s*u*m[0],q[1]+s*u*m[1]],reach:u*4+1});
 }
 if(th&&!closed)for(const [e,p,q] of [['s',pts[0],pts[1]],['e',pts[n-1],pts[n-2]]]){const m=normal(p,q);lines.push({name:id+':'+e,a:[p[0]+u*m[0],p[1]+u*m[1]],b:[p[0]-u*m[0],p[1]-u*m[1]],reach:.5})}
 pts.forEach((p,i)=>{
  if(!p.tags)return;
  if(!th){for(const t of p.tags)remember(p[0],p[1],{...t,s:0,u:0});return}
  const before=closed||i?normal(pts[(i+n-1)%n],p):null,after=closed||i<n-1?normal(p,pts[(i+1)%n]):null;
  const a=before||after,b=after||before,k=1+a[0]*b[0]+a[1]*b[1];if(k<.05)return;
  // A stroke may run along an arc backwards (C, G). The side is measured along the arc itself.
  const along=t=>{const nx=pts[(i+1)%n].tags?.find(o=>o.a.id===t.a.id&&o.i!==t.i),pv=pts[(i+n-1)%n].tags?.find(o=>o.a.id===t.a.id&&o.i!==t.i);
   const wrap=d=>Math.abs(d)>t.a.n/2?-d:d;return nx&&(closed||i<n-1)?Math.sign(wrap(nx.i-t.i)):pv?Math.sign(wrap(t.i-pv.i)):1};
  for(const s of [1,-1])for(const t of p.tags)remember(p[0]+s*u*(a[0]+b[0])/k,p[1]+s*u*(a[1]+b[1])/k,{...t,s:s*along(t),u});
 });
};
// Letters reused inside other glyphs are shifted or scaled after drawing. Their sources go with them.
const moved=(k,dx,dy)=>({sample:t=>({...t,x:t.x*k+dx,y:t.y*k+dy,u:t.u*k,a:{...t.a,F:v=>{const p=t.a.F(v);return [p[0]*k+dx,p[1]*k+dy]}}}),
 line:l=>({...l,a:[l.a[0]*k+dx,l.a[1]*k+dy],b:[l.b[0]*k+dx,l.b[1]*k+dy],reach:l.reach*k})});
ctx.__shift=(dx,dy)=>{if(!dx&&!dy)return;const m=moved(1,dx,dy);samples.push(...samples.map(m.sample));lines.push(...lines.map(m.line))};
// An alternate is drawn after its standard form. Forget the first drawing.
ctx.__restart=()=>{nextId=0;strokes=0;lines=[];samples=[];indexed=-1};
ctx.__mark=()=>[samples.length,lines.length];
ctx.__move=([a,b],k,dx,dy)=>{const m=moved(k,dx,dy);samples=samples.slice(0,a).concat(samples.slice(a).map(m.sample));lines=lines.slice(0,b).concat(lines.slice(b).map(m.line));indexed=-1};
// Clipper rounds to 0.01 and re-intersects inner edges, which slides a shallow corner by up to about 0.1.
function lookup(x,y,tol=.15){
 index();
 const X=Math.floor(x*10),Y=Math.floor(y*10),out=[];
 for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)for(const t of cells.get(cellKey(X+i,Y+j))||[]){
  const off=Math.hypot(t.x-x,t.y-y);if(off<tol)out.push({...t,off})}
 return out;
}
function patch(src,pairs){for(const [a,b] of pairs){if(!src.includes(a))throw Error('patch target moved: '+a.slice(0,60));src=src.split(a).join(b)}return src}
const patches={
 'specimen/display-forms.js':[["    return G.get(c,s,alt);\n","    __restart();vm_cache_clear();return G.get(c,s,alt);\n"]],
 'geometry.js':[
  ["{return Array.from({length:11},(_,i)=>{let q=(start+(end-start)*i/10)*Math.PI/180;return [x+r*Math.cos(q),y+ry*Math.sin(q)]})}","{return __arc(x,y,r,start,end,ry,10)}"],
  [" if(th<.15)return;\n"," if(th<.15)return;__merge(points,closed);\n"],
  [" let co=new C.ClipperOffset(3,.1),result=[];"," __reg(points,th,closed);let co=new C.ClipperOffset(3,.1),result=[];"],
  ["let pts=arc(x,y,d/2,0,360);","let pts=arc(x,y,d/2,0,360);__merge(pts,true);__reg(pts,0,true);"],
  ["add(c==='6'?pts:pts.map(([x,y])=>[w-x,100-y]))","add(c==='6'?pts:__map(pts,([x,y])=>[w-x,100-y]))"]],
 'accents.js':[
  ["{return Array.from({length:count+1},(_,i)=>{let t=i/count,u=1-t;return [u*u*a[0]+2*u*t*b[0]+t*t*c[0],u*u*a[1]+2*u*t*b[1]+t*t*c[1]]})}","{return __quad(a,b,c,count)}"],
  ["{return Array.from({length:n+1},(_,i)=>{let theta=(a+(b-a)*i/n)*Math.PI/180;return [x+rx*Math.cos(theta),y+ry*Math.sin(theta)]})}","{return __arc(x,y,rx,a,b,ry,n)}"],
  [" const co=new C.ClipperOffset(3,.1),out=[];"," __merge(points,closed);__reg(points,th,closed);const co=new C.ClipperOffset(3,.1),out=[];"],
  ["{return contours.map(p=>p.map(([x,y])=>[round(x+dx),round(y+dy)]))}","{__shift(dx,dy);return contours.map(p=>p.map(([x,y])=>[round(x+dx),round(y+dy)]))}"]],
 'punctuation.js':[
  ["   const g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);","   const mark=__mark(),g=glyph(ch,{...o,weight:o.weight*st,width:ww,wear:0},at,f);__move(mark,scale,x,y);"],
  ["return Array.from({length:n+1},(_,i)=>{let q=(start+(end-start)*i/n)*Math.PI/180;return [x+rx*Math.cos(q),y+ry*Math.sin(q)]})","return __arc(x,y,rx,start,end,ry,n)"],
  ["return Array.from({length:n+1},(_,i)=>{let j=i/n,k=1-j; return [k*k*k*p0[0]+3*k*k*j*p1[0]+3*k*j*j*p2[0]+j*j*j*p3[0],k*k*k*p0[1]+3*k*k*j*p1[1]+3*k*j*j*p2[1]+j*j*j*p3[1]]})","return __curve(p0,p1,p2,p3,n)"],
  ["   points=points.filter((p,i)=>!i||","   __merge(points,closed);points=points.filter((p,i)=>!i||"],
  ["   let co=new C.ClipperOffset(2.7,.09),out=[];","   __reg(points,th,closed);let co=new C.ClipperOffset(2.7,.09),out=[];"],
  ["{paths.push(coords(arc(x,y,d/2,0,360,d/2,24).slice(0,-1)));","{const ring=arc(x,y,d/2,0,360,d/2,24);__merge(ring,true);__reg(ring,0,true);paths.push(coords(ring.slice(0,-1)));"]]
};
for(const f of ['geometry.js','accents.js','punctuation.js','specimen/proportions.js','specimen/display-forms.js']){
 let src=fs.readFileSync(path.join(dist,f),'utf8');if(patches[f])src=patch(src,patches[f]);
 vm.runInNewContext(src,ctx);
}
ctx.vm_cache_clear=()=>vm.runInNewContext('cache.clear()',ctx);
const NOTCH=+(process.env.NOTCH||.5);
const Disp=ctx.WWDisplay,info=ctx.cornerInfo;

function offsetAt(tag,t){
 const F=tag.a.F,h=1e-4,n=normal(F(t-h),F(t+h)),p=F(t);
 return {p:[p[0]+tag.s*tag.u*n[0],p[1]+tag.s*tag.u*n[1]],d:[n[1],-n[0]]};
}
const dist2=(a,b)=>(a[0]-b[0])**2+(a[1]-b[1])**2,cross=(a,b)=>a[0]*b[1]-a[1]*b[0],dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
const bend=(a,b)=>Math.abs(Math.atan2(cross(a,b),dot(a,b)))*180/Math.PI;
// A primitive runs in the direction of the outline. A line's parameter is distance; an arc's is 0..1.
function linePrimitive(names,a,b){const l=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/l,(b[1]-a[1])/l];return {line:true,names,at:t=>({p:[a[0]+d[0]*t,a[1]+d[1]*t],d}),near:p=>(p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]}}
function arcPrimitive(e,first,last){
 const f=e.dir>0?t=>t:t=>1-t,at=t=>{const q=offsetAt(e.tag,f(t));return e.dir>0?q:{p:q.p,d:[-q.d[0],-q.d[1]]}};
 // Which way the offset curve really runs: past its centre an inside offset turns back.
 let len=0;for(let i=0;i<24;i++)len+=Math.sqrt(dist2(at(i/24).p,at((i+1)/24).p));
 return {arc:e.tag.a,names:[e.label],first:f(first/e.tag.a.n),last:f(last/e.tag.a.n),facet:len/e.tag.a.n,len,at,near:p=>{
  let t=0,g=1e9;for(let i=-3;i<=43;i++){const q=dist2(at(i/40).p,p);if(q<g){g=q;t=i/40}}
  let step=1/40;for(let k=0;k<26;k++){for(const c of [t-step,t+step]){const q=dist2(at(c).p,p);if(q<g){g=q;t=c}}step/=1.6}return t}};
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
const pieces=a=>a.n===40?12:Math.max(1,Math.ceil(a.sweep/(90/perQuarter)-.01));
function arcPoints(X,t0,t1){
 // Cut into pieces that turn equally. On a circle that is equal lengths.
 const k=pieces(X.arc),N=96,run=[0];let last=null;
 for(let i=0;i<=N;i++){const d=X.at(t0+(t1-t0)*i/N).d;if(last)run.push(run.at(-1)+Math.min(bend(last,d)*Math.PI/180,.5)+.002);last=d}
 const cut=q=>{const g=q*run[N];let i=1;while(i<N&&run[i]<g)i++;return t0+(t1-t0)*(i-1+(g-run[i-1])/(run[i]-run[i-1]))/N};
 const at=Array.from({length:k+1},(_,j)=>X.at(j===0?t0:j===k?t1:cut(j/k))),out=[at[0].p];
 for(let j=0;j<k;j++)out.push(control(at[j],at[j+1]));
 out.push(at[k].p);return out;
}
function control({p,d},{p:q,d:e}){
 const det=cross(d,e),mid=[(p[0]+q[0])/2,(p[1]+q[1])/2];if(Math.abs(det)<1e-4)return mid;
 const s=cross([q[0]-p[0],q[1]-p[1]],e)/det,x=[p[0]+s*d[0],p[1]+s*d[1]];return dist2(x,mid)<4*dist2(p,q)+1e-9?x:mid;
}
function edgeNames(p,q){
 const out=[],len=Math.hypot(p[0]-q[0],p[1]-q[1]);if(len<.02)return out;
 for(const l of lines){
  const x=l.b[0]-l.a[0],y=l.b[1]-l.a[1],n=Math.hypot(x,y);if(n<.02)continue;
  const off=v=>Math.abs((v[0]-l.a[0])*y-(v[1]-l.a[1])*x)/n,at=v=>((v[0]-l.a[0])*x+(v[1]-l.a[1])*y)/n;
  if(off(p)<.06&&off(q)<.06&&Math.min(at(p),at(q))>-l.reach&&Math.max(at(p),at(q))<n+l.reach&&(len>.4||bend([x,y],[q[0]-p[0],q[1]-p[1]])%180<12))out.push(l);
 }
 return out;
}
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
 for(const e of list)if(!e.arc){e.on=edgeNames(e.a,e.b);if(!e.on.length&&e.len<.45)e.drop=true}
 // A stretch from an arc's sample to a cut lies on that arc even when no whole facet survives.
 list.forEach((e,j)=>{
  if(e.arc||e.on.length)return;
  for(const [at,far,way] of [[j,e.b,1],[(j+1)%n,e.a,-1]])for(const t of tags[at]){
   const X=arcPrimitive({tag:t,dir:1,label:''},0,0),here=t.i/t.a.n,g=X.near(far);if(Math.abs(g-here)*t.a.n>1.3||Math.abs(g-here)<1e-3||dist2(X.at(g).p,far)>.02)continue;
   e.arc={tag:t,label:t.a.id+'/'+t.s,dir:Math.sign(g-here)*way,from:t.i,to:t.i};e.tail=true;e.drop=false;return;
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
  if(!e.arc||dist2(e.a,e.b)>.04||p.arc&&q.arc&&p.arc.label===q.arc.label)continue;
  const z=[(e.a[0]+e.b[0])/2,(e.a[1]+e.b[1])/2];p.b=z;q.a=z;run.splice(i,1)}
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
  const closeX=X.arc&&X.arc.sweep<360&&!e.cut1&&X.last>1-reach,closeY=Y.arc&&Y.arc.sweep<360&&!f.cut0&&Y.first<reach;
  if(closeX&&closeY&&dist2(endX.p,startY.p)<.12&&bend(endX.d,startY.d)<7){e.end=1;f.start=0;e.joint=null;return}
  if(closeX&&!Y.arc){const k=Y.near(endX.p),q=Y.at(k);if(dist2(q.p,endX.p)<.03&&bend(endX.d,q.d)<7){e.end=1;f.start=k;e.joint=null;return}}
  if(closeY&&!X.arc){const k=X.near(startY.p),q=X.at(k);if(dist2(q.p,startY.p)<.03&&bend(startY.d,q.d)<7){f.start=0;e.end=k;e.joint=null;return}}
  const z=meet(X,Y,guess);
  if(z){e.end=z.s;f.start=z.t;e.joint={p:z.p}}else{e.end=X.near(guess);f.start=Y.near(guess);e.joint={p:guess}}
 });
 for(const e of run)if(e.X.arc?.sweep===360)while(e.end<=e.start)e.end+=1;
 // Cutter radius at each true corner. The free length is the exposed edge. On an arc 0.88 used
 // whatever part of a facet the merge left, anything from none to a whole one, so the rounding
 // jumped from master to master. Half a nominal facet is its average, and continuous.
 const room=e=>{const X=e.X;if(X.arc)return Math.max(.01,Math.min(X.facet*NOTCH,Math.abs(e.end-e.start)*X.len));return Math.max(.01,e.end-e.start)};
 run.forEach((e,i)=>{
  if(!e.joint)return;const f=run[(i+1)%m],V=e.joint.p,x=e.X.at(e.end).d,y=f.X.at(f.start).d,l=room(e),q=room(f);
  const c=info([[V[0]-x[0]*l,V[1]-x[1]*l],V,[V[0]+y[0]*q,V[1]+y[1]*q]],1,t,opt,tips);e.joint.c=c;e.joint.back=c.setback;
 });
 run.forEach((e,i)=>{
  if(!e.joint)return;const f=run[(i+1)%m],{p:V,c}=e.joint;
  if(c.setback<=.02){e.joint.pts=[V,V,V];return}
  const s=e.X.near(c.pre),k=f.X.near(c.post);e.joint.s=s;e.joint.k=k;
  const A=e.X.at(s),B=f.X.at(k);const q=control(A,B);e.joint.pts=[A.p,dist2(q,V)<.25*c.setback**2?q:V,B.p];
 });
 return run.map((e,i)=>{
  const g=run[(i+m-1)%m],ring=e.X.arc?.sweep===360,t0=g.joint?.k??e.start;let t1=e.joint?.s??e.end;if(ring){t1-=Math.floor(t1-t0);if(t1-t0<1e-6)t1+=1}
  return [e.X.arc?'a':'l',e.X.names,e.X.arc?arcPoints(e.X,t0,t1):[e.X.at(t0).p,e.X.at(t1).p],e.joint?.pts??null];
 });
}
const plain=ctx.rounded;
ctx.rounded=(poly,t,opt,tips=[])=>{const str=plain(poly,t,opt,tips);store.set(str.replace(/\s*Z\s*$/,'').trim(),structure(poly,t,opt,tips));return str};

const near=q=>q.map(z=>Math.round(z*1000)/1000);
const out={};
const glyphs=vm.runInNewContext("[...new Set([...chars,...accentChars,...punctuationInventory,'[',']','O/S'])]",ctx);
const opts={bowlBlend:(Number(R)-50)/50,barLift:+LIFT};
for(const c of glyphs){
 const k=ctx.WWProportions.root(c);if(+LIFT&&!'AEFH'.includes(k))continue;
 const count=c==='Ł'?0:Disp.forms[k]||0;
 for(const cut of 'HUTAKROLNP28'.includes(k)&&c!=='O/S'?['poster','beam']:['poster'])for(let v=0;v<=count;v++){
  reset();vm.runInNewContext('cache.clear()',ctx);
  const g=Disp.glyph(c,+W,+D,cut,v,opts),rings=g.path.trim().split(/\s*Z\s*/).filter(Boolean).map(s=>store.get(s.trim()));
  out[[c,cut,v].join('|')]={w:g.w,path:g.path,c:rings.some(r=>!r)?null:rings.map(r=>r.map(([k,n,p,c])=>[k,n,p.map(near),c&&c.map(near)]))};
 }
}
process.stdout.write(JSON.stringify(out));
