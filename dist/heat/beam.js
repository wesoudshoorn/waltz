// Normalprofil 28. Read the three registered Beam outlines in photograph
// coordinates. Only the unlettered area of the photograph supplies paint texture.
(function(scope){
'use strict';
const crop=[92,383,500,206];
function painted(ctx,photo,marks,Path){
 const [x,y,cw,ch]=crop,w=ctx.canvas.width,h=ctx.canvas.height,k=w/cw;
 ctx.clearRect(0,0,w,h);
 for(const m of marks){
  ctx.save();ctx.scale(k,k);ctx.translate(m.x-x,m.y-y);ctx.scale(m.scale,m.scale);
  ctx.fill(new Path(m.d),'evenodd');ctx.restore();
 }
 const mask=ctx.getImageData(0,0,w,h).data,stroke=18.6*k;
 const {field}=scope.MillSteel.emboss(mask,w,h,stroke);
 ctx.drawImage(photo,391,169,cw,ch,0,0,w,h);
 const plate=ctx.getImageData(0,0,w,h).data,frame=ctx.createImageData(w,h);
 const out=frame.data,n=w*h;
 const average=new Float32Array(n);
 for(let i=0;i<n;i++)average[i]=plate[4*i+1];
 scope.MillSteel.smooth(average,w,h,5*k);
 return function light(angle){
  const lx=Math.cos(angle*Math.PI/180),ly=Math.sin(angle*Math.PI/180);
  for(let i=0,j=0;i<n;i++,j+=4){
   const a=field[i];
   const dx=(field[i+1]-field[i-1])*.1*stroke||0;
   const dy=(field[i+w]-field[i-w])*.1*stroke||0;
   const q=dx*lx+dy*ly;
   const slope=dx*dx+dy*dy;
   const texture=plate[j+1]-average[i];
   const spec=Math.max(0,1-10*(.312+slope-1.116*q));
   const streak=Math.max(0,1-Math.abs(q-.54)*8);
   const side=1+.81*Math.abs(dx);
   const light=(q>0?51:79)*q*side+spec*spec*32+streak*streak*(49+texture*2.7)-slope*8;
   const value=166+texture*(.96-.73*a)+light;
   out[j]=value-5;out[j+1]=value;out[j+2]=value+7;out[j+3]=255;
  }
  ctx.putImageData(frame,0,0);
 };
}
scope.WWBeam={painted,crop};
})(typeof module!=='undefined'?module.exports:window);
