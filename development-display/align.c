// Monotone circular matching of the actual cutter corners. Costs use shape,
// incoming and outgoing vector directions and local turning angles.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { double x,y,u,v; } V;
static void describe(double *q,V *p,int n){
 double l=1e9,t=l,r=-l,b=-l;
 for(int i=0;i<n;i++){
  double x=q[i*6+2],y=q[i*6+3],dx=q[((i+1)%n)*6+2]-x,dy=q[((i+1)%n)*6+3]-y,d=fmax(.00001,hypot(dx,dy));
  p[i]=(V){x,y,dx/d,dy/d};l=fmin(l,x);r=fmax(r,x);t=fmin(t,y);b=fmax(b,y);
 }
 for(int i=0;i<n;i++){p[i].x=(p[i].x-l)/fmax(1,r-l);p[i].y=(p[i].y-t)/fmax(1,b-t);}
}
static double sq(double a){return a*a;}
void warp(double *a,int m,double *b,int n,int *output,double tangent){
 V p[m],q[n];describe(a,p,m);describe(b,q,n);
 double cost[m][n],prev[n+1],next[n+1],best=1e50;
 unsigned char trace[m][n];
 for(int i=0;i<m;i++)for(int j=0;j<n;j++){
  V u=p[i],v=q[j],s=p[(i+m-1)%m],t=q[(j+n-1)%n];
  cost[i][j]=sq(u.x-v.x)+sq(u.y-v.y)+tangent*(sq(u.u-v.u)+sq(u.v-v.v)+sq(s.u-t.u)+sq(s.v-t.v));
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
