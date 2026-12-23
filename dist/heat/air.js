// Optical layer only. A rising, two-scale flow refracts the image just above
// bright steel. The independent CPU render also works on devices without GL.
window.heatAir=function(canvas,base){
 const gl=canvas.getContext('webgl',{alpha:false,antialias:false,depth:false});
 if(!gl)return;
 function shader(type,src){
  const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
  return s;
 }
 const p=gl.createProgram();
 gl.attachShader(p,shader(gl.VERTEX_SHADER,`
 attribute vec2 point;
 varying vec2 st;
 void main(){st=vec2(.5+.5*point.x,.5-.5*point.y);gl_Position=vec4(point,0.,1.);}
 `));
 gl.attachShader(p,shader(gl.FRAGMENT_SHADER,`
 precision highp float;
 uniform sampler2D slab;
 uniform sampler2D turbulence;
 uniform float clock,intensity,hit;
 uniform vec2 size;
 varying vec2 st;
 void main(){
   vec2 pixel=1./size;
   vec2 uv=st*size/min(size.x,size.y);
   vec2 rise=vec2(0.,clock*.18);
   vec2 air=texture2D(turbulence,(uv+rise)*vec2(.14,.068)).rg-.5;
   air+=.41*(texture2D(turbulence,(uv+1.7*rise)*vec2(.37,.19)).rg-.5);
   float light=texture2D(slab,st+vec2(0.,.021)).g*.55+texture2D(slab,st+vec2(.001,.068)).g*.30+texture2D(slab,st+vec2(-.002,.132)).g*.15;
   float heat=(intensity+.52*hit)*smoothstep(.045,.77,light);
   vec2 q=st+(air*vec2(.0028,.0016))*heat;
   vec3 steel=texture2D(slab,q).rgb;
   float nearby=texture2D(slab,q+vec2(0.,.004)).g+texture2D(slab,q-vec2(0.,.004)).g;
   nearby+=texture2D(slab,q+vec2(.004,0.)).g+texture2D(slab,q-vec2(.004,0.)).g;
   vec3 color=steel+vec3(.12,.038,.003)*(light+.22*nearby)*intensity*(.55+air.r*.5);
   color+=hit*vec3(.72,.48,.26)*(.3+steel.r+light);
   gl_FragColor=vec4(color,1.);
 }`));
 gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error('WebGL link');
 gl.useProgram(p);
 const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 const attr=gl.getAttribLocation(p,'point');gl.enableVertexAttribArray(attr);gl.vertexAttribPointer(attr,2,gl.FLOAT,false,0,0);
 const u=Object.fromEntries(['slab','turbulence','clock','intensity','hit','size'].map(n=>[n,gl.getUniformLocation(p,n)]));
 function texture(unit,wrap){
  gl.activeTexture(gl.TEXTURE0+unit);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  for(const axis of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,axis,wrap);
  for(const filter of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,filter,gl.LINEAR);
 }
 texture(1,gl.REPEAT);
 const flow=Uint8Array.from({length:128*128*4},()=>Math.random()*256);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,128,128,0,gl.RGBA,gl.UNSIGNED_BYTE,flow);
 texture(0,gl.CLAMP_TO_EDGE);gl.uniform1i(u.slab,0);gl.uniform1i(u.turbulence,1);
 return {
  refresh(){
   if(canvas.width!==base.width||canvas.height!==base.height){canvas.width=base.width;canvas.height=base.height}
   gl.viewport(0,0,canvas.width,canvas.height);gl.uniform2f(u.size,canvas.width,canvas.height);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,base);
  },
  draw(t,intensity,flash){
   gl.uniform1f(u.clock,t);gl.uniform1f(u.intensity,intensity);gl.uniform1f(u.hit,flash);gl.drawArrays(gl.TRIANGLES,0,3);
   canvas.hidden=gl.isContextLost();
  }
 };
};
