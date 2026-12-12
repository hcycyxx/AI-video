// A S T R A   /   Beyond Imagination
// All objects & light in this story are made here, including every blade of the iris.
// CPU scan converter, no downloaded models, no footage. The variable t is in seconds.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
constexpr float pi=3.14159265359f,tau=2*pi;
constexpr int W=1920,H=1080,N=W*H;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator/(float b)const{return *this*(1/b);}
 void operator+=(V b){*this=*this+b;}
 void operator*=(float f){*this=*this*f;}
};
inline V operator*(float b,V a){return a*b;}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float len(V a){return sqrtf(dot(a,a));}
V norm(V a){return a/max(1e-6f,len(a));}
V Rx(V a,float b){float s=sinf(b),c=cosf(b);return {a.x,c*a.y-s*a.z,c*a.z+s*a.y};}
V Ry(V a,float b){float s=sinf(b),c=cosf(b);return {c*a.x+s*a.z,a.y,c*a.z-s*a.x};}
V Rz(V a,float b){float s=sinf(b),c=cosf(b);return {c*a.x-s*a.y,c*a.y+s*a.x,a.z};}
template<class T> T mix(T a,T b,float x){return a+(b-a)*x;}
float sq(float f){return f*f;}
float sat(float v){return clamp(v,0.f,1.f);}
float fr(float v){return v-floorf(v);}
float S(float a,float b,float t){t=sat((t-a)/(b-a));return t*t*(3-2*t);}
float bell(float x){return 1/(1+x*x);}
float cube(float x){return x*x*x;}
float power8(float x){x*=x;x*=x;return x*x;}
unsigned int hash32(unsigned int n){n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;return n^(n>>16);}
float r(int i){return hash32(unsigned(i))*2.32830643654e-10f;}
float noise(float u,int seed=0){int i=int(floorf(u));return mix(r(seed+i),r(seed+i+1),S(0,1,u-i));}
float ns(float u,float v,int seed=0){int j=int(floorf(v));return mix(noise(u,seed+j*887),noise(u,seed+(j+1)*887),S(0,1,v-j));}
constexpr V ivory{1.f,.934f,.805f},white{1,1,1},honey{1,.61f,.255f},copper{.85f,.388f,.16f},azure{.38f,.80f,.97f},mint{.235f,.87f,.829f},night{.008f,.020f,.045f},ink{.036f,.103f,.142f},iron{.075f,.18f,.215f};
struct Mask{
 int w=0,h=0; vector<unsigned char>d;
 void load(string file){ifstream f("type/"+file+".bin",ios::binary); if(!f){cerr<<"Missing type "<<file<<endl;exit(2);}f.read((char*)&w,4);f.read((char*)&h,4);d.resize(w*h);f.read((char*)&d[0],d.size());}
} caption[20];
const char* words[]={"ask","wish","curve","wind","place","sky","myname","last","logo","eng","version","cncover","astcover","cnend"};
struct Cam{
 V view,U,B,T; float d,F,ox,oy;
 void set(float az,float el,float dist,float F_,float x=960,float y=540,float roll=0,V cent={}){
 view={sinf(az)*cosf(el),sinf(el),cosf(az)*cosf(el)};V a{cosf(az),0,-sinf(az)},b=cross(view,a);U=a*cosf(roll)+b*sinf(roll);B=b*cosf(roll)-a*sinf(roll);T=cent;F=F_;ox=x;oy=y;d=dist;
 }
 V proj(V a){a=a-T;float z=d-dot(view,a);if(z<=.035f)return {-100000,-100000,-1};return {ox+dot(U,a)*F/z,oy-dot(B,a)*F/z,1/z};}
};
struct P{V q,c;};
struct Frame{
 vector<V> img; vector<float> depth; vector<unsigned char>rgb; Cam cam; float t;int idx;
 Frame():img(N),depth(N),rgb(N*3){}
 inline void put(int x,int y,V c,float a,bool add){if(unsigned(x)<W&&unsigned(y)<H){V &d=img[y*W+x];if(add)d+=c*a;else d=mix(d,c,a);}}
 // Analytic discs, thin illuminated strokes and text coverage masks.
 void dot2(float x,float y,float rad,V c,bool add=true,float alpha=1){
 if(rad<.04f||x+rad<-1||x-rad>W||y+rad<-1||y-rad>H)return;
 int j0=max(0,(int)floorf(y-rad)),j1=min(H-1,(int)ceilf(y+rad));float a=rad+.5f;
 for(int j=j0;j<=j1;j++){float d=a*a-sq(j-y);if(d<=0)continue;float rw=sqrtf(d);
 for(int i=max(0,int(x-rw));i<=min(W-1,int(x+rw+1));i++)put(i,j,c,alpha*sat((d-sq(i-x))/(rad*2+.01f)),add);}
 }
 void halo(float x,float y,float rad,V col,float squeeze=1){
 if(rad<1)return;
 int a=max(0,int(y-rad*squeeze)),b=min(H-1,int(y+rad*squeeze)),l=max(0,int(x-rad)),h=min(W-1,int(x+rad));
 for(int j=a;j<=b;j++){float d=1-sq((j-y)/(rad*squeeze));for(int i=l;i<=h;i++){float f=max(0.f,d-sq((i-x)/rad));img[j*W+i]+=col*sq(sq(f));}}
 }
 void shine(float x,float y,float amp,V c,float size=1){if(amp<.001f)return;c*=amp;dot2(x,y,2.f*size,c*2);halo(x,y,35*size,c*.43f);halo(x,y,215*size,c*.13f,.038f);halo(x,y,260*size,c*.12f,.012f);halo(x,y,140*size,c*.12f); }
 void seg(V p,V q,float width,V col,bool add=true,bool ztest=false,float opacity=1){
 if(width<.02f||min(p.x,q.x)>W+width||min(p.y,q.y)>H+width||max(p.x,q.x)<-width||max(p.y,q.y)<-width||p.z<0||q.z<0)return;
 bool sw=fabsf(p.x-q.x)<fabsf(p.y-q.y);if(sw){swap(p.x,p.y);swap(q.x,q.y);}if(p.x>q.x)swap(p,q);
 float dx=q.x-p.x,dy=q.y-p.y;if(dx<.3f)return;
 float f=dy/dx,dz=(q.z-p.z)/dx,ww=width*.5f*sqrtf(1+f*f);int tw=sw?H:W,th=sw?W:H;
 int start=max(0,(int)floorf(p.x+.5f)),end=min(tw,(int)floorf(q.x+.5f));
 for(int a=start;a<end;a++){
 float v=p.y+(a-p.x)*f,z=p.z+(a-p.x)*dz;int lo=max(0,int(floorf(v-ww+.5f))),hi=min(th-1,int(v+ww+.5f));
 for(int b=lo;b<=hi;b++){int k=sw?a*W+b:b*W+a;if(ztest&&depth[k]>z*1.0016f)continue;float cov=opacity*min(ww*2,max(0.f,min(1.f,ww+.5f-fabsf(b-v))));if(add)img[k]+=col*cov;else img[k]=mix(img[k],col,cov);}
 }}
 void tri(P a,P b,P c,bool ztest=true){
 if(min(a.q.z,min(b.q.z,c.q.z))<0)return;
 if(b.q.y<a.q.y)swap(a,b);if(c.q.y<a.q.y)swap(c,a);if(c.q.y<b.q.y)swap(c,b);
 if(c.q.y<0||a.q.y>=H||c.q.y-a.q.y<.01f||max(a.q.x,max(b.q.x,c.q.x))<0||min(a.q.x,min(b.q.x,c.q.x))>=W)return;
 int st=max(0,int(ceilf(a.q.y))),en=min(H,int(ceilf(c.q.y)));float is=1/(c.q.y-a.q.y);
 for(int y=st;y<en;y++){
 bool f=y<b.q.y;P &m=f?a:b,&n=f?b:c;
 float s=(y-a.q.y)*is,t=(y-m.q.y)/max(1e-6f,n.q.y-m.q.y);V l=mix(a.q,c.q,s),r=mix(m.q,n.q,t),u=mix(a.c,c.c,s),v=mix(m.c,n.c,t);if(l.x>r.x){swap(l,r);swap(u,v);}
 int x0=max(0,int(ceilf(l.x))),x1=min(W,int(ceilf(r.x)));if(x0>=x1)continue;
 float inv=1.f/max(.001f,r.x-l.x),dz=(r.z-l.z)*inv,z=l.z+dz*(x0-l.x);V dc=(v-u)*inv,cc=u+dc*(x0-l.x);
 for(int k=y*W+x0,k1=y*W+x1;k<k1;k++,z+=dz,cc+=dc){if(!ztest||z>depth[k]){if(ztest)depth[k]=z;img[k]=cc;}}
 }}
 void quad(P a,P b,P c,P d,bool test=true){tri(a,b,c,test);tri(a,c,d,test);}
 V pr(V a){return cam.proj(a);}
 void label(int id,float x,float y,V col,float alpha,float scale=1.f,float reveal=1.f){
 auto &g=caption[id];if(alpha<.001f)return;float l=x-g.w*scale*.5f,top=y-g.h*scale*.5f;int a=max(0,int(l)),b=min(W-1,int(l+(g.w-1)*scale)),d=max(0,int(top)),e=min(H-1,int(top+(g.h-1)*scale));
 for(int j=d;j<=e;j++){float v=(j-top)/scale;if(v<0||v>=g.h-1)continue;int k=int(v)*g.w;float vf=v-int(v);for(int i=a;i<=b;i++){float u=(i-l)/scale;if(u<0||u>=g.w-1)continue;int m=k+int(u);float uf=u-int(u);float val=mix(mix(float(g.d[m]),float(g.d[m+1]),uf),mix(float(g.d[m+g.w]),float(g.d[m+g.w+1]),uf),vf)*(alpha/255.f);if(reveal<.999f)val*=S(0.f,.09f,reveal*1.1f-u/g.w);if(val>0)put(i,j,col,val,false);}}
 }
 void say(int id,float a,float b,float x=960,float y=948,float factor=1.f){
 float s=S(a,a+.56f,t)*S(b,b-.45f,t);if(s<=0)return;float f=(t-a)/(b-a);float yy=y+9*(1-S(a,a+.7f,t))-3*f;
 float wipe=S(a-.23f,a+.75f,t);
 if(y>895&&id==3){for(int j=777;j<H;j++)for(int i=0;i<W;i++)img[j*W+i]*=1-.785f*s*S(777,951,j)*S(128,566,i)*S(W-128,W-566,i);}
 label(id,x,yy+3,night,.92f*s,factor,wipe);label(id,x,yy,{1.01,.979,.90},s,factor,wipe);
 }
 void starfield(float tone=1);
 void iris();
 void quill();
 void orbit(float u,float mult=1);
 void motion();
 void sky();
 void afterglow();
 void cover();
 void post(float exposure);
 void render(int f,bool cover=false);
 void bird(float cycle,float spread,float build,float bank,float pitch,float turn,float heat);
};
void Frame::starfield(float tone){
 for(int y=0;y<H;y++){float dy=sq((y-530)/600.f);for(int x=0;x<W;x++){float dx=sq((x-960)/1040.f);float n=sq(sat(1-dx*.54f-dy*.56f));img[y*W+x]=tone*(night+V{.026f,.091f,.123f}*n);}}
 halo(620+420*cosf(.21*t),390,890,azure*(.054f*tone),.82f);
 halo(1160-300*sinf(.33*t),635,1050,honey*(.037f*tone),.6f);
 for(int i=0;i<1670;i++){float d=r(15+i*7),z=sq(d),s=r(i*7+4)*tau,x=fr(r(i*7+123)+(t*.004f*(1+z)))*W,y=fr(r(i*7+575)-t*.0021f*(1+z)+.009f*sinf(s+t*.8f))*H;
 float v=(.085f+.44f*power8(z))*(.67f+.33f*sinf(t*2+s))*tone;V col=mix(azure,ivory,r(88+7*i));dot2(x,y,.42f+.78f*d,col*v);
 if(d>.97f)halo(x,y,8,col*v*.24f);}
}


