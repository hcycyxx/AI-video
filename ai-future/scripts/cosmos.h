#pragma once
#include "lens.h"
struct Film : Lens {
 void marker(int n,float a,float b,float x=145,float y=117){
  float k=gate(a,b,t,.68f);if(k<=0)return;
  text("a"+to_string(n),x+65,y,.92f,k,Milk*1.7f);
  string q="b"+to_string(n);text(q,x+get(q).w*.5f-8,y+41,1,k,Gold*1.3f);
  line({x-9,y+21},{x-9+153*S(a,a+1.05f,t),y+21},Sun*k,1.2f);
 }
 void stars(int n,float drift=1,float glow=1,float roll=0){
  float co=cosf(roll),si=sinf(roll);
  for(int i=0;i<n;i++){
   float d=frac(R(i,211)-t*drift*.008f);float x=rn(i,15)*1500/(.28f+d),y=rn(i,30)*1260/(.28f+d);
   P p={960+x*co-y*si,503+x*si+y*co};if(p.x<-20||p.x>1940||p.y<-20||p.y>1100)continue;
   float g=.095f+sq(sq(R(i,623)))*.98f;V c=(i%7==1?Sun:Ice)*(g*glow*gate(0,1,d,.08f)*(.8f+.2f*sinf(i+1.2f*t)));
   if(i%33==0)spark(p,c,1.65f+R(i,14)*1.65f);else if(i%7==4)dot(p,c,2.f);else point(p.x,p.y,c);
  }
 }
 void sea(Cam&cam,float y,float gain=1){
  for(int i=0;i<41000;i++){
   float x=rn(i,9)*24,z=rn(i,54)*17;
   float a=.055f*sinf(z*4.3f+t*1.26f+x*.4f)+.04f*sinf(z*8.6f-t*.87f+x*1.88f)+.028f*sinf(8.f*x+7*z+.94f*t);
   P p=cam({x,y+a,z});if(p.x<0||p.x>W||p.y<0||p.y>H||!p.good())continue;
   float alpha=gain*(.17f+.9f*R(i,31))*S(-.06f,.099f,a)*S(26,16,fabsf(x))*S(16.f,9.f,fabsf(z));
   V c=mix(Cyan,Sun,.7f*S(2.f,.2f,fabsf(z)))*alpha;
   if(i%5==3)line(p,p.off(1+4.f*R(i,2),0.f),c*.83f);
   else point(p.x,p.y,c*1.28f);
  }}
 void bridge(Cam&cam,float u,float bend,float power=1,float draw=1,float hue=.4f){
  auto path=[&](float h,float lng,float lat){float q=h*2-1.f;
   float curve=sinf(q*PI)*bend*2.05f;
   float y=.18f+.55f*cosf(q*PI*.65f);return V{q*7.8f,y+lng,curve+lat};};
  for(int i=0;i<29;i++){
   P prev;float offset=(i/28.f-.5f)*1.22f;
   for(int j=0;j<=220;j++){
    float h=j/220.f;if(h>draw)break;float tri=frac(h-u*.194f+i*.0005f);
    V p=path(h,i==0||i==28?.17f:(i==1||i==27?0.f:-.065f),offset);P q=cam(p);
    if(j)line(prev,q,(i==0||i==28?Gold:i==1||i==27?Ice:Cyan)*(power*(i==0||i==28?1.65f:i==1||i==27?.94f:.087f)*(.77f+1.33f*powf(tri,8))));
    if(i==28||i==0){
     if(j%2==0)line(q,cam(path(h,-.135f,offset)),Sun*(power*.72f));
     if(j%10==0)spark(q,Sun*power*.9f,2.28f);
    }prev=q;
   }
  }
  for(int i=0;i<76;i++){
   float h=i/75.f;if(h>draw)continue;
   line(cam(path(h,-.07f,-.6f)),cam(path(h,-.07f,.6f)),Ice*(power*.3f));
   if((i-2)%9)continue;
   for(int j=0;j<22;j++){
    float a=j*TAU/22.f;P last;
    for(int q=0;q<=12;q++){
     float v=q/12.f,rad=.11f+.53f*sq(sq(1-v));
     V w=path(h,0,0);w.y=mix(w.y-.08f,-1.69f,v);
     w.x+=sinf(a)*rad;w.z+=cosf(a)*rad*.6f;
     P c=cam(w); if(q)line(last,c,Ice*(power*(j%4==0?.46f:.14f)));last=c;
    }}
  }
  for(int i=0;i<312;i++){
    float h=frac(R(i,816)+u*.056f*(i%2?1:-1));if(h>draw)continue;float lateral=(i%2?.25f:-.25f)+rn(i)*.19f;
    P q=cam(path(h,.087f,lateral));if(i%9==0)spark(q,(i%3?Sun:Milk)*power,2.1f);
    else dot(q,(i%3?Sun:Ice)*(.78f*power),1.88f);
  }
  if(draw<1) sun(cam(path(draw,0,0)),Sun*(.74f*power),31);
 }
 void core(float u,float scale,float p,float xpos=960,float ypos=530,bool warm=false){
  float la=u*.2f;Cam cam({sinf(la)*10,1.5f*sinf(u*.45f),-10.f*cosf(la)},{},940*scale,.08f*sinf(u*.2f),xpos,ypos);
  P cp=cam({});dot(cp,Ind*(.23f*p),530*scale);dot(cp,Ice*(.105f*p),191*scale);
  for(int i=0;i<21000;i++){
   float y=1.f-2.f*(i+.5f)/21000.f;float f=sqrtf(1-y*y);float d=(float(i)*2.39996323f+u*(.4f+y*.29f));
   float a=1.65f+.19f*sinf(d*6+y*9+u*1.3f)*sinf(d*2.f-u+y*3.f)+.11f*R(i);V w=V{f*cosf(d),y,f*sinf(d)}*a;
   P q=cam(w);float bright=(.14f+.87f*sq(R(i,44)))*p;V col=mix(warm?Gold:Ice,Sun,.3f+.23f*sinf(y*12-u));
   if(i%281==1)spark(q,col*bright,2.48f*min(scale,1.25f));else dot(q,col*bright,.75f+R(i,99)*1.9f);
  }
  for(int i=0;i<13;i++){
   float radius=(i/3)*.58f+2.11f+R(i,18)*.1f;
   float tilt=rn(i,431)*1.1f+u*.223f,phi=rn(i,312)*1.18f+u*.128f;
   auto ring=[&](float f){float a=f*TAU+.17f*sinf(1.5f*u+i);return cam(V{radius*cosf(a),radius*sinf(a),0}.rx(tilt).ry(phi).rz(.1f*i));};
   V col=(i%3==0?Gold:i%3==1?Ice:Cyan)*p;P last=ring(0);
   for(int j=1;j<=450;j++){
    float f=j/450.f;P q=ring(f);float b=frac(f-.13f*u+.064f*i);if(i%3!=2||j%9<=4)line(last,q,col*(.128f+.065f*(i%3)+1.34f*sq(sq(sq(b)))));
    if(j%19==0)dot(q,col*.78f,1.85f);last=q;
   }
   P q=ring(u*.13f-.064f*i);spark(q,col*(i%2?.8f:1.35f),2.1f+1.9f*R(i));
  }
  sun(cp,(warm?Sun:Ice)*(.56f+.3f*sinf(2.5f*u))*p,52*min(scale,2.f));
 }
 void spiral(float u,float k){
  float z=16-2.17f*u;Cam cam({2.9f*cosf(.31f*u),5.5f-.64f*u,-z},{},1220,.15f+u*.115f);
  for(int i=0;i<49000;i++){
   float w=R(i,13),r=w*w*17+.06f;
   float a=.265f*u+(i%5)*TAU/5.f+sqrtf(r)*1.91f+(rn(i,41)+rn(i,135))*.31f;
   float y=(rn(i,66)+rn(i,51)+rn(i,38))*(.1f+r*.055f);
   V v={r*cosf(a),y,r*sinf(a)};P p=cam(v);if(!p.good()||p.x<-14||p.x>1934||p.y<-14||p.y>1094)continue;
   float pow=(.17f+sq(R(i,452)))*k*S(17.f,9.f,r)*S(.04f,1.3f,r)*S(0,1,p.z);
   V c=(i%9==5?Gold:mix(Ice,Lilac,R(i,65)*.83f))*pow;
   if(i%32==2)spark(p,c,.83f+1.93f*R(i,97));
   else if(p.z<4.f)line(p,p.off((p.x-960)*.012f,(p.y-540)*.012f),c*.7f);
   else point(p.x,p.y,c);
  }
  float g=1.08f+.43f*sinf(u);
  sun(cam({}),Sun*(k*g),55.f+u*9.f);
 }
 void neurons(float u,float k){
  V eye={2*sinf(u*.62f),cosf(u*.48f),-8+u*3.35f};Cam cam(eye,{.7f,.8f,eye.z+11},1190,.16f*sinf(u*.48f));
  auto node=[&](int i){float a=R(i,2)*TAU,r=1.7f+8.f*R(i,11);return V{r*cosf(a)+.31f*sinf(i*.67f+u*.44f),r*sinf(a)*.66f+.23f*cosf(i*.8f+u*.446f),i*.055f-9};};
  for(int i=0;i<823;i++){
    V w=node(i);P q=cam(w);if(!q.good()||q.z>27||q.z<.98f)continue;
    float p=k*S(27,7,q.z)*S(1,3,q.z);V col=(i%15==1?Sun:Ice)*p;
    float r=min(10.f,20.f/q.z);spark(q,col*(.2f+.69f*R(i,47)),r);
    if(i%27==1&&q.z<13) text("glyph"+to_string(i%26),q.x+20,q.y,.44f+.46f*r,.31f*p,Ice);
    for(int j=1;j<=4;j++){
     V v=node(i+j*18);float d=(v-w).len();if(d>6.3f)continue;
     P b=cam(v);line(q,b,col*((.26f-.029f*d)));
     float f=frac(u*.5f+R(i,77)+j*.13f);
     if(R(i,5)<.43f){P a=cam(mix(w,v,f));spark(a,(j==1?Sun:Ice)*p,1.8f);line(cam(mix(w,v,max(f-.14f,0.f))),a,col*.43f);}
    }
  }
 }
 void act1(){
  if(t<3.38f){
   float f=t/3.38f;Cam c({11.f-4*f,4.8f-2.3f*f,-8.4f-4*f},{.4f,0,0},1600-140*f,.13f*(1-f));
   haze({984,470},Ind*.27f,518);stars(2900,.72f,.65f);sea(c,-1.7f,1.18f);bridge(c,t*1.25f,0,1.46f,.52f+.5f*S(-.1,1.62,t));dust(550,.94,.77f);
   float a=gate(.38f,3.64f,t,.42f);text("c11",961,267,.78f,a,Sun*1.6f);text("e7",961,315,.8f,a,Ice);
   flash=.21f*expf(-t*6);
  }else if(t<5.55f){
   float u=S(3.38f,4.74f,t);
   plate("hands",.58f+.033f*u,.48f-.024f*u,1.29f+.28f*u,2.f,1.1f);
   P a={960+(.634f-.58f-.033f*u)*(1.29f+.28f*u)*W,540+(.44f-.48f+.024f*u)*(1.29f+.28f*u)*H};sun(a,Gold*(.5f+.28f*sinf(t*5)),55);dust(300,.45f,.61f);
   fade=S(5.42,4.96,t);
  }else if(t<15.28f){
   float k=S(8.9,12.6,t); float u=t-8.6f;
   if(k>0){haze({945,536},Cyan*(.28f*k),441);stars(10020,2.22f,.78f*k,-.14f*u);spiral(u,1.44f*k);}
   float alpha=S(5.68,6.24,t)*(1-S(9.48,10.67,t));
   float op=alpha*(.07f+.93f*S(-.3f,.04f,sinf((t-5.7f)*6.28f)));
   P cp={960,540};
   if(alpha>0){for(int x=-2;x<=2;x++)line(cp.off(x,-39),cp.off(x,39),Milk*(3*op));dot(cp,Cyan*(op*.58f),98);dust(660,.39f,alpha*.25f);}
   marker(0,6.54,10.73);flash=.45f*S(14.91f,15.5f,t);
  }else if(t<21.4f){
   float u=t-15.28f;haze({1157,432},Ind*.25f,690);stars(6350,1.18,.83f);neurons(u,1.74f);
   dust(140,.61,.48f);flash=.25f*expf(-u*4.4f)+.32f*S(21.06f,21.4f,t);
  }else{
   float u=t-21.4f,k=S(2.,4.8,u),r=1.27f-.68f*S(0.f,4.2f,u);
   haze({960,422},Ind*.21f,560);stars(4150,.86f,.8f,-.04f*u);
   core(u,r*(1.05f+.1f*sinf(u)),1.34f,960,540-232*k);
   dust(585,.45f,.65f);float o=gate(23.62,29.96,t,.82f);
   text("astra",960,604+18*(1-k),.73f,o,Sun*2.7f);
   text("headline",960,718,.92f,o,Milk*4.f);text("en",960,804,1,o,Ice*2.14f);
   flash=.31f*expf(-3.9f*u);fade=S(30,29.54,t);
  }
 }
 void field(float u,float amp,float alpha,bool top=false);void mesh(float u,P center,float size,float energy,int mode=0);void city(float u,float z,float lift=0,float cold=0);void tunnel(float u,float speed,float bend,float power=1);void hud(float u,float alpha);void pods(float u,float alpha);void rain(float power);void simulation(float u);void shore(float u);
 void act2();void act3();void act4();void act5();
 void shoot(float time){clean(time);if(t<30)act1();else if(t<65)act2();else if(t<110)act3();else if(t<145)act4();else act5();finish();}
};
