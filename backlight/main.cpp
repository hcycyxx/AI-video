#include <algorithm>
#include <vector>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <array>
#include <math.h>
#include <memory>
#include <utility>
using namespace std;
using u8=uint8_t;using u32=uint32_t;
constexpr int W=1920,H=1080, N=W*H, MX=3584,MY=2160;
constexpr float pi=3.14159265359f,TAU=pi*2.f;
static float t;
float sat(float f){return min(1.f,max(0.f,f));}
float sq(float f){return f*f;}
float smooth(float x){float k=sat(x);return k*k*(3.f-2.f*k);}
float ease(float a,float b,float x){return smooth((x-a)/(b-a));}
float lerp(float a,float b,float p){return a+(b-a)*p;}
float ramp(float a,float b,float k=0){return ease(a,b,t+k);}
float span(float a,float b,float c,float d){return ramp(a,b)*ramp(d,c);}
float fract(float v){return v-floorf(v);}
float beat(float base=2,float exponent=4){return expf(-fract(t*base)*exponent);}
u32 hash32(u32 x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
u32 state=12;
float rnd(){state^=state<<13;state^=state>>17;state^=state<<5;return (state>>8)*(1./16777216);}
float uni(float a,float b){return a+(b-a)*rnd();}
template<class T> struct Vec3{
 T x=0,y=0,z=0;
 Vec3()=default;
 Vec3(T a,T b,T c):x(a),y(b),z(c){}
 Vec3 operator+(const Vec3&o)const{return {x+o.x,y+o.y,z+o.z};}
 Vec3 operator-(const Vec3&o)const{return {x-o.x,y-o.y,z-o.z};}
 Vec3 operator*(float k)const{return {x*k,y*k,z*k};}
 Vec3 operator*(Vec3 b)const{return {x*b.x,y*b.y,z*b.z};}
 void operator+=(const Vec3&o){x+=o.x;y+=o.y;z+=o.z;}
 void operator*=(float o){x*=o;y*=o;z*=o;}
};
using V=Vec3<float>;
const V WHITE(1,1,1),DARK(.002,.004,.013),AMBER(1,.255,.033),GOLD(1,.47,.09),ICE(.085,.475,1),AQUA(.077,.78,1),CORAL(1,.055,.02),BLUE(.048,.16,1),TEAL(.055,.6,.67);
V mix(V a,V b,float p){return a+(b-a)*p;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
float lensq(V a){return dot(a,a);}
V norm(V a){return a*(1.f/sqrtf(.000001f+lensq(a)));}
struct R{
 float c,s;
 R(float a):c(cosf(a)),s(sinf(a)){}
 void operator()(float&x,float&y)const{float l=x*c-y*s;y=x*s+y*c;x=l;}
 V xy(V p)const{(*this)(p.x,p.y);return p;}
 V xz(V p)const{(*this)(p.x,p.z);return p;}
 V yz(V p)const{(*this)(p.y,p.z);return p;}
};
struct Camera{
 V eye,f,r,u;
 float zoom;
 Camera(V from={0,0,8},V at={},float fl=1550,float roll=0):eye(from),zoom(fl){
 f=norm(at-from);r=norm(cross(f,{0,1,0}));u=cross(r,f);auto rr=r;r=r*cosf(roll)+u*sinf(roll);u=u*cosf(roll)-rr*sinf(roll);}
 V operator()(V p){V a=p-eye;float z=dot(f,a);return {960+zoom*dot(a,r)/z,540-zoom*dot(a,u)/z,z};}
};
static V frame[N];
static float dep[N];
static V glow1[W/4*H/4],glow2[W/16*(H/16)],glow3[W/48*(H/48)];
static u8 sky[MY*MX*4],earth[MY*MX*4];
static float vignette[N],filmgrain[513*515],expLUT[65536]; 
float luminosity=1,bloom=.42f;
void pt(float xx,float yy,V c){
 if(xx<0||xx>=W-1||yy<0||yy>=H-1)return;
 int x=xx,y=yy;float u=xx-x,v=yy-y;V* p=frame+y*W+x;
 p[0]+=c*((1-u)*(1-v));p[1]+=c*(u*(1-v));p[W]+=c*((1-u)*v);p[W+1]+=c*(u*v);}
void pix(V a,V c){if(a.z>0)pt(a.x,a.y,c);}
void blob(float x,float y,float rx,float ry,V c){
 if(rx<.78f||ry<.78f){pt(x,y,c);return;}
 int x0=max(0,int(x-rx)),x1=min(W-1,int(x+rx)),y0=max(0,int(y-ry)),y1=min(H-1,int(y+ry));if(x0>x1||y0>y1)return;
 float ax=1.f/rx,ay=1.f/ry;
 for(int j=y0;j<=y1;j++){float d=1.f-sq((j-y)*ay);V* p=frame+j*W;
 for(int i=x0;i<=x1;i++){float z=max(0.f,d-sq((i-x)*ax));p[i]+=c*sq(z);}}}
void star(float x,float y,float r,V c){
 blob(x,y,r*1.25,r*1.25,c*2);blob(x,y,r*6,r*6,c*.098);
 blob(x,y,r*14,max(.9,r*.25),c*.21);blob(x,y,max(.85,r*.26),r*5.9,c*.093);}
void line(float x,float y,float a,float b,V c,float thick=1){
 if(max(x,a)<0||max(y,b)<0||min(x,a)>=W||min(y,b)>=H)return;
 float dx=a-x,dy=b-y,q=max(fabsf(dx),fabsf(dy)); if(q<.62){pt(x,y,c);return;}
 int m=ceilf(q);if(m>8500)return;
 dx/=m;dy/=m;
 if(thick<=1.1f){c*=thick;for(int i=0;i<m;i++,x+=dx,y+=dy)pt(x,y,c);}
 else{int r=(thick>3)?int(thick*.86f):2;
  c*=.8;for(int i=0;i<m;i++,x+=dx,y+=dy){for(int k=-r;k<=r;k++){
   float f=sat((.5*thick+.57)-abs(k));if(f>.002)pt(x-(dy*k),y+(dx*k),c*f);}}}
}
void ln(V a,V b,V c,float w=1){if(a.z>.02&&b.z>.02)line(a.x,a.y,b.x,b.y,c,w);}
void ray(V a,V b,V c,float w=1){
 if(a.z<=0||b.z<=0)return;
 ln(a,b,c*2,w);ln(a,b,c*.27,w*3.5);ln(a,b,c*.087,w*9.4);ln(a,b,c*.024,w*21);}
void rect(int x,int y,int w,int h,V c){
 int x0=max(0,x),x1=min(W,x+w),y0=max(0,y),y1=min(H,y+h);
 if(x0>=x1)return;
 for(int j=y0;j<y1;++j)fill(frame+j*W+x0,frame+j*W+x1,c);}
void ellipse(float cx,float cy,float r,float ry,float rot,float from,float len,V c,float thick=1,int n=180){
 R turn(rot); float x0=0,y0=0;for(int i=0;i<=n;i++){
 float a=from+len*i/n,x=r*cosf(a),y=ry*sinf(a);turn(x,y);x+=cx;y+=cy;
 if(i)line(x,y,x0,y0,c,thick);
 x0=x;y0=y;}}
struct Pass{int w,h;V* buf;};
template<int W0,int H0,int STEP,bool soft>
void down(V* src,V* dst){
 for(int j=0;j<H0/STEP;j++)for(int i=0;i<W0/STEP;i++){
  V c;
  for(int y=j*STEP;y<(j+1)*STEP;y++){
   V* p=src+y*W0+i*STEP;
   for(int x=0;x<STEP;x++)c+=p[x];
  }
  c*=1.f/(STEP*STEP);
  if(soft)c*=sat((c.x+c.y+c.z)*2.75f-.19f);
  dst[j*(W0/STEP)+i]=c;
 }}
static V tmpb[W*H/16];
template<int sw,int sh>void boxblur(V* src,int r){
 float d=1.f/(r*2+1);
 for(int y=0;y<sh;++y){V* p=src+y*sw;V sum=p[0]*(r+1);
 for(int k=1;k<=r;k++)sum+=p[k];
 for(int x=0;x<sw;x++){
  tmpb[y*sw+x]=sum*d;
  sum+=p[min(sw-1,x+r+1)]-p[max(0,x-r)];
 }}
 for(int x=0;x<sw;x++){V* p=tmpb+x;V sum=p[0]*(r+1);for(int y=1;y<=r;y++)sum+=p[y*sw];
 for(int y=0;y<sh;y++){
 src[y*sw+x]=sum*d;
 sum+=p[min(sh-1,y+r+1)*sw]-p[max(0,y-r)*sw];
 }}}
template<int sw,int sh> void up(V* src,V* dst,int s,int dw,int dh,float brightness){
 V col[sw+1];float is=1.f/s;
 for(int y=0;y<dh;y++){float yy=(y+.5f)*is-.5f;int k=clamp(int(yy),0,sh-2);float a=sat(yy-k);
 for(int j=0;j<sw;++j)col[j]=mix(src[k*sw+j],src[(k+1)*sw+j],a)*brightness;col[sw]=col[sw-1];
 V* p=dst+y*dw;
 for(int x=0;x<dw;x++){float xx=max(0.f,(x+.5f)*is-.5f);int i=min(sw-1,int(xx));p[x]+=mix(col[i],col[i+1],xx-i);}
 }}
static float flicker=1;
void finish(u8* out){
 if(bloom>0){
 down<W,H,4,true>(frame,glow1);
 down<W/4,H/4,4,false>(glow1,glow2);
 down<W/16,H/16,3,false>(glow2,glow3);
 boxblur<W/48,H/48>(glow3,2);boxblur<W/48,H/48>(glow3,1);
 boxblur<W/16,H/16>(glow2,2);boxblur<W/16,H/16>(glow2,1);
 up<W/48,H/48>(glow3,glow2,3,W/16,H/16,.97);
 boxblur<W/4,H/4>(glow1,2);boxblur<W/4,H/4>(glow1,1);
 up<W/16,H/16>(glow2,glow1,4,W/4,H/4,.86);
 up<W/4,H/4>(glow1,frame,4,W,H,bloom);
 }
 float q=luminosity*3150;
 for(int y=0;y<H;y++){
  int offset=(y*1093+int(t*60)*9131)%257987;float* grain=filmgrain+offset;
  for(int x=0;x<W;x++){
   int i=x+y*W; V s=frame[i];float gn=grain[x],k=q*vignette[i];
   auto tone=[&](float z)->u8{return u8(expLUT[clamp(int(z*k),0,65535)]+gn);};
   out[i*4+0]=tone(s.z);out[i*4+1]=tone(s.y);out[i*4+2]=tone(s.x);out[i*4+3]=255;
  }
 }}
void init(){
 FILE*f=fopen("nebula.raw","rb");fread(sky,1,sizeof(sky),f);fclose(f);
 f=fopen("planet.raw","rb");fread(earth,1,sizeof(earth),f);fclose(f);
 for(int i=0;i<N;i++){float x=(i%W-960)/960.f,y=(i/W-540)/540.f;vignette[i]=.99-.177*(x*x+y*y);}
 for(auto &f:filmgrain)f=(rnd()+rnd()-1)*1.42+.47;
 for(int i=0;i<65536;i++){float z=i/3150.f;float s=(z*(2.51*z+.072))/(z*(2.43*z+.63)+.25);expLUT[i]=min(253.f,1.1f+251.7f*sqrtf(sat(s)));}
}
V tx(u8* src,float x,float y){
 // approx 2x2 bilinear
 int i=int(x),j=int(y);u8* p=src+(i+j*MX)*4;float dx=x-i,dy=y-j;
 auto sample=[](u8*p)->V{return V{float(p[0]),float(p[1]),float(p[2])};};
 return mix(mix(sample(p),sample(p+4),dx),mix(sample(p+MX*4),sample(p+MX*4+4),dx),dy)*(1.f/255.f);
}
void space(float ox,float oy,float zoom,float weight,float roll=0,V bias=DARK){
 R turn(roll);
 float c=turn.c*zoom,s=turn.s*zoom;
 for(int j=0;j<H;j++){
 V*p=frame+j*W;float x=ox-960*c-(j-540)*s,y=oy-960*s+(j-540)*c;
 for(int i=0;i<W;i++,x+=c,y+=s){
  V u=tx(sky,clamp(x,0.f,float(MX-2)),clamp(y,0.f,float(MY-2)));
  p[i]=bias+u*u*weight+u*(weight*.091);
 }}
 state=91610;
 for(int i=0;i<10800;i++){
 float x=uni(30,3500)-ox,y=uni(60,2150)-oy;
 float u=(x*c+y*s)/sq(zoom)+960,v=(y*c-x*s)/sq(zoom)+540;
 float b=rnd(),l=rnd(),r=rnd();
 if(u<-25||u>=W+25||v<-25||v>=H+25)continue;
 V co=mix(V(.39,.73,1),V(1,.79,.47),r);
 co*=weight*4*(.038+sq(sq(l))*1.15)*(.91+.09*sinf(t*(r*3+.6)+u));
 if(b<.015)star(u,v,1.42+r*1.18,co*1.8);else pt(u,v,co);
 }}
void flare(float x,float y,V co,float radius,float bright){
 V c=co*bright;float d2=radius*radius;
 // radiant core and atmosphere
 for(int j=max(0,int(y-radius*3));j<min(H,int(y+radius*3));j++){
 float v=sq(j-y);V*p=frame+j*W;
 for(int i=max(0,int(x-radius*3));i<min(W,int(x+radius*3));i++){
 float d=(sq(i-x)+v)/d2;
 p[i]+=c*(.033f/(.0017f+d)+.055f*sq(sat(1-d*.124f)));
 }}
 blob(x,y,radius*.076,radius*.076,(co+WHITE)*bright*10);
 blob(x,y,radius*3,radius*.018,c*.58);blob(x,y,radius*7,max(1.6f,radius*.007f),c*.76);
 blob(x,y,radius*4,max(3.f,radius*.044f),mix(co,ICE,.55)*bright*.098);
 blob(x,y,radius*.011,radius*.72,c*.55);
 float dx=960-x,dy=540-y;
 for(float k:{1.18f,1.22f,1.37f,1.49f,1.91f,2.08f}){float xx=x+k*dx,yy=y+k*dy,r=radius*.2*sq(k-.77);
 V p=mix(ICE,co,fract(k*7))*bright;
 blob(xx,yy,r,r,p*.026);ellipse(xx,yy,r,r,0,0,TAU,p*.026,1.f,90);
 }}
#include "orbit.cpp"
#include "urban.cpp"
#include "holo.cpp"
#include "mirror.cpp"
extern "C" void render(float sec,u8*buf){
 static bool first=true;if(first){init();first=false;}
 t=sec;state=439;luminosity=1;bloom=.39;
 if(t<8)orbit(t);
 else if(t<22)iris(t-8,0);
 else if(t<30)urban(t-22,0);
 else if(t<40)world(t-30);
 else if(t<48)dialog(t-40);
 else if(t<54)world(t-48+10);
 else if(t<64)terrain(t-54);
 else if(t<84)mirror(t-64);
 else if(t<104.5)urban(t-84,1);
 else if(t<114)terrain(t-104.5+10);
 else iris(t-114,1);
 finish(buf);
}