void Frame::iris(){
 fill(img.begin(),img.end(),night);
 float p=S(-.5f,4.8f,t),go=S(4.26f,5.2f,t),cc=S(-.1f,2.4f,t);
 float ox=mix(1270.f,940.f,p)-65*sinf(t*1.5f),oy=500+50*cosf(t*.81f),R=(555-190*cc+85*S(2.5f,4.86f,t))*(1+5*sq(go)),pupil=.275f+.086f*sinf(t*1.42f)+.18f*go;
 auto coord=[&](float a,float rr){return V{ox+cosf(a)*rr*R,oy+sinf(a)*rr*R,0};};
 // Enamel surrounding the aperture. A chiseled scale is cut into strips before the moving highlight is applied.
 for(int j=10;j>=0;j--){
 float u=.95f+.173f*j,du=.52f+j*.007f;
 for(int s=0;s<57;s++){
 float a=tau*(s+j*.35f)/57+.03f*t;
 float start=.35f*r(s+54*j),q=.58f+.34f*cosf(a*2+t*.72f)+start;
 P prev[2];
 for(int k=0;k<=9;k++){
 float h=k/9.f,arm=u+du*h,w=.079f*(.26f+.74f*sqrtf(sinf(h*pi*.985f))),a0=a+.18f*h+.06f*h*h;
 V b=iron*(q*(.47f+.58f*h))+.09f*mint*power8(cosf(5*a0-t*.53f))*q+.15f*honey*power8(cosf(4*a0+t*.34f+2*h))*q;
 P z[2]={{coord(a0-w,arm),b*.25f},{coord(a0+w,arm),b*(.68f+.62f*h)}};
 if(k){quad(prev[0],z[0],z[1],prev[1],false);seg(prev[0].q,z[0].q,1.9f,mix(azure,honey,start+.18f)*(.22f*q));for(int l=2;l<8;l++)seg(mix(prev[0].q,prev[1].q,l*.125f),mix(z[0].q,z[1].q,l*.125f),.72f,azure*(q*.033f));}
 prev[0]=z[0];prev[1]=z[1];
 }}}
 dot2(ox,oy,R*1.11,night,false);
 for(int l=0;l<16;l++){
 float u=1.107f-l*.008f;
 V old=coord(0,u);for(int i=1;i<=380;i++){
 float a=i*tau/380;V o=coord(a,u);
 float b=.3f+.26f*sinf(57*u+t*1.5f)+.8f*power8(cosf(2*a-.48f*t+l*.021f));
 seg(old,o,.009f*R,(l==0||l==15?ivory:(l==3||l==10?honey:iron))*(b+.08f));old=o;}}
 // Radial etched fibers. Individual curves flex and refract as the aperture breathes.
 for(int i=0;i<2300;i++){
 float a=tau*i/2300, spin=.022f*t+.042f*sinf(t*1.72f),dist=.011f*sinf(177*a)+.024f*r(i*7),k=.54f+.37f*cosf(a*3+t*.55f)+.11f*cosf(31*a-.61f*t);
 float br=(.04f+.57f*cube(r(i*71+728)))*(.32f+.68f*r(int(a*57)+216));
 V v0=coord(a,pupil);
 for(int j=1;j<=26;j++){
 float f=j/26.f,rr=pupil+(.975f-pupil)*f,ang=a+spin+.11f*sinf(5*f+2*t+.12f*sinf(a*7))*f+dist*sinf(15*f+19*a+t*.8f)+.015f*sinf(f*10+32*a+t*.62f);
 V v1=coord(ang,rr),h=mix(mint,azure,.35f+.34f*sinf(a*6+t));V col=mix(honey,h,S(.08f,.45f,f+.19f*sinf(a*16)));
 float intensity=br*(.4f+k)*(.17f+.87f*sinf(f*pi)+.58f*power8(cosf(f*9+t*4+a*2)))+power8(cosf(f*pi*.475f))*.087f;
 seg(v0,v1,(i%99==0?1.75f:1.12f),col*intensity);v0=v1;
 }}
 // Articulated shutter blades and finely marked brass rings.
 for(int i=0;i<128;i++){
 float a=tau*i/128+t*.1f; V b=coord(a,.974f);
 seg(b,coord(a+.036f,.81f-.1f*r(18+i)),1.9f,night,false,false,.64f);seg(b,coord(a,.92f),1.4,honey*(.12f+.37f*r(i)));
 if(i%8==0)dot2(b.x,b.y,.006f*R,ivory*.9f);}
 for(int i=0;i<13;i++){
 float a=i*tau/13-.45*t,delta=.57f-.2f*cc;
 V old=coord(a,pupil);for(int k=1;k<=26;k++){
 float u=k/26.f;V b=coord(a+u*delta,pupil+u*.3f);seg(old,b,2.f,night,false,false,.84f-u*.61f);seg(old+V{2,0,0},b+V{2,0,0},1,honey*.24f);old=b;}}
 dot2(ox,oy,R*pupil,V{.007f,.015f,.026f},false);
 for(int l=0;l<8;l++){float ra=pupil+l*.006f;V old=coord(0,ra);
 for(int i=1;i<=260;i++){float a=i*tau/260;V q=coord(a,ra);seg(old,q,1.35f,honey*(.13f+.81f*power8(cosf(a*3+t)))*(l%2?.38f:1.f));old=q;}}
 for(int i=0;i<570;i++){float a=r(i*3+6)*tau,rr=pupil+r(i*17)*.58f;V q=coord(a+t*.019f,rr);dot2(q.x,q.y,r(i+50)*1.6f,ivory*(.14f+.89f*r(i)));}
 float sx=ox-R*(.27f-.05f*sinf(t*1.06f)),sy=oy-R*.34f;
 halo(sx,sy,R*.65f,azure*.22f,.52f);halo(ox+R*.3f,oy+R*.22f,R*.54f,honey*.14f,.76f);
 for(int j=0;j<12;j++){float ang=3.77f+.06f*sinf(t*.7f);V old=coord(ang,.63f);for(int i=1;i<=66;i++){
 float u=i/66.f,a=ang+.73f*u;V q=coord(a,.63f-.24f*u-.0028f*j+.064f*sin(u*pi));
 seg(old,q,1.8f,ivory*(.15f*cube(sinf(u*pi))));old=q;}}
 shine(sx,sy,.83,ivory,1.7);shine(ox+.32f*R,oy+.2f*R,.65,honey,.88);
 // Thread reflected in the dark of the cornea.
 float amt=S(2.2f,4.33f,t);
 for(int x=-250;x<=250;x++){float u=x/251.f;float w=sq(1-u*u);V a{ox+x*R*pupil*.0034f,oy+R*pupil*.29f*sinf(u*8-t*4.f)*w,0};dot2(a.x,a.y,.83f+.004f*R,honey*(.37f*amt));}
 shine(ox,oy,amt*.48f,honey,1.12f);
 if(go>.02f){for(int j=0;j<H;j++)for(int i=0;i<W;i++)img[j*W+i]*=1-.9f*go;} 
 float lr=S(3.65,3.08,t);
 if(lr>.01f)for(int y=0;y<H;y++)for(int x=0;x<950;x++)img[y*W+x]*=1-lr*.925f*(1-S(60,940,x));
 say(0,.45f,3.67f,372,542,.977f);
}
void Frame::quill(){
 float u=t-5;starfield(.58f);
 float cast=S(0,2.7f,u),shape=S(1.11f,4.7f,u),fade=1-.75f*S(4.4f,5.f,u);
 for(int j=0;j<162;j++){
 float p=(j-81)/81.f,w=1.f-fabsf(p)*.42f;V old{},last{};float a=r(j+87);
 for(int k=0;k<=440;k++){
 float x=k/440.f,h=2*x-1,z=abs(h);float phase=7*x-2.6f*u+.74f*p;
 float A=sinf(pi*x)*(.15f+.85f*cast);
 float h1=A*(140*sinf(phase*1.2f)+p*80*sinf(phase*2+2*p+.11f*sinf(18*x+8*a))+.6f*sinf(70*x+tau*a));
 float h2=(305.f+67*p)*sinf(powf(z,.78f)*pi)-z*113.f+65*p*sinf(pi*z+.5f)*sinf(pi*z+.6f)+45*sinf(z*pi*2+u*.8f)*z;
 V q{960+h*(810+33*cast)-20*p*sinf(x*pi*2),516-mix(h1,h2,shape),0};
 if(k){
 float br=.028f+.06f*power8(cosf(phase*1.27f+p*1.6f))+1.24f*power8(cosf(p*pi*.5f))*power8(cosf(phase*.68f-u*2));
 float e=S(-1.f,-.68f,h)*S(1,.68f,h)*(.18f+.82f*S(.5,1.f,1+.06f*u-.16f*z));
 if(j==81)br=1.8f;
 seg(old,q,j==81?1.88f:1.03f,mix(azure,honey,.49f+.5f*sinf(phase+p+u*1.25f))*br*fade*e);
 if(k%23==0&&a>.5f)dot2(q.x,q.y,a,ivory*(.5f*fade*e));
 if(j==81&&k==int(440*fr(.31f*u+.47f)))shine(q.x,q.y,fade*.9f,honey,1.57f);
 }old=q;
 }}
 say(1,5.04f,9.4f,960,829,1.22f);
}


