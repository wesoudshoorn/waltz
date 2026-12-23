#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
#include <cstdio>
using namespace std;
using U=unsigned char;
constexpr float PI=M_PI;
constexpr float tau=2*PI;
float square(float x) {return x*x;}
float exp2n(float x) {x=std::max(0.f,1-x/256);x*=x;x*=x;x*=x;x*=x;x*=x;x*=x;x*=x;return x*x;}
float plate(float d, float w) {return exp2n(square(d/w));}
float fill(float a){return min(1.f,max(0.f,a));}
float mix(float a,float b,float f){return a+(b-a)*f;}
float hashXY(int i,int j){
 unsigned x=unsigned(i)*49711u+unsigned(j)*1553u;x*=32359367;x^=x>>16;x*=0x85ebca6bu;
 x^=x>>16;return float((x>>8)&0xffff)/65535-.5f;
}
struct F{float x,y,z;};
struct Vertex{float x,y,z,u,v;};
struct Projection{
 float s1,c1,s2,c2,s3,c3,d,width,n;
 F rot(float x,float y,float z){
   float a=y*c1+z*s1,b=z*c1-y*s1,h=x*c2+b*s2;
   return {c3*h-s3*a,s3*h+c3*a,c2*b-s2*x};
 }
 Vertex vertex(float x,float y,float z,float u,float v){
  auto p=rot(x,y,z);
  float q=d/(d+p.z);
  return {n*(.5f+p.x*q/width),n*(.5f+p.y*q/width),q,u*q,v*q};
 }
};
struct Material{float nx,ny,nz,ao; int kind;};
struct Render{
 int n,w,h;
 U*out,*texture;
 vector<float> depth,buffer;
 float t,f;
 float tex(float x,float y){
   x=min(float(w)-1.14f,max(.02f,x*w));
   y=min(float(h)-1.14f,max(.02f,y*h));
   int a=x,b=y;
   float u=x-a,v=y-b;
   const U*p=texture+(a+b*w);
   return mix(mix(p[0],p[1],u),mix(p[w],p[w+1],u),v)/255.f;
 }
 void pixel(int i,int j,float q,float hu,float hv,const Material&m){
   int k=i+n*j;
   if(q<depth[k])return;
   depth[k]=q;
   float u=hu/q,v=hv/q;
   float x=(i+.5f)/n-.5f;
   float y=(j+.5f)/n-.5f;
   float phase=t*(tau/4.4f);
   float beam=.52f*sinf(phase)+.31f*cosf(phase*2);
   // Rectangular lamps reflected against black flags.
   float a=x+.68f*y-1.8f*m.nx-.93f*m.ny+beam;
   float edgeAngle=.41f*sinf(phase+.3f)+.85f;
   float disc=(x*edgeAngle+y-.08f*cosf(phase)+.73f*sinf(phase*1.0f+.6f)-.66f*m.nx-.24f*m.ny);
   float b=y-.22f*x-2.f*m.ny+1.1f*m.nx+.45f*cosf(phase);
   float foil=84+67*abs(m.nz)+51*m.nx-23*m.ny;
   foil+=23*fill(-m.nx)*abs(m.nz);
   foil+=63*plate(disc,.09f)+24*plate(disc-.25f,.028f);
   foil-=48*plate(disc-.105f,.088f);
   foil+=34*plate(a+.62f,.06f);
   foil+=plate(a,.39f)*88+plate(a-.39f,.036f)*51-64*plate(a+.51f,.28f);
   foil+=54*plate(b+.24f,.14f)+57*plate(b+.34f,.028f)-45*plate(b-.48f,.13f);
   foil+=22*plate(a-.63f,.12f);
   float grain=hashXY(int(floor(u*490)),int(floor(v*4750)));
   float line=hashXY(int(floor(u*11)),int(floor(v*3980)));
   float scratch=grain*13+line*13;
   scratch+=4*hashXY(int(floor(u*2)),int(floor(v*671)))+3*hashXY(int(floor(u*8)),int(floor(v*1445)));
   float s;
   if(m.kind==0||m.kind==1){
     float yy=m.kind==0?v:1-v;
     float logo=tex(u,yy);
     float stamp=0;
     if(logo>.92){
       stamp=tex(u+.00125f,yy+.00195f)-tex(u-.00125f,yy-.00195f);
     }
     float ink=21+8*m.nx-7*m.ny;
     ink+=5*plate(a,.44f)+10*plate(b+.24f,.17f)+7*plate(disc,.09f);
     ink+=10*plate(a+.21f,.032f);
     ink+=13*powf(fill(1-abs(m.nz)),2);
     float edge=min(v,1.0f-v);
     float rim=1-fill((edge-.0009f)*270);
     s=mix(ink+scratch*.30f,foil+scratch+stamp*50,logo)+rim*63;
     float groove=min(abs(u-.2725f),abs(u-.7275f));
     float shade=f*(plate(groove,.035f)+.4f*plate(groove,.12f));
     float middle=f*plate(u-.5f,.11f);
     s*=1-.47f*(m.kind==0?shade:middle);
   }else{
     s=foil+scratch;
     if(m.kind==3){
      float z=1.75f*x-.48f*y+.74f*sinf(phase+.47f);
      // Black flags on the leading edge of a polished cut.
      float face=184+57*plate(z,.12f)-103*plate(z-.24f,.196f)+45*plate(z-.56f,.2f);
      face+=63*plate(a+.3f,.24f)-63*plate(a-.05f,.16f);
      s=mix(s,face+scratch*.89f,.78f);
     }
   }
   buffer[k]=s*m.ao;
 }
 void triangle(Vertex a,Vertex b,Vertex c,Material m){
   float det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
   if(abs(det)<1e-5f)return;
   int i0=max(0,(int)floor(min({a.x,b.x,c.x})));
   int i1=min(n,(int)ceil(max({a.x,b.x,c.x})));
   int j0=max(0,(int)floor(min({a.y,b.y,c.y})));
   int j1=min(n,(int)ceil(max({a.y,b.y,c.y})));
   for(int j=j0;j<j1;j++)for(int i=i0;i<i1;i++){
     float x=i+.5f-a.x,y=j+.5f-a.y;
     float k=(x*(c.y-a.y)-y*(c.x-a.x))/det;
     float l=(y*(b.x-a.x)-x*(b.y-a.y))/det;
     if(k<-.000005f||l<-.000005f||k+l>1.000005f)continue;
     float p=1-k-l;
     pixel(i,j,p*a.z+k*b.z+l*c.z,p*a.u+k*b.u+l*c.u,p*a.v+k*b.v+l*c.v,m);
   }
 }
 void plane(const vector<Vertex>&chain,Material m){
   vector<Vertex> intersections;int cnt=chain.size();
   for(int j=0;j<n;j++){
    intersections.clear();
    for(int k=0;k<cnt;k++){
     auto a=chain[k],b=chain[(k+1)%cnt];
     if((a.y>j+.5f)==(b.y>j+.5f))continue;
     float q=(j+.5f-a.y)/(b.y-a.y);
     intersections.push_back({mix(a.x,b.x,q),float(j),mix(a.z,b.z,q),mix(a.u,b.u,q),mix(a.v,b.v,q)});
    }
    sort(intersections.begin(),intersections.end(),[](auto a,auto b){return a.x<b.x;});
    for(int k=1;k<(int)intersections.size();k+=2){
     auto a=intersections[k-1],b=intersections[k];
     int l=max(0,int(ceil(a.x-.5f))),r=min(n,int(ceil(b.x-.5f)));
     for(int i=l;i<r;i++){
      float f=(i+.5f-a.x)/(b.x-a.x);
      pixel(i,j,mix(a.z,b.z,f),mix(a.u,b.u,f),mix(a.v,b.v,f),m);
     }
    }
   }
 }
 void finish(){
   for(int j=0;j<n;j++)for(int i=0;i<n;i++){
    int k=j*n+i;
    float s=buffer[k];
    if(depth[k]>0){
     if(i&&j&&(depth[k-1]==0||depth[k-n]==0))s+=83;
     if(i>2&&j>2&&(depth[k-2]==0||depth[k-2*n]==0))s+=41;
     if(i<n-1&&j<n-1&&(depth[k+1]==0||depth[k+n]==0))s+=33;
     else if(i<n-3&&j<n-3&&(depth[k+2]==0||depth[k+2*n]==0))s*=.53f;
    }else{
     float x=(i+.5f)/n-.5f,y=(j+.5f)/n-.5f;
     s=5+9*(1-x*x-y*y);
    }
    out[4*k]=min(255.f,max(0.f,s*1.02f+1));
    out[4*k+1]=min(255.f,max(0.f,s*1.005f));
    out[4*k+2]=min(255.f,max(0.f,s));
    out[4*k+3]=255;
   }
 }
};
extern "C" void project(U*out,int n,F*pts,int cnt,int idx,U*texture,int w,int h,float pitch,float yaw,float roll,float width,float dist,float f,float t,float H){
 Projection P{sinf(pitch),cosf(pitch),sinf(yaw),cosf(yaw),sinf(roll),cosf(roll),dist,width,float(n)};
 Render r{n,w,h,out,texture,vector<float>(n*n,0),vector<float>(n*n,0),t,f};
 vector<Vertex> up,lo,end;
 for(int k=0;k<cnt;k++){
  auto a=pts[k];
  up.push_back(P.vertex(a.x,-H/2,a.y,a.z,0));
  lo.push_back(P.vertex(a.x,H/2,a.y,a.z,1));
  end.push_back(P.vertex(a.x,H/2,a.y,.5f+a.x/1800,.5f+a.y/1000));
 }
 for(int k=0;k<cnt;k++){
  int j=(k+1)%cnt;
  auto a=pts[k],b=pts[j];
  float dx=b.x-a.x,dz=b.y-a.y;
  float len=sqrtf(dx*dx+dz*dz);if(len<1.e-5)continue;
  float nx=dz/len,nz=-dx/len;
  auto N=P.rot(nx,0,nz);
  if(N.z*dist+nx*a.x+nz*a.y>=0)continue;
  int kind=(k==idx-1||k==cnt-1)?2:(k>=idx?1:0);
  Material m{N.x,N.y,N.z,1.f,kind};
  r.triangle(up[k],lo[k],up[j],m);r.triangle(lo[k],lo[j],up[j],m);
 }
 auto N=P.rot(0,1,0);
 if(N.z*dist+H/2<0)r.plane(end,Material{N.x,N.y,N.z,1.00f,3});
 r.finish();
}
