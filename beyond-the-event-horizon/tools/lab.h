#pragma once
#include "film.h"
namespace Lab {
static constexpr int A=W/8,B=H/8;
static C x[A*B],y[A*B],z[A*B];
void boxblur(C*p,C*q,int R){
 for(int j=0;j<B;j++){
  C sum;for(int k=-R;k<R;k++)sum+=p[j*A+max(k,0)];
  for(int i=0;i<A;i++){sum+=p[j*A+min(A-1,i+R)];q[j*A+i]=sum*(1.f/(2*R+1));sum=sum-p[j*A+max(i-R,0)];}
 }
 for(int i=0;i<A;i++){
  C sum;for(int k=-R;k<R;k++)sum+=q[max(k,0)*A+i];
  for(int j=0;j<B;j++){sum+=q[min(B-1,j+R)*A+i];p[j*A+i]=sum*(1.f/(2*R+1));sum=sum-q[max(0,j-R)*A+i];}
 }
}
static float gammaT[8192];
void grade(float fade=1.,float exposure=1.f,float flashes=0.f){
 for(int i=0;i<8192;i++){float f=i*.125f;gammaT[i]=f<193?f:193+62*(1-expf(-(f-193)/62));}
 #pragma omp parallel for
 for(int j=0;j<B;j++)for(int i=0;i<A;i++){
  C q;for(int h=0;h<8;h+=2)for(int w=0;w<8;w+=2){
   C v=frame[(j*8+h)*W+i*8+w];q+=v*sm(80,240,v.g*.64f+v.r*.36f);
  }
  x[j*A+i]=q*(1.f/16);
 }
 boxblur(x,y,1);boxblur(x,y,2);memcpy(z,x,sizeof x);boxblur(z,y,7);boxblur(z,y,12);
 for(int i=0;i<A*B;i++)x[i]=x[i]*.19f+z[i]*.41f;
 #pragma omp parallel for
 for(int j=0;j<H;j++){
  int v=clamp((j-4)/8,0,B-2);float b=sat((j-4)*.125f-v);
  float vy=sq((j-530.f)/630);
  for(int i=0;i<W;i++){
   int u=clamp((i-4)/8,0,A-2);float a=sat((i-4)*.125f-u);C*q=x+v*A+u;
   C glow=mix(mix(q[0],q[1],a),mix(q[A],q[A+1],a),b);
   C src=frame[j*W+i];float vig=exposure*max(.415f,1.f-.174f*(sq((i-960.f)/970)+vy));
   C c=(src+glow)*vig;
   float d=flashes+((i*17+j*43+(i*j*113))%59)/59.f;
   auto map=[&](float p){return (byte8)min(255.f,fade*(gammaT[clamp(int(8*p),0,8191)]+d));};
   out[j*W+i]={map(c.r*1.008f),map(c.g),map(c.b*1.03f)};
  }
 }
}
}
