#include "lens.h"
inline float noise(float x,float y){int i=floorf(x),j=floorf(y);float u=sm(x-i),v=sm(y-j);int k=i+413*j;return mix(mix(R(k),R(k+1),u),mix(R(k+413),R(k+414),u),v);}
float nebula[480*270];
void seedSky(){
 for(int y=0;y<270;y++)for(int x=0;x<480;x++){
  float u=x*.009f,v=y*.012f;float f=0,w=1;
  for(int i=0;i<7;i++){float a=noise(u,v);f+=w*a;w*=.62f;float q=u*1.77f+v*1.18f;v=v*1.77f-u*1.18f;u=q;}
  nebula[480*y+x]=.1f+.56f*f*f;
 }}
void Lens::haze(P p,V c,float rad){
 const int stride=4;float X=16.f/sq(rad),Y=16.f/sq(rad*.76f);
 float a[271][481];
 for(int y=0;y<=270;y++)for(int x=0;x<=480;x++){
  float u=x-p.x*.25f,v=y-p.y*.25f;
  float n=nebula[480*(min(y,269))+min(x,479)];a[y][x]=n/(1+sq(u)*X+sq(v)*Y);
 }
 for(int y=0;y<H;y++){
  V*row=&px[y*W];for(int x=0;x<480;x++){
   int j=y/4;float f=(y%4)*.25f;float m=mix(a[j][x],a[j+1][x],f),n=mix(a[j][x+1],a[j+1][x+1],f);float d=(n-m)*.25f;
   row[x*4]+=c*m;row[x*4+1]+=c*(m+d);row[x*4+2]+=c*(m+2*d);row[x*4+3]+=c*(m+3*d);
  }}
}
void Lens::dust(int n,float speed,float lum,float span){
 for(int i=0;i<n;i++){
  float z=R(i,12),tt=t*speed;
  float x=frac(R(i,11)+tt*(z+.1f)*.007f+.021f*sinf(i+tt*.19f))*(W+300)-150,y=frac(R(i,14)-tt*(z+.15f)*.031f+.012f*cosf(i+tt*.67f))*(H+300)-150;
  float alpha=lum*(.7f+.3f*sinf(i+2.12f*tt))*(.35f+.65f*R(i,19));
  V col=(i%9==1?Gold:Ice)*alpha;
  if(z>.96f)dot({x,y},col*.046f,span*(10+48*R(i,77)));
  else if(z>.8f)dot({x,y},col*.31f,span*(2+5*R(i,107)));
  else dot({x,y},col*.8f,span*1.1f);
 }}
void Lens::plate(string id,float ax,float ay,float zoom,float bias,float k,int mode){
 auto&i=get(id);int w=i.w,h=i.h;float s=w/(W*zoom);float u=ax*w-s*960,v=ay*h-s*540;
 float ctab[256];for(int l=0;l<256;l++)ctab[l]=-logf(1-l/257.f)*k*1.045f;
 for(int y=0;y<H;y++){
  float yy=clamp(v+s*y,0.f,float(h-1.01f));int iy=int(yy);float fy=yy-iy;
  float parallax=sm((float(y)/H-.25f)*1.42f);
  float p=u+parallax*bias; 
  if(mode==1)p+=.73f*S(604.f,826.f,float(y))*sinf(y*.21f+3.23f*t);
  if(mode==2)p+=.6f*S(365.f,940.f,float(y))*sinf(y*.24f+3.4f*t);
  if(mode==3)p+=.65f*sinf(y*.086f+1.66f*t);
  V*row=&px[y*W];const B*r0=i.px.data()+3*w*iy;const B*r1=r0+3*w;
  for(int x=0;x<W;x++){
   float xx=clamp(p+x*s,0.f,float(w-1.01f));int ix=int(xx);float fx=xx-ix;
   const B*f=r0+ix*3,*g=r1+ix*3;
   auto at=[&](int n){return ctab[int(.5f+mix(mix(f[n],f[n+3],fx),mix(g[n],g[n+3],fx),fy))];};
   row[x]={at(0),at(1),at(2)};
  }
 }}