void Frame::bird(float cycle,float spread,float build,float bank,float pitch,float turn,float heat){
 float sm=S(.065f,.34f,build);
 V L=norm(V{.38f,.84f,.53f}),key=norm(V{-.55f,.50f,-.62f});
 V a=Ry(Rz(Rx({1,0,0},bank),pitch),turn),b=Ry(Rz(Rx({0,1,0},bank),pitch),turn),c=cross(a,b);
 auto rot=[&](V v){return a*v.x+b*v.y+c*v.z;};
 auto project=[&](V v){return pr(rot(v));};
 auto material=[&](V n,V base,float facet,float gold,float altitude){
 n=rot(n);if(dot(n,cam.view)<0)n=-n;
 float nv=sat(dot(n,cam.view)),nl=sat(dot(n,L)),edge=cube(1-nv);
 V reflect=n*(2*nv)-cam.view;float tex=.53f+.47f*sinf(8*reflect.y+1.65f*reflect.x+facet*2);
 float sheen=.36f*tex+.9f*power8(dot(reflect,L))+.75f*power8(dot(reflect,key))+.38f*power8(cosf(4*reflect.y-.57f*reflect.z+.13f*t));
 V high=mix(azure,ivory,.92f*gold+.1f);
 V col=base*(.24f+.50f*nl+.15f*altitude+.09f*tex)+high*(.035f+.39f*sheen+.42f*edge);
 col+=honey*(heat*(.18f*nl+.82f*cube(sat(dot(n,key)))+.75f*edge));
 col+=high*(.25f*power8(sinf(2*reflect.y+.1f*t)));
 return col;
 };
 // A ruled strip is the unit of construction. Its centre ridge and folded barbs shade separately.
 auto feather=[&](auto shape,V base,float seed,float gold,float form,int major,int barbs,float sa){
 if(form<.006f)return;
 const int w=6; V prev[w+1]; P grid[20][w+1]; 
 for(int k=0;k<=major;k++){
 float u=k/float(major),uf=u*form;
 V edge=shape(uf,-1),edge2=shape(uf,1),mid=shape(uf,0);
 V up=norm(cross(edge2-edge,shape(uf+.008f,0)-mid));if(up.y<0)up=-up;
 float rise=len(edge2-edge)*(.065f+.075f*sinf(u*pi));
 for(int j=0;j<=w;j++){
 float h=j/float(w)*2-1,v=1-fabsf(h),accent=.6f+.4f*seed;
 V pos=mix(edge,edge2,.5f+h*.5f)+up*(rise*v*(.7f+.3f*v)); 
 V normal=norm(up+norm(edge-edge2)*(-h)*(.25f+.036f*sinf(9*uf)));
 float band=S(.86f,.90f,u);float inset=S(.912f,.926f,u)*S(.979f,.954f,u);
 V local=mix(base,base*.24f+ivory*.055f,band-inset*.7f);
 V soft=material(normal,local,seed,gold,uf)*((.45f+.46f*v+.055f*h)*accent*(.74f+.28f*u));if(j==3)soft+=honey*(.081f+.124f*gold);
 if(k==major)soft+=ivory*(.18f+.42f*gold+.96f*(1-form));
 grid[k][j]={project(pos),soft*form};if(k&&j)quad(grid[k-1][j-1],grid[k][j-1],grid[k][j],grid[k-1][j]);
 }}
 for(int k=1;k<=major;k++){
 seg(grid[k-1][0].q,grid[k][0].q,1.18f,(gold>.6f?honey:azure)*(.13f+gold*.21f)*form,true,true);
 seg(grid[k-1][3].q,grid[k][3].q,sa,honey*(.17f+.36f*gold+.05f*heat)*form,true,true);
 seg(grid[k-1][6].q,grid[k][6].q,.78f,ivory*(.11f+.11f*gold)*form,true,true);
 }
 if(form<.999f){V g=grid[major][3].q;shine(g.x,g.y,form*.53f,ivory,.44f);}
 if(barbs>0)for(int n=0;n<barbs;n++){
 float s=(n+.3f)/(barbs+1.f)*.93f,q=s*major,z=(s+.052f)*major;int i=int(q),l=int(z);V start=mix(grid[i][3].q,grid[i+1][3].q,fr(q));
 for(int j=0;j<=6;j+=6){V end=mix(grid[l][j].q,grid[l+1][j].q,fr(z));seg(start,end,.65f,(gold>.6f?honey:azure)*(.049f+.08f*r(n+int(seed*68)))*form,true,true);}}
 };
 auto wing=[&](int side,float s,float v){
 float beat=cycle-1.38f*s-.19f*v;float a=spread*(.82f*sinf(beat)-.19f*sq(s)*cosf(beat))+.07f+.11f*sin(pi*s);
 float x=.295f+.328f*sinf(3.8f*s)-.68f*s*s-v*(.98f+.68f*sinf(s*3.1f)-.4f*powf(s,4));
 float y=.095f+3.47f*s*sinf(a)+.16f*sinf(pi*v)-.095f*v+.135f*s*spread*sinf(beat-.8f)*v;
 float z=.042f+3.55f*s*cosf(a)+.26f*sinf(pi*s)*v;
 return V{x,y,z*side};
 };
 // Forked rudder bearing long satin tips.
 for(int i=-5;i<=5;i++){
 float s=i/5.f,rel=fabsf(s),l=1.32f+rel*.29f+.91f*sq(sq(rel));
 auto f=[&](float u,float v){
 float w=.084f*(.67f+.97f*sinf(pi*u))*sqrtf(sat(1.001f-power8(u)));
 float x=-.54f-l*u,y=.01f-.16f*u+.13f*rel+.15f*u*sinf(cycle-.6f-1.5f*u)+rel*sq(u)*.106f*sinf(5*u-t*4);
 float z=(.13f+(.53f+.18f*sinf(cycle-.4f))*u)*s+w*v+.15f*sq(u)*sinf(u*7-t*2);
 return V{x,y,z};};
 feather(f,mix(iron,mint*.77f,rel),r(i+85),rel>.91f?.94f:.28f,S(.19f+.039f*abs(i),.45f+.039f*abs(i),build),13,15,1.36f);
 if(abs(i)==5&&build>.91f){
 V tip=f(1,0),last=project(tip);
 for(int k=1;k<128;k++){
 float u=k/127.f,x=u*(t<25?2.7f:6.1f),amp=.33f+.16f*cosf(u*13+2.2*t);
 V p=tip+V{-x,sinf(cycle*.72f-1.8f*x)*u*amp+.05f*x,s*sinf(x*1.25f+t*2)*u*.48f};V q=project(p);
 seg(last,q,1.56f-1.25f*u,honey*(.78f*(1-u))*S(.91f,1,build),true,true);last=q;
 }}
 }
 for(int side:{-1,1}){
  // Fine gold spar is drawn first, before its vanes.
  for(int i=0;i<19;i++){
   float x=(i+.1f)/19.f;V old=project(wing(side,x*.94f,0));
   for(int j=1;j<=17;j++){float u=j/17.f;V q=project(wing(side,x*.94f+.118f*u,u));
    float g=S(.026f+x*.44f+.15f*u,.134f+x*.44f+.15f*u,build);
    seg(old,q,1.58f,honey*g*.64f,true,true);if(j==15&&g>.01f&&build<.76f)dot2(q.x,q.y,1.7f,ivory*g);old=q;}
  }
  for(int layer=0;layer<4;layer++){
   int count=layer==0?20:(layer==1?24:(layer==2?27:30));
   for(int k=count-1;k>=0;k--){
    float s=(k+.7f)/(count+.3f),seed=r(layer*130+k*753+170);
    float born=.15f+.37f*s+.105f*layer+.036f*seed;
    float p=S(born,born+.155f,build);if(p<.003f)continue;
    float h=1-.206f*layer,w=1.13f/(count+.3f),offset=.057f+.118f*s+.034f*sinf(s*pi);
    auto f=[&](float u,float v){
      float inset=.027f*layer;
      float vx=s+v*w*(.71f+.24f*sinf(pi*u))*sqrtf(sat(1.002f-power8(u)))-offset*(1-u)*h;
      float vy=u*(h+.028f*seed+.028f*sinf(12*s))-.024f;
      V a=wing(side,vx,vy);a.y+=inset+.014f*(1-s)+.025f*seed*u;
      return a;
    };
    float gold=(layer==3||k==count-1)?1:(.096f+.20f*seed);
    V base=layer==0?mix(ink,V{.21f,.551f,.621f},s):layer==1?V{.021f,.42f,.47f}:layer==2?V{.126f,.614f,.595f}:V{.87f,.47f,.161f};
    if(k==count-1)base=honey*.73f;
    feather(f,base,seed*.8f+.2f,gold,p,layer==0?16:11,layer<2?21:9,layer==0?1.62f:.96f);
   }
  }
  for(int phase=0;phase<3;phase++){V last=project(wing(side,0,.02f));for(int j=1;j<=130;j++){
   float x=(j/130.f);V u=wing(side,x,.009f+.017f*phase);u.y+=.067f;V q=project(u);
   float h=S(.43f*x,.43f*x+.13f,build);
   seg(last,q,phase==0?2.14f:1.2f,(phase==0?ivory:honey)*h*(phase==0?.46f:.3f),true,true);
   if(phase==1&&j%7==0&&build<.95f&&h>0)shine(q.x,q.y,h*.35f,ivory,.33f);
   last=q;
  }}
 }
 // Enamel hull, ringed cheek, swept crown and bill.
 auto revolved=[&](V centre,V rad,float tilt,int layer,int nu=22,int nv=46){
 P prev[72];
 for(int j=0;j<=nu;j++){
 float u=j/float(nu),h=cosf(pi*u),d=sinf(pi*u);P last{},up{};
 for(int i=0;i<=nv;i++){
 float v=i*tau/nv,cy=cosf(v),sz=sinf(v);
 V n{h,d*cy,d*sz};
 V o=centre+Rz(n*rad,tilt);V norm0=Rz(norm({n.x/rad.x,n.y/rad.y,n.z/rad.z}),tilt);
 float facet=.54f+.27f*cosf(i*.44f+.7f*j),gold=0.f;V base=iron;
 if(layer==0){
 base=mix(V{.59f,.67f,.68f},V{.033f,.368f,.379f},S(-.5f,.49f,cy));
 if(h<-.39f)base*=.56f;
 if((j==7)||(j==14)||(j==19)||j==4){gold=.97f;base=honey*.82f;}
 if(cy>.64f)base=iron;
 }else if(layer==1){
 base=(cy>.26f?V{.023f,.35f,.362f}:(cy<-.30f?ivory*.64f:night));
 if(j==17||j==16){base=honey*.88f;gold=1;}
 }else if(layer==2){base=honey;gold=1;}else base=night;
 V materialCol=material(norm0,base,facet,gold,.5f)*(.67f+.18f*facet);
 if(layer==3)materialCol=night;
 P now{project(o),materialCol*sm};
 if(i&&j)quad(last,now,prev[i],up);
 if(i&&j&&(j%4==0&&layer==0))seg(last.q,now.q,.84f,honey*(sm*.32f),true,true);
 up=prev[i];prev[i]=now;last=now;
 }}
 };
 if(sm>.001f){
 revolved({-.059f,.006f,0},{1.116f,.291f*sm,.278f*sm},.09f,0,25,50);
 revolved({.753f,.191f,0},{.431f,.285f*sm,.254f*sm},.08f,1);
 for(int side:{1,-1}){
  V eye{.88f,.225f,.237f*side};
  revolved(eye,{.092f,.078f,.043f},.04f,2,11,24);
  revolved(eye+V{.006f,.006f,.021f*side},{.067f,.058f,.035f},.05f,3,10,22);
  V h=project(eye+V{.019f,.019f,.057f*side});if(side*dot(c,cam.view)>.08f)shine(h.x,h.y,.96f,honey,clamp(cam.F/cam.d*.00125f,.35f,2.f));
  for(int l=0;l<3;l++){
   V prev{};
   for(int k=0;k<=28;k++){float u=k/28.f;
    V p=project({1.f-.65f*u,.277f+.093f*sinf(u*2.16f)+l*.018f,side*(.204f+.026f*sinf(u*pi)-.062f*u)});
    if(k)seg(prev,p,1.8f-l*.35f,(l==0?ivory:honey)*sm*.58f,true,true);prev=p;}
  }
  for(int u=0;u<14;u++){float v=u/14.f;V aa=project({.35f-1.32f*v,.15f-.09f*v,side*.237f}),bb=project({.24f-1.30f*v,.038f-.10f*v,side*.263f}),cc=project({-.12f-1.08f*v,-.024f-.05f*v,side*.24f});
  seg(aa,bb,1.3f,honey*.49f*sm,true,true);seg(bb,cc,1.27f,azure*.35f*sm,true,true);}
 }
 for(int i=0;i<16;i++){
 float x=i*tau/16,y=(i+1)*tau/16;
 V u{1.048f,.165f+.117f*cosf(x),.167f*sinf(x)},v{1.048f,.165f+.117f*cosf(y),.167f*sinf(y)},end{1.632f,.115f,0};
 float sh=.5f+.45f*cosf(x)+.15f*cosf(4*x+.5f*t);
 tri({project(u),honey*(sm*sh)},{project(v),honey*(sm*sh)},{project(end),ivory*(sm*(.74f+sh*.54f))});
 }
 }
}


