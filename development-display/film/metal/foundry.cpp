#include <cstdlib>
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <chrono>
#include <omp.h>
using namespace std;
using u8=uint8_t;
template<class T> T mix(T a,T b,float d){return a+(b-a)*d;}
inline float sat(float a){return max(0.f,min(1.f,a));}
inline float sqr(float a){return a*a;}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float step(float min,float max,float x){return smooth((x-min)/(max-min));}
inline float pulse(float x){return 1/sqr(1+x*x);}
inline float inv(float x){return 1/x;}
inline float rad(float ang){return ang*.01745329252f;}
struct V {
 float x,y,z;
 inline V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 inline V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 inline V operator*(float t)const{return {x*t,y*t,z*t};}
 inline V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 inline float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 inline V norm()const{return (*this)*(1/sqrtf(dot(*this)));}
};
template<class T> inline void box(vector<T>& in,vector<T>& buf,int w,int h,int r){
 #pragma omp parallel for
 for(int y=0;y<h;y++){
  T *p=&in[y*w],*b=&buf[y*w];
  T c=p[0]*(float)(r+1);
  for(int j=1;j<=r;j++) c=c+p[j];
  for(int x=0;x<w;x++){b[x]=c*(1.f/(2*r+1));c=c+(p[min(x+r+1,w-1)]-p[max(x-r,0)]);}
 }
 #pragma omp parallel for
 for(int x=0;x<w;x+=128){
  int n=min(w-x,128);
  T c[128];
  for(int i=0;i<n;i++)c[i]=buf[x+i]*(float)(r+1);
  for(int j=1;j<=r;j++)for(int i=0;i<n;i++)c[i]=c[i]+buf[j*w+x+i];
  for(int y=0;y<h;y++){
   T *p=&in[y*w+x],*head=&buf[min(h-1,y+r+1)*w+x],*tail=&buf[max(0,y-r)*w+x];
   for(int i=0;i<n;i++){p[i]=c[i]*(1.f/(2*r+1)); c[i]=c[i]+(head[i]-tail[i]);}
  }
 }
}
unsigned hash32(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float n[1024*1024];
inline float noise(float x,float y){
 int a=floorf(x),b=floorf(y);
 float fx=smooth(x-a),fy=smooth(y-b);
 int i=a&1023,j=(a+1)&1023,k=(b&1023)<<10,l=((b+1)&1023)<<10;
 return mix(mix(n[k+i],n[k+j],fx),mix(n[l+i],n[l+j],fx),fy);
}
template<typename T>inline T sample(const T* m,int w,float x,float y){
 int ix=(int)x,iy=(int)y; float fx=x-ix,fy=y-iy;
 const T *p=m+iy*w+ix;
 return mix(mix(p[0],p[1],fx),mix(p[w],p[w+1],fx),fy);
}
inline float mirror(float x,float w){x-=2*w*floorf(x/(w*2));return x<w?x:2*w-x;}
struct Photo{
 vector<float> field;int w=1672,h=941;
 void init(const char* name){field.resize(w*h);vector<u8> p(w*h);FILE*f=fopen(name,"rb");size_t ct=fread(p.data(),1,p.size(),f);fclose(f);if(ct!=p.size())exit(1);for(int i=0;i<w*h;i++)field[i]=p[i]/255.f;}
 float get(float x,float y){return sample(field.data(),w,mirror(x,w-2),mirror(y,h-2));}
};
int W,H,N; float cap,met;
struct Pt{float dx,dy,heat,oxid,rough,crest,scatter,a;};
vector<float> high;
vector<Pt> pts;
// Start with the shaped letter mask. Model the heated stock with two diffusion
// lengths and sample multi-scale oxides at each point on the same 3D surface.
void init(bool full){
 W=full?9600:4800;H=4000;N=W*H;cap=full?1000:1650;met=cap*.001;
 for(unsigned i=0;i<1024*1024;i++)n[i]=(int)hash32(i+12345u)*4.65661287e-10f;
 Photo bed,fire; bed.init("bed");fire.init("fire");
 vector<float> thin(N),bulk(N),temp(N),skin(N);
 high.resize(N);pts.resize(N);
 {
 vector<u8> b(N);FILE*f=fopen(full?"WALTZWORK.mask":"WA.mask","rb");if(fread(b.data(),1,N,f)!=N)exit(1);fclose(f);
 for(int i=0;i<N;i++)thin[i]=b[i]/255.f;
 }
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float u=x/met,v=y/met;
    float dx=met*(noise(u*.008,v*.008)*6+noise(u*.027,v*.031)*3+noise(u*.074,v*.079)*1.45+noise(u*.2,v*.19)*.93);
    float dy=met*(noise(5+u*.009,v*.008)*6+noise(u*.023,v*.028)*3+noise(u*.073,v*.081)*1.48+noise(u*.22,v*.2)*.98);
    bulk[y*W+x]=sample(thin.data(),W,clamp(x+dx,0.f,(float)W-2.f),clamp(y+dy,0.f,(float)H-2.f));
 }
 thin=bulk;for(int i=0;i<3;i++)box(thin,temp,W,H,int(met*12));
 for(int i=0;i<3;i++)box(bulk,temp,W,H,int(met*50));
 skin=bulk; for(int i=0;i<3;i++)box(skin,temp,W,H,int(met*125));
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int i=y*W+x;float u=x/met,v=y/met;
   float dust=n[((y&1023)<<10)+(x&1023)],grit=noise(u*.63,v*.6),pits=noise(u*.25,v*.36),fuzz=noise(u*.13,v*.18),flake=noise(u*.034,v*.037),hull=noise(u*.012,v*.01),coal=noise(u*.0025,v*.003);
   float xx=u+.5*grit+1.7*fuzz+8*flake+21*hull+(full?39*coal:0.f);
   float yy=v+.6*pits+1.5*fuzz+7*flake+15*hull;
   float steel=fire.get(xx*.7,yy*.73),mill=full?bed.get(222+xx*.484-yy*.046,185+yy*.538+xx*.129):bed.get(183+xx*.536,130+yy*.62);
   float scale=fire.get(-xx*1.2+172,yy*1.25-421),cold=bed.get(-xx*1.34+1664,-yy*1.48+311);if(full){mill=min(mill,0.35f); if(mill>.19f)mill=.19f+(mill-.19f)*.4f;}
   float base=.6*thin[i]+.4*bulk[i];
   float crust=step(.52,.25,steel+.064*grit+.07*fuzz+.062*flake+.027*dust+.034*pits);
   float carbon=step(.39,.15,scale+.07*grit+.045*pits+.038*dust);
   float foil=step(.15,.48,mill+.02*fuzz+.06*flake);
   float saturn=step(.13,.4,cold);
   float wear=step(.055,.00,mill);
   float rust=sat(.8*crust+.39*carbon+.46*wear+.26*saturn-.25*base);
   float spot=.75+.14*dust+.24*grit+.18*pits+.17*fuzz+.19*flake+.14*hull;
   float rough=(.62+.26*rust-.19*base+.13*spot);
   float micro=(dust*.062+grit*.113+pits*.196+fuzz*.42+flake*1.2)*rough;
   float gritmask=step(.42,.22,scale-.2*pits);
   high[i]=met*(base*48.0f+ .98*crust+.9*carbon-1.7*wear+2.5*foil+.49*saturn-1.2*gritmask+.72*micro +3*hull+2.9*coal +.33*steel+.33*mill);
   float fres=.62*base+.38*skin[i];float scorch=2.3*(steel-.6)*.53+.36*(scale-.61)+.14*pits+.24*flake+.09*grit+.065*dust+.13*fuzz+.17*coal+.14*hull;
   float heat=.08+.575*base+.145*bulk[i]+.175*skin[i]+.34*scorch+.25*foil - .42*crust-.17*carbon-.23*wear;
   float clr=sat((.43+1.4*(mill-.11)+.55*(cold-.11)+.27*base+.18*foil+.14*saturn-.21*wear-.34*crust)*(spot*.55+.72));
   pts[i]={0,0,heat,clr,rough,base,skin[i],sat(scorch*.33+.4+.35*foil+.18*crust)};
 }
 #pragma omp parallel for
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
   int i=y*W+x;auto&p=pts[i];
   p.dx=(high[i+1]-high[i-1])*.5f;
   p.dy=(high[i+W]-high[i-W])*.5f;
 }
}
struct Camera{float x,y,span,pitch,rot,focus,aperture,heat,dir,roll,peak;};
Camera camera(float frame){
 if(frame<0)return Camera{4790,2000,9070,0,0,0,0,frame==-1?0.f:1.01f,-.24,.26,1.14f};
 if(frame<60){
   float q=frame/60,t=.45*q+.55*smooth(q);
   return {1450+t*435,1650+t*388,1010+t*292,56-t*11, -28+t*15,.013f+t*.084f,1.63f,.14f+.33f*t+.21f*step(.73,1,q),-.6f+.94f*t,-.25f+.31f*t,.79f+.15f*t};
 }
 float q=(frame-60)/60,t=.48f*q+.52f*(1-sqr(1-q));
 return {1725+t*820,2060-t*295,2180+t*985, 42-t*15, 21-t*13,.03f-.12f*t,1.18f,.89f+.177f*t,-.36f-.34f*t,.54f+.63f*t,.87f+.13f*t};
}
static inline Pt point(float x,float y){
 int ix=x,iy=y;float a=x-ix,b=y-iy;auto p=pts.data()+W*iy+ix;
 Pt res;
 #define F(M) res.M=mix(mix(p->M,p[1].M,a),mix(p[W].M,p[W+1].M,a),b)
 F(dx);F(dy);F(heat);F(oxid);F(rough);F(crest);F(scatter);F(a);
 #undef F
 return res;
}
V heatcolor(float a){
 a=max(0.f,a);
 float r=3.85*sqr(a),g=.73*sqr(sqr(a)),b=.132*sqr(sqr(a)*a);
 return V{r,g,b};
}
inline V renderpixel(float cx,float cy,float ax,float ay,V ray,Camera c,float &coc,float vy){
 // Intersect the camera ray with the displaced metal.
 float lo=-13*met,hi=63*met,z=0;
 if(cx<=100||cx>=W-100||cy<=100||cy>=H-100){coc=0;return {0,0,0};}
 for(int k=0;k<9;k++){
   z=.5f*(lo+hi);
   float x=cx+ax*z,y=cy+ay*z;
   float q=sample(high.data(),W,clamp(x,1.f,(float)W-2.f),clamp(y,1.f,(float)H-2.f));
   if(z<q)lo=z; else hi=z;
 }
 float x=cx+ax*z,y=cy+ay*z;
 if(x<1||x>W-2||y<1||y>H-2){coc=0;return {0,0,0};}
 auto p=point(x,y);float u=x/met,v=y/met;
 V normal=V{-p.dx,-p.dy,1}.norm(),eye=ray.norm();
 float nv=max(normal.dot(eye),0.f);
 V ref=normal*(2*nv)-eye;
 float theta=c.dir,rough=p.rough;
 float f=p.oxid;
 float shadow=1;
 // A grazing light and the short contact shadow at the foot of the stroke.
 V light=V{theta,-1,.51}.norm();
 if(nv>0&&p.crest<.99f){
   for(float i=3;i<=146;i*=2.2f){
    float xx=x+i*light.x*met,yy=y+i*light.y*met;
    float ht=sample(high.data(),W,clamp(xx,1.f,(float)W-2.f),clamp(yy,1.f,(float)H-2.f));
    shadow=min(shadow,.075f+.925f*sat(1.24f+ (z-ht)/(i*met*.66f)));
   }
 }
 float d=max(0.f,normal.dot(light))*shadow;
 float world=(x-c.x)/c.span;
 // reflected strip boxes with anisotropic roughness
 float strip=pulse((ref.x-.07f+c.roll+world*.48f)/(.085f+.14f*rough))*step(.25,-.58,ref.y)*sat(ref.z*1.4f+.28f);
 float stripv=pulse((ref.y+.65f-c.roll*.21f)/(.1f*rough+.08f))*sat(ref.z*1.75f+.2f);
 float k= max(0.f,ref.dot(light));
 float lobe=sqr(sqr(sqr(k)));lobe=sqr(sqr(lobe));
 float glint=shadow* (strip*.55f+stripv*.46f+lobe*1.87f);
 float fold= sat((1-normal.z)*2.3f);
 float bright= .48f+.61f*p.crest+.16f*fold; if(c.span>5000)bright=.20f+1.78f*p.crest+.4f*fold;
 float matte=(.0010f+.021f*d+.023f*d*fold)*(.12f+f*f*3.5f)+.041f*f*f*f;
 float chrome= .28f*glint*(.34f+2.2f*f*f)*(.4f+.55f*fold+.42f*nv);
 float edge= (matte+chrome)*bright; if(c.span>5000)edge+=p.crest*(.044f+.031f*f)*shadow;
 float aura=.11f+ .56f*p.scatter+.34f*p.crest;
 float heat=c.heat;
 float temp=max(0.f,p.heat);
 float moon=step(0,.99f,heat);



 float beam= pulse((ref.x-.82f)/.355f)*sat(ref.z+.21f);
 float over=clamp(2*heat-.42f,0.f,1.f);
 float crack=(step(.67f,.88f,p.a)*.75f + step(.91f,1.f,p.heat)*.17f)*(.6f+.4f*aura);
 float embers= max(0.f,.175f*heat+crack*.43f*step(.02,.14,heat));
 float bloom= max(0.f, (temp+.09f*d-.095f*(1-shadow)+.02f*fold)*heat-(1-over)*.6f+embers*.39f-.114f*(1.f-p.crest) );
 if(c.span<5000) bloom+=crack*step(.26f,.55f,crack)*.5f*smooth(heat*6)*smooth(1.12f-heat);
 if(c.span>5000){bloom=max(0.f,bloom-.23f*(1-p.crest)+.06f*p.crest*heat);bloom*=.2f+.8f*smooth(heat*1.21f);}
 float redglow=sqr(heat)*.17f*p.scatter;
 V cool=V{.76f,.875f,1.04f}*(edge*c.peak +.001f);
 V warm= V{1.f,.18f,.019f}*((.0025f+ .31f*beam)*f*sat(heat*6.1f)*bright+redglow);
 V color= cool*(1-.65f*moon)+ warm+heatcolor(bloom);
 if(c.span>5000){
    float bedheat=(.04f+p.scatter*.5f+.05f*p.oxid);
    color= cool*(1-.92f*moon)+ warm*bedheat+heatcolor(bloom);
 }
 coc=clamp(c.aperture*12*abs(vy-c.focus-z*.85f/c.span),0.f,8.f);
 return color;
}
struct Pyramid{
 int w,h;vector<V> a;
 void set(int width,int height){w=width;h=height;a.resize(w*h);}
 void down(Pyramid& bigger){
   set(bigger.w/2,bigger.h/2);
   #pragma omp parallel for
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
     V *p=bigger.a.data()+y*2*bigger.w+x*2;
     a[y*w+x]=(p[0]+p[1]+p[bigger.w]+p[bigger.w+1])*.25f;
   }
   vector<V> buf(a.size());box(a,buf,w,h,1);
 }
 V get(float x,float y)const{return sample(a.data(),w,clamp((x*w-.5f),.01f,w-1.002f),clamp((y*h-.5f),.01f,h-1.002f));}
};
inline float tonemap(float a){a=max(0.f,a);return sat((a*(2.51f*a+0.03f))/(a*(2.43f*a+0.59f)+0.14f));}
inline u8 display(float v,float grain){
 float y=sqrtf(tonemap(v));
 return clamp((int)(y*254.5f+3.5f+grain*(.36f+.64f*step(0,.16f,y))),0,255);
}
void frame(int w,int h,int f){

 vector<float> coc(w*h);
 Pyramid p[7];p[0].set(w,h);
 int rays=f>=0?4:5;
 const float a1[]={-.125f,.375f,-.375f,.125f,0.f};
 const float b1[]={-.375f,-.125f,.125f,.375f,0.f};
 if(getenv("FAST"))rays=1;
 for(int k=0;k<rays;k++){
 // Four shutter and aperture samples per pixel, respecting the two-second cut.
 float ft=f;
 if(f>=0&&rays>1)ft=max(f>=60?60.f:0.f,f+((k+.5f)/rays-.5f)*(f<60?.32f:.235f));
 Camera c=camera(ft);
 if(getenv("PAIRED")){c=camera(f>=2?69:15); c.heat=(f%2==0?0.125f:(f>=2?.94f:.88f));}
 float s=sinf(rad(c.pitch)),ct=cosf(rad(c.pitch)),a=cosf(rad(c.rot)),b=sinf(rad(c.rot));
 V X{a,b,0},side{-b,a,0},Z{0,0,1},Y=side*ct-Z*s,N=side*s+Z*ct;
 float dist=c.span*(f<0?20:2.95f);
 V eye=V{c.x,c.y,22*met}+N*dist;
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  float u=(x+.5f+a1[k]-w*.5f)/w, v=(y+.5f+b1[k]-h*.5f)/w;
  V ray=N*dist-(X*u+Y*v)*c.span;
  float ax=ray.x/ray.z,ay=ray.y/ray.z;
  float px=eye.x-ax*eye.z,py=eye.y-ay*eye.z;
  p[0].a[y*w+x]= p[0].a[y*w+x]+renderpixel(px,py,ax,ay,ray,c,coc[y*w+x],v)*(1.f/rays);
  }
 }
 for(int i=1;i<=6;i++)p[i].down(p[i-1]);
 vector<u8> out(w*h*3);
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int i=y*w+x;float u=(x+.5f)/w,v=(y+.5f)/h;
  float r=sqr(2*u-1)+sqr(2*v-1);
  float vignette=sat(1-.31f*r-.099f*r*r); if(f<0)vignette=sat(1-.044f*r-.046f*r*r-.53f*step(.15f,.45f,abs(v-.5f)));
  float b=coc[i]*w/1920.f;
  V col=p[0].a[i];
  if(b>.1f){
    V d=p[1].get(u,v);
    col=mix(col,d,smooth(b*.5f));
    if(b>2.f)col=mix(col,p[2].get(u,v),smooth((b-2)*.5f));
    if(b>4.f)col=mix(col,p[3].get(u,v),smooth((b-4)*.25f));
  }
  V glow=p[3].get(u,v)*.023f+p[5].get(u,v)*.031f+p[6].get(u,v)*.033f;
  col=(col+glow*V{1.f,.72f,.68f})*(.08f+.92f*vignette);
  float grain=(int)hash32((unsigned)i+(unsigned)f*5319769u)*1.397e-9f;
  out[3*i]=display(col.x,grain);out[3*i+1]=display(col.y,grain);out[3*i+2]=display(col.z,grain);
 }
 auto written=fwrite(out.data(),1,out.size(),stdout);
}
int main(int argc,char**argv){
 auto time=[](){return omp_get_wtime();};double t=time();
 if(argc!=6) return 2;
 int w=atoi(argv[1]),h=atoi(argv[2]),start=atoi(argv[3]),end=atoi(argv[4]),step=atoi(argv[5]);
 if(w<160||h<160||step<=0||end<=start)return 2;
 init(start<0);fprintf(stderr,"Init %.2f s.\n",time()-t);
 for(int i=start;i<end;i+=step){
  t=time();frame(w,h,i);fprintf(stderr,"Rendering %d in %.3f s.\n",i,time()-t);
 }
}
