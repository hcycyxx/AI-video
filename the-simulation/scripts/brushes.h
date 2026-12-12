// Wet asphalt. A cinematic CPU rasterizer: perspective-guided stroke, sampled
// material and illumination with a floating-point colour buffer.
#pragma once
static float fsq(float x){return x*x;}
static float fall(float x){return 1.f/(1.f+x*x);}
static float fast(float a){return a<0?0:(a>1?1:a);}
struct Brush:Lens {
 static constexpr V dark={.005f,.016f,.025f},aqua={.127f,.64f,.68f},orange={1.82f,.66f,.172f},light={1.21f,1.36f,1.31f};
 vector<V> scratch;
 vector<float> mat;
 Brush():scratch(N),mat(1024*1024){
   for(int y=0;y<1024;y++)for(int x=0;x<1024;x++){
    float r=noise(x*.077f,y*.066f),j=noise(y*.029f,x*.026f);
    mat[x+1024*y]=.44f*noise(x*.006f+3*r,y*.007f+1.8f*j)+.25f*noise(x*.018f+j,y*.016f-r)+.157f*r+.086f*noise(y*.168f,x*.166f)+.042f*noise(x*.39f,y*.35f)+.025f*R(x+y*1024);
   }
 }
 inline float tile(float x,float y){return mat[(int(x)&1023)+((int(y)&1023)<<10)];}
 inline void box(float x,float y,float a,float b,V color,float alpha=1){
   int x0=max(0,int(x)),x1=min(W,int(a)),y0=max(0,int(y)),y1=min(H,int(b));
   if(x0>=x1||y0>=y1)return;
   if(alpha>=.999f){for(int v=y0;v<y1;v++)fill(&px[v*W+x0],px.data()+v*W+x1,color);}
   else {V z=color*alpha;float k=1-alpha;for(int v=y0;v<y1;v++){V*q=&px[v*W];for(int u=x0;u<x1;u++)q[u]=q[u]*k+z;}}
 }
 inline void ell(P p,float a,float b,V color,float alpha=1.f){
   if(!p.good()||a<.1f||b<.1f||p.x+a<0||p.x-a>=W||p.y+b<0||p.y-b>=H)return;
   int y0=max(0,int(p.y-b)),y1=min(H-1,int(p.y+b));float by=1.f/b;
   for(int y=y0;y<=y1;y++){
    float wi=a*sqrtf(max(0.f,1.f-sq((y-p.y)*by)));
    int x0=max(0,int(p.x-wi)),x1=min(W,int(p.x+wi));
    if(x1<=x0)continue;
    V*r=px.data()+y*W;
    if(alpha>.999f)fill(r+x0,r+x1,color);
    else for(int x=x0;x<x1;x++)r[x]=mix(r[x],color,alpha);
   }
 }
 inline void poly(P *p,int n,V c,float a=1){
  float x0=1.e9f,x1=-x0,y0=x0,y1=-x0;
  for(int k=0;k<n;k++){x0=min(x0,p[k].x);x1=max(x1,p[k].x);y0=min(y0,p[k].y);y1=max(y1,p[k].y);}
  if(x1<0||x0>=W||y1<0||y0>=H)return;
  int start=max(0,(int)ceilf(y0-.5f)),end=min(H,(int)ceilf(y1-.5f));
  for(int v=start;v<end;v++){
   float y=v+.5f,l=x1,r=x0;
   for(int k=0,j=n-1;k<n;j=k++){
    auto A=p[k],B=p[j];
    if((A.y<=y&&y<B.y)||(B.y<=y&&y<A.y)){float xi=A.x+(y-A.y)*(B.x-A.x)/(B.y-A.y);l=min(l,xi);r=max(r,xi);}
   }
   int low=max(0,int(l+.5f)),high=min(W,int(r+.5f));if(low>=high)continue;
   V*row=px.data()+v*W;
   if(a>=.999f)fill(row+low,row+high,c);
   else for(int x=low;x<high;x++)row[x]=mix(row[x],c,a);
  }
 }
 inline void quad(P n,P m,P o,P p,V c,float a=1){
   if(!n.good()||!m.good()||!o.good()||!p.good())return;
   P v[]={n,m,o,p};poly(v,4,c,a);
 }
 inline void tri(P n,P m,P o,V c,float a=1){
   if(!n.good()||!m.good()||!o.good())return;
   P v[]={n,m,o};poly(v,3,c,a);
 }
 inline void stroke(P a,P b,float wa,float wb,V c,float opacity=1){
   if(!a.good()||!b.good())return;
   float x=a.y-b.y,y=b.x-a.x,r=1.f/sqrtf(max(.001f,x*x+y*y));
   x*=r*.5f;y*=r*.5f;
   quad(a.off(-x*wa,-y*wa),b.off(-x*wb,-y*wb),b.off(x*wb,y*wb),a.off(x*wa,y*wa),c,opacity);
 }
 inline void rod(P a,P b,float w,V c,float alpha=1){stroke(a,b,w,w,c,alpha);}
 inline void cube(const Cam&C,V p,V e,V top,V front,V side){
   float a=p.x-e.x,b=p.x+e.x,q=p.z-e.z,w=p.z+e.z,l=p.y-e.y,h=p.y+e.y;
   float f=C.o.z<p.z?q:w,s=C.o.x<p.x?a:b;
   P u=C({s,h,q}),v=C({s,h,w});
   quad(u,v,C({s,l,w}),C({s,l,q}),side);
   quad(C({a,h,f}),C({b,h,f}),C({b,l,f}),C({a,l,f}),front);
   if(C.o.y>h)quad(C({a,h,q}),C({a,h,w}),C({b,h,w}),C({b,h,q}),top);
 }
 inline V air(V a,float z,float e=.021f)const{
  return mix(a,{.29f,.437f,.493f},.877f*(1.f-expf(-e*z)));
 }
 inline void grade(float r=1){
  for(int j=0;j<N;j++){V&col=px[j];col=col*r;}
 }
 inline void flashcut(float a,float b=.24f,float lum=.092f){
   flash+=lum*fall((t-a)/b);
 }
 inline void bitshatter(float strength,float offset,int seed=13){
  if(strength<.001)return;
  V linebuf[W];
  for(int y=0;y<H;y++){
    float k=R(y/17,seed);
    if(k<.52f)continue;
    V*m=px.data()+W*y;
    int off=(int)(strength*(rn(y/17,seed+6)*156+28*rn(y/3,seed+4)));
    copy_n(m,W,linebuf);
    int d=int(strength*offset);
    for(int x=0;x<W;x++){
     int n=x+off;
     V c=linebuf[clamp(n,0,W-1)];c.x=linebuf[clamp(n+d,0,W-1)].x;c.z=linebuf[clamp(n-d,0,W-1)].z;
     m[x]=c*(1.f+strength*(k-.62f)*.51f);
    }
  }
 }
};

