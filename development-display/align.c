// Monotone circular matching of the actual cutter corners. Costs use shape,
// incoming and outgoing vector directions and local turning angles.
//
// The same source must build the same font on every machine, so nothing here
// may depend on the processor or the compiler. It used to. On symmetric bowls
// (B, P, R, 8) two pairings cost almost exactly the same, and which one won
// came down to the last bit of a double. Two things moved that bit:
//   - a*b+c. Clang on Apple Silicon fuses it into one rounding (FMA); Intel
//     builds round twice. Same expression, different last bit.
//   - hypot. C libraries do not all round it the same way.
// Five machines built four different fonts from one commit, up to 2.4 units
// apart, in up to eleven glyphs.
//
// Now every operation is one whose result IEEE 754 fixes exactly: add,
// subtract, multiply, divide, sqrt. Each product goes through mul(), which
// stores it before anything is added, so no compiler can fuse it, whatever
// its flags. sqrt of the summed squares replaces hypot. Near-ties are still
// settled by rounding, but by rounding that is the same everywhere. exact()
// lets the build refuse to run on a machine where that is not true.
//
// Whole-number costs with ties broken by point index were tried and dropped.
// Exact ties are common in symmetric glyphs, and settling them by index moved
// 26 glyphs that every machine had agreed on, the zero by 8 units.
//
// With the arithmetic fixed, the order of preference decides, and it is a
// property of the outlines, not of the machine:
//   1. the anchor is the corner with the sharpest turn; the lowest index wins;
//   2. start points on the other outline are tried cheapest first, lowest
//      index first, and a later one must be strictly cheaper to win;
//   3. at each step, pairing both corners beats holding the second outline's
//      corner, which beats holding the first outline's corner.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { double x,y,u,v; } V;
#pragma STDC FP_CONTRACT OFF
static double mul(double a,double b){volatile double p=a*b;return p;}
static double sq(double a){return mul(a,a);}
// 1 when a stored product is rounded to a double and sqrt is exact.
// (1+2^-27)^2 is 1+2^-26 once rounded; fused or wider arithmetic would keep
// the 2^-54 that rounding drops.
int exact(void){volatile double a=1+0x1p-27,c=-(1+0x1p-26);return mul(a,a)+c==0&&sqrt(sq(3)+sq(4))==5;}
static void describe(double *q,V *p,int n){
 double l=1e9,t=l,r=-l,b=-l;
 for(int i=0;i<n;i++){
  double x=q[i*6+2],y=q[i*6+3],dx=q[((i+1)%n)*6+2]-x,dy=q[((i+1)%n)*6+3]-y,d=fmax(.00001,sqrt(sq(dx)+sq(dy)));
  p[i]=(V){x,y,dx/d,dy/d};l=fmin(l,x);r=fmax(r,x);t=fmin(t,y);b=fmax(b,y);
 }
 for(int i=0;i<n;i++){p[i].x=(p[i].x-l)/fmax(1,r-l);p[i].y=(p[i].y-t)/fmax(1,b-t);}
}
void warp(double *a,int m,double *b,int n,int *output,double tangent){
 V p[m],q[n];describe(a,p,m);describe(b,q,n);
 double cost[m][n],prev[n+1],next[n+1],best=1e50;
 unsigned char trace[m][n];
 for(int i=0;i<m;i++)for(int j=0;j<n;j++){
  V u=p[i],v=q[j],s=p[(i+m-1)%m],t=q[(j+n-1)%n];
  cost[i][j]=sq(u.x-v.x)+sq(u.y-v.y)+mul(tangent,sq(u.u-v.u)+sq(u.v-v.v)+sq(s.u-t.u)+sq(s.v-t.v));
 }
 // Anchor at a corner with maximum absolute turn to minimise ambiguity.
 int start=0;double strength=0;
 for(int i=0;i<m;i++){V u=p[i],s=p[(i+m-1)%m];double v=sq(u.u-s.u)+sq(u.v-s.v);if(v>strength){strength=v;start=i;}}
 int candidate[6],count=0;
 for(int j=0;j<n;j++){
  int k=count;while(k>0&&cost[start][j]<cost[start][candidate[k-1]])k--;
  if(k<6){if(count<6)count++;for(int i=count-1;i>k;i--)candidate[i]=candidate[i-1];candidate[k]=j;}
 }
 for(int k=0;k<count;k++){
  int shift=candidate[k];if(cost[start][shift]>=best)continue;
  prev[0]=0;for(int j=1;j<=n;j++)prev[j]=1e50;
  for(int i=0;i<m;i++){
   int pi=(i+start)%m; next[0]=1e50;
   for(int j=0;j<n;j++){
    double d=prev[j],y=prev[j+1]+.008,x=next[j]+.008;
    unsigned char op=0;if(d>y){op=1;d=y;}if(d>x){op=2;d=x;}
    trace[i][j]=op; next[j+1]=d+cost[pi][(j+shift)%n];
   }
   memcpy(prev,next,sizeof(prev));
  }
  if(prev[n]<best){
   best=prev[n];int i=m-1,j=n-1,len=0;
   while(i>=0&&j>=0){
    output[1+2*len]=(start+i)%m;output[2+2*len]=(shift+j)%n;len++;
    int op=trace[i][j];if(op!=2)i--;if(op!=1)j--;
   }
   output[0]=len;
  }
 }
}