void Frame::orbit(float phase,float mult){
 if(mult<=.0001f)return;
 float cx=960+141*sinf(phase*.72f),cy=489+45*cosf(phase*.6f),depth1=cosf(phase*.9f);
 for(int l=0;l<12;l++){
 float k=l*1.f,rad=(355+25*l+129*(l/5))*mix(2.25f,1.f,S(0,1,mult));
 float twist=.5f*sinf(phase*.48f+.43f*(l/3)),tilt=.68f+.28f*sinf(phase*.38f+1.f*(l/4)),sp=(l%2==0?.92f:-.81f)*t*(.047f+.02f*l);
 auto at=[&](float a,float rr){float z=rad*rr*(1+.26f*cosf(a)*depth1);return V{cx+z*(cosf(a)*tilt*cosf(twist)-sinf(a)*sinf(twist)),cy+z*(cosf(a)*tilt*sinf(twist)+sinf(a)*cosf(twist)),0};};
 for(int i=0;i<420;i++){
 float a=i*(tau/420.f)+sp;float b=(.1f+power8(sinf(a*2.6f+t*.35f)))*mult;
 V pt=at(a,1),qt=at(a+tau/420.f,1);
 V e=mix(azure,honey,l%4==0||l%4==3?.89f:.04f);
 if((l%3!=1||i%12<7)&&!(l%3==2&&i%50<8))seg(pt,qt,l%4==0?2.04f:1.f,e*(.25f+.1f*(l%4))*b);
 if(l%3==0)seg(pt,at(a,i%15==0?.958f:.987f),1.08f,e*b*.54f);
 if(i%105==0&&l%3==0){dot2(pt.x,pt.y,2.1,e*mult);shine(pt.x,pt.y,b*.48f,e,.83f);}
 }
 }
 for(int i=0;i<650;i++){
  float a=r(i+248)*tau+phase*(.08f+.38f*r(i+966)),h=fr(r(5*i)+.215f*t),rad=(100+868*h);
  float x=cx+rad*cosf(a),y=cy+.68f*rad*sinf(a);float br=mult*sinf(pi*h);
  dot2(x,y,.39f+r(88+i)*1.63f,honey*br*(.3f+.42f*r(i+37)));if(i<38)halo(x,y,r(i+93)*38,honey*(.25f*br));
 }}
