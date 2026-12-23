#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
#include <cstdio>
using namespace std;
using U=unsigned char;
constexpr float PI=M_PI;
constexpr float tau=2*PI;
float fill(float a){return min(1.f,max(0.f,a));}
float mix(float a,float b,float f){return a+(b-a)*f;}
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
   // Each printed panel keeps a flat tint. The section always prints
   // in the same orange ink, with no specular or reflective components.
   float value=.0f;
   float light=fill(-.61f*m.nx-.62f*m.ny-.52f*m.nz);
   if(m.kind==3){ value=-1.f; }
   else if(m.kind==2){ value=.67f+.33f*light; }
   else{
     float a=tex(u,m.kind==0?v:1-v);
     float fade=fill(3.0f*f);
     fade=fade*fade*(3-2*fade);
     // Fold along the neutral axis of each W stroke. The unrolled
     // surface has four tint plates, alternating in the light.
     bool forward=(u<.27253521f || (u>.5f && u<.7274648f));
     float white=forward?.67f+.15f*light:.86f+.14f*light;
     float black=forward?.054f+.036f*light:.190f+.085f*light;
     if(m.kind==1){
       a=1-a;
       white=forward?.37f+.20f*light:.58f+.21f*light;
       black=.020f+.04f*light;
     }
     value=mix(a,mix(black,white,a),fade);
     if(v>1-t/1680.f)value=-1;
   }
   buffer[k]=value;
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
 void finish(int onPaper){
   for(int j=0;j<n;j++)for(int i=0;i<n;i++){
    int k=j*n+i;
    float s=buffer[k];
    // Paper mode 2 uses a solid black section, including the closing fold.
    if(onPaper==2 && s<0) s=1;
    bool ember=s<0;
    if(onPaper&&!ember) s=1.f-s;
    out[4*k]=ember?42:15+(239-15)*s;
    out[4*k+1]=ember?96:17+(245-17)*s;
    out[4*k+2]=ember?255:16+(246-16)*s;
    out[4*k+3]=255;
   }
 }
};
extern "C" void project(U*out,int n,F*pts,int cnt,int idx,U*texture,int w,int h,float pitch,float yaw,float roll,float width,float dist,float f,float t,float H,int onPaper){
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
 r.finish(onPaper);
}
