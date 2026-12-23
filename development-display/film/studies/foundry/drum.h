constexpr int DR=704;
vector<V> guts[45];
void loadDrums(){
 for(int k=0;k<45;k++){
  char a[100];sprintf(a,"drum%02d.raw",k);raw(guts[k],DR*DR,a);
 }
}
inline float fract(float x){return x-floorf(x);}
inline float wrap(float x){return fract(x+.5f)-.5f;}
inline V drumInk(int i,float x,float y){
 x=clamp((x+.5f)*DR,0.f,DR-1.01f);
 y=clamp((y+.5f)*DR,0.f,DR-1.01f);
 int a=int(x),b=int(y);V*p=&guts[i][a+DR*b];
 return mix(mix(p[0],p[1],x-a),mix(p[DR],p[DR+1],x-a),y-b);
}
struct Drums{
 float t,az,pitch,roll,dist,width,focus;
 V aim,eye,right,down,front;
 float number[5];
 static constexpr float R=9.f/TAU;
 inline static float motor(float u,float dur=.6f){
  if(u<0)return 0;
  if(u>dur){
   float dt=u-dur;
   return 1.f+.016f*sinf(dt*66)*expf(-dt*21);
  }
  float p=u/dur;
  float go=smooth(.045,1,p)*.92f+p*p*.08f;
  return go-.024f*gauss(p-.105,.105f)*smooth(0,.05f,p);
 }
 Drums(float T):t(T){
  float a=TAU*T/4.f;
  for(int k=0;k<5;k++){
   float s0=motor(t-.23-.07*k);
   float s1=motor(t-1.47-.07*(4-k));
   float s2=motor(t-3.12f,.62f);
   number[k]=3*(s0+s1+s2);
  }
  float g1=gauss(t-.54f,.239f),g2=gauss(t-1.78f,.28f),g3=gauss(t-3.43,.218f);
  float s1=smooth(.26f,1.10f,t),s2=smooth(1.54f,2.24f,t),s3=smooth(3.23f,3.91f,t);
  float s=2.f*s1-1.f-2.f*s2+2.f*s3;
  float punch=0;
  for(int i=0;i<5;i++){
   float t1=t-.83f-i*.07f,t2=t-2.07f-i*.07f;
   if(t1>0)punch+=.025f*exp(-t1*28.f)*cos(t1*45.f);
   if(t2>0)punch+=.025f*exp(-t2*28.f)*cos(t2*45.f);
  }
  if(t>3.74)punch+=.067f*exp(-(t-3.74f)*27.f);
  float marquee=smooth(2.04,2.58,t)*smooth(3.38,2.82,t);
  float turn=(s1-s2)*(-.163f)+(.114f*(1-s1+s3))+.078f*(s2-s3)+.048f*sin(2*a);
  az=-.157f*cos(a)+.67f*g1-.632f*g2+.35f*g3;
  pitch=.024f*sin(a)+.29f*g1-.21f*g2+.45f*g3;
  roll=turn+.19f*g1-.32f*g2+.73f*g3;
  dist=12.45f-3.0f*g1-4.5f*g2+.69f*cos(a);
  width=6.59f-.87f*marquee-4.15f*g1-4.57f*g2-2.89f*g3-punch;
  aim=V(.13f*sin(a)-.84f*g1+1.48f*g2,0,.99f);
  front=V(sin(az)*cos(pitch),sin(pitch),cos(az)*cos(pitch));
  V q=V(cos(az),0,-sin(az)),p=V(-sin(az)*sin(pitch),cos(pitch),-cos(az)*sin(pitch));
  right=q*cos(roll)+p*sin(roll);
  down=p*cos(roll)-q*sin(roll);
  eye=aim+front*dist;
  focus=dist-.40f;
 }
 inline V env(V e,V P,float rough=.06f,float seed=0)const{
  float x=e.x+P.x*.028f,y=e.y+.08f*P.y,z=e.z;
  float p=.5f*TAU*t;
  float sky0=-.33-.035*sin(p)-.12*x+.018*seed;
  float sky=smooth(-.73f+sky0,.23f+sky0,y)*(1-smooth(.23f+sky0,.64f+sky0,y));
  float rim=smooth(.20f+rough,.17f-rough,abs(y+.78f-.15f*x));
  float balcony=weld(y-.48f-.09f*x,.041f,rough+.026f);
  float strip=weld(y+.74f+.038f*x,.032f,rough*.53f)*(.65+.33f*gauss(x,.95f));
  float side=gauss(x-.43f-.226f*cos(p),.089f+rough);
  float k=smooth(-.63,.40,z);
  float vertical=gauss(x+.29,.13f+rough);
  float card=gauss(y+.11f,.52f)*k;
  V silver(.91f,.97f,1.f);
  V fill=V(.54f,.63f,.78f)*(.012f+.056f*rim+.013f*sky);
  fill+=silver*((.12f*sky+.33f*card+.54f*balcony)*(1+.88f*side-.41f*vertical)+strip*1.5f)*k;
  fill+=V(1,.078f,.009f)*(.52f*smooth(.57f,.99f,y)*smooth(-.4f,.56f,z)+.19f*gauss(z+.61f,.27f)+.51f*gauss(y-.72f,.17f)*smooth(.45f,-.54f,z));
  fill+=silver*(gauss(x+.88f,.11f)*.42f+gauss(x-.87f,.15f)*.89f)*smooth(-.21f,.52f,z);
  return fill;
 }
 Pixel trace(float X,float Y)const{
  V ray=(right*X+down*Y)*(width/dist)-front;
  float A=sq(ray.y)+sq(ray.z),B=eye.y*ray.y+eye.z*ray.z,C=sq(eye.y)+sq(eye.z);
  float best=1e5f,radius=0,tx=0;
  int idx=0;
  bool side=false;
  auto cylinder=[&](int k,float center,float hw,float r){
   float D=sq(B)-A*(C-r*r);if(D<0)return;
   float root=sqrtf(D);
   float lens=(-B-root)/A;
   if(lens>=best)return;
   float off=eye.x+ray.x*lens-center;
   if(abs(off)<=hw){
    best=lens;side=false;idx=k;radius=r;tx=off;return;
   }
   if(off*ray.x>=0)return;
   float uv=(copysignf(hw,off)-off)/ray.x+lens;
   if(uv>=best||uv>(-B+root)/A)return;
   best=uv;idx=k;radius=r;tx=copysignf(hw,off);side=true;
  };
  // outer machined drums, milled bearings, oxidised core and lathed hub
  for(int k=0;k<5;k++)cylinder(k,float(k-2),.491f,R);
  cylinder(5,0,2.629f,1.365f);
  for(int side:{-1,1}){
   cylinder(6,side*2.547f,.042f,R+.005f);
   cylinder(7,side*2.626f,.032f,R-.020f);
   cylinder(8,side*2.749f,.077f,R+.03f);
   cylinder(9,side*2.84f,.029f,R-.029f);
   cylinder(10,side*2.965f,.09f,1.34f);
   cylinder(11,side*3.139f,.08f,1.216f);
   cylinder(12,side*3.279f,.044f,1.07f);
  }
  cylinder(13,0,6,.53f);
  cylinder(14,0,3.237f,.97f);
  V ground(3.46f,.093f,.0022f);
  if(!radius){
   V bg=eye+ray*((-2.44f-eye.z)/ray.z);
   float g=.66f+.42f*sat(.56f-Y)-.091f*X+.04f*sin(t*TAU/4);
   float shade=gauss(bg.y-1.78f+.17f*bg.x,1.47)*weld(bg.x+.36f,2.67f,1.27f);
   return {ground*g*(1.f-.83f*shade),5.4f};
  }
  V P=eye+ray*best;
  float phi=atan2f(P.y,P.z);
  V normal=V(0,P.y,P.z).norm(),tang(0,normal.z,-normal.y),ax(1,0,0),Vw=(ray*-1.f).norm();
  float axx=abs(tx);
  float focal=abs(best-focus)*(3.3f+11.f*abs(az));
  if(side){
   V n=ax*copysignf(1.f,tx);
   V rv=n*(2*n.dp(Vw))-Vw;
   float p=hypotf(P.y,P.z);
   float machined=sin(p*155.f);
   return {env(rv,P)*(.17f+.052f*machined+.03f*cos(phi*4))+.015f,focal};
  }
  float paper=0;
  if(idx<5){
   float pos=number[idx]+phi*R;
   int k=(int(floorf(pos+.5f))+90)%9;
   float y=wrap(pos);
   V mark=drumInk(k*5+idx,tx,y);
   paper=mark.x;
   float l=abs(tx);
   float groove=(smooth(.472f,.495f,l)*.87f-1.41f*gauss(l-.443f,.0058f)+.75f*gauss(l-.453f,.005f))*copysignf(1.f,tx);
   float stria=((randf(int((tx+.5f)*980)+1209*idx)-.5f)*.044f+.012f*sin(tx*400));
   V n=(normal+ax*(groove-mark.y+stria)-tang*mark.z).norm();
   V rv=n*(2*n.dp(Vw))-Vw;
   float light=1-.8f*smooth(.435f,.5f,l);
   float fine=randf(int((tx+.5f)*1650)+int((y+.5f)*1400)*3000)-.5f;
   float tooth=randf(int((tx+.5f)*850+1124*idx))-.5f;
   float lathe=sin(tx*740+idx*1.31f)*.037f+.021f*cos(903*tx);
   float pebble=sin(31*tx-16*y)*sin(41*tx+37*y)*.025f;
   float finish=1+.12f*tooth+lathe+pebble+.17f*fine;
   V chrome=env(rv,P,.079f,idx-2)*(1.48f*light*finish);
   float glaze=weld(y-.48f,.0043f,.0025f)*(1.f-weld(tx,.425f,.008f));
   chrome=chrome*(1-.68f*glaze);
   V dark(.0018,.0024,.0025);
   float read=gauss(phi,.607f);
   float ink=paper*sat(1.f-abs(mark.y)-abs(mark.z));
   V base=mix(chrome,dark+env(rv,P)*(.005f*read+.048f*(1-read)),ink);
   if(k%3!=0)base=mix(base,chrome,.46f);
   // local guide marks are physically milled on each ring
   float offguide=abs(y);
   if(l>.36f && l<.42f){
    float g=smooth(.008f,.002f,abs(wrap(y*5))*.2f);
    if(offguide<.03f)base=mix(base,V(1.5f,.021f,.001f),weld(y,.011f,.0024f));
    else if(l>.393f)base=base*(1-.87f*g);
   }
   return {base,focal};
  }
  if(idx==5)return {V(.0018f,.0019f,.0024f),focal};
  float ring=sin(phi*164);
  float axial=0,around=0,p=.18f;
  if(idx==6||idx==9){p=1.4f;axial=tx*23.f;}
  if(idx==7){p=.16f;axial=tx*6.f;}
  if(idx==8){p=.34f;around=ring*.24f;axial=.17f*tx;}
  if(idx==10){p=.41f;around=.47f*sin(phi*93)*sin(tx*88);axial=.34f*cos(phi*93)*cos(tx*88);}
  if(idx==11){p=1.11f;axial=tx*5.7f;}
  if(idx==12){p=.1f;around=ring*.12f;}
  if(idx==13)p=.54f;
  V n=(normal+ax*axial+tang*around).norm();
  V rv=n*(2*n.dp(Vw))-Vw;
  V col=env(rv,P)*p+V(.004f);
  if(idx==7)col=V(1,.032f,.002f)*(.56f+.31f*max(0.f,normal.z))+col*.043f;
  return {col,focal};
 }
};
