#pragma once
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
#include <cstring>
#include <string>
#include <random>
#include <cassert>
#include <omp.h>
#include <chrono>
using namespace std;
using byte8=unsigned char;
const int W=1920,H=1080,N=W*H; const float PI=3.14159265358979f,TAU=2*PI;
inline float sat(float x){return min(max(x,0.f),1.f);}
inline float sq(float a){return a*a;}
inline float smooth(float a){a=sat(a);return a*a*(3-2*a);}
inline float sm(float a,float b,float x){return smooth((x-a)/(b-a));}
inline float mix(float a,float b,float x){return a+(b-a)*x;}
inline float fract(float x){return x-floorf(x);}
inline float gauss(float x){return 1.f/sq(1+.5f*x*x);}
struct C{
 float r=0,g=0,b=0;
 C operator*(float a)const{return {r*a,g*a,b*a};}
 C operator*(C a)const{return {r*a.r,g*a.g,b*a.b};}
 C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}
 C operator-(C a)const{return {r-a.r,g-a.g,b-a.b};}
 void operator+=(C q){r+=q.r;g+=q.g;b+=q.b;}
};
inline C mix(C a,C b,float t){return a+(b-a)*t;}
struct V{
 float x=0,y=0,z=0;
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator/(float a)const{return {x/a,y/a,z/a};}
 V operator+(V q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(V q)const{return {x-q.x,y-q.y,z-q.z};}
 V operator-()const{return {-x,-y,-z};}
 float dot(V q)const{return x*q.x+y*q.y+z*q.z;}
 V cross(V q)const{return {y*q.z-z*q.y,z*q.x-x*q.z,x*q.y-y*q.x};}
 float norm()const{return sqrtf(dot(*this));} V unit()const{return *this/max(norm(),1.e-10f);}
 V rz(float a)const{return {x*cosf(a)-y*sinf(a),x*sinf(a)+y*cosf(a),z};}
 V ry(float a)const{return {x*cosf(a)-z*sinf(a),y,x*sinf(a)+z*cosf(a)};}
 V rx(float a)const{return {x,y*cosf(a)-z*sinf(a),y*sinf(a)+z*cosf(a)};}
};
inline V mix(V a,V b,float u){return a+(b-a)*u;}
static C *frame=new C[N];
struct RGB{byte8 r,g,b;};
static RGB out[N];
struct RGBA{byte8 r,g,b,a;operator C()const{return {float(r),float(g),float(b)};}};
void load(const char*p,void*a,size_t n){FILE*f=fopen(p,"rb");if(!f){perror(p);exit(2);}size_t k=fread(a,1,n,f);if(k!=n){fprintf(stderr,"file short: %s\n",p);exit(2);}fclose(f);}
inline void add(int x,int y,C c){if(unsigned(x)<W&&unsigned(y)<H)frame[y*W+x]+=c;}
inline void put(float x,float y,C c){int u=(int)x,v=(int)y;float a=x-u,b=y-v;if(unsigned(u)<W-1&&unsigned(v)<H-1){C*p=frame+v*W+u;*p+=c*((1-a)*(1-b));p[1]+=c*(a*(1-b));p[W]+=c*((1-a)*b);p[W+1]+=c*(a*b);}}
inline void orb(float x,float y,float R,C c){if(R<=.76f){put(x,y,c);return;}int m=max(0,int(x-2.7f*R)),M=min(W-1,int(x+2.7f*R)),k=max(0,int(y-2.7f*R)),K=min(H-1,int(y+2.7f*R));float ir=.9f/(R*R);for(int j=k;j<=K;j++)for(int i=m;i<=M;i++){float d=ir*(sq(x-i)+sq(y-j));frame[j*W+i]+=c*((sat(1-.15f*d))/sq(1+d));}}
void flare(float x,float y,float R,C c){orb(x,y,R*1.8f,c*2);orb(x,y,R*6,c*.55f);orb(x,y,R*22,c*.24f);int r=int(R*48);for(int j=max(0,int(y-R*4));j<=min(H-1,int(y+R*4));j++)for(int i=max(0,int(x-r));i<=min(W-1,int(x+r));i++){float f=(sq((y-j)/R)*4+sq((x-i)/R)*.007f);frame[j*W+i]+=c*(.67f/(1+f));}}
inline void line(float x,float y,float a,float b,C c){float dx=a-x,dy=b-y;if(max(x,a)<0||min(x,a)>=W||max(y,b)<0||min(y,b)>=H)return;int n=max(1,int(max(abs(dx),abs(dy))));if(n>15000)return;dx/=n;dy/=n;for(int i=0;i<n;i++,x+=dx,y+=dy)put(x,y,c);}
struct Lens{float x,y,R,tilt,roll,sx=2148,sy=2070,zoom=1,exposure=1,sky=1,phase=0;};
