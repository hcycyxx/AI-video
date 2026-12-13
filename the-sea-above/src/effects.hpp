#pragma once
#include "characters.hpp"
// The animation and the orchestra both read the exact same score.
void fire(double x,double y,double k=1,double len=1,bool submerged=false){
  Scope a;screenAdd();
  for(int j=f0;j<f1;j++){
     auto &e=N[j];double z=T-e.t;
     if(z<0||z>2.51)continue;
     bool loud=e.name=="glass"||e.name=="vox";
     if(!loud&&e.name!="harp"&&e.name!="strike"&&e.name!="tick")continue;
     double r=(loud?6:2.7)*k*sm(2.5,1.25,z);
     if(r<.3)continue;
     V p={x+(e.p-65)*k*len*17.+k*z*(117.+e.pan*115),y-k*z*(128+138*rnd(j,72))+k*15*sin(z*5+j)};
     double q=sm(2.5,1.47,z);U co=(submerged||j%3==0)?mint:gold;
     glow(p.x,p.y,r*5.6,co,q*(.28+.42*exp(-6*z)));
     if(loud)star(p.x,p.y,r*(1+1.69*exp(-5.*z)),cream,q);else dot(p.x,p.y,r*.61,cream,q);
     if(z<.73 && loud){ellipse(p.x,p.y,6+r*7.4*z,5+r*7.4*z);stroke(co,k*1.1,.45*(1.-z/.73));}
  }
}
void shoal(double x,double y,double k,double a,double count=53,bool forward=true,bool warm=false){
 Scope g;place(x,y,k,a);if(!forward)scale(-1,1);
 for(int i=0;i<count;i++){
   double p=fract(rnd(i,413)-T*(.038+.024*rnd(i,14))),o=T-i*.093;
   double xx=(p-.5)*2440,yy=135*sin(p*TAU+o*.66)+sin(T*1.72+i*2)*9+(rnd(i,417)-.5)*(312+189*sin(p*TAU*2.));
   double tilt=cos(p*TAU+o*.66)*.36+.06*sin(7*T+i);double s1=.37+pow(rnd(i,414),2)*1.55;
   Scope f;place(xx,yy,s1,tilt);
   double dy=sin(i+7*T)*4;bool goldfish=(i%6==0)||warm;
   U co=goldfish?0xff9755:0x9be9ee,ink2=goldfish?0xcb4224:0x147790;
   M(-23.,0);C(-12,-9,1,-6,15.,dy);L(24,-8+dy);L(22,dy);L(25,7+dy);L(15,1+dy);C(2,6,-11,8,-23,0);X();
   grad(0,-6,0,5,{{0,co},{.52,ink2},{1,cream}});fill();
   M(-18,0);C(-4,0,7,dy-2,16,dy);stroke(cream,.82,.81);dot(-15,-1.8,1.2,ink);
   if(goldfish){glow(-14,0,18,gold,.31);M(-4,-4);L(6,-11);L(11,-2);fil(co,.7);}
 }
}
void lanterns(int count,double scale1=1,double speed=.047,double offset=0,double ya=0){
 for(int i=0;i<count;i++){
    double k=(.09+.87*pow(rnd(i,212),3.54))*scale1;
    double x=fract(rnd(i,211)+.0029*T+offset)*2380-230+34*sin(T*.41+i);
    double y=fract(rnd(i,213)-speed*T*(.48+k))*1560-250+ya;
    if(x<-100||x>2020||y<-110||y>1190)continue;
    if(k<.30){glow(x,y,k*91,gold,.39);dot(x,y,4*k,cream);}else paperlight(x,y,k,.16*sin(1.27*T+i),.57+.22*sin(1.75*T+i)+Ding*.19);
 }
}
void foam(double x,double y,double k,double swell,double p){
 Scope q;place(x,y,k);
 for(int j=0;j<2;j++){
    Scope f;if(j)scale(-1.,1.);
    for(int l=0;l<13;l++){
       double height=(.3+.75*rnd(l,8+j))*swell;
       double length=(362+rnd(l,72)*480)*(swell*.39+.74),rise=height*(92+103*rnd(l,224+j));
       double x0=33+l*11;
       M(x0,20);C(length*.24,-rise*.20,length*.56,-rise*1.45,length+21,-rise*.25);
       C(length*.76,-rise*.62,length*.84,4,x0,21);
       grad(x0,6,length,-rise*.6,{{0,0x20638b,0},{.6,0x30b7c5,.18},{1,0xd5fff0,.49}});fill();
       M(x0,17);C(length*.24,-rise*.20,length*.56,-rise*1.45,length+21,-rise*.25);
       stroke(seafoam,.9+.71*rnd(l,22),.33*swell);
    }
 }
 for(int i=0;i<570;i++){
    double u=fract(rnd(i,39)+p*(.24+.46*rnd(i,9))),sign=i%2?-1:1;
    double x0=sign*((72+rnd(i,24)*310)+(104+rnd(i,87)*614)*u),y0=-4*u*(1-u)*(22+rnd(i,696)*271)*swell;
    double a=1.-u,r=.51+2.71*rnd(i,81);double width=.65+1.6*.46*rnd(i,24);
    if(i%5==2)line(x0-7*sign*width,y0+width*23*(.5-u),x0,y0,seafoam,r,a);
    else dot(x0,y0,r,cream,a);
    if(i%26==2)glow(x0,y0,12*width,seafoam,.49*a);
 }
}
void ruffle(double x,double y,double k){
  Scope s;place(x,y,k);
  for(int i=0;i<86;i++){
    double a=fract(rnd(i,721)+T*.6),b=(i%2?1:-1)*(a*142+64+rnd(i,310)*121),w=3+36*rnd(i,810),z=-a*(1-a)*43;
    M(b-w,z);C(b-w*.46,z+2,b+6,z-3,b+w,z+1);stroke(i%5?seafoam:gold,rnd(i,742)*1.61+.37,.67*(1.-a));
  }
  for(int i=0;i<7;i++){double u=fract(i*.142857+T*.32);ellipse(0,12,211+105*u,7+30*u);stroke(mint,1.28,.44*(1.-u));}
}
void depth(double offset,double lightpos,double quality=1){
 grad(0,0,0,H,{{0,0x186478},{.32,0x073a59},{.68,0x061b37},{1,0x03091a}});cairo_paint(c);
 {Scope p;screenAdd();
  glow(lightpos,-200,1411,0x46e3d2,.29);
  glow(lightpos,-20,468,0x82fde4,.53);
  for(int i=0;i<42;i++){
    double t0=rnd(i,917)-.5;
    double x=lightpos+t0*2240.+72*sin(i+.3*T)-offset;
    double w=21+rnd(i,733)*151,m=391+896*rnd(i,734);
    M(x,-18);L(x+w,-18);L(x+w*1.6+t0*1100-200,m);L(x-.3*w+t0*1100-200,m);X();
    double intensity=(.013+.078*rnd(i,912))*(.48+.56*cos(i+T*.61));
    grad(x,0,x,m,{{0,0xaafff9,intensity},{1,mint,0}});fill();
  }
  for(int i=0;i<89;i++){
    double x=fract(rnd(i,140)-T*.017)*2290-160,y=1.+112*pow(rnd(i,152),2)+14*sin(.006*x+T+i);
    double w=27+170*rnd(i,928);
    M(x-w,y);C(x-w*.41,y-12,x+w*.42,y+6,x+w,y);stroke(0xacf5ef,.6+rnd(i,77)*3,.24);
  }
 }
 for(int i=0;i<126;i++){
    double x=fract(rnd(i,807)-offset*.0007)*2030-45+18*sin(T+i),y=fract(rnd(i,811)-T*(.025+.05*rnd(i,816)))*1160-40;
    double r=.8+pow(rnd(i,813),5)*9;
    arc(x,y,r,.47,5.62);stroke(0xa2f5f3,.75,.33);dot(x-r*.65,y-r*.49,r*.17,0xffffff,.76);
 }
 for(int i=0;i<9;i++){
   double x=fract(rnd(i,1102)-T*.027-offset*.0004)*2160.-120,y=fract(rnd(i,1112)-T*.027)*1430.-180;
   jelly(x,y,.26+.29*rnd(i,1114),i*1.44,.16*cos(.55*T+i),i%3?mint:0xffb2a1);
 }
 wind(.64);
}
void floatingTemple(double x,double y,double k,int towercount){
 Scope s;place(x,y,k,.034*sin(T*.76+towercount));
 for(int i=0;i<towercount;i++){
   double x1=(i-towercount*.5)*57,y1=-8-36*rnd(i,331);
   tower(x1,y1,.61+rnd(i,831)*.87,.97,2+i%5);
   for(int j=0;j<3;j++){
      double a=x1+52*rnd(i,j)-24,b=y1+9*rnd(i,3+j);
      M(a-16,10);L(a,b-47);L(a+21,6);fil(0x143e4c);
   }
 }
 double w=47*towercount;
 M(-w,1);for(int j=0;j<=42;j++){double p=j/42.;L((2*p-1)*w,-13-51*sin(p*PI)*rnd(j,20));}
 L(w,0);
 for(int j=42;j>=0;j--){double p=j/42.;L((2*p-1)*w,(36+102*rnd(j,631))*sin(p*PI));}X();
 grad(0,-50,0,155,{{0,0x15313c},{.22,0x331637},{1,0x773553}});fill();
 for(int i=0;i<40;i++)dot((rnd(i,810)-.5)*1.7*w,-13+14*rnd(i,741),.6+rnd(i,482)*1.1,gold,.73);
 for(int i=0;i<7;i++){
   double a=(rnd(i,912)-.5)*w*1.46,b=62+146*rnd(i,78);
   for(int j=0;j<3;j++){
     M(a+2*j,5);C(a+j*4,72,a+j*6-6,b*.61,a+11*sin(i+T)+j*9,b);grad(a,0,a,b,{{0,mint,.79},{1,cream,0}});st(2+j);
   }
 }
}
void seals(double a,double x,double y,double k,bool ending=false){
 Scope z;place(x,y,k);
 if(a<.001)return;
 if(!ending){
   for(int i=0;i<3;i++){
      double s0=sm(4.13+.19*i,5.14+.19*i,T);
      const char* names[]={"倒","悬","海"};
      double x0=(i-1)*(139+12*(1-s0));
      txt(names[i],x0,4+25*(1-s0),114,0x020b21,.73*a*s0,true);
      txt(names[i],x0,0+25*(1-s0),114,cream,a*s0,true);
   }
   rect(196,-12,33,35);fil(0xbd292b,a);
   txt("潮",212.5,15,25,cream,a,true);
 }
 double xx=0,yy=ending?0:65;
 const string letters="THE SEA ABOVE";double space=ending?26:21;
 for(int i=0;i<int(letters.size());i++){
    string sub=letters.substr(i,1);txt(sub.c_str(),(i-6)*space,yy,19,cream,a*.89);
 }
 line(-205,yy-6,-155,yy-6,gold,1.22,.8*a);line(155,yy-6,205,yy-6,gold,1.22,.8*a);
 star(-207,yy-6,5,gold,.93*a);star(207,yy-6,5,gold,.93*a);
}
void meteor(double t,double x,double y,double d,double k,U co=cream){
 if(t<0||t>1.75)return;
 Scope b;screenAdd();place(x+t*d,y+t*172,k,atan2(172.,d));
 double a=sm(0,.2,t)*sm(1.74,.77,t),len=442*sm(0,.5,t);
 grad(-len,0,0,0,{{0,co,0},{.77,co,a*.29},{1,co,a}});M(-len,0);L(0,-1.6);L(0,1.6);fill();glow(0,0,33,co,a*.69);star(0,0,13,cream,a);
}
void finalGrade(double vignette=.53,double flash=0){
 Scope sc;rad(960,492,1245,{{0,0x00091e,0},{.49,0x00071a,.014},{.76,0x000716,vignette*.35},{1,0x010417,vignette*.89}});rect(0,0,W,H);fill();
 if(flash>.002)wash(cream,sat(flash));
}

