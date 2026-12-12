#pragma once
#include "light.h"
namespace Film{
void mesh(float time,float amp=1,float size=1,float travel=0){
 if(amp<=.002f)return;
 const int NUM=520;
 Noise rn{156869};
 V node[NUM];C colors[NUM];V ws[NUM];
 float rot=.071f*time;
 V eye{0,0,0};
 auto project=[&](V v){
  V p=v.ry(rot).rx(.11f*time*.18f).rz(-.18+.035f*time);
  p=p*size;
  float d=1750.f-p.z-travel;
  return V{960+1750*p.x/d,533+1750*p.y/d,d};};
 for(int i=0;i<NUM;i++){
  int arm=i%5;float q=rn.rand(),theta=arm*TAU/5+4*q+time*.014f+.18f*rn.soft();
  float d=1650*q+57*rn.soft();
  V p{d*cosf(theta),d*sinf(theta)*.67f+110*rn.soft(),rn.soft()*403+208*cosf(theta*3+time*.172f)};
  p=p+V{14*sinf(i+time*.544f),17*cosf(1.73f*i+.48f*time),15*sinf(1.2f*i-.42f*time)};
  ws[i]=p;node[i]=project(p);colors[i]=(rn.rand()>.83f?C{252,185,113}:C{89,177,236})*(.24f+.76f*rn.rand());
 }
 for(int i=0;i<NUM;i++){
  V a=node[i];C c=colors[i];if(a.z<55)continue;
  float fade=sm(55,341,a.z)*amp;float z=1720.f/a.z;
  float f=gauss((1.0f+cosf(.27f*i+time*1.6f))*8);
  int lim=0;
  for(int j=i+1;j<NUM&&lim<6;j++){
   V b=node[j];if(b.z<55)continue;
   V d=ws[i]-ws[j];float u=d.dot(d);if(u>136900.f)continue;
   float intensity=(1-u/136900.f);float offset=fract(time*.32f+.167f*j+.053f*i);
   edge(a,b,(c+colors[j])*(.117f*intensity*fade));
   if(((i+j)&2)==0){
    V p=mix(a,b,offset);C w=c*(intensity*fade*sm(0,.1,offset)*sm(1,.82,offset));
    orb(p.x,p.y,min(6.f,1.17f*z),w*1.8f);edge(p,mix(a,b,max(0.f,offset-.028f)),w*.48f);
   }lim++;
  }
  if(a.x<-45||a.x>1965||a.y<-45||a.y>1125)continue;
  float w=clamp(1.88f*z,.7f,15.f);
  orb(a.x,a.y,w,c*(fade*(.68f+1.72f*f)));
  orb(a.x,a.y,w*4.1f,c*((.098f+.21f*f)*fade));
  if((i%29==0||i<10)&&f>.05f)flare(a.x,a.y,w*1.02f,c*(fade*f*.58f));
 }
}
void spectro(float t){
 float u=(t-63.74f)/14.48f;
 Space::draw({0,0,0,0,0,1815+410*u,1856-30*u,1.35f-.31f*u,.74f,.46f},t);
 mesh(t-63,.72f,1.27f,330+335*u);drift(t,.76f,.34f*u);
 // Braided 3-D worldlines, orbital parallax and photons
 float focus=sm(68.2f,69.87f,t);float convergence=sm(74.84f,78.31f,t);
 float phi=-.63f+u*1.12f;
 float pointX=939-53*u,pointY=496-141*u*(1-u);
 Noise rn{138173};
 auto P=[&](float q,int k,float dx,float dy,float dz){
  float winding=k*TAU/3+q*(2.28f+2.6f*focus)+u*3.25f;
  float r=(405-219*convergence)*(1-.428f*sq(q));
  V v{q*(1086-304*focus)+dx,r*sinf(winding)+dy,r*cosf(winding)+dz};
  V pp=v.ry(phi).rz(.13f-.297f*u);
  return V{pointX,pointY,0}+pp*(1650.f/(1650-pp.z));
 };
 for(int k=0;k<3;k++){
  C c=k==0?C{114,208,255}:k==1?C{253,186,100}:C{208,229,248};
  float arrival=63.9f+4.91f*k;
  float pulse=.62f*gauss((t-arrival-1.24f)/1.57f);
  float alpha=1.05f+pulse;
  for(int m=-31;m<=31;m++){
   float y=rn.soft()*(m%6==0?78:34),z=rn.soft()*(m%5==0?81:34),a=rn.rand()*TAU;
   float shift=.36f*rn.bi();V last;
   for(int j=0;j<=340;j++){
    float q=(j-170)/146.f;
    float sine=cosf(a+q*12+t*1.2f);
    V p=P(q,k,0,y*sine,z*sinf(a+q*9+t*.94f));
    float lum=.42f+.62f*gauss((q-2*fract(t*.23f+.18f*k+shift)+1)/.19f);
    C color = c*(alpha*lum*sm(1.163f,.75f,abs(q))*(m==0?1.25f:.06f+(m%13==0?.18f:0)));
    if(j)edge(last,p,color);
    if(m%6==0&&j%2==0){orb(p.x,p.y,5.8f,color*.29f);orb(p.x,p.y,19,color*.06f);}
    last=p;
   }
  }
  for(int j=0;j<4700;j++){
   float q=fract(rn.rand()+t*(.06f+.016f*rn.rand()))*2.52f-1.26f;
   float s=j%6==0?96:36;V p=P(q,k,0,rn.soft()*s,rn.soft()*s);
   C color=c*((.27f+.42f*rn.rand())*sm(1.20f,.69f,abs(q))*(1+pulse));
   orb(p.x,p.y,j%15==0?2.1f:.63f,color);
  }
  float path=2*fract(.123f*(t-63.9f)+k*.35f)-1;
  V p=P(path,k,0,0,0);
  flare(p.x,p.y,3.5f,c*(1+pulse));orb(p.x,p.y,94.f,c*.124f);
  float z=window(t,arrival,arrival+4.2f,.73f);
  Type::print(41+k,303,848,z,c*1.19f);
  if(z>0){
   line(186,889,423,889,c*(.37f*z));line(186,889,186+237*(t-arrival)/4.2f,889,c*(1.6f*z));
   for(int i=0;i<30;i++)line(186+8*i,886,186+8*i,886-(i%5==0?9:4),c*(.63f*z));
  }
 }
 float s=gauss((t-63.65f)*2.1f)+gauss((t-78.29f)*3.1f);
 orb(950,523,428,cyan*(s*1.31f));flare(950,523,23,cyan*s);flash=21*s;
}
void cockpit(float t){
 if(t<54.17f){
  float u=(t-48.f)/6.17f;float d=.16f+.09f*sinf(t*.37f);
  Space::draw({984+221*u,490+22*u,259+70*u,.15f,.117f+.07f*u,2100+62*u,1739+215*u,1.11f,.85f,.86f},t);
  Camera cam{{.48f-.32f*u,.72f+.11f*u,1.554f-.16f*u},{.055f-.045f*u,.05f,1.385f},1220+234*u,984,545,.075f-.09f*u};
  Model::draw(1,cam,t,.81f+.17f*cosf(.58f*t),-.27f+.18f*cosf(.88f*t));
 }else{
  float u=(t-54.17f)/9.57f;float zoom=sm(60.81f,63.9f,t);
  Lens z{535-58*u,402+201*u,149+85*u,.093f+.031f*u,.052f+.032f*u,2020-91*u,1980-181*u,1.22f-.28f*u,.63f,.74f};
  Space::draw(z,t);
  Camera cam{{-.63f-.14f*u,-.87f+.21f*u,1.61f-.24f*u},{-.17f-.031f*u,.22f,1.379f},1189+231*u+560*zoom,1085,530,-.067f+.108f*u};
  Model::draw(1,cam,t,.93f+.09f*cosf(t),.18f+.16f*sinf(.75f*t));
  float w=sm(56.25,57.73,t);
  float x=874+86*zoom,y=682-148*zoom,r=122+14*u+sq(zoom)*216;
  astra(x,y,t,r,w);
  Type::print(36,x,y+167,w*sm(61.6,61.02,t),C{177,228,251});
  if(zoom>.01f){drift(t,zoom*.84f,-.24f*u);mesh(t-63,.54f*zoom,1.12f,114*zoom);}
  float s=gauss((t-63.76f)*4.f);
  orb(x,y,395,cyan*(s*1.31f));flare(x,y,23,cyan*s);flash=25*s;
 }
}
}
