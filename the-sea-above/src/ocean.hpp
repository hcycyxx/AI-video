#pragma once
#include "canvas.hpp"
struct Note{string name;double t,p,d,v,pan,room,e;int art;};
vector<Note> N;
double T,Kick,Ding,Bass,Cho,Tap,Crest;
int f0,f1;
void readScore(){
 ifstream f("build/score.txt");Note a;
 while(f>>a.name>>a.t>>a.p>>a.d>>a.v>>a.pan>>a.room>>a.e>>a.art)N.push_back(a);
 if(N.empty())abort();
}
void at(double t){
 T=t;Kick=Ding=Bass=Cho=Tap=Crest=0;
 f0=f1=0;
 for(int i=0;i<N.size();i++){
    auto &e=N[i];double p=T-e.t;
    if(p>3.1){f0=i+1;continue;}
    if(p<-.002){break;}f1=i+1;
    if(e.name=="glass"||e.name=="strike")Ding=max(Ding,e.v*exp(-5*p)*3.7);
    if(e.name=="vox")Cho=max(Cho,e.v*exp(-1.*p)*4.7);
    if(e.name=="bloom")Crest=max(Crest,e.v*exp(-3*p)*4.3);
    if(e.name=="kick")Kick=max(Kick,e.v*exp(-12*p)*1.55);
    if(e.name=="snare"||e.name=="tom")Tap=max(Tap,e.v*exp(-10*p)*3.2);
    if(e.name=="bass"||e.name=="tom")Bass=max(Bass,e.v*exp(-4*p)*2.4);
 }
}
Surf scene,sky(2880,1296),sun(1376,1376),noiseTex(1650,1024),dawn(2880,1296);
constexpr U gold=0xffce83,cream=0xfff3cf,mint=0x88feee,seafoam=0xb0fcff,ink=0x071629;
constexpr int SZ=2048;float rng[SZ][SZ];
void heavens(Surf &b,bool am){
  int ww=b.w,hh=b.h;
  for(int j=0;j<hh;j++)for(int i=0;i<ww;i++){
      double u=(i-ww*.44)/hh,y=j*1./hh;
      double X=u*2+3,Y=y*2+4;
      double n=fbm(X,Y,5),m=fbm(X+.65*n,Y+.78*n,7);
      double w=fbm(X*2-m,Y*2+1.8*m,7);
      double spiral=u*.43+.64*y+.06*sin(u*3.6)-.16,cloud=exp(-12*sqr(spiral+.25*(.48-n)));
      double d=sat((m*.81+w*.77-.56)*1.66);
      double q=cloud*d, v=sm(.2,1.,y+.056*w);
      U col=tint(am?0x151739:0x020c22,am?0xd46156:0x146e86,v);
      col=tint(col,am?0xffcb82:0x39b5b5,sm(.53,.86,y+.035*w)*.93);
      col=tint(col,am?0x592957:0x174e85,q*.88);
      col=light(col,am?0xcf6a3e:0x208c91,q*(.41+w));
      col=light(col,am?0x9b3b22:0x4bcbb4,q*q*sm(.54,.86,w)*.84);
      double ridges=fbm(X*.88+.34*n,Y*6+u*1.3+3*w*.15,6);
      double layer=sm(.38,.66,ridges)*sat(1.1-abs(y-.51)*2.6);
      col=tint(col,am?0x391b46:0x102643,layer*.70);
      col=light(col,am?0xff8c45:0x48bfc4,layer*sm(.73,.89,ridges)*.61);
      double strand=fbm(X*1.4+4,Y*23+1.6*u+.47*n,5);
      col=tint(col,am?0xffca7a:0x82f1dd,sm(.52,.75,strand)*sm(.48,.83,y)*.38);
      double dust=(rnd(i,j)-.5)*4;
      b.px[j*ww+i]=rgb(R(col)+dust,G(col)+dust,B(col)+dust)|0xff000000u;
  }
  b.dirty();
  {Scope sc(b);screenAdd();
    for(int i=0;i<12514;i++){
       double x=rnd(i,201)*ww,y=rnd(i,202)*hh*.74;
       double mag=rnd(i,203),a=(1-.79*y/hh)*(.16+.66*mag)*(am?.52:1);
       U tintA=rnd(i,204)<.38?gold:seafoam;
       double r=.24+pow(mag,7)*1.04;
       if(mag>.985)glow(x,y,r*7,tintA,a*.24);
       dot(x,y,r,tintA,a);
    }
    for(int i=0;i<26;i++){
      double x=rnd(i,17)*ww,y=rnd(i,53)*hh*.62;
      glow(x,y,24.+rnd(i,72)*38,mint,.22);
      star(x,y,3+rnd(i,12)*10,cream,.93);
    }
  }
}
void moonTexture(){
 int size=sun.w;
 for(int j=0;j<size;j++)for(int i=0;i<size;i++){
    double x=(i-size*.5)/(size*.498),y=(j-size*.5)/(size*.498),r=hypot(x,y);
    if(r>1.)continue;
    double a=fbm(x*3+12,y*3+23),m=fbm(x*7.+a*2,y*8+.61*a,7);
    double v=fbm(x*24+5*m,y*21+.88*a,6);
    double k=sm(.45,.62,m+.11*(v-.51)+.19*(a-.5));U col=tint(0xfff9d9,0xf1ae6c,k*.54);
    col=tint(col,0xb36c4b,k*sm(.65,.95,m)*.25);
    col=tint(col,0xef8a53,sm(.08,.98,y)*.52);col=tint(col,0xffffea,sm(.955,1.,r));
    double grain=(rnd(i,j)-.5)*12+(v-.5)*22;
    sun.px[j*size+i]=rgb(R(col)+grain,G(col)+grain,B(col)+grain)|0xff000000;
 }
 sun.dirty();
 {Scope sc(sun);
 for(int i=0;i<600;i++){
    double x=sun.w*rnd(i,730),y=sun.h*rnd(i,731),r=pow(rnd(i,732),4)*36+1;
    if(hypot(x-sun.w/2.,y-sun.h/2.)>sun.w*.491-r)continue;
    arc(x,y,r,1.04,3.3);stroke(0xfff7cf,r*.072+.2,.4);
    arc(x,y,r,4.27,6.19);stroke(0x9e6843,r*.078+.4,.19);
 }
 }
}
void caches(){
 ifstream f("build/cloud.atlas",ios::binary);
 auto load=[&](Surf&b){f.read((char*)b.px.data(),b.w*b.h*4);b.dirty();};
 if(f.good()){
   load(sky);load(sun);load(dawn);f.read((char*)rng,sizeof(rng));
   if(!f.good())abort();return;
 }
 heavens(sky,false);heavens(dawn,true);moonTexture();
 for(int j=0;j<SZ;j++)for(int i=0;i<SZ;i++)rng[j][i]=noise(i*.14,j*.32)-.5;
 ofstream o("build/cloud.atlas",ios::binary);auto save=[&](Surf&s){s.flush();o.write((char*)s.px.data(),s.w*s.h*4);};
 save(sky);save(sun);save(dawn);o.write((char*)rng,sizeof(rng));
}
void stars(double offset=0,double a=1){
 Scope sc;screenAdd();
 for(int i=0;i<136;i++){
    double x=fract(rnd(i,311)-T*.0021+offset)*2120.-100,y=rnd(i,313)*802;
    double r=1.2+pow(rnd(i,312),3.5)*7.7,u=(.51+.47*cos(T*(.7+rnd(i,315)*2.6)+i))*a;
    star(x,y,r*(1+.26*Ding),i%3?cream:mint,u);if(i%7==0)glow(x,y,r*4,seafoam,.12*u);
 }
}
void orbital(double x,double y,double r,double a,double turn,U co=cream){
 Scope a1;place(x,y,1,turn);
 for(int j=0;j<3;j++){
   double R=r*(1+j*.022);double op=(j==0?1:.46)*a;
   for(int i=0;i<3;i++){
     double o=i*2.094+j*.24;
     arc(0,0,R,o+.055,o+2.084);stroke(co,j==0?1.55:.94,op);
   }
 }
 for(int j=0;j<120;j++){
   double k=j*TAU/120.,m=j%10==0?1.052:j%2==0?1.023:1.014;
   line(r*cos(k),r*sin(k),r*m*cos(k),r*m*sin(k),co,j%10==0?1.4:.83,a*.87);
   if(j%10==0){star(r*cos(k)*1.065,r*sin(k)*1.065,6,co,a);dot(r*cos(k),r*sin(k),2.22,co,a);}
 }
}
void skyScene(double x,double y,double r,double sunup,double orbitA=.64,double slide=0,bool eclipse=false){
 double shift=sin(T*.089)*115+slide;
 put(sky,-482+shift,-122+53*sin(T*.126));
 if(sunup>.002)put(dawn,-482+shift,-122+53*sin(T*.126),1,sunup);
 stars(shift*.0002,1-sunup*.5);
 double z=r*(1+.006*Bass);
 {
   Scope s;screenAdd();glow(x,y,z*2.45,0xffaf61,.24+.07*Ding);
   glow(x,y,z*1.42,0xff985e,.54);
 }
 put(sun,x-z,y-z,2*z/sun.w);
 if(eclipse){dot(x-z*.063,y-z*.042,z*.993,0x060c20,.996);glow(x+z*.75,y+z*.65,z*.44,gold,.34);}
 circle(x,y,z*1.005);stroke(cream,2.,.75);
 if(orbitA>.02)orbital(x,y,r*1.126,orbitA,T*.028);
 {Scope sc;screenAdd();
  for(int i=0;i<29;i++){
    double x0=fract(rnd(i,736)+T*.0058)*1.48*W-W*.24,y0=rnd(i,739)*450+243;
    double rx=40+rnd(i,740)*390;
    grad(x0-rx,y0,x0+rx,y0,{{0,0xffc890,0},{.54,0xffc890,.135},{1,0xffc890,0}});
    ellipse(x0,y0,rx,.5+rnd(i,332)*2.9);fill();
  }
 }
}
void ridge(double y,double h,double pos,U low,U high,int layer,double a=.98,bool homes=false){
 Scope sc;
 auto f=[&](double x){
   double p=(x+pos)/h+10*layer+814;
   return y-h*(.122+pow(fbm(p*.6,72+layer,7),2.6)*2.29+.024*noise(p*32.,1));
 };
 M(-100,y+190);
 for(int i=-100;i<=2050;i+=4)L(i,f(i));
 L(2050,y+190);X();grad(0,y-h*.76,0,y,{{0,high,a},{1,low,a}});fill();
 if(homes){
   for(int i=-150;i<W+200;i+=16){
     double xpos=i-fmod(pos,16.), level=f(xpos);int key=int(round((xpos+pos)/16));
     double height=(2.+rnd(key,layer)*12.)*h/120.;
     if(rnd(key,11)>.65)continue;
     M(xpos-6,level+6);L(xpos,level-height);L(xpos+5,level+7);fil(low,.66);
   }
 }
}
void tower(double x,double y,double sc,double alpha=1.,int floors=5){
 Scope z;place(x,y,sc);
 for(int j=0;j<floors;j++){
   double r=29-j*2.5,y0=-j*28;
   rect(-r*.57,y0-25,r*1.14,29);fil(0x0b1d32,alpha);
   for(int q=-2;q<=2;q++){
     rect(q*4.7-1,y0-17,2.2,8);fil(0xffcb72,alpha*(.47+.46*rnd(q,j)));
   }
   M(-r,y0-26);C(-r*.8,y0-15,-r*.5,y0-22,0,y0-34);C(r*.43,y0-22,r*.8,y0-15,r,y0-26);L(r*.89,y0-18);L(-r*.85,y0-18);X();fil(0x081525,alpha);
   M(-r,y0-26);C(-r*.8,y0-15,-r*.5,y0-22,0,y0-34);C(r*.43,y0-22,r*.8,y0-15,r,y0-26);stroke(0xffc36c,.88,.64*alpha);
 }
 line(0,-28*floors,0,-28*floors-18,ink,1.5,alpha);dot(0,-28*floors-18,1.8,gold,alpha);
}
void coast(double y,double warm,double shift=0,bool temples=false){
 U dark=tint(0x052338,0x260f25,warm);
 ridge(y+31,305,T*7+shift,tint(0x4a94a1,0xce7971,warm),tint(0x196381,0x703a59,warm),1,.62);
 ridge(y+21,181,T*11+shift*1.6,tint(0x2c7380,0x8a4356,warm),tint(0x123958,0x38203c,warm),6,.91);
 if(temples){
   for(int i=0;i<14;i++){
      double x=fract(rnd(i,312)-T*.013)*2240-160;
      double y0=y-33-33*rnd(i,313);
      tower(x,y0,.43+rnd(i,314)*.58,.89,2+i%5);
   }
 }
 ridge(y+18,97,T*16+shift*1.9,dark,tint(0x0d3445,0x2f1831,warm),7,1,true);
 for(int i=0;i<390;i++){
    double x=fract(rnd(i,160)-T*.009)*2130-105,y0=y-2-21*rnd(i,164);
    if(rnd(int(x*.034+T*.62),8)>.38)continue;
    dot(x,y0,.53+1.15*rnd(i,165),gold,.79);
    if(i%9==0)glow(x,y0,12,gold,.21);
 }
}
float sintab[65536];float sn(float theta){return sintab[int(theta*10430.378f)&65535];}
inline U bl(U x,U y,int factor){
 U a=x&0xff00ff,b=y&0xff00ff,d=x&0xff00,f=y&0xff00;
 return (((a*(256-factor)+b*factor)>>8)&0xff00ff)|(((d*(256-factor)+f*factor)>>8)&0xff00);
}
void water(double horizon,double mx,double mr,double warm,double swell=1,bool inverse=false){
 scene.flush();
 int y0=int(horizon),ymax=inverse?y0:H-y0,sign=inverse?-1:1;
 if(y0<=0||y0>=H)return;
 U low=tint(0x041323,0x120e26,warm),high=tint(0x08465d,0x512442,warm),surf=tint(0x18889a,0xd46256,warm),spark=tint(0xffd697,0xffb25c,warm);
 for(int j=0;j<ymax;j++){
   int y=y0+j*sign;float f=j*1./ymax,u=sm(f);
   U col=tint(high,low,.37+.67*u);
   float flow=134*log(1+j*.082)-T*5.4;
   float dx=1.95+f*6,scale=.011/(.43+f),w=1/(mr*(.78+f*.39)+35);
   int k=abs(int(flow*1.43))&(SZ-1),l=abs(int(flow*.62+718))&(SZ-1);
   U*out=scene.px.data()+y*W;
   float t1=T*.23;
   const int move=int(80*sin(t1)+T*9.);
   for(int i=0;i<W;i++){
     float d=i-mx,fr=sn(flow*.94+i*scale*.21+sn(i*.013+flow*.65+t1)*.48+t1);
     float z=rng[k][((i+move)>>1)&2047]*1.6+rng[l][((i-move)>>2)&2047]*.87+.66*fr+sn(flow*2.1+i*.037f)*.19f;
     float c0=z*(.94+.06*sn(i*.053f+T*2));
     int sy=clamp(y0-sign*(1+int(j*(.70f+.18f*c0)+swell*dx*5*z)),0,H-1);
     sy=sign==1?min(y0-1,sy):max(y0+1,sy);
     int sx=clamp(i+int(z*(22+57*f)),0,W-1);
     U src=scene.px[sy*W+sx];
     int u0=clamp(int(109-73*f+52*c0),0,225);U pixel=bl(col,src,u0);
     int spec=int((c0-.45f)*106);if(spec>0)pixel=bl(pixel,surf,min(spec,143));
     float sunK=max(0.f,1.f-abs((d+z*48)*w));
     int sun0=int(sunK*max(0.f,(c0-.43f)*425.f)*(1.f-.2f*f));
     if(sun0>0)pixel=bl(pixel,spark,min(248,sun0));
     out[i]=0xff000000|pixel;
   }
 }
 scene.dirty();
 for(int i=0;i<780;i++){
    double pos=fract(rnd(i,800)+T*.021),x=fract(rnd(i,801)+T*.007)*2140.-110;
    double y=y0+sign*(pos*pos*ymax),len=(4+65*rnd(i,802))*pos;
    double a=.17*(.52+.48*sin(2.06*T+i));if(abs(mx-x)<mr*.72)a*=2.;
    if(int(sign*(y-y0))<=0||a<.034)continue;
    M(x-len,y);C(x-len*.15,y-1.5,x+len*.36,y+1.,x+len,y);stroke(abs(mx-x)<mr*.7?cream:seafoam,.38+1.17*pos,a);
 }
}
void current(double y,double a,double width,double scale0,U co,double opacity,double seed){
 auto f=[&](double x){return y+width*(sin(x/scale0+seed-T*.8)+.4*sin(x/scale0*1.8+T*1.3)+.31*sin(x/scale0*.55+seed*2+T));};
 M(-29,H+10);for(int i=-29;i<W+52;i+=9)L(i,f(i));L(W+30,H+10);X();
 grad(0,y-width,0,H,{{0,co,opacity},{1,0x030d22,.97*opacity}});fill();
 for(int j=0;j<3;j++){
    for(int i=-29;i<W+52;i+=10){double yy=f(i)+j*5+(j?sin(i/36.+j+T)*2:0); if(i==-29)M(i,yy);else L(i,yy);}
    stroke(0x89e2dd,j?.74:1.3,a/(1+j));
 }
}
void wind(double factor=1){
  Scope b;screenAdd();
  for(int i=0;i<250;i++){
    double x=fract(rnd(i,95)-T*(.013+rnd(i,97)*.031))*2120-100;
    double y=fract(rnd(i,96)-T*(.003+.03*rnd(i,99)))*1180-50+13*sin(.7*T+i);
    double r=.45+pow(rnd(i,88),4)*2.14,a=(.51+.44*sin(T*1.83+i*6.1))*factor;
    U color=i%5?0xc1fff2:gold;
    if(r>1.86)glow(x,y,r*7,color,.29*a);
    dot(x,y,r,color,min(1.,a));
  }
}

