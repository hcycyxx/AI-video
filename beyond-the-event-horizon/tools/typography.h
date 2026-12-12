#pragma once
#include "film.h"
namespace Type{
struct Glyph{int w,h;float start,end;vector<byte8>a,blur;};
static Glyph gs[64];static bool ready=false;
void init(){
 if(ready)return;FILE*f=fopen("work/glyphs.raw","rb");assert(f);int n;
 while(fread(&n,4,1,f)){auto&g=gs[n];int ok=fread(&g.w,4,4,f);assert(ok==4);
  g.a.resize(g.w*g.h);g.blur.resize(g.w*g.h);
  ok=fread(g.a.data(),1,g.a.size(),f);ok+=fread(g.blur.data(),1,g.a.size(),f);assert(ok==2*g.a.size());
 }fclose(f);ready=true;
}
void print(int id,float x,float y,float power=1,C color={223,236,247},float back=.43f){
 if(power<=.001f)return;init();auto&g=gs[id];int x0=roundf(x-.5f*g.w),y0=roundf(y-.5f*g.h);
 for(int v=max(0,-y0);v<min(g.h,H-y0);v++)for(int u=max(0,-x0);u<min(g.w,W-x0);u++){
  C& dst=frame[(v+y0)*W+u+x0];int j=v*g.w+u;
  dst=mix(dst*(1-g.blur[j]*power*(back/255.f)),color,power*(g.a[j]*(1.f/255)));
 }
}
void caption(float t){init();
 for(int i=0;i<34;i++){auto&g=gs[i];if(t<g.start||t>g.end)continue;
  float fade=sm(g.start,g.start+.075f,t)*sm(g.end,g.end-.10f,t);int x0=(W-g.w)/2,y0=H-99-g.h/2;
  for(int v=0;v<g.h;v++)for(int u=0;u<g.w;u++){
   RGB& dst=out[(v+y0)*W+u+x0];int j=v*g.w+u;
   float a=g.a[j]*fade*(1.f/255),s=(1-.975f*fade*g.blur[j]*(1.f/255))*(1-a);
   dst={(byte8)(dst.r*s+249*a),(byte8)(dst.g*s+249*a),(byte8)(dst.b*s+245*a)};
  }
 }
}
}
