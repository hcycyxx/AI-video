#pragma once
#include "film.h"
// Orthographic distant-camera geodesic table. In Schwarzschild-radius units,
// u=1/r obeys u''=1.5u^2-u. Integration ends on escape or capture.
namespace Space{
const int P=8192, Q=640, RF=1024;
const float bc=2.59807621f;
static float rg[P+1][2*Q+2],deflect[P+1],plasma[2048][4096];
static RGBA sky[4096][4096];
struct A{float ph,ang;};
static A ua[16386];
static C lut[16384];
static float rot[2048],weights[2048];
static bool init=false;
void pre(){
 if(init)return;
 load("work/plasma.raw",plasma,sizeof plasma);load("work/sky.rgba",sky,sizeof sky);
 #pragma omp parallel for schedule(dynamic,128)
 for(int j=0;j<=P;j++){
  double b=(j+.0001)*double(bc)/RF,u=0,v=1./b,ds=PI/Q;
  bool escaped=false;deflect[j]=0;
  auto acc=[](double t){return 1.5*t*t-t;};
  for(int k=0;k<=2*Q+1;k++){
   rg[j][k]=(u>0&&u<.37&&!escaped)?min(40.,1./u):0.;
   if(escaped||u>=1.)continue;
   double a=ds*acc(u)*.5;v+=a;u+=v*ds;v+=ds*acc(u)*.5;
   if(u<=0){float D=float((k+1)*ds-u/v-M_PI);deflect[j]=sinf(D)/(1.1f+.68f*cosf(D));escaped=true;}
  }
 }
 for(int i=0;i<16384;i++){float a=i/2048.f;lut[i]={339.f*(1-expf(-.91f*powf(a,.80f))),308.f*(1-expf(-.72f*powf(a,.98f))),283.f*(1-expf(-.52f*powf(a,1.095f)))};}
 for(int i=0;i<2048;i++){
  float r=3.0f+i/2048.f*14;
  weights[i]=sm(2.96f,3.47f,r)*sm(16.97f,7.0f,r)*powf(3.6f/r,1.8f)*(1+.32f*gauss((r-3.72f)*6)+.17f*gauss((r-4.6f)*8));
 }
 init=true;
}
inline C stars(float u,float v){
 u+=8192;v+=8192;int i=int(u),j=int(v);float a=u-i,b=v-j;
 RGBA*row=sky[j&4095],*row2=sky[(j+1)&4095];int x=i&4095,y=(i+1)&4095;
 return mix(mix(C(row[x]),C(row[y]),a),mix(C(row2[x]),C(row2[y]),a),b);
}
inline float torus(float R,float angle){
 if(R<3||R>16.95f)return 0;
 float v=(R-3.f)*(2048.f/14.f);
 int y=(int)v;float dy=v-y;
 float u=angle+mix(rot[y],rot[y+1],dy)+8192;int x=(int)u;float dx=u-x;
 int xp=(x+1)&4095;x&=4095;
 float d=mix(mix(plasma[y][x],plasma[y][xp],dx),mix(plasma[y+1][x],plasma[y+1][xp],dx),dy);
 return weights[y]*(d+.16f);
}
void draw(Lens z,float t){
 pre();
 const float s=sinf(z.tilt),co=cosf(z.tilt),cr=cosf(z.roll),sr=sinf(z.roll);
 const float rcenter=1.f/z.R;
 for(int l=0;l<16386;l++){
  float yy=clamp(l/8192.f-1.f,-1.f,1.f),xx=sqrtf(1-yy*yy);
  ua[l]={atan2f(s,-co*yy)*(Q/PI),atan2f(xx*s,-yy)*(4096/TAU)};
 }
 for(int i=0;i<2048;i++)rot[i]=4096*(2+z.phase/TAU-.009f*t*powf(3.f/(3.f+14*i/2048.f),1.5f));
 const float rs=max(300.f,z.R*.86f)*z.zoom;
 #pragma omp parallel for schedule(dynamic,12)
 for(int y=0;y<H;y++){
  C*dst=frame+y*W;
  for(int x=0;x<W;x++){
   float dx=(x-z.x),dy=z.y-y;
   if(z.R<.001f){dst[x]=stars(z.sx+(x-960)*z.zoom,z.sy+(y-540)*z.zoom)*z.sky;continue;}
   float d=sqrtf(dx*dx+dy*dy+.0001f),ir=1.f/d,rad=d*rcenter;
   float qx=(dx*cr+dy*sr)*ir,qy=(-dx*sr+dy*cr)*ir;
   float a=min(rad*RF,P-.001f);int i=int(a);float fx=a-i;
   C space={1.1f,1.7f,2.6f};
   if(rad>=1.f){
    float def=(rad>8.f?.454f/rad:mix(deflect[i],deflect[i+1],fx));
    float warp=z.zoom-def*rs*ir;
    space=stars(z.sx+(z.x-960)*z.zoom+dx*warp,z.sy+(z.y-540)*z.zoom-dy*warp)*(z.sky*sm(1.f,1.009f,rad));
   }
   float light=0.f;
   if(rad<7.f){
    float ff=(qy+1)*8192;int ia=int(ff);ff-=ia;
    float ang=mix(ua[ia].ang,ua[ia+1].ang,ff)*(qx>0?1:-1);
    float pos=mix(ua[ia].ph,ua[ia+1].ph,ff);int k=int(pos);float h=pos-k;
    auto radius=[&](int b){return mix(mix(rg[i][b],rg[i][b+1],h),mix(rg[i+1][b],rg[i+1][b+1],h),fx);};
    float r=radius(k);
    float power=torus(r,ang);
    if(rad<1.88f&&rad>.965f){
      float r2=radius(k+Q);
      if(r2>2.99f&&r2<17.f)power+=.59f*torus(r2,ang+2048.f);
    }
    light=power*(1.50f-.54f*qx + .08f*qx*qx);
    float dd=(rad-1.0036f)*min(364.f,z.R*.93f);
    light+=1.47f*gauss(dd)+.22f*gauss((rad-1.005f)*34.f)+.025f*gauss((rad-1.08f)*4.f);
    float band=gauss((qy*rad+1.4f*s)/(s*2.7f+.062f));
    light+=.076f*band*sm(6.98f,.0f,rad)*sm(.16f,.85f,rad+band*.54f);
   }
   C color=lut[min(16383,int(light*2048*z.exposure))];
   float k=sm(.6f,2.4f,light)*max(-qx,0.f);
   color.b+=51*k;color.g+=10*k;
   dst[x]=space*(1.f-sat(light*1.65f))+color;
  }
 }
}
}
