#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <unistd.h>

using std::vector; using std::string; using U=uint32_t; using S=int32_t; using P=void*; using D=double;
extern "C" {
 P eglGetPlatformDisplay(unsigned,P,P);
 U eglInitialize(P,S*,S*);
 U eglChooseConfig(P,const S*,P*,S,S*);
 P eglCreateContext(P,P,P,const S*);
 P eglCreatePbufferSurface(P,P,const S*);
 U eglMakeCurrent(P,P,P,P);
 U eglGetError();
 P eglGetProcAddress(const char*);
}
template<class T> T gl(const char* n) {
 auto v=eglGetProcAddress(n);
 if(!v){fprintf(stderr,"no proc %s\n",n);exit(1);}
 return reinterpret_cast<T>(v);
}
int W,H;
U obj[262144]={};
void initgl(int width,int height,int aa) {
 W=width;H=height;
 P dpy=eglGetPlatformDisplay(0x31DD,0,0),cfg=0,ctx,sur;
 if(!dpy||!eglInitialize(dpy,0,0)){fprintf(stderr,"Cannot init EGL\n");exit(1);}
 S attr[]={0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3026,8,0x3031,aa,0x3038},n=0;
 if(!eglChooseConfig(dpy,attr,&cfg,1,&n)||!n){fprintf(stderr,"Cannot open multisample %d config\n",aa);exit(2);}
 S tex[]={0x3057,W,0x3056,H,0x3038},cp[]={0x3098,3,0x3038};
 sur=eglCreatePbufferSurface(dpy,cfg,tex);ctx=eglCreateContext(dpy,cfg,0,cp);
 if(!ctx||!sur||!eglMakeCurrent(dpy,sur,sur,ctx)){fprintf(stderr,"EGL context fail: %x\n",eglGetError());exit(3);}
 auto get=gl<const char*(*)(unsigned)>("glGetString"); fprintf(stderr,"EGL: %s %s %dx%d AA%d\n",get(0x1F01),get(0x1F02),W,H,aa);
}
vector<U> b;
U*p; U r() {return *p++;} S s(){return (S)*p++;} U o(){return obj[r()];} float f(){float v;std::memcpy(&v,p++,4);return v;}
long z(){return (long)(S)*p++;}
const void* v(){U n=*p++; if(n==0xffffffff)return nullptr; U*q=p;p+=(n+3)>>2;return q;}
void checkShader(U obj,bool prog) {
 static auto gs=gl<void(*)(U,U,S*)>("glGetShaderiv"),gp=gl<void(*)(U,U,S*)>("glGetProgramiv");
 S ok=0;
 if(prog)gp(obj,0x8b82,&ok);else gs(obj,0x8b81,&ok);
 if(!ok){char buf[8192]={};gl<void(*)(U,S,S*,char*)>(prog?"glGetProgramInfoLog":"glGetShaderInfoLog")(obj,8191,0,buf);fprintf(stderr,"ERROR: %s\n",buf);exit(4);}
}
#include "grade.inc"
int main(int argc,char**argv) {
 initgl(atoi(argv[1]),atoi(argv[2]),0);
 static auto error=gl<U(*)()>("glGetError");
 static auto read=gl<void(*)(int,int,int,int,U,U,void*)>("glReadPixels");
 U resolved=0,rb=0,srcaa=0,srccolor=0,srcz=0;
 if(atoi(argv[3])){
  gl<void(*)(int,U*)>("glGenFramebuffers")(1,&resolved);
  gl<void(*)(int,U*)>("glGenRenderbuffers")(1,&rb);
  gl<void(*)(U,U)>("glBindRenderbuffer")(0x8D41,rb);
  gl<void(*)(U,U,S,S)>("glRenderbufferStorage")(0x8D41,0x8058,W,H);
  gl<void(*)(U,U)>("glBindFramebuffer")(0x8ca9,resolved);
  gl<void(*)(U,U,U,U)>("glFramebufferRenderbuffer")(0x8ca9,0x8ce0,0x8d41,rb);
  gl<void(*)(U,U)>("glBindFramebuffer")(0x8ca9,0);
  gl<void(*)(U,U)>("glBindRenderbuffer")(0x8d41,0);
  auto genFrame=gl<void(*)(int,U*)>("glGenFramebuffers"),genRender=gl<void(*)(int,U*)>("glGenRenderbuffers");
  auto bindFrame=gl<void(*)(U,U)>("glBindFramebuffer"),bindRender=gl<void(*)(U,U)>("glBindRenderbuffer");
  auto ms=gl<void(*)(U,S,U,S,S)>("glRenderbufferStorageMultisample");
  auto attach=gl<void(*)(U,U,U,U)>("glFramebufferRenderbuffer");
  genFrame(1,&srcaa);genRender(1,&srccolor);genRender(1,&srcz);
  bindFrame(0x8d40,srcaa);
  bindRender(0x8d41,srccolor);ms(0x8d41,atoi(argv[3]),0x8058,W,H);attach(0x8d40,0x8ce0,0x8d41,srccolor);
  bindRender(0x8d41,srcz);ms(0x8d41,atoi(argv[3]),0x88f0,W,H);attach(0x8d40,0x821a,0x8d41,srcz);
  bindRender(0x8d41,0);
  fprintf(stderr,"MSAA %s status: %x\n",argv[3],gl<U(*)(U)>("glCheckFramebufferStatus")(0x8d40));
  obj[0]=0;
 
 }
 bool debug=getenv("CHECKGL");
 vector<unsigned char> pixels(W*H*4);
 int done=0;
 for(;;) {
  U bytes=0;
  if(!fread(&bytes,4,1,stdin))break;
  if(bytes%4||bytes>=1u<<29)return 9;
  b.resize(bytes>>2);
  if(bytes && fread(b.data(),1,bytes,stdin)!=bytes)return 8;
  p=b.data();auto end=p+b.size();
  while(p<end) {
   U cmd=*p++;
   switch(cmd) {
    case 0:
            if(resolved){
             gl<void(*)(U,U)>("glBindFramebuffer")(0x8ca9,resolved);
             gl<void(*)(U,U,U,U,U,U,U,U,U,U)>("glBlitFramebuffer")(0,0,W,H,0,0,W,H,0x4000,0x2600);
             gl<void(*)(U,U)>("glBindFramebuffer")(0x8ca9,0);
             gl<void(*)(U,U)>("glBindFramebuffer")(0x8ca8,resolved);
            }
            read(0,0,W,H,0x1908,0x1401,pixels.data());
            if(resolved)gl<void(*)(U,U)>("glBindFramebuffer")(0x8d40,srcaa);
            if(getenv("GRADE"))grade(pixels.data(),W,H);
            if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 7;
            ++done;break;
#include "ops.inc"
    default: fprintf(stderr,"unknown op %u (%ld of %u bytes), frame %d\n",cmd,(p-b.data())*4,bytes,done);return 5;
   }
   if(debug){U err=error();if(err){fprintf(stderr,"GL error 0x%x after cmd %u, frame %d\n",err,cmd,done);return 6;}}
  }
  if(p!=end)return 11;
 }
 fprintf(stderr,"EGL rendered %d frames\n",done);
 return 0;
}
