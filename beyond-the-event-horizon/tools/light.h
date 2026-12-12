#pragma once
#include "foreground.h"
// Light comes from three populations: foreground ice, sparse 3-D links,
// and linked oscillators; their colors recur in the final pullout.
namespace Film{
struct Noise{
 unsigned k;
 float rand(){k^=k<<13;k^=k>>17;k^=k<<5;return (k>>8)*(1.f/16777216.f);}
 float bi(){return 2*rand()-1;}
 float soft(){return .5f*(bi()+bi()+bi()+bi());}
};
void march(V a,V b,float s,C c){V q=mix(a,b,s);put(q.x,q.y,c);}
void edge(V a,V b,C c){line(a.x,a.y,b.x,b.y,c);}
void circle(float x,float y,float r,C c,float a=0,float b=TAU,float k=1,float tilt=0){
 int n=std::max(10,int(r*(b-a)*.24f));float ca=cosf(tilt),sa=sinf(tilt);
 auto pos=[&](float t){return V{x+r*(cosf(t)*ca-k*sinf(t)*sa),y+r*(k*sinf(t)*ca+cosf(t)*sa),0};};
 V prev=pos(a);
 for(int j=1;j<=n;j++){V v=pos(mix(a,b,float(j)/n));edge(prev,v,c);prev=v;}
}
void drift(float t,float a,float r=0){
 if(a<.001f)return;
 Noise e{11791};
 float cs=cosf(r),ss=sinf(r);
 for(int i=0;i<4200;i++){
  float x=e.bi()*1630,y=e.bi()*920,d=fract(e.rand()-t*.045f)+.07f;
  float x1=960+(x*cs+y*ss)/d,y1=540+(y*cs-x*ss)/d;
  if((x1 < -48)||(x1>1967)||(y1 < -48)||(y1>1127))continue;
  C c=(i%18==0?amber:cyan)*(a*(.26f+.18f*sinf(1.65f*t+x*.081f))*sm(1.07,.68,d)*sm(.08,.26,d));
  float s=.14f/d+.22f;if(d<.48f&&i%6==0){s=.9f/d;c=c*.21f;}
  orb(x1,y1,s,c*2.4f);
 }
}
void astra(float x,float y,float t,float r,float a){
 if(a<=0)return;
 float w=sm(58.63,59.34,t)*sm(62,61.38,t);
 float p=.5f+.46f*sinf(t*13)+.04f*cosf(t*28);
 float amp=(1+w*.82f)*a;
 C tint=C{119,199,255};
 orb(x,y,r*.64f,tint*(.16f*amp));orb(x,y,r*.27f,tint*(.27f*amp));
 flare(x,y,r*.033f,tint*((.33f+.19f*p)*amp));
 for(int k=0;k<19;k++){
  float f=float(k)/18.f;V v;
  for(int i=0;i<=500;i++){
   float q=i*TAU/500;
   float d=r*(.59f+.031f*sinf(7*q+f*4+t)+.135f*cosf(2*q+f*5-1.37f*t)+.15f*f+.09f*w*p*sinf(q*4-t*6-f));
   V u{x+d*cosf(q),y+d*sinf(q),0};
   if(i)edge(v,u,tint*(amp*(.25f+.085f*cosf(4*q-f*6+t))));
   v=u;
  }
 }
 for(int k=0;k<3;k++){
  float q=t*(k%2==0?-.37f:.29f)+k*TAU/3;
  circle(x,y,r*(1+.026f*k),tint*(a*.8f),q,q+1.94f);
 }
 for(int k=0;k<132;k++){
  float q=t*.023f+k*TAU/132,s=k%11==0?.08f:.024f;
  V v{cosf(q),sinf(q),0};edge(V{x,y,0}+v*(1.17f*r),V{x,y,0}+v*((1.17f+s)*r),tint*(a*.63f));
 }
}
inline float wave(float x){
 const float h=86*gauss((x+242)/29)+14*gauss((x+81)/6)+67*gauss((x-10)/21)+173*gauss((x+174)/10)+93*gauss((x-129)/13)+125*gauss((x-264)/32);
 return h*(.87f+.13f*cosf(.094f*x)+.09f*cosf(.295f*x+.6f))+18*gauss((x-101)/200);
}
void pulses(float t){
 float u=(t-78.22f)/13.38f;
 Lens s{0,0,0,0,0,1810+106*u,1953-125*u,1.17f-.24f*u,.7f,.362f};
 Space::draw(s,t);drift(t,.51f,-.03f*t);
 float forward=sm(84.93f,88.03f,t);
 float join=sm(87.05f,89.15f,t);
 float exit=sm(90.81f,91.68f,t);
 float align=1-join;
 float scale=.89f+.24f*u+.87f*exit;
 float angle=-.085f+.092f*u;
 auto pos=[&](float x,float y,float z=0){
  V p=V{x,y,z}.rz(angle).rx(.1f+.012f*exit).ry(.23f-.38f*u);
  return V{960,532,0}+p*(scale*3200.f/(3200-p.z));
 };
 for(int j=-36;j<=36;j++){
  float x=j*21;C c=cyan*((j%6==0?.122f:.043f)*sm(38,25,float(abs(j))));
  auto q=pos(x,-301);auto w=pos(x,301);edge(q,w,c);
  edge(w,pos(x,301+(j%6?5:18)),c*5.4f);
 }
 for(int j=-10;j<=10;j++)edge(pos(-810,j*30),pos(810,j*30),cyan*(j%5?.047f:.144f));
 float cursor=-598+1200*fract(.073f*(t-78.24f));
 float rise=sm(78.22f,79.18f,t);
 for(int m=1;m>=0;m--){
  float y=(m?167:-141)*align;
  float offset=(m?1:-1)*157*(1-forward);
  C col=(m?amber:cyan)*(rise*1.16f);
  for(int k=0;k<6;k++){
   float back=float(k);V old{};
   for(int j=-800;j<=800;j++){
    float x=j,d=wave(x-offset);
    float height=d*cosf((x-offset)*.33f+sin(.075f*(x-offset)+.5f*t)+k*.19f-t*2.3f)+4.34f*sinf(t+(.131f*k+.067f)*x)*align;
    float spread=(1-k*.163f);
    V v=pos(x,y-height*spread,k*21);
    float br=sm(792.f,557.f,abs(x))*(k==0?.966f:.34f-k*.041f)*(1+.21f*sinf(.032f*x+t));
    if(j>-800)edge(old,v,col*(br*1.12f));old=v;
    if(!k){
     orb(v.x,v.y,2.9f,col*(br*.091f));
     if(j%3==0){
      V p=pos(x,y-height*.33f,-5);edge(v,p,col*(br*.27f));
      float g=gauss((cursor-x)/11);
      if(g>.004f)orb(v.x,v.y,7,col*(g*.27f));
     }
    }
   }
  }
  V a=pos(-636,y-81);Type::print(37+m,a.x,a.y,(1-join)*.98f,col*1.32f);
 }
 float pn=sm(78.83,80.3,t)*(1-forward);
 Type::print(39,1450,512,pn,C{296,306,305});
 Type::print(40,958,763,window(t,89,91.51,.39f),C{178,233,250});
 float punch=gauss((t-89.18f)*2.8f);
 orb(960,535,299,cyan*(punch*.48f));flare(960,535,7,C{174,197,229}*punch);
}
void routes(float t){
 float u=(t-91.6f)/11.f;
 Lens z{957+32*u,516+36*u,158+42*u,.162f-.03f*u,.054f-.124f*u,1885+116*u,1843+146*u,.98f-.1f*u,.383f,.79f};
 Space::draw(z,t);
 float a=.16f-.29f*u;
 float seen=sm(91.58,92.55,t),header=sm(100.28,101.27,t);
 auto curve=[&](float f,int s,float d=0){
   float q=f*2-1;
   float b0=(s?-1:1)*(z.R*1.789f+d);
   return V{z.x,z.y,0}+V{q*(679+36*u),b0*(1-q*q)*(1-.47f*q*q),0}.rz(a);
 };
 V source=curve(0,0),target=curve(1,0);
 star(source.x,source.y,.78f*gauss((t-93.04f)*2.1f),1.38f);
 astra(target.x,target.y,t,34,seen);
 for(int i=0;i<2;i++){
  float start=92.78f+.76f*i;
  float v=sm(start,start+4.8f+.447f*i,t);
  C c=i==1?cyan:amber;
  float alpha=i==1?1:.91f-.741f*header;
  for(int k=-5;k<=5;k++){
   V prev=source;
   for(int j=1;j<=480;j++){
    float f=j/480.f;
    float ripple=.166f+.82f*gauss((f-fract((t-start)*.35f))/.084f);
    V p=curve(f,i,k*(2.72f+1.11f*cosf(9*f+k*.66f+t)));
    C q=c*(alpha*(k==0?1.39f:.29f)*sm(v+.01f,v-.06f,f)*(.59f+ripple));
    edge(prev,p,q);prev=p;
    if(!k){orb(p.x,p.y,3.9f,q*.15f);if(j%23==0)orb(p.x,p.y,2.54f,q*.59f);}
   }
  }
  if(v>.001f&&v<.998f){V p=curve(v,i);flare(p.x,p.y,3.6f,c);}
 }
 Type::print(44,971,160,header);
} 
}
