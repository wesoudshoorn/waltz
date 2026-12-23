/* The same NP 28 paths power the photo study, the reversed roll and its impression.
   The camera looks down onto a side view. One full turn feeds one circumference. */
(()=>{
 'use strict';
 const frame=document.getElementById('mill-drawing');
 if(!frame)return;
 const play=document.getElementById('mill-play'),dial=document.getElementById('mill-position');
 const angle=document.querySelector('.mill-angle'),scene=frame.parentElement;
 const ctx=frame.getContext('2d'),theme=getComputedStyle(frame);
 const colour=name=>theme.getPropertyValue('--'+name).trim();
 const ink=colour('ink'),paper=colour('paper'),hot=colour('hot'),box=colour('box');
 const turn=2*Math.PI,R=176,pitch=turn*R,proj=.57,depth=154,thickness=21;
 const reduced=matchMedia('(prefers-reduced-motion:reduce)');
 let paths=[],width,origin,pixel,phase=0,visible=false,playing=false,last=0,raf=0;
 let impression=null,register=0,columns=[],failed=false;
 // Reuse the native cap-height outlines before their placement over the photograph.
 // Split long straight segments so diagonals and bars follow the cylindrical surface.
 function contours(svg){
  const letters=Array.from(new DOMParser().parseFromString(svg,'image/svg+xml').querySelectorAll('path.trace'));
  if(letters.length!==13)throw Error('Missing beam contours');
  let advance=0;
  paths=letters.map((node,i)=>{
   const d=node.getAttribute('d'),shape=new Path2D(d);
   const tokens=d.match(/[MLQZ]|-?(?:\d*\.)?\d+/g);
   const curves=[];
   let x=0,min=Infinity,max=-Infinity,y=0;
   for(let j=0;j<tokens.length;){
    const op=tokens[j++];
    if(op==='Z'){curves.push([op]);continue}
    const bend=op==='Q'?[+tokens[j++],+tokens[j++]]:[];
    const u=+tokens[j++],v=+tokens[j++];
    min=Math.min(min,u);max=Math.max(max,u);
    if(op==='L'){
     const n=Math.ceil(Math.abs(u-x)/7);
     for(let k=1;k<n;k++)curves.push([op,x+(u-x)*k/n,y+(v-y)*k/n]);
    }
    curves.push([op,...bend,u,v]);x=u;y=v;
   }
   if(i>0)advance+=([4,9,11].includes(i)?55:12);
   const scale=.795,offset=(advance-min)*scale;
   advance+=max-min;
   return {curves,offset,scale,shape};
  });
 }
 function fill(c){ctx.fillStyle=c;ctx.fill()}
 function line(c,w=2){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}
 function circle(x,y,r,c,stroke,w=2){
  ctx.beginPath();ctx.arc(x,y,r,0,turn);
  if(c)fill(c);
  if(stroke)line(stroke,w);
 }
 function poly(points,c,w){
  ctx.beginPath();ctx.moveTo(...points[0]);
  for(const p of points.slice(1))ctx.lineTo(...p);
  if(w)line(c,w);else fill(c);
 }
 function band(y,r,span,c){
  ctx.beginPath();
  ctx.ellipse(0,y-span/2,r,r*proj,0,Math.PI,turn);
  ctx.ellipse(0,y+span/2,r,r*proj,0,0,Math.PI);
  ctx.closePath();fill(c);line(paper,2);
 }
 // At the crown the slope along the tangent is -1. At contact it is +1.
 // Projection reverses the inscription on the tool without redrawing a letter.
 function engrave(distance){
  ctx.beginPath();
  for(const {curves,scale,offset} of paths){
   const a=(distance+offset)%pitch;
   if(a+80<pitch*.25||a>pitch*.75)continue;
   for(const [op,x,y,u,v] of curves){
    if(op==='Z'){ctx.closePath();continue}
    const t=Math.max(Math.PI/2,Math.min(1.5*Math.PI,(x*scale+a)/R));
    const px=R*Math.sin(t),py=(Math.cos(t)-1)*R*proj+y*scale-32;
    if(op==='M')ctx.moveTo(px,py);
    else if(op==='L')ctx.lineTo(px,py);
    else{
     const z=Math.max(Math.PI/2,Math.min(1.5*Math.PI,(u*scale+a)/R));
     ctx.quadraticCurveTo(px,py,R*Math.sin(z),(Math.cos(z)-1)*R*proj+v*scale-32);
    }
   }
  }
  fill(ink);
 }
 // Render the custom texture once per edit or resize, never once per frame.
 // Keep the cylinder and the steel on the same texel grid. The transparent
 // gutter lets even the first and last columns interpolate smoothly.
 const texture=document.createElement('canvas'),drum=document.createElement('canvas');
 const mask=texture.getContext('2d',{willReadFrequently:true});
 const face=drum.getContext('2d',{willReadFrequently:true});
 let sample,image;
 function project(){
  if(!impression||!width)return;
  const {canvas,width:w,height:h}=impression;
  const sw=Math.ceil(w*pixel),sh=Math.ceil(h*pixel),dy=sh/h;
  texture.width=sw+2;texture.height=sh+1;
  mask.imageSmoothingQuality='high';mask.drawImage(canvas,1,0,sw,sh);
  sample=mask.getImageData(0,0,sw+2,sh+1).data;
  const length=Math.ceil(R*2*pixel),rise=R*proj*dy;
  drum.width=length;drum.height=Math.ceil(rise)+sh+1;
  face.fillStyle=ink;face.fillRect(0,0,length,drum.height);
  image=face.getImageData(0,0,length,drum.height);
  for(let i=3;i<image.data.length;i+=4)image.data[i]=0;
  columns=[];
  // Unwrap the visible half of the cylinder, from right to left. Projection in
  // the vertical axis is the height of its circular profile above the crown.
  for(let x=0;x<length;x++){
   const local=(x+.5)*2/length-1;
   const depth=rise*(1-Math.sqrt(1-local*local)),whole=Math.floor(depth);
   columns.push({arc:R*(Math.PI-Math.asin(local)),start:(whole*length+x)*4+3,blend:depth-whole});
  }
 }
 function wrap(distance,step){
  const {width:w,height:h}=impression,px=(texture.width-2)/w;
  const out=image.data,dest=4*drum.width,src=4*texture.width;
  // Only the alpha channel changes. Read adjacent samples along each column,
  // then deposit their coverage between adjacent rows on the curved face.
  for(const {arc,start,blend} of columns){
   let u=(arc-distance)%step;
   if(u<0)u+=step;
   if(u>step-.5/px)u-=step;
   let j=start;
   if(u>=w+.5/px){
    for(let y=0;y<texture.height;y++,j+=dest)out[j]=0;
    continue;
   }
   const x=u*px+.5,left=Math.floor(x),mix=x-left;
   let i=left*4+3,prev=0;
   for(let y=0;y<texture.height;y++,i+=src,j+=dest){
    const next=sample[i]+mix*(sample[i+4]-sample[i]);
    out[j]=next+blend*(prev-next);
    prev=next;
   }
  }
  face.putImageData(image,0,0);
  ctx.save();ctx.clip();
  ctx.drawImage(drum,-R,-2*R*proj-h/2,2*R,drum.height*h/(texture.height-1));
  ctx.restore();
 }
 function roller(top,distance,step){
  const y=top?-R*proj:R*proj+thickness;
  band(y,R,depth,top?paper:box);
  if(top){if(impression)wrap(distance+register,step);else engrave(distance)}
  ctx.save();ctx.translate(0,y+depth/2);ctx.scale(1,proj);
  ctx.rotate((top?-1:1)*distance/R);
  circle(0,0,R,ink,paper);
  circle(0,0,R-14,null,paper);
  circle(0,0,68,box,paper);
  circle(0,0,40,ink,paper);
  for(let i=0;i<12;i++){
   if(i%2===0)circle(114,0,12,i===0?hot:box,i===0?hot:paper);
   ctx.rotate(turn/12);
  }
  ctx.fillStyle=paper;ctx.fillRect(-8,-40,16,17);
  ctx.beginPath();ctx.arc(0,0,R-14,-.5,.5);line(hot,9);
  ctx.restore();
 }
 // Side section through one repeated stroke. The groove and the raised
 // profile share a pitch, and move together at the narrowest roll gap.
 // Depth and reduction are magnified to make the impression legible.
 let section=false;
 function sectionView(){
  const radius=Math.min(418,.336*width),cx=.44*width;
  const top=231,bottom=389,reduction=34;
  const travel=(phase%1)*turn*radius,spacing=turn*radius/6;
  const entry=Math.acos(1-reduction/radius);
  // A broad, slightly crowned face meeting the web at a softer shoulder.
  function band(t){t=Math.min(1,Math.max(0,t));return t*t*(3-2*t)}
  function groove(s){
   const u=(s-travel)/spacing;
   const edge=Math.abs(u-Math.round(u))*spacing;
   return 46*(.57*band((58-edge)/24)+.43*band((70-edge)/70));
  }
  function disk(upper){
   const cy=upper?top-radius:bottom+radius;
   ctx.save();ctx.translate(0,cy);
   ctx.rotate((upper?-1:1)*travel/radius);
   if(upper){
    ctx.beginPath();
    for(let i=0;i<=1440;i++){
     const a=turn*i/1440,r=radius-groove(a*radius+travel);
     ctx.lineTo(r*Math.sin(a),r*Math.cos(a));
    }
    ctx.closePath();fill(paper);
   }else circle(0,0,radius,box,paper,3);
   const edge=upper?ink:paper;
   circle(0,0,radius-68,null,edge,2);
   circle(0,0,radius-77,null,edge,2);
   for(let i=0;i<18;i++){
    ctx.rotate(turn/18);
    circle(0,radius-102,9,i%3===2?hot:edge);
   }
   ctx.restore();
  }
  ctx.save();ctx.translate(cx,0);
  disk(false);disk(true);
  ctx.beginPath();ctx.moveTo(-cx,top-reduction);
  // Hot web at entry, partial filling, then full contact at the exit.
  for(let i=0;i<=120;i++){
   const t=i/120,a=entry*(t-1),f=t*t*(3-2*t);
   const r=radius-f*groove(a*radius);
   ctx.lineTo(r*Math.sin(a),top-radius+r*Math.cos(a));
  }
  for(let x=0;x<=width-cx+1;x++)ctx.lineTo(x,top-groove(x));
  ctx.lineTo(width-cx+1,bottom);ctx.lineTo(0,bottom);
  ctx.arc(0,bottom+radius,radius,-Math.PI/2,-Math.PI/2-entry,true);
  ctx.lineTo(-cx,bottom+reduction);ctx.closePath();fill(hot);line(ink,2);
  // One direction of travel, between the two labels on the web.
  const middle=width*.5-cx;
  poly([[middle-58,310],[middle+58,310]],ink,7);
  poly([[middle+30,282],[middle+58,310],[middle+30,338]],ink,7);
  ctx.restore();
 }
 function draw(){
  if(!width||(!paths.length&&!impression))return;
  const d=phase%1*pitch,offset=d+193;
  // An integral number of impressions per turn keeps short words in view
  // and aligns the first and last frames, even when the text changes.
  const repeats=impression?Math.max(1,Math.floor(pitch/(impression.width+88))):1;
  const step=pitch/repeats;
  ctx.setTransform(pixel,0,0,pixel,0,0);
  ctx.fillStyle=ink;ctx.fillRect(-1,-1,width+2,622);
  if(section){sectionView();return}
  ctx.translate(origin,300);
  roller(false,d);
  // Guide rollers turn at the same linear surface speed as the steel.
  for(let x=R+73;x<width-origin+85;x+=137){
   ctx.save();ctx.translate(x,depth/2+thickness+44*proj);ctx.scale(1,proj);ctx.rotate(d/44);
   circle(0,0,44,box,paper);circle(0,0,14,ink,paper);
   ctx.fillStyle=paper;ctx.fillRect(-3,-44,6,13);ctx.restore();
  }
  ctx.fillStyle=hot;ctx.fillRect(-origin,-depth/2,width,depth+thickness);
  ctx.fillStyle='rgba(0,0,0,.35)';ctx.fillRect(-origin,depth/2,width,thickness);
  // Incoming stock is slightly thicker, with the reduction occurring at the nip.
  poly([[-origin,-depth/2-12],[-56,-depth/2-12],[0,-depth/2],[-origin,-depth/2]],hot);
  ctx.save();
  ctx.beginPath();ctx.rect(0,-depth/2,width-origin,depth);ctx.clip();
  if(impression){
   const {width:w,height:h}=impression;
   const start=(offset+register)%step;
   for(let x=start-step;x<width-origin;x+=step){
    if(x+w>0)ctx.drawImage(texture,1,0,texture.width-2,texture.height-1,x,-h/2,w,h);
   }
  }else for(let i=-1;i<=1;i++){
   ctx.save();ctx.translate(offset+i*pitch,0);
   ctx.fillStyle=ink;
   for(const letter of paths){
    ctx.save();ctx.translate(letter.offset,-32);ctx.scale(letter.scale,letter.scale);
    ctx.fill(letter.shape,'evenodd');ctx.restore();
   }
   ctx.restore();
  }
  ctx.restore();
  roller(true,offset,step);
  // Direction chevrons on the incoming stock.
  for(let x=-origin+22;x< -R-13;x+=25)poly([[x,-20],[x+14,0],[x,20]],ink,5);
  if(width>=1100){
   poly([[119,-201],[width*.45-origin,-201]],paper,2);
   poly([[119,-201],[171,-201]],ink,2);
   circle(119,-201,6,hot,ink);
   const callout=R+73+(width>1250?2.5:1.5)*137;
   poly([[callout,depth/2-8],[callout,221],[width*.665-origin,221]],paper,2);
   circle(callout,depth/2-8,6,ink);
  }
 }
 function resize(){
  const bounds=frame.getBoundingClientRect();
  if(!bounds.width||!bounds.height)return;
  width=Math.round(bounds.width*620/bounds.height);
  origin=width<900?224:width<1250?260:304;
  const ratio=Math.min(devicePixelRatio||1,2.5);
  const nextW=Math.round(bounds.width*ratio),nextH=Math.round(bounds.height*ratio);
  if(pixel&&frame.width===nextW&&frame.height===nextH)return;
  frame.width=nextW;frame.height=nextH;
  pixel=frame.height/620;project();draw();
 }
 function paint(){
  const n=Math.round(phase*360);
  if(angle.textContent!==String(n)){
   dial.value=n;angle.textContent=n;
   dial.setAttribute('aria-valuetext',n+' degrees');
   window.paintRange?.(dial);
  }
  draw();
 }
 function run(){
  cancelAnimationFrame(raf);last=0;
  if(visible&&playing&&!document.hidden&&(!failed||impression))raf=requestAnimationFrame(tick);
 }
 function toggle(next){
  playing=next;
  play.toggleAttribute('data-playing',playing);
  play.lastElementChild.textContent=playing?'Pause':'Play';
  if(playing&&phase>=1){phase=0;paint()}
  run();
 }
 function tick(time){
  if(last)phase=(phase+Math.min(70,time-last)/(section?19000:9600))%1;
  last=time;paint();
  raf=requestAnimationFrame(tick);
 }
 function fallback(){
  const fallback=failed&&!impression;
  scene.classList.toggle('mill-photo',fallback);
  if(fallback){
   scene.setAttribute('role','img');scene.setAttribute('aria-label','Inscription on the painted beam');
  }else{
   scene.removeAttribute('role');scene.removeAttribute('aria-label');
  }
  play.parentElement.hidden=fallback;
 }
 const mode=document.getElementById('mill-section'),normal=document.getElementById('mill-roll-view');
 function setSection(on){
  if(section===on)return;
  section=on;
  normal.setAttribute('aria-pressed',String(!on));
  mode.setAttribute('aria-pressed',String(on));
  scene.classList.toggle('section-view',on);
  if(on){
   frame.dataset.normalLabel=frame.getAttribute('aria-label');
   frame.setAttribute('aria-label','Side view of hot steel flowing into a groove in the top roll.');
  }else{
   if(frame.dataset.normalLabel)frame.setAttribute('aria-label',frame.dataset.normalLabel);
  }
  draw();
 }
 function init(){
  mode.onclick=()=>setSection(true);normal.onclick=()=>setSection(false);
  frame.addEventListener('mill-impression',({detail})=>{
   if(detail&&(!detail.canvas?.width||!detail.canvas.height||!(detail.width>0&&detail.width<=931&&detail.height>0&&detail.height<=107)))return;
   // Register the first new drawing just beyond the nip, independently of
   // the shaft angle. Subsequent edits keep the moving text in place.
   if(!impression&&detail)register=-(phase%1)*pitch;
   if(section)setSection(false);
   impression=detail||null;project();
   if(failed){fallback();run()}
   draw();
  });
  frame.addEventListener('mill-resume',()=>{if(!playing)toggle(true)});
  resize();window.addEventListener('resize',resize);
  if('ResizeObserver' in window)new ResizeObserver(resize).observe(scene);
  play.onclick=()=>toggle(!playing);
  dial.oninput=()=>{if(playing)toggle(false);phase=+dial.value/360;paint()};
  dial.addEventListener('pointerdown',()=>toggle(false));
  document.addEventListener('visibilitychange',run);
  reduced.addEventListener?.('change',e=>{if(e.matches)toggle(false)});
  if('IntersectionObserver' in window){
   new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;run()},{threshold:.12}).observe(frame);
  }else visible=true;
  toggle(!reduced.matches);
 }
 init();
 fetch('specimen/layers/np28.svg').then(r=>r.text()).then(svg=>{
  contours(svg);draw();
 }).catch(()=>{failed=true;fallback();run()});
})();
