#include <algorithm>
#include <cstdint>
#include <vector>
// Two transposed box passes give the optical falloff of a small aperture.
using D=unsigned char;
void pass(const D*a,D*b,int n,int r){
 float f=1.f/(r*2+1); int sum[4];
 for(int j=0;j<n;j++){
  const D*p=a+j*n*4;
  for(int ch=0;ch<4;ch++)sum[ch]=p[ch]*r;
  for(int k=0;k<=r;k++)for(int ch=0;ch<4;ch++)sum[ch]+=p[k*4+ch];
  for(int i=0;i<n;i++){
   D*q=b+4*(n*i+j);
   int k=4*std::max(i-r,0),l=4*std::min(i+r+1,n-1);
   for(int ch=0;ch<4;ch++){
     q[ch]=int(sum[ch]*f+.5f);
     sum[ch]+=int(p[l+ch])-int(p[k+ch]);
   }
  }
 }
}
extern "C" void soften(D*p,int n,int r){
 static std::vector<D> temp;
 temp.resize(n*n*4);
 pass(p,temp.data(),n,r);pass(temp.data(),p,n,r);
 pass(p,temp.data(),n,r);pass(temp.data(),p,n,r);
}