void Frame::motion(){
 if(t<25){
  float s=t-10,zo=S(14.0f,16.2f,t),out=S(17.1f,19.85f,t),az=pi/2-1.32f*S(9.5f,15.42f,t)-1.02f*S(16.36f,20.f,t)-.83f*S(20.25f,24.4f,t);
  float jump=S(23.44f,25.f,t);
  float u=S(9.96f,17.5f,t),amp=.53f-.30f*S(10.5f,14.0f,t)+.45f*S(18.f,20.f,t);
  float cycle=2.25f+.64f*s+2.05f*S(16.2f,19.93f,t)+.88f*max(0.f,t-20.f)+1.78f*jump;
  float h=.235f+.376f*S(10.3f,15.84f,t)+.22f*zo+.32f*S(16.4f,18.88f,t)-.896f*S(19.f,23.52f,t);
  starfield(.73f);
  orbit(.16f+s*.76f,S(9.94f,11.54f,t)*(1-.54f*zo+.51f*out)*S(25,23.68f,t));
  halo(960,498,900,honey*.13f,.88f);
  cam.set(az,h,7.5f-4.34f*zo+4.84f*out+2.7f*jump,1540.f+266*zo-393*out+240*jump,960-160*zo+211*out,540+37*zo-77*out+38*sinf(1.42f*t),.09f*sinf(.83f*s)-.51f*zo+.57f*out,{.09f*(zo-out),.09f*(zo-out),.445f*(zo-out)});
  if(t<11.24f){float lag=S(11.24f,10.f,t);for(int sign:{-1,1}){
    V prev{960,516,0};for(int j=0;j<220;j++){
     float x=j/219.f;V pt{960+843*x*sign,516-305.f*sinf(powf(x,.78f)*pi)+x*113.f-45*sinf(x*pi*2+4)*x,0};
     seg(prev,pt,1.4f,ivory*lag*.6f);prev=pt;}}}
  bird(cycle,amp,.036f+.964f*(.68f*u+.32f*S(10,18.1,t)),.08f*cosf(t*.96f)+.15f*(zo-out),.08f+.06f*sinf(t*.9f),0,.24f+.31f*(zo-out));
  if(t<12.7f){
   V pt=pr({.25f,.04f,.0f});
   float glow=S(12.7f,11.32f,t);
   shine(pt.x,pt.y,glow*2.f,honey,2.7f);
   halo(pt.x,pt.y,275.f,ivory*(.89f*glow));
  }
  // One traveling spark marks the point where the last feather locks into place.
  float l=S(16.2f,17.35f,t)*S(19.9f,18.38f,t);shine(850+462*(t-17.7f),420+144*sinf(4.2f*t),l,honey,2.2f);
  if(t>23.75f){float s2=S(23.75f,25,t);
   for(int k=0;k<200;k++){float u=r(k*21),a=tau*r(k+77),z=235+917*u;V b{cosf(a),sinf(a),0},p=V{960,480,0}+b*z;
    seg(p,p+b*(s2*147),.72f,ivory*(.29f*s2));}}
  say(2,10.47f,14.57f,960,931);say(3,15.68f,19.8f,960,932);
 }else{
  float s=t-25,u=s*.2f,end=S(28.25f,30.f,t),fade=S(25,25.86f,t);
  float cx=960+225*sinf(1.33f*s),cy=465+72*cosf(1.7f*s);
  starfield(.62f);
  // Continuous parallax on a helical tunnel instead of repeated zoom cuts.
  for(int i=0;i<88;i++){
   float z=fr(.113f*i-.58f*s),R=91/(z+.053f),tilt=.55f*t+.24f*i;
   if(R>1590)continue;
   int count=max(48,int(.59f*R)); 
   auto locus=[&](float x){float v=R*(1+.072f*sinf(3*x+z*7+t));return V{mix(960.f,cx,z)+v*cosf(x),mix(490.f,cy,z)+v*sinf(x)*.87f,0};};
   V old=locus(tilt);
   for(int j=1;j<=count;j++){
    float a=j*tau/count+tilt;V p=locus(a);float tr=(.08f+.61f*power8(cosf(4*a+z*6+2*t)))*S(.02f,.2f,z)*S(1,.6f,z);
    if(i%5==0||sinf(7*a+z*38)>.26f)seg(old,p,1.05f,mix(azure,honey,fr(.68f*i))*(.72f*tr));
    old=p;
   }}
  for(int i=0;i<1450;i++){
   float z=fr(r(i*31)-s*(.39f+.19f*r(i*13+1))),a=tau*r(i+347)+.38f*t+.9f*z,l=(53.f+303*r(i+333))/(z+.07f);
   V base{mix(960.f,cx,z),mix(475.f,cy,z),0},p=base+V{cosf(a),sinf(a),0}*l;
   float q=S(0,.21f,z)*S(1,.64f,z);V col=mix(ivory,honey,r(i))*(q*.47f);
   seg(p,mix(p,base,.036f+.09f*(1-z)),.65f+.55f*r(i-80),col);dot2(p.x,p.y,1.4f,col);
  }
  halo(cx,cy,409+1080*end,ivory*(.94f+2*end));
  cam.set(-pi/2-.27f*sinf(s*1.87f),.13f+.14f*sinf(s*1.32f),8.f+4.f*s+38*end,1560,cx+(960-cx)*.62f,552-47*cosf(2.47f*s),.22f*sinf(2.3f*s));
  bird(20.08f+s*4.62f,.42f+.1f*cosf(1.8f*s),1,.32f*cosf(2.6f*s),.084f,0,.42f);
  halo(cx,cy,1560*end,ivory*(1.24f*end));
  say(4,25.83f,28.97f,960,930,1.07f);
 }}

