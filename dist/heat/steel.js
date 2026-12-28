// The mask is shaped by the browser from the released variable face.
// Distances are in image pixels. All physical details scale with cap height.
(function(scope){
'use strict';
const clip=(x,hi=1)=>Math.max(0,Math.min(hi,x));
const stops=[
 [0,12,7,6],[72,42,15,10],[155,115,22,7],[235,201,34,4],[315,249,60,5],
 [425,255,100,7],[550,255,148,15],[675,255,188,35],[810,255,219,87],
 [960,255,239,155],[1120,255,249,208],[1370,255,255,251]
];
const ramp=new Uint8ClampedArray(1371*3);
for(let i=1;i<stops.length;i++){
 const a=stops[i-1],b=stops[i];
 for(let v=a[0];v<=b[0];v++)for(let k=0;k<3;k++)ramp[v*3+k]=a[k+1]+(b[k+1]-a[k+1])*(v-a[0])/(b[0]-a[0]);
}
function shape(ctx,lines,area,face){
 const set=size=>{ctx.font='900 '+size+'px "'+face+'"';ctx.fontKerning='normal'};
 set(300);
 const metrics=lines.map(t=>ctx.measureText(t)),unit=ctx.measureText('H').actualBoundingBoxAscent;
 const span=Math.max(...metrics.map(m=>m.actualBoundingBoxLeft+m.actualBoundingBoxRight));
 const block=metrics.map(m=>({up:Math.max(unit,m.actualBoundingBoxAscent),down:Math.max(0,m.actualBoundingBoxDescent)}));
 const lineGap=unit*.175;
 const total=block.reduce((n,m)=>n+m.up+m.down,-lineGap)+lines.length*lineGap;
 const s=Math.min(area.width/span,area.height/(total+.12*unit));
 const cap=s*unit;
 set(300*s);
 let y=area.y+(area.height-s*total)/2-cap*.038;
 ctx.fillStyle='white';
 lines.forEach((t,i)=>{
   const m=ctx.measureText(t);
   y+=s*block[i].up;
   ctx.fillText(t,area.x+(area.width-m.actualBoundingBoxRight+m.actualBoundingBoxLeft)/2,y);
   y+=s*(block[i].down+lineGap);
 });
 return cap;
}
// A single continuous web. Model the extra height the roll leaves behind.
// Two diffusion lengths remove ridgelines at junctions and let narrow
// details rise a little less. No hard cap, side wall or offset silhouette.
function smooth(field,w,h,r){
 const tmp=new Float32Array(w*h);
 const ax=(src,dst,stride,rows,step,len,radius)=>{
  const ir=Math.floor(radius),f=radius-ir,norm=1/(2*radius+1);
  for(let j=0;j<rows;++j){
   const base=stride*j,last=base+(len-1)*step;
   let sum=0;
   for(let k=-ir;k<=ir;++k)sum+=src[Math.max(base,Math.min(last,base+k*step))];
   for(let i=base;i<=last;i+=step){
    const edge=src[Math.min(last,i+step*(ir+1))];
    dst[i]=(sum+f*(edge+src[Math.max(base,i-step*(ir+1))]))*norm;
    sum+=edge-src[Math.max(base,i-ir*step)];
   }
  }
 };
 r=Math.max(.15,r-.44);
 for(let i=0;i<3;i++){ax(field,tmp,w,h,1,w,r);ax(tmp,field,1,w,w,h,r)}
 return field;
}
function textureNoise(seed){
 const table=new Float32Array(65536);
 for(let k=0;k<table.length;k++)table[k]=((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/2147483648-1;
 return (x,y)=>{
  const X=Math.floor(x),Y=Math.floor(y),i=X&255,j=(X+1)&255,k=(Y&255)<<8,m=((Y+1)&255)<<8;
  x-=X;y-=Y;x=x*x*(3-2*x);y=y*y*(3-2*y);
  return (table[k+i]*(1-x)+table[k+j]*x)*(1-y)+(table[m+i]*(1-x)+table[m+j]*x)*y;
 };
}
function emboss(mask,w,h,stroke){
 const n=w*h,field=new Float32Array(n),noise=textureNoise(6773);
 const band=Math.max(1.8,stroke),p=.77/band;
 // Small variations in the amount of metal displaced, measured in stroke units.
 for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i++){
  const u=x*p,v=y*p;
  const dx=band*(noise(u,v)*.048+noise(u*5,v*5)*.014);
  const dy=band*(noise(52+v,16+u)*.049+noise(27+v*5,u*5)*.014);
  const a=x+dx,b=y+dy,ix=Math.floor(a),iy=Math.floor(b);
  if(ix<0||iy<0||ix>=w-1||iy>=h-1)continue;
  const f=a-ix,g=b-iy,j=(iy*w+ix)*4+3;
  field[i]=((1-f)*mask[j]+f*mask[j+4])*(1-g)/255+((1-f)*mask[j+w*4]+f*mask[j+w*4+4])*g/255;
 }
 const broad=smooth(field.slice(),w,h,.277*band);
 smooth(field,w,h,.073*band);
 for(let i=0;i<n;i++){
  const a=field[i],b=broad[i];
  field[i]=.57*a+.43*b;
 }
 // Heat spreads farther through the steel than the raised portion.
 const spill=smooth(broad,w,h,Math.min(band*.99,h*.14));
 return {field,spill};
}
function build(ctx,bed,scale,text,area,face='Waltz Works',drawing=null){
 const w=ctx.canvas.width,h=ctx.canvas.height;
 const get=()=>ctx.getImageData(0,0,w,h);
 const cover=(img)=>{
  const s=Math.max(w/img.width,h/img.height);
  ctx.drawImage(img,(w-s*img.width)/2,(h-s*img.height)/2,img.width*s,img.height*s);
  return get().data;
 };
 ctx.clearRect(0,0,w,h);
 let cap;
 if(drawing){
  const fit=Math.min(area.width/drawing.width,area.height/(drawing.height+drawing.cap*.09));
  cap=drawing.cap*fit;ctx.fillStyle='white';
  drawing.paint(ctx,area.x+(area.width-fit*drawing.width)/2,area.y+(area.height-fit*drawing.height)/2-.03*cap,fit);
 }else cap=shape(ctx,text.toUpperCase().normalize('NFC').split('\n'),area,face);
 const mask=get().data,stroke=cap*(drawing?drawing.stroke/drawing.cap:.19);
 const {field,spill}=emboss(mask,w,h,stroke);
 const plate=cover(bed),skin=cover(scale),n=w*h;
 const energy=new Uint16Array(n),optic=new Uint8ClampedArray(4*n);
 const sources=[],grain=textureNoise(1936);
 let seed=837861;
 const noise=()=>((seed=Math.imul(seed,1664525)+1013904223|0)>>>0)/4294967296;
 const size=Math.min(w,h),s=125/size,relief=.208*stroke;
 const vignetteDist=Math.max(w,h)*.5;
 // Precompute one common surface normal and temperature field. The bright
 // shoulders and the occlusion at the foot follow the slope of the metal.
 for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i++){
  const j=4*i,u=x*s,v=y*s,a=field[i],f=spill[i],speck=noise()-.5;
  const mill=skin[j]*.00207+skin[j+1]*.00185;
  const luma=plate[j]*.38+plate[j+1]*.62;
  const fleck=grain(u,v),mottle=grain(u*.123,v*.19),coal=grain(u*.031,v*.042);
  const pitted=grain(u*2.8,v*3);
  const crust=clip((.606-mill)*5+.34*fleck+.14*pitted);
  const foil=clip((luma-27)/61,1.3);
  const dark=clip((34-luma)/31);
  const tint=clip(.58+fleck*.15+speck*.36+coal*.13+mottle*.14+foil*.22);
  const ease=clip(a*1.2-.1);
  const dx=(field[i+(x<w-1?1:0)]-field[i-(x?1:0)])*.5*relief;
  const dy=(field[i+(y<h-1?w:0)]-field[i-(y?w:0)])*.5*relief;
  const rough=.65+.42*(1-ease)+.78*crust;
  const xSlope=dx+rough*(.035*pitted+speck*.094+fleck*.03);
  const ySlope=dy+rough*(.028*pitted+(noise()-.5)*.12+mottle*.019);
  const radial=.51*((x-w*.5)/vignetteDist)**2+.87*((y-h*.51)/(.66*h))**2;
  const center=clip(1-radial*.8);
  // The roller breaks through the cooler scale in the strokes. Small patches
  // of it survive on the crown, and the same hot stock shows through on the web.
  const local=coal*68+mottle*49+fleck*20+speck*28+pitted*11;
  const web=-25+center*131+f*262+foil*124-dark*58+local+(mill-.8)*145-crust*97;
  const crown=835+(mill-.80)*621+local*1.48-speck*4-crust*357;
  const value=web+(crown-web)*a-67*Math.max(0,(.5-Math.abs(a-.5))*2);
  energy[i]=clip(value,1350);
  optic[j]=128+xSlope*135;optic[j+1]=128+ySlope*135;
  optic[j+2]=(.26+.74*center)*(.42+foil*.41+.58*tint+.25*ease-.24*dark-.2*crust)*126;
  optic[j+3]=a*255;
  if(a>.20&&a<.78&&noise()<.014)sources.push(x/w,y/h);
 }
 const frame=ctx.createImageData(w,h),out=frame.data,lookup=new Uint8ClampedArray(1352*3);
 function expose(temp,sunX=-.6,sunY=-.8){
  const heat=clip((temp-400)/790,1.25),gain=clip((temp-420)/790,1.25);
  const blue=clip((650-temp)/570),cherry=clip((temp-380)/440);
  const cold=1-.65*cherry;
  const shine=81+61*heat,boost=(temp-1190)*.60;
  for(let i=0;i<1352;i++){
   const j=3*Math.round(clip(i*gain+boost*.23,1370));
   lookup[i*3]=ramp[j];lookup[i*3+1]=ramp[j+1];lookup[i*3+2]=ramp[j+2];
  }
  for(let i=0,j=0;i<n;++i,j+=4){
   const nx=(128-optic[j])*.0074074,ny=(128-optic[j+1])*.0074074;
   const dot=sunX*nx+sunY*ny,slope2=nx*nx+ny*ny;
   const slopeLit=clip(dot*1.7),shadow=clip(-dot*1.65+slope2*.24);
   const f=optic[j+2]*.0079,crest=optic[j+3]/255;
   const side=clip(slope2*6.2);
   const spec=clip(1-(slope2-1.12*dot+.314)*4.9);
   const spec2=spec*spec;
   const line=clip(1-Math.abs(dot-.55)*6); const glint=spec2*spec2*shine+63*slopeLit+line*line*58;
   const metal=(6+f*(64+crest*17)+glint*1.03+side*28*slopeLit)*(1-shadow*.85);
   const hot=clip(energy[i]+(slopeLit*136-shadow*305-48*side)*heat,1350)|0;
   const idx=hot*3;
   const reflect=cold*metal;
   out[j]=reflect*(.74-.06*blue)+lookup[idx]+glint*heat*.42;
   out[j+1]=reflect*(.81+.04*blue)+lookup[idx+1]+glint*heat*.65;
   out[j+2]=reflect*(.84+.16*blue)+lookup[idx+2]+glint*heat*.44;
   out[j+3]=255;
  }
  ctx.putImageData(frame,0,0);
 }
 return {expose,sources,cap,width:w,height:h};
}
scope.MillSteel={build,emboss,smooth};
})(typeof module!=='undefined'?module.exports:window);
