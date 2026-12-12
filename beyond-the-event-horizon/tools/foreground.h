#pragma once
#include "objects.h"
#include "space.h"
#include "lab.h"
#include "typography.h"
namespace Film{
using Model::Camera;
float fade,expn,flash;
C cyan={97,188,241},amber={252,177,88};
float window(float t,float a,float b,float speed){return sm(a,a+speed,t)*sm(b,b-speed,t);}
void star(float x,float y,float a,float brightness=1.f){
 const C q{176,221,255};float r=1.44f+2.63f*a;
 flare(x,y,r,q*((.48f+1.14f*a)*brightness));orb(x,y,21+r*2,q*(.044f*(1+a)*brightness));
 for(int i=-480;i<=480;i++){float z=gauss(i/(28.f+48*a));put(x+i,y+.01f*i,C{138,185,255}*(z*.75f*a*brightness));}
 for(int i=-52;i<=52;i++){float z=gauss(i/(6.f+5.f*a));put(x+.035f*i,y+i,q*(z*.39f*(a+.15f)*brightness));}
}
void ghosts(float x,float y,float a){
 float d=960-x,e=540-y;
 for(int k=0;k<4;k++){
  float i=k==0?.5f:k==1?1.46f:k==2?1.63f:2.05f;
  orb(x+d*i,y+e*i,k==0?33:k==1?60:k==2?21:95,k%2?C{3,9,16}*a:C{13,6,2}*a);
 }
}
void mark(float x,float y,float r,float p,int id){
 if(p<=0)return;
 for(int i=0;i<4;i++){
  float a=i*PI*.5f+.55f,b=a+.47f;
  for(int j=0;j<30;j++){
   float u=mix(a,b,j/30.f),v=mix(a,b,(j+1)/30.f);
   line(x+r*cosf(u),y+r*sinf(u),x+r*cosf(v),y+r*sinf(v),cyan*(1.38f*p));
  }
 }
 Type::print(id,x,y+r+29,p,C{193,233,251});
}
void pairStars(Lens z,float t,float when,float w=1,float guide=0){
 float angle=.606f+z.roll+.027f*sinf(t*.33f);
 for(int j=0;j<2;j++){
  float r=z.R*(j?-2.25f:2.40f);
  float x=z.x+r*cosf(angle),y=z.y-r*sinf(angle);
  float p=gauss((t-when-j*3.2f)*2.58f);
  star(x,y,p,w*(j?.875f:1.f));ghosts(x,y,p*w);mark(x,y,51+4*p,guide,j+51);
 }
}
void opening(float t){
 if(t<9.8f){
  float u=t/9.8f;
  Lens z{1030-u*97,535-56*u,208+90*u+43*u*u,.069f+.117f*u,.146f-.17f*u,2100-48*u,2010+55*u,1.25f-.39f*u,.86f,.75f};
  Space::draw(z,t);
  fade=sm(0,1.35f,t);expn=.78f+.23f*sm(.32f,3.7f,t);
  star(z.x-2.61f*z.R,z.y-1.01f*z.R,.61f*gauss((t-6.1f)*2),.45f);
 }else if(t<19.4f){
  float u=(t-9.8f)/9.6f;
  Lens z{1793-235*u,506+157*u,581+58*u,.196f-.032f*u,-.088f+.11f*u,1840-180*u,2310+81*u,.84f,.688f,1.06f};
  Space::draw(z,t);
  float x=353+164*u,y=202+105*u,p=gauss((t-15.79f)*1.85f);
  star(x,y,p);ghosts(x,y,p);
 }else if(t<26.f){
  float u=(t-19.4f)/6.6f;
  Lens z{1280+107*u,479-71*u,193+31*u,.081f+.02f*u,.122f+.034f*u,2134+50*u,2097+50*u,1.08f-.15f*u,.86f,.84f};
  Space::draw(z,t);float a=-.85f+.61f*u;
  V pos=V{0,-18.f-14*u,6.5f-4*u}.rz(a);
  Model::draw(0,{pos,{0,.2,0},1510,380+443*u,587+65*u,-.03f+.17f*u},t);
  float w=window(t,20.0f,25.35f,.65f);
  Type::print(34,1584,819,w);Type::print(35,1582,862,w*.82f,cyan);
 }else if(t<35.91f){
  float u=(t-26)/9.91f;
  Lens z{1006-69*u,528+22*u,249+54*u,.16f-.076f*u,-.082f+.053f*u,1944+56*u,2050-31*u,.92f-.09f*u,.749f,.72f};
  Space::draw(z,t);
  pairStars(z,t,31.3f,1,.91f*window(t,26.4,35.82,.9));
 }else if(t<38.3f){
  float u=(t-35.91f)/(38.3f-35.91f);
  Lens z{960,515,0,.07f,.12f,1998+50*u,2008-55*u,1.1f-.2f*u,.64f,.49f};
  Space::draw(z,t);
  float d=14.7f*(1-u)+.30f;
  Camera cam{{2.25f*sq(1-u),8.16f+d,1.56f*sq(1-u)},{0,8.13f,0},1408,960,540,.16f-.13f*u};
  Model::draw(0,cam,t,1.04f-.58f*u);fade=sm(38.3f,38.01f,t);
 }else if(t<48){
  float u=(t-38.3f)/9.7f;
  Lens z{985+144*u,536-146*u,139+95*u,.11f+.014f*u,.148f-.072f*u,2050+165*u,2050+40*u,1.21f-.31f*u,.81f,.79f};
  Space::draw(z,t);
  Camera cam{{.028f+.46f*u,-2.03f+.63f*u,1.627f+.034f*u},{.013f+.248f*u,.4f,1.412f},1160+128*u,963,535,.045f-.062f*u};
  Model::draw(1,cam,t,1.12f,-.13f*sm(41.6f,44.f,t)+.052f*sinf(.75f*t));
  fade=sm(38.25f,38.61f,t);
 }
}
}
