// Thin ink over uncoated paper. Texture produced in print coordinates, not in
// the earlier cut's motion graphics. Offset cyan/red edges and uninked fibres.
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
static inline uint32_t scramble(uint32_t u){
 u^=u>>16;u*=0x7feb352du;u^=u>>15;u*=0x846ca68bu;u^=u>>16;return u;
}
static inline float noise(int x,int y){
 return float(scramble(uint32_t(x)*1299821+uint32_t(y)*47901)>>16)/32768.0f-1.f;
}
static inline float fb(float x,float y){
 int i=int(x+920)-920,j=int(y+920)-920;float a=x-i,b=y-j;
 return (1-b)*(noise(i,j)*(1-a)+noise(i+1,j)*a)+b*(noise(i,j+1)*(1-a)+noise(i+1,j+1)*a);
}
extern "C" void print_ink(uint8_t *img,int width,int fid){
 static vector<float> alpha,grain;
 float s=1080.f/width;
 if(grain.size()!=width*width){
  grain.resize(width*width);alpha.resize(width*width);
  for(int y=0;y<width;y++)for(int x=0;x<width;x++){
   float u=x*s,v=y*s;
   float z=fb(u*.13f,v*.17f)*.8f+fb(.046f*u,.077f*v)*.5f+fb(.019f*u,.024f*v)*.4f;
   float n=noise(x,y)*.42+fb(u*.395,v*.42)*.38+fb(u*.93,v*.88)*.31;
   float p=n+.26f*z+.18f*fb(u*.045f,v*.92f);
   int j=x+width*y;
   grain[j]=p*19.f+.085f*(u/1080.f+.3f*(v/1080.f)-.65f)*100.f;
   float halftone=0.5*(sin((.998*u+.496*v)*1.49f)+sin((.998*v-.496*u)*1.49f));
   float scuff=clamp(6.50f*(p+.24f*halftone-.875f),0.f,.48f);
   alpha[j]=scuff+max(halftone-.72f,0.f)*.18f;
  }
 }
 vector<unsigned char> row;
 for(int y=0;y<width;y++){
  int base=y*width;
  uint8_t* line=img+4*base;
  row.assign(line,line+width*4);
  for(int x=0;x<width;x++){
   int i=base+x;
   const int left=max(0,x-2),right=min(width-1,x+1);
   float n=grain[i]+2.5f*noise(x,y+fid*24266);
   for(int c=0;c<3;c++){
    float value=row[x*4+c];
    float other=row[(c==0?left:c==1?x:right)*4+c];
    float misregister=value+.42f*(other-value);
    line[4*x+c]=uint8_t(clamp(misregister+n+alpha[i]*(250.f-misregister),0.f,255.f));
   }
  }
 }
}
