#pragma once
#include "nebula.h"
namespace Film{
void bending(Lens z,float t,float a){
 if(a<.0005f)return;
 Noise g{2431};
 // A second, strongly lensed stratum of far stars. The apparent arcs
 // lengthen and curve as impact parameter converges on the photon ring.
 for(int i=0;i<3400;i++){
  float phase=TAU*g.rand();float rate=0.04f+g.rand()*.11f;
  float radial=(1+sq(g.rand())*1.39f);
  float ang=phase-.11f*radial-(rate+.057f/radial)*(t-113.2f);
  float d=z.R*radial;
  float r=1.f+.056f*cosf(ang*6+t*.56f);
  float s=sq(g.rand());
  C c=(i%4?C{112,169,226}:C{226,196,162})*(a*(.07f+1.593f*s*s)*sm(2.1f,1.f,radial));
  float px=z.x+d*cosf(ang),py=z.y-d*sinf(ang);
  if(px<-150||py<-150||px>2070||py>1230)continue;
  float size=gauss(4*(radial-1))*a*s;
  float len=d*.129f*size*size;
  int n=1+int(len);
  for(int k=0;k<n;k++){
   float u=k*1.f/n,alph=ang+k/d;
   put(z.x+d*cosf(alph),z.y-d*sinf(alph),c*(.13f+.88f*(1-u)));
  }
  if(i%9==0)orb(px,py,1.17f*r,c*(.4f+1.2f*s));
 }
}
void shutter(float t,float when){
 float u=t-when;
 if(u<-.10||u>.27)return;
 float gain=sm(-.051,0,u)*sm(.08,.0,u);
 flash+=77*gain;
 float b=sm(.02,.075,u)*sm(.189,.099,u);
 fade*=1-b*.709f;
}
void spaceflight(float t){
 if(t<114.12f){
  float u=(t-108.5f)/5.62f;
  Lens z{1290+166*u,588-244*u,278+122*u,.122f-.043f*u,-.203f+.43f*u,2100+226*u,1860-134*u,1.14f-.39f*u,.701f,.88f};
  Space::draw(z,t);
  float v=.64f*u+.36f*smooth(u);
  Camera cam{V{0,-15.f-19*v,-3.2f+9.8f*v}.rz(-1.14f+.96f*v),{0,.25,0},1465,380+574*v,565-131*v,-.09f+.79f*v};
  Model::draw(0,cam,t,1.34f+2*gauss((t-111.8f)*1.6f));
  drift(t,.37f*sm(109.2,113.5,t),-.32f*u);
 }else if(t<118.72f){
  float u=(t-114.12f)/4.6f;
  Lens z{784+571*u,461+265*u,342+217*u,.236f-.146f*u,-.366f+.543f*u,1980-589*u,1568+320*u,.881f-.363f*u,.64f,.99f};
  Space::draw(z,t);
  bending(z,t,sm(114.1f,117.f,t));
 }else if(t<123.f){
  float u=(t-118.72f)/4.28f;
  Lens z{896+383*u,905+921*u,646+1023*u,.171f+.039f*u,.17f+.39f*u,2165-387*u,1814-268*u,.677f-.338f*u,.69f+.21f*u,1.06f};
  Space::draw(z,t);bending(z,t,1.f);
  float flarep=sm(119,123.4,t);ghosts(1020-333*u,275,flarep);
  flash=78*sm(122.7,123,t);
 }else if(t<134.25f){
  float u=(t-123)/11.25f;
  Lens z{892+94*u,405+110*u,440-173*u,.191f-.056f*u,.087f+.071f*u,2158-213*u,1970-71*u,.691f+.18f*u,.658f,.674f};
  Space::draw(z,t);pairStars(z,t,128.6f,.69f,0);
  Camera cam{{-.126f-.233f*u,.509f+.162f*u,1.51f-.105f*u},{-.029f-.055f*u,.137f,1.454f-.051f*u},1580-64*u,863+116*u,520,-.071f+.135f*u};
  Model::draw(1,cam,t,.54f-.12f*u,.14f*sm(123.77,127.8,t)+.049f*sinf(.8f*t));
  expn=.71f+.18f*sm(123,132,t);fade=.37f+.63f*sm(123,124.39,t);
 }else if(t<144.91f){
  float u=(t-134.25f)/(144.91f-134.25f);
  Lens z{624+303*u,478-125*u,214+42*u,.113f-.045f*u,.099f-.12f*u,2145-59*u,2144-67*u,1.02f-.08f*u,.65f,.81f};
  Space::draw(z,t);pairStars(z,t,138.35f,.7f,0);
  Camera cam{{-.52f-.147f*u,-1.402f+.711f*u,1.487f+.177f*u},{-.17f-.132f*u,.41f,1.42f},961+318*u,982,552,-.094f+.072f*u};
  Model::draw(1,cam,t,.93f+.183f*cosf(.75f*t),.14f-.165f*sm(139,142.3,t));
  expn=.9f+.097f*u;
 }else if(t<149.76f){
  float u=(t-144.91f)/(149.76f-144.91f);
  Lens z{963+19*u,532-22*u,269+11*u,.103f+.01f*u,-.068f+.038f*u,1939-35*u,2152+15*u,.90f-.05f*u,.727f,.95f};
  Space::draw(z,t);pairStars(z,t,145.44f,1.28f,.457f);
  C q=cyan*.8f;
  for(int a=-1;a<=1;a+=2)for(int b=-1;b<=1;b+=2){
    int x=960+a*784,y=540+b*403;
    line(x,y,x-70*a,y,q);line(x,y,x,y-70*b,q);
  }
  shutter(t,145.44f);shutter(t,148.64f);
 }
}
void finale(float t){
 if(t<149.76f){spaceflight(t);return;}
 float u=sat((t-149.76f)/20.48f),p=u*u*(2-u);
 float travel=expf(-6.82f*powf(p,1.34f));
 float rad=268*travel+2.f;
 Lens z{956+318*travel,503-85*travel,rad,.083f+.092f*u,.137f-.163f*u,2089-89*u,1921+89*u,1.375f-.516f*travel,.849f,.72f};
 if(t<170.5f){
  Space::draw(z,t);
  if(t<165.67f){
   float d=expf(4.71f*powf(u,.946f));
   Camera cam{V{0,-19.8f,5.4f}.rz(-.79f+.97f*p)*d,{0,.17,0},1470,968-483*travel,539+198*travel,.214f-.215f*sqrtf(u)};
   Model::draw(0,cam,t,1.32f);
  }
  float g=sm(158,166.4,t);
  mesh(t-158,g*3.75f,2.36f-1.403f*sm(156,170,t),215.f*(1-u));drift(t,.83f*g,.041f*t);
  float lum=sm(160.7,167,t);
  flare(z.x,z.y,3.6f,amber*(lum*1.29f));
 }else{
  Space::draw({0,0,0,0,0,2000-2*(t-170.5f),2010-.6f*(t-170.5f),1.375f,.849f,.72f},t);
  mesh(t-158,3.75f*sm(176,170.49,t),.957f-.15f*sm(170,176,t),0);drift(t,.83f*sm(175,170,t),.041f*t);
  flare(956,503,3.6f,amber*(1.29f*sm(173,170.5,t)));
 }
 float cosmic=window(t,159.17f,174.11f,4.6f);
 if(cosmic>.0001f){
  float move=(t-158.f);
  float sweep=move*.10f;
  Noise e{41313};
  for(int i=0;i<17;i++){
   float a=i*2.40f+sweep*.61f;
   float length=390+987*e.rand();
   float b0=e.bi()*.361f+.19f;
   float y=e.bi()*.52f;
   V prev={956,503,0};
   for(int j=1;j<=250;j++){
    float v=j*.004f;float d=length*v;
    float phi=a+b0*cosf(v*5+i*.6f-sweep)+sin(.65f*v+.249f*i+sweep)*.483f;
    V p{956+d*cosf(phi),503+d*(.657f*sinf(phi)+v*y*.34f),0};
    float q=gauss((v-fract((t-159)*.212f+i*.401f))/.038f);
    C c=(i%5?cyan:amber)*(cosmic*sm(1,.19,v));
    edge(prev,p,c*(.18f+.633f*q));
    if(j%(41-i)==0)orb(p.x,p.y,1.74f,c*1.36f);
    for(int k=0;k<3;k++){float s=(.25f+v*6);put(p.x+e.soft()*s*8,p.y+e.soft()*s*8,c*(.27f+.43f*q));}
    prev=p;
   }
  }
  orb(956,503,72,amber*(cosmic*.33f));
 }
 float title=sm(170.5f,173.7f,t);
 if(title>0){
  #pragma omp parallel for
  for(int i=0;i<N;i++)frame[i]=frame[i]*(1-.787f*title);
  Type::print(45,960,421,title,C{245,239,227});
  Type::print(46,960,553,sm(171.35f,173.89f,t),C{248,218,180});
  float s=sm(173.13f,175.18f,t);
  Type::print(47,960,719,s,C{209,231,243});
  Type::print(48,960,792,s,C{213,232,239});
  Type::print(49,960,236,s,C{129,179,207});
  Type::print(50,960,982,s,C{183,196,213});
  float n=324*sm(170.91,175,t);
  line(960-n,319,960+n,319,amber*(title*.713f));
  flare(960,319,1.47f,amber*(.39f+.61f*sinf(PI*title)));
 }
 fade=sm(181.78,178.91,t);
}
}
