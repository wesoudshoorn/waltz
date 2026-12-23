#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <algorithm>
#include <vector>
using namespace std;
using byte8=unsigned char;
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float sq(float x){return x*x;}
inline float ramp(float x){return 1-sq(sq(1-sat(x)));}
inline float smooth(float x){x=sat(x);return sq(x)*(3-2*x);}
inline float mix(float a,float b,float x){return a+x*(b-a);}
inline float lobe(float x){return 1/sq(1+x*x);}
inline float edge(float x){return x/(1+abs(x));}
struct V{
 float z,gx,gy,v;
 inline V operator+(V b)const{return {z+b.z,gx+b.gx,gy+b.gy,v+b.v};}
 inline V operator*(float a)const{return {z*a,gx*a,gy*a,v*a};}
};
V metal[3072*3072];
byte8 base[2048*1153*3];
inline V mat(float x,float y){
 x=clamp((x-298)*8-.5f,0.f,3070.9f);y=clamp((y-298)*8-.5f,0.f,3070.9f);
 int i=x,j=y;float a=x-i,b=y-j;
 const V* p=metal+j*3072+i;
 return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[3072]*(1-a)+p[3073]*a)*b;
}
inline float source(float x,float y,int c){
 x-=.5f;y-=.5f;
 int i=x,j=y;float a=x-i,b=y-j;
 const byte8* p=base+3*(j*2048+i)+c;
 return mix(mix(p[0],p[3],a),mix(p[6144],p[6147],a),b);
}
unsigned hash2(unsigned x){
 x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;
}
int W,H,N;
vector<float> acc,buffer,sum,tmp,blur;
vector<byte8> rgb;
void box(int r){
 #pragma omp parallel for
 for(int j=0;j<H;++j){
  float s=0,*src=buffer.data()+j*W,*d=tmp.data()+j*W;
  for(int x=-r;x<=r;x++)s+=src[max(0,x)];
  for(int x=0;x<W;++x){d[x]=s/(r+r+1);s+=src[min(x+r+1,W-1)]-src[max(0,x-r)];}
 }
 #pragma omp parallel for
 for(int x=0;x<W;x+=64){
  float s[64]={};int n=min(W-x,64);
  for(int y=-r;y<=r;y++)for(int i=0;i<n;++i)s[i]+=tmp[max(0,y)*W+x+i];
  for(int y=0;y<H;++y){
   auto a=&tmp[min(H-1,y+r+1)*W+x],b=&tmp[max(0,y-r)*W+x];
   for(int i=0;i<n;++i){buffer[y*W+x+i]=s[i]/(r+r+1);s[i]+=a[i]-b[i];}
  }
 }
}
struct Camera{
 float x,y,mag,ang,tilt,light,focus,slope,phase,direction;
};
Camera pose(float t,float scene){
 if(scene==0){
  float a=t/.75f;
  return {430+11*a,560-33*a,23-2*a,-.68f+.15f*a,.65f,-.21f+.51f*a,-.13f+.18f*a,-.64f,a,1};
 }
 if(scene==1){
  float a=(t-.7666667f)/.7333333f;
  return {479+38*a,417+6*a,24+4*a,-.36f-.12f*a,.58f,.26f-.38f*a,.15f-.26f*a,.38f,a,-1};
 }
 if(scene==2){
  float a=(t-1.5f)*2;
  return {458+41*a,496-11*a,18-4*a,.27f-.16f*a,.49f,-.38f+.52f*a,.12f-.13f*a,-.15f,a,1};
 }
 float a=(t-2)*2;
 float q=smooth(a/.95f);
 return {491+(1-q)*8,490-5*(1-q),3.4f*expf(1.415f*(1-q)),.11f*(1-q),.49f*(1-q),.14f-.12f*a,-.01f,-.15f,a,1};
}
void frame(int frame,int samples){
 float t=float(frame)/30;
 int scene=frame<23?0:frame<45?1:frame<60?2:3;
 float fade=smooth((t-2.05f)/.39f);
 fill(buffer.begin(),buffer.end(),0.f);
 for(int sm=0;sm<samples&&fade<1.f;sm++){
  Camera a=pose(t+((sm+.5f)/samples-.5f)*.52f/30,scene);
  float ca=cosf(a.ang),sa=sinf(a.ang);
  float opening=scene==0?.27f+.77f*ramp(a.phase*2.7f):1;
  float lightdir=scene==2?.35f:a.direction;
  #pragma omp parallel for
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   float u=(i+.5f)/W-.5f,v=(j+.5f-H/2)/W;
   float p=(u*ca+v*sa)*1920/a.mag;
   float q=(-u*sa+v*ca)*1920/a.mag;
   float tilt=a.tilt;
   float X=a.x+p/(1+tilt*v),Y=a.y+q*(1+tilt*.62f)/(1+tilt*v);
   V m=mat(X,Y);
   float depth=m.z*.78f*tilt;
   m=mat(X-depth*sa,Y-depth*ca);
   float x=(u+v*(scene==1?-.6f:.4f))-a.light;
   float irradiance=lobe(x*4.6f)*.93f+lobe(x*1.7f)*.18f+.017f;
   float key=lightdir*m.gx+.68f*m.gy;
   float rim=lobe((key-.79f+x*.68f)*3.7f);
   float broad=lobe((key-.42f+x*.56f)*1.95f);
   float dark=sat((m.v-.25f)*1.6f);
   float ambient=.016f+.048f*dark;
   float shade=sat(.75f+.31f*m.z);
   float gloss=.20f+.8f*shade;
   float spot=(rim*2.4f+broad*.49f)*(.38f+.78f*dark)*gloss;
   float luminance=(ambient+spot+.07f*sat(key))*irradiance*opening;
   luminance+=.13f*dark*shade*lobe((x+.27f)*7);
   luminance*=1.17f-1.74f*(u*u+v*v);
   float dof=abs(v-a.focus-u*a.slope-.012f*m.z);
   float radius=.08f+23*powf(max(0.f,dof-.026f),1.15f)+126*sq(max(0.f,dof-.026f));
   int idx=i+j*W;
   blur[idx]=radius;
   buffer[idx]+=luminance/samples;
  }
 }
 // Build an HDR diffusion pyramid and blend near the focus plane.
 sum=buffer;float last=0;
 for(float radius:{1.f,4.f,11.f,27.f,57.f}){
  if(fade>=1)break;
  int k=max(1,int(roundf(radius*(W/1920.f))));
  box(k);box(k);
  #pragma omp parallel for
  for(int i=0;i<N;i++)sum[i]=mix(sum[i],buffer[i],smooth((blur[i]-last)/(radius-last)));
  last=radius;
 }
 #pragma omp parallel for
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  float u=(i+.5f)/W-.5f,v=(j+.5f-H/2)/W;
  int idx=i+j*W;
  float b=1.3f*sum[idx]+.076f*buffer[idx];
  b=1.1f*b/(b+.49f);
  unsigned h=hash2(idx+(frame+2026)*93265);
  float noise=((h&255)+int((h>>8)&255)-255.f)*.024f;
  Camera a=pose(t,scene);
  for(int c=0;c<3;c++){
   float lit=3+b*(c==2?242:252)+noise;
   if(fade>0){
    float p=(u*cosf(a.ang)+v*sinf(a.ang))*1920/a.mag;
    float q=(-u*sinf(a.ang)+v*cosf(a.ang))*1920/a.mag;
    float X=a.x+p/(1+a.tilt*v),Y=a.y+q*(1+a.tilt*.62f)/(1+a.tilt*v);
    lit=mix(lit,source(X,Y,c)+noise*.55f,fade);
   }
   rgb[idx*3+c]=byte8(clamp(lit+.5f,0.f,255.f));
  }
 }
 fwrite(rgb.data(),1,N*3,stdout);
}
int main(int argc,char**argv){
 W=atoi(argv[1]);H=W*9/16;N=W*H;
 FILE*f=fopen("surface.raw","rb");if(!f||fread(metal,1,sizeof metal,f)!=sizeof metal)return 2;fclose(f);
 f=fopen("plate.rgb","rb");if(!f||fread(base,1,sizeof base,f)!=sizeof base)return 2;fclose(f);
 buffer.resize(N);tmp.resize(N);sum.resize(N);blur.resize(N);rgb.resize(3*N);
 for(int i=atoi(argv[2]);i<atoi(argv[3]);i+=atoi(argv[4]))frame(i,atoi(argv[5]));
}
