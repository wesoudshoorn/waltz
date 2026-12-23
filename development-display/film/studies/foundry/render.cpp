#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
#include <random>
#include <omp.h>
using namespace std;
constexpr float PI=3.141592654f,TAU=2*PI;
inline float sq(float a){return a*a;}
inline float sat(float x){return clamp(x,0.f,1.f);}
inline float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
inline float smooth(float a,float b,float x){float u=ramp(a,b,x);return u*u*(3-2*u);}
inline float gauss(float x,float w){float s=x/w;return abs(s)>3.3f?0.f:expf(-s*s);}
inline float weld(float x,float w,float att){return smooth(w+att,w-att,abs(x));}
inline float lerp(float a,float b,float f){return a+(b-a)*f;}
struct V{
 float x,y,z;
 V(float s=0):x(s),y(s),z(s){}
 V(float x,float y,float z):x(x),y(y),z(z){}
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator/(float s)const{return *this*(1/s);}
 V&operator+=(V a){*this=*this+a;return *this;}
 float dp(V a)const{return x*a.x+y*a.y+z*a.z;}
 V norm()const{return *this/sqrtf(dp(*this));}
 V rot(float c,float s)const{return {c*x-s*y,s*x+c*y,z};}
 float lum()const{return .3f*x+.6f*y+.1f*z;}
};
inline V mix(V a,V b,float f){return a+(b-a)*f;}
inline unsigned hash32(unsigned h){h^=h>>15;h*=0xd168aaadu;h^=h>>15;h*=0xaf723597u;h^=h>>15;return h;}
inline float randf(unsigned h){return (hash32(h)>>8)*(1.f/16777216);}
template<class T>void raw(vector<T>&b,int len,const char*f){b.resize(len);FILE*fp=fopen(f,"rb");if(!fp||fread(b.data(),sizeof(T),len,fp)!=len)abort();fclose(fp);}
struct Point{float z,dx,dy,fac,ao;};
struct Pixel{V c;float blur;};
vector<Point> die;
constexpr int N=3072;
inline float height(float x,float y){
 int i=clamp(int(x+N*.5f),0,N-1),j=clamp(int(y+N*.5f),0,N-1);
 return die[i+j*N].z;
}
inline Point sample(float x,float y){
 x=clamp(x+N*.5f-.5f,0.f,N-1.01f);y=clamp(y+N*.5f-.5f,0.f,N-1.01f);
 int i=int(x),j=int(y);float u=x-i,v=y-j;auto p=&die[i+j*N];
 Point o;
 #define J(k) o.k=lerp(lerp(p[0].k,p[1].k,u),lerp(p[N].k,p[N+1].k,u),v);
 J(z)J(dx)J(dy)J(fac)J(ao)
 #undef J
 return o;
}
struct Seal {
 float t,theta,ct,st,width,dist,c,s,basez,focus,power,glint;
 V center,eye,u,v,d,light1,light2;
 Seal(float T):t(T){
  float p=t/4.8f;
  // cinematic move from a crossbar to a stamping die then over its crown
  float peak=smooth(.101f,.47f,p)*smooth(.974f,.59f,p);
  float open=smooth(0,.45,p);
  width=490+2670*peak;
  theta=.92-.50*peak+.08*sin(p*TAU);
  ct=cos(theta);st=sin(theta);dist=2.67*width;
  float turn=-.41f+.69f*p+.023f*sin(p*TAU);
  c=cos(turn);s=sin(turn);basez=55;
  center=V(-412*(1-open)+246*smooth(.611,.979,p),320*(1-open)-607*smooth(.56,1.03,p)+100*peak,basez);
  u=V(1,0,0).rot(c,s);v=V(0,ct,-st).rot(c,s);d=V(0,-st,-ct).rot(c,s);eye=center-d*dist;
  focus=dist-48*ct+width*(.082f*sin(TAU*p-.64f));
  power=smooth(.004,.088,p)*smooth(.996,.91,p);
  glint=.70-1.31*p;
  light1=V(.68f-1.3f*p,-.63f+.45f*p,.74f).norm();
  light2=V(.86f-.7f*p,.38f, .23f).norm();
 }
 Pixel trace(float x,float y)const{
  V ray=d+(u*x+v*y)*(width/dist);
  V O=eye+ray*((basez-eye.z)/ray.z);
  V R=ray/ray.z;

  // scan upper surface, then refine to subpixel depth
  float z=99;float prev=z;
  for(int l=0;l<26;l++){
   V P=O+R*(z-basez);
   float dh=z-height(P.x,P.y);
   if(dh<.5f)break;
   prev=z;z-=min(26.f,max(.7f,dh*.89f));
  }
  if(prev-z>1.1f){
   float a=z,b=prev;
   for(int l=0;l<5;l++){float m=.5f*(a+b);V P=O+R*(m-basez);if(m<height(P.x,P.y))a=m;else b=m;}
   z=.5f*(a+b);
  }
  V P=O+R*(z-basez);Point m=sample(P.x,P.y);
  P.z=m.z;
  V n=V(-m.dx,-m.dy,1.f).norm();
  n=n.rot(c,-s);
  V Vw=(ray*-1.f).norm().rot(c,-s);V rv=n*(2*n.dp(Vw))-Vw;
  float f=m.fac;float metal=.115+.95*f;
  // brushed steel anisotropy: rotating rectangular cards reflected by the microbevels
  float r=hypotf(P.x,P.y);
  float rash=.016f+.24f*(1-f);
  float a=(P.x*c+P.y*s)/760,b=(-P.x*s+P.y*c)/760;
  float phi=atan2f(b,a);
  float keyx=rv.x+.35*a+glint;
  float keyy=rv.y+.28*b+.27-.19*sin(t*1.3f);
  float strip=.115f+(.56f-.115f)*smooth(.1,.48,t/4.8)*smooth(.9,.58,t/4.8);
  float stripe1=weld(keyx,strip*.42f,rash+.16f)*gauss(keyy,.68f)*smooth(-.13,.39,rv.z);
  float stripe2=weld(keyx-.312f,.018f,rash+.031f)*gauss(keyy,.62f)*smooth(-.36,.7,rv.z);
  float satin=gauss(sin(phi-.48f-.5f*t),.31f);
  float edge=gauss(rv.y+.14f*b+.94f,.115f+rash*.5f)*smooth(-.66,.54,rv.z);
  float rx=rv.x-.52f+.26f*a+.22f*(t-2);
  float ry=rv.y+.92f+.11f*b-.39f*smooth(.96f,3.64f,t);
  float red=gauss(rx,.23f+rash)*gauss(ry,.35f+rash)*smooth(-.64f,.54f,rv.z);
  float red2=gauss(ry,.057f+rash*.38f)*gauss(rx,.54f+rash)*smooth(-.64f,.54f,rv.z);
  // microshadow under the raised meniscus
  float sh=1.f;
  for(float i:{11.f,24.f,41.f,73.f,118.f,172.f}){
   float s=height(P.x+i*.25f,P.y-i)-P.z;
   sh=min(sh,1.f-.82f*smooth(.22f,.87f,s/i));
  }
  float ang=sat(n.dp(Vw));float rim=(1-ang)*(1-ang);
  float grazing=gauss(ang,.38f);
  float eyeSweep=smooth(-.97,.35,-keyx)*.45+.53f;
  float room=.009f+.022f*sat(n.dp(light1))+.044f*sat(n.dp(light2))*eyeSweep;
  V silver(.79f,.91f,1.04f),bronze(1,.38f,.15f);
  V light=silver*(room+stripe1*(.84f+.33f*satin)+stripe2*.79f+edge*.43f+rim*.092f+grazing*.08f);
  light+=bronze*((red*1.11f+red2*1.83f)*smooth(.33f,2.76f,t)+.076f*max(0.f,rv.x));
  light+=V(.22f,.36f,.58f)*(.18f*gauss(rv.x+.93,.17)*smooth(-.33,.44,rv.z));
  V col=light*(metal*m.ao*m.ao*sh*(1+.52f*rim));
  float spot=.84f-.50f*sq(x+.13)-.67f*sq(y+.08);
  float black=1-.998f*smooth(1397,1430,r);
  float dlight=smooth(.09,.31,t/4.8)*smooth(.93,.69,t/4.8);
  col=col*(power*spot*black*(.92+.59*dlight));
  float blur=min(39.f,abs(((P-eye).dp(d)-focus)/width)*lerp(17,86,1-smooth(550,2300,width)));
  return {col,blur};
 }
};
#include "drum.h"
int W=480;
V box(vector<V>&A,int x,int y,int n){
 return A[clamp(y,0,n-1)*n+clamp(x,0,n-1)];
}
V read(vector<V>&A,float x,float y,int n){
 x=x*n-.5f;y=y*n-.5f;int i=floor(x),j=floor(y);
 return mix(mix(box(A,i,j,n),box(A,i+1,j,n),x-i),mix(box(A,i,j+1,n),box(A,i+1,j+1,n),x-i),y-j);
}
inline uint8_t ton(float a,float grain){
 float x=max(0.f,a);
 float b=(x*(2.51f*x+.028f))/(x*(2.43f*x+.59f)+.14f);
 return uint8_t(clamp(255.f*sqrtf(sat(b))+grain+.5f,0.f,255.f));
}
template<class Scene>void render(Scene&sc,int f,int aa,float shutter,bool seal){
 int n=W*W;
 vector<Scene> slots;
 for(int i=0;i<aa;i++)slots.emplace_back((f+shutter*(float(i+.5f)/aa-.5f))/30.f);
 vector<Pixel> data(n); vector<vector<V>> pyr(8);
 vector<int> ww(8);
 ww[0]=W;
 pyr[0].resize(n);
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<W;y++)for(int x=0;x<W;x++){
  V c;float b=0;
  for(int i=0;i<aa;i++){
   float dx=aa==1?.5f:(i+.5f)/aa,dy=aa==1?.5f:(float((i*(aa-1)+aa/2)%aa)+.5f)/aa;
   if(aa>=8){dx=((i*3)%aa+.5f)/aa;dy=((i*5+2)%aa+.5f)/aa;}
   if(aa==4){dx=(i%2?.75f:.25f)+.125f*(i>1?1:-1);dy=(i>1?.75f:.25f)+.125f*(i%2?-1:1);}
   Pixel p=slots[i].trace((x+dx)/W-.5f,(y+dy)/W-.5f);
   c+=p.c;b+=p.blur;
  }
  data[x+y*W]={c/aa,b/aa};
  pyr[0][x+y*W]=c/aa;
 }
 for(int i=1;i<8;i++){
  auto&p=pyr[i-1],&q=pyr[i];
  int U=ww[i-1],D=ww[i]=(U+1)/2;
  q.resize(D*D);
  #pragma omp parallel for
  for(int y=0;y<D;y++)for(int x=0;x<D;x++){
   int u=min(2*x,U-1),v=min(2*y,U-1);
   int j=min(u+1,U-1),k=min(v+1,U-1);
   q[x+y*D]=(p[u+v*U]+p[j+v*U]+p[u+k*U]+p[j+k*U])*.25f;
  }
 }
 vector<unsigned char> pixels(n*3);
 #pragma omp parallel for
 for(int i=0;i<n;i++){
  int x=i%W,y=i/W;
  float a=(x+.5f)/W,b=(y+.5f)/W;
  float ld=clamp(log2f(1.f+.58f*data[i].blur*W/1080.f),0.f,5.85f);
  int l=int(ld);V c=mix(read(pyr[l],a,b,ww[l]),read(pyr[l+1],a,b,ww[l+1]),ld-l);
  if(ld>1.4f){
    float radius=.19f*data[i].blur/1080.f;
    V extra;
    for(int j=0;j<6;j++){
     float r=a+radius*cosf(j*PI/3.f),s=b+radius*sinf(j*PI/3.f);
     extra+=mix(read(pyr[l-1],r,s,ww[l-1]),read(pyr[l],r,s,ww[l]),ld-l);
    }
    c=mix(c,extra*(1.f/6),smooth(1.4f,2.8f,ld)*.65f);
  }
  c+=read(pyr[5],a,b,ww[5])*(seal?.055f:.007f)+read(pyr[6],a,b,ww[6])*(seal?.06f:.008f);
  int j=3*i;
  float g=3.65f*(randf(i+199771*f)+randf(i+339458*f+4837)-1.f);
  pixels[j]=ton(c.x,g);pixels[j+1]=ton(c.y,g);pixels[j+2]=ton(c.z,g);
 }
 fwrite(pixels.data(),1,pixels.size(),stdout);fflush(stdout);
}
int main(int argc,char**argv){
 if(argc!=7 || atoi(argv[2])<=0 || atoi(argv[5])<=0 || atoi(argv[6])<=0)return 2;
 bool seal=argv[1][0]=='r';
 W=atoi(argv[2]);int s=atoi(argv[3]),e=atoi(argv[4]),step=atoi(argv[5]),aa=atoi(argv[6]);
 double t=omp_get_wtime();
 if(seal)raw(die,N*N,"die.raw");else loadDrums();
 for(int f=s;f<e;f+=step){
  float time=f/30.f;
  if(seal){Seal a(time);render(a,f,a.width<900 && aa>2 ? 2:aa,.31f,true);}
  else {Drums a(time);
   bool fast=(f>7&&f<32)||(f>43&&f<69)||(f>93&&f<113);
   render(a,f,fast?aa:min(aa,4),fast?.29f:.34f,false);
  }
  if(f%10==0||step>1)fprintf(stderr,"%d %.2fs\n",f,omp_get_wtime()-t);
 }
}
