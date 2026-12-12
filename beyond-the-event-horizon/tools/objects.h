#pragma once
#include "film.h"
namespace Model{
struct Material{C c;int glow;};
struct Triangle {int grp,m;V p[3],n[3];};
static Material mat[64]; static vector<Triangle> geo[2];
static float depth[N];static C reflected[N];
static bool ready=false;
void init(){if(ready)return;FILE*f=fopen("work/geometry.bin","rb");assert(f);int n;fread(&n,4,1,f);fread(mat,sizeof(Material),n,f);Triangle a;while(fread(&a,sizeof(a),1,f))geo[a.grp>1].push_back(a);fclose(f);ready=true;}
struct Camera{
 V src,at;float f,sx=960,sy=540,roll=0;
 V D,X,Y;
 void basis(){D=(at-src).unit();V xx=D.cross({0,0,1}).unit(),yy=xx.cross(D);X=xx*cosf(roll)+yy*sinf(roll);Y=xx*sinf(roll)-yy*cosf(roll);}
 V proj(V p)const{p=p-src;float d=1.f/p.dot(D);return {sx+p.dot(X)*f*d,sy+p.dot(Y)*f*d,d};}
};
struct T{V a,b,c;C q,r,s;int m;float area;};
static T raw[90000];
static constexpr int B=24;
static vector<int> strips[(H+B-1)/B];
struct Rig{
 V sun,fill,eye;float s,k,h,U;int mode;
 C shade(V p,V n,int m){
  C base=mat[m].c;
  if(mat[m].glow){float st=1;if(m==13)st=.37f+.63f*s;return base*(st*(m==12?2.1f:m==19?.74f:1.14f));}
  V e=(eye-p).unit();
  float ang=sat(e.dot(n));
  float light=n.dot(sun),side=n.dot(fill);
  float shad=mode?(.68f+.32f*sm(.37f,1.65f,p.z)):(.45f+.55f*sm(.8f,2.55f,sqrtf(p.x*p.x+p.z*p.z)+fabsf(p.y)*.245f));
  float r=sat((sun+e).unit().dot(n)),rr=r*r;rr*=rr;rr*=rr;rr*=rr;rr*=rr;
  float gloss=rr*rr;
  float gloss2=sq(sq(sat((fill+e).unit().dot(n))));gloss2*=gloss2;gloss2*=gloss2;
  float metal=m==14?.18f:(m==16||m==8?1.63f:.85f);
  float edge=sq(1-ang);
  float key=shad*k*sat(light),bounce=shad*h*sat(side);
  float ao=mode?(.13f+.05f*n.z):(.105f+.09f*n.z);
  if(mode && m==16)return C{.45f*edge,.43f*edge,.4f*edge};
  C c=base*(C{.95f,.71f,.48f}*key+C{.32f,.60f,.95f}*bounce+C{.36f,.56f,.85f}*(ao*shad))
    +(C{249,185,112}*((.34f*rr+.9f*gloss)*key)+C{100,169,246}*(.75f*gloss2*bounce))*metal
    + C{91,128,160}*(edge*(.044f+bounce*.36f)*metal)+C{255,191,109}*(edge*key*.32f*metal);
  if(mode&&p.y<.38f)c+=base*C{.16f,.56f,.78f}*(.17f*sat(n.y)*gauss((p.z-.86f)/.45f)*U);
  return c+C{1.3f,2.6f,4.3f};
 }
};
void draw(int mode,Camera cam,float t,float lights=1,float head=0){
 init();cam.basis();
 float angle=.14f*t,c=cosf(angle),s=sinf(angle),cc=cosf(head),ss=sinf(head);
 Rig rig={mode?V{-.54f,1,.47f}.unit():V{.32f,1,.47f}.unit(),mode?V{.75,-.55,.2}.unit():V{-.67,-.38,.52}.unit(),cam.src,.5f+.5f*cosf(8*t),(mode?1.15f:1.37f)*lights,mode?.41f:.67f,lights,mode};
 if(mode){if(cam.src.y>.2)memcpy(reflected,frame,sizeof(C)*N);else if(cam.src.x>.5)memcpy(reflected,frame,sizeof(C)*N);}
 for(auto&a:strips)a.clear();
 const auto& gs=geo[mode];int ct=0;
 for(const Triangle& tr:gs){
  V pos[3],nor[3];bool skip=false;
  V pp[3];
  for(int i=0;i<3;i++){V p=tr.p[i],n=tr.n[i];
   if(tr.grp==1){p={p.x*c-p.z*s,p.y,p.x*s+p.z*c};n={n.x*c-n.z*s,n.y,n.x*s+n.z*c};}
   if(tr.grp==4){p={p.x*cc-p.y*ss,p.y*cc+p.x*ss,p.z};n={n.x*cc-n.y*ss,n.y*cc+n.x*ss,n.z};}
   if(tr.grp>2)p.z+=.0045f*sinf(1.62f*t);
   pos[i]=p;nor[i]=n;pp[i]=cam.proj(p);
   if(pp[i].z<=0||pp[i].z>55){skip=true;break;}
  }if(skip)continue;
  V a=pp[0],b=pp[1],d=pp[2];
  int l=(int)min(min(a.y,b.y),d.y),u=(int)max(max(a.y,b.y),d.y);
  if(u<0||l>=H||min(min(a.x,b.x),d.x)>=W||max(max(a.x,b.x),d.x)<0)continue;
  float area=(b.x-a.x)*(d.y-a.y)-(b.y-a.y)*(d.x-a.x);
  if(fabs(area)<.021f)continue;
  if(area>0&&tr.m!=16)continue;
  C col[3];
  for(int i=0;i<3;i++)col[i]=rig.shade(pos[i],nor[i],tr.m);
  raw[ct]={a,b-a,d-a,col[0],col[1]-col[0],col[2]-col[0],tr.m,1.f/area};
  for(int i=max(0,l)/B;i<=min(H-1,u)/B;i++)strips[i].push_back(ct);
  ct++;
 }
 #pragma omp parallel for schedule(dynamic,2)
 for(int i=0;i<((H+B-1)/B);i++){
  int lo=i*B,hi=min((i+1)*B,H);
  memset(depth+lo*W,0,sizeof(float)*W*(hi-lo));
  for(int it:strips[i]){
   auto&tri=raw[it];V a=tri.a,b=tri.b,e=tri.c;
   int xl=max(0,int(ceilf(a.x+min(0.f,min(b.x,e.x))))),xh=min(W-1,int(a.x+max(0.f,max(b.x,e.x))));
   int yl=max(lo,int(ceilf(a.y+min(0.f,min(b.y,e.y))))),yh=min(hi-1,int(a.y+max(0.f,max(b.y,e.y))));
   float ir=tri.area;
   for(int y=yl;y<=yh;y++){
    float dy=y-a.y;int idx=y*W;
    for(int x=xl;x<=xh;x++){
     float dx=x-a.x;float beta=(dx*e.y-dy*e.x)*ir,gamma=(b.x*dy-b.y*dx)*ir;
     if(min(beta,gamma)<0||beta+gamma>1.00004f)continue;
     float z=a.z+b.z*beta+e.z*gamma;
     if(z<=depth[idx+x])continue;
     depth[idx+x]=z;C L=tri.q+tri.r*beta+tri.s*gamma;
     if(tri.m==16){
      int uu=int((x-960)*.872f+990+68*sinf(t*.17f)),vv=int((y-540)*.825f+522+69*sinf(t*.34f));
      C r=reflected[W*clamp(vv,0,H-1)+clamp(uu,0,W-1)];
      L=C{4,8,12}+r*C{.43f,.52f,.64f}*(.9f+L.r)+L*46;
     }
     frame[idx+x]=L;
    }
   }
  }
 }
 // Light scattering from exposed nozzles.
 if(!mode){
  float power=sat((-cam.src.y-4)*.14f);for(int i=0;i<5;i++){
   float a=i*TAU/4+PI/4;V p=cam.proj(i==4?V{0,-7.78,0}:V{1.31f*cosf(a),-7.78f,1.31f*sinf(a)});
   if(p.z>0&&power>.01f)flare(p.x,p.y,clamp(.102f*p.z*cam.f,.6f,20.f),C{54,133,244}*(power*.77f));
  }
 }
}
}
