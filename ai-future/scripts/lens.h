// When AI Stops Waiting | point-cloud renderer • per-frame linear light accumulation on CPU
#pragma once
#include <algorithm>
#include <cmath>
#include <array>
#include <ctime>
#include <iostream>
#include <fstream>
#include <map>
#include <string>
#include <cstdio>
#include <vector>
#include <chrono>
#include <functional>
using namespace std;
constexpr int W=1920,H=1080,N=W*H;
constexpr float PI=3.14159265f,TAU=6.2831853f;
using U=unsigned int;
using B=unsigned char;
struct V{float x=0,y=0,z=0;
 V operator+(V p)const{return {x+p.x,y+p.y,z+p.z};}
 V operator-(V p)const{return {x-p.x,y-p.y,z-p.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator*(V p)const{return {x*p.x,y*p.y,z*p.z};}
 V operator/(float a)const{return {x/a,y/a,z/a};}
 void operator+=(V p){x+=p.x;y+=p.y;z+=p.z;}
 float d(V p)const{return x*p.x+y*p.y+z*p.z;}
 V cross(V p)const{return {y*p.z-z*p.y,z*p.x-x*p.z,x*p.y-y*p.x};}
 float len()const{return sqrtf(d(*this));}V unit()const{return *this/max(1.e-8f,len());}
 V ry(float a)const{return {x*cosf(a)+z*sinf(a),y,-x*sinf(a)+z*cosf(a)};}
 V rz(float a)const{return {x*cosf(a)-y*sinf(a),x*sinf(a)+y*cosf(a),z};}
 V rx(float a)const{return {x,y*cosf(a)-z*sinf(a),y*sinf(a)+z*cosf(a)};}
};
constexpr V Ice{.42f,.78f,1.18f},Cyan{.12f,.57f,.87f},Ind{.12f,.28f,.68f},Gold{1.34f,.61f,.20f},Sun{1.5f,.95f,.57f},Lilac{.55f,.4f,.91f},Milk{1.04f,1.08f,1.15f},Hot{1.1f,.26f,.08f},Ink{.008f,.017f,.034f};
inline float sat(float a){return max(0.f,min(1.f,a));}
inline float sq(float x){return x*x;}
inline float sm(float a){a=sat(a);return a*a*(3-2*a);}
inline float S(float a,float b,float u){return sm((u-a)/(b-a));}
inline float frac(float a){return a-floorf(a);}
inline float mix(float a,float b,float f){return a+(b-a)*f;}
inline V mix(V a,V b,float f){return a+(b-a)*f;}
inline U hh(U x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
inline float R(U i,U m=0){return (float)(hh(i+m*0x9e3779b9U)>>8)*(1.f/16777216.f);}
inline float rn(U i,U m=0){return 2*R(i,m)-1;}
inline float gate(float a,float b,float t,float pad=.5f){return S(a,a+pad,t)*S(b,b-pad,t);}
struct P{float x=0,y=0,z=1; bool good()const{return z>.08f;} P off(float xx,float yy)const{return {x+xx,y+yy,z};}};
struct Cam{
 V o,u,v,w;float zoom,cx,cy;
 Cam(V eye={0,0,-12},V aim={},float z=1400,float roll=0,float x=W/2,float y=H/2):o(eye),zoom(z),cx(x),cy(y){
   w=(aim-o).unit();V ortho=V{0,1,0}.cross(w).unit();u=ortho*cosf(roll)+w.cross(ortho)*sinf(roll);v=w.cross(u);}
 P operator()(V p)const{p=p-o;float d=p.d(w);if(d<.08f)return {0,0,-1};float s=zoom/d;return {cx+p.d(u)*s,cy-p.d(v)*s,d};}
};
struct Sprite{
 int w=0,h=0,c=0;vector<B>px;
 Sprite(string path){ifstream file("work/"+path+".raw",ios::binary);if(!file){cerr<<"missing texture "<<path<<endl;exit(13);} file.read((char*)&w,4); file.read((char*)&h,4); file.read((char*)&c,4);px.resize(w*h*c);file.read((char*)px.data(),px.size());}
};
map<string,Sprite> bank;
Sprite& get(string id){return bank.try_emplace(id,id).first->second;}
struct Cue{int n;float a,b;};
vector<Cue> captions;
array<float,N> vign;
array<B,65536> lut;
array<float,16385> gkernel;
array<B,2*1024*1024> grain;
struct Copy{string id;float x,y,scale,alpha;V tint;float clip;};
void init(){
 for(int i=0;i<65536;i++)lut[i]=clamp(int(.5f+255*(1-expf(-i/4096.f))),0,255);
 for(int i=0;i<=16384;i++)gkernel[i]=expf(-6.8f*i/16384.f);
 for(int i=0;i<N;i++){float x=(i%W-W*.5f)/(W*.5f),y=(i/W-H*.5f)/(H*.5f);vign[i]=1.01f-.145f*(x*x+y*y)-.071f*sq(x*y);grain[i]=int(R(i)*4);}
 ifstream s("work/subs.txt"); Cue c;while(s>>c.n>>c.a>>c.b)captions.push_back(c);
}
struct Lens {
 vector<V> px;vector<B>rgb;
 vector<Copy>copy;
 float t,fade=1,flash=0;V tint={.65f,.86f,1.f};
 Lens():px(N),rgb(N*3){}
 inline void point(float x,float y,V c){
  int a=(int)floorf(x),b=(int)floorf(y);if((unsigned)a>=W-1||(unsigned)b>=H-1)return;
  V*p=px.data()+a+W*b;float u=x-a,v=y-b;
  p[0]+=c*((1-u)*(1-v));p[1]+=c*(u*(1-v));p[W]+=c*((1-u)*v);p[W+1]+=c*(u*v);}
 inline void dot(P a,V c,float radius=1.f,float stretch=1){
  if(!a.good())return;float ry=radius,rx=radius*stretch;
  if(a.x < -rx||a.x>=W+rx||a.y < -ry||a.y>=H+ry)return;
  if(rx<=1.28f&&ry<=1.28f){point(a.x,a.y,c);return;}
  int l=max(0,(int)ceilf(a.x-rx)),r=min(W-1,(int)(a.x+rx)),b=max(0,(int)ceilf(a.y-ry)),e=min(H-1,(int)(a.y+ry));
  float ix=16384.f/(rx*rx),iy=16384.f/(ry*ry);
  for(int y=b;y<=e;y++){V*p=px.data()+y*W;float dy=sq(y-a.y)*iy;for(int x=l;x<=r;x++){int j=int(dy+sq(x-a.x)*ix);if(j<16385)p[x]+=c*gkernel[j];}}
 }
 inline void spark(P a,V c,float r=2.f,float k=1){
  if(!a.good()||a.x<-r*6||a.x>W+r*6||a.y<-r*6||a.y>H+r*6)return;
  dot(a,c*(.16f*k),r*6);dot(a,c*.65f,r*2.4f);dot(a,c*2.9f,r);}
 inline void sun(P a,V c,float rad,float f=1){
  dot(a,c*(.11f*f),rad*6);dot(a,c*(.21f*f),rad*2.5f);dot(a,c*.74f,rad);dot(a,c*2.55f,rad*.25f);dot(a,c*.24f,rad*.03f+1.2f,49);dot(a,c*.15f,rad*.08f+2.f,69);}
 void line(P a,P b,V c,float width=1){
  if(!a.good()||!b.good()||max(a.x,b.x)<0||max(a.y,b.y)<0||min(a.x,b.x)>=W||min(a.y,b.y)>=H)return;
  float dx=b.x-a.x,dy=b.y-a.y;
  int n=max(1,int(max(fabsf(dx),fabsf(dy))+.5f));if(n>7600)return;
  float ax=dx/n,ay=dy/n;
  if(width<=1.25f){V q=c*width;for(int i=0;i<n;i++)point(a.x+i*ax,a.y+i*ay,q);}
  else{V q=c*(1.3f/width);for(int i=0;i<=n;i++)dot({a.x+i*ax,a.y+i*ay},q,width);}
 }
 void disk(P p,float r,V c,float opacity=1.f){
  if(!p.good()||r<0||r>4096)return;
  int b=max(0,int(p.y-r)),e=min(H-1,int(p.y+r));for(int y=b;y<=e;y++){
   float rw=sqrtf(max(0.f,r*r-sq(y-p.y)));int l=max(0,int(p.x-rw)),z=min(W-1,int(p.x+rw));V *pp=px.data()+W*y;
   for(int x=l;x<=z;x++)pp[x]=mix(pp[x],c,opacity);
  }}
 void circle(P p,float rx,float ry,V c,float a=0,float b=TAU,float w=1){
  int n=clamp(int((b-a)*max(rx,ry)/9.f),12,360);P last{};for(int i=0;i<=n;i++){float f=mix(a,b,i/(float)n);P q=p.off(rx*cosf(f),ry*sinf(f));if(i)line(last,q,c,w);last=q;}
 }
 void text(string id,float x,float y,float z,float alpha,V tint=Milk,float clip=1){if(alpha>.004f&&z>.05f)copy.push_back({id,x,y,z,sat(alpha),tint,clip});}
 void stamp(const Copy &c){
  auto&i=get(c.id);float x0=c.x-i.w*.5f*c.scale,y0=c.y-i.h*.5f*c.scale;
  int top=max(0,int(y0)),bottom=min(H-1,int(y0+i.h*c.scale)),left=max(0,int(x0)),right=min(W-1,int(x0+c.clip*i.w*c.scale));
  float s=1/c.scale;V color=c.tint;
  for(int y=top;y<bottom;y++){
   float fy=(y-y0+.5f)*s-.5f;int yy=int(floorf(fy));if(yy<0||yy>=i.h-1)continue;fy-=yy;V*row=&px[W*y];
   for(int x=left;x<right;x++){
    float fx=(x-x0+.5f)*s-.5f;int xx=(int)floorf(fx);if(xx<0||xx>=i.w-1)continue;fx-=xx;const B*p=i.px.data()+2*(yy*i.w+xx);
    auto bil=[&](const B* ptr){return mix(mix(ptr[0],ptr[2],fx),mix(ptr[i.w*2],ptr[i.w*2+2],fx),fy);};
    float v=c.alpha*(1/255.f);row[x]=row[x]*(1-v*bil(p+1))+color*(v*bil(p)); 
   }}}
 void plate(string id,float ax,float ay,float zoom,float bias,float k=1,int mode=0);
 void dust(int n,float speed=1,float lum=1,float span=1);
 void haze(P p,V color,float rad);
 void finish(){
  for(auto&c:copy)stamp(c);
  for(auto&cu:captions)if(t>=cu.a&&t<cu.b)stamp({"S"+to_string(cu.n),960,977,1,gate(cu.a,cu.b,t,.067f),{4.4f,4.45f,4.5f},1});
  float f=fade*4095.f;V burst=tint*flash;
  int j0=(int(t*60)*37621u);for(int i=0;i<N;i++){
   V b=(px[i]+burst)*(vign[i]*f); int n=grain[(i+j0)%(N-1)]-1;
   auto ton=[&](float v){int z=lut[clamp(int(v),0,65535)];return B(clamp(z+n*(z>8&&z<249),0,255));};
   rgb[3*i+0]=ton(b.x);rgb[3*i+1]=ton(b.y);rgb[3*i+2]=ton(b.z);
  }
 }
 void clean(float time){t=time;fill(px.begin(),px.end(),Ink);copy.clear();fade=1;flash=0;tint={.65f,.86f,1.f};}
};
