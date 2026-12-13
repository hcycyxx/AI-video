#pragma once
#include "ocean.hpp"
void iris(double x,double y,double r,double blinkoff=0,double peek=0){
 Scope q;place(x,y,r);double blink=0;
 for(double v:{3.73,30.49,46.82,69.82,117.86}){
   blink=max(blink,sm(.19,.013,fabs(T+blinkoff-v)));
 }
 for(int i=0;i<4;i++){
    double h=i*.36;
    M(-3-h,.16);C(-1.6,-.77-h,-.36,-2-h,1.05,-1.25-.82*h);C(2.61,-.55-.4*h,3.45,1.,4.6+h,1.04);
    stroke(0x82d7d7,.025,.6-i*.105);
 }
 M(-2.69,.31);C(-1.84,-.56,-.43,-1.80,1.39,-.84);C(2.38,-.33,2.72,.57,3.32,.63);C(1.82,.55,.06,2.16,-2.69,.31);X();fil(0x03101c);
 {
 Scope qw;scale(1,1-.976*blink);
 M(-2.3,.22);C(-1.23,-1.44,.79,-1.35,2.42,.47);C(.73,1.2,-.81,1.52,-2.3,.22);X();clip();
 grad(0,-1,0,1,{{0,0x0d324b},{.61,0x33849a},{1,0x94efe3}});cairo_paint(c);
 tr(-.18+.068*sin(.86*T),.022*cos(.89*T));
 rad(0,0,1.19,{{0,0x361218},{.54,0xba4625},{.77,0xffb63e},{.88,0xffdb7d},{1,0x331921}});
 circle(0,0,1.24);fill();
 for(int i=0;i<96;i++){
     double ang=i*TAU/96.,m=.63+.31*rnd(i,1);line(cos(ang)*m,sin(ang)*m,cos(ang)*1.06,sin(ang)*1.06,(i%2?cream:0x69210e),.014+.017*rnd(i,3),.49);
 }
 dot(0,0,.717,0x030919);
 glow(-.12,-.38,1.46,0x38aece,.42);
 arc(0,0,.73,1.,3.5);stroke(cream,.057,.64);
 dot(-.364,-.368,.23,cream);dot(-.04,-.52,.088,0xffffff);dot(.166,-.43,.055,cream,.81);
 if(peek>.001){
    double k=peek;
    for(int i=0;i<8;i++)line(-.49,.182+i*.021,.58,.18+i*.024,gold,.003,k*.45);
    M(-.31,.085);C(-.18,.14,.13,.185,.351,.112);L(.26,.181);L(-.21,.17);fil(ink,k);
    line(.09,.13,.09,-.22,ink,.018,k);dot(.09,-.211,.066,0xfb5026,k);glow(.09,-.22,.173,0xff8616,.69*k);
 }
 }
 M(-2.4,.24);C(-1.4,.3-1.56*(1-blink),1.,.29-1.54*(1-blink),2.45,.53);stroke(0x020916,.17);
 M(-2.33,.36);C(-1.,.56+1.01*(1-blink),.45,.71+.71*(1-blink),2.52,.55);stroke(gold,.035,.79);
}
void flipper(double x,double y,double s1,double r,U co,bool far=false){
 Scope p;place(x,y,s1,r);
 auto path=[](){
    M(-12,-16);C(56,-24,125,9,164,42);C(224,95,304,117,327,154);
    C(316,158,308,153,299,155);C(284,150,263,149,249,146);C(229,135,212,139,193,128);
    C(172,120,166,125,142,112);C(125,110,108,101,99,94);C(62,80,43,73,21,56);C(-16,26,-23,4,-12,-16);X();};
 path();grad(80,-15,31,101,{{0,far?0x146080:0x0b2c48},{.59,co},{.79,0x37959f},{.93,0xb5ede3},{1,0xfbf0c4}});fill();
 {Scope a;path();clip();
 for(int i=0;i<18;i++){
    M(3,-12+i*3.86);C(119,i*3.8+1,216,124+i*1.76,330,157-i*.43);stroke(i%4==0?gold:0x69c7bd,.59,.59);
 }
 for(int i=0;i<108;i++)dot(332*rnd(i,912),153*rnd(i,322),.47+rnd(i,712)*.96,seafoam,.47);
 }
 M(26,-17);C(61,-18,119,3,164,42);C(218,88,289,108,326,154);stroke(mint,1.6,.78);
 M(102,103);C(168,138,230,146,325,154);stroke(cream,.76,.69);
}
void whale(double xx,double yy,double size,double tilt,double phase0=0,bool reverse=false,bool lantern=false){
 Scope all;place(xx,yy,size,tilt);if(reverse)scale(-1,1);tr(-468,0);
 double motion=T*1.31+phase0,bend=sin(motion),pitch=cos(motion+.43),h=43*bend;
 double fin=-.32+.44*sin(motion-.59);
 // The far fin beats a little ahead of the near one.
 flipper(271,72,.84,fin+.47,0x0d3b53,true);
 { Scope sc;place(856,-42+h*.60,1,.36*pitch+.17*bend);
   M(-58,0);C(-16,-46,37,-68,68,-95);C(102,-117,123,-140,151,-142);
   C(156,-106,139,-51,54,-5);L(48,4);C(111,-13,157,1,190,38);C(137,36,119,69,45,29);C(-6,15,-44,21,-58,0);X();
   grad(84,-122,84,56,{{0,0x71cecc},{.105,0x388ba7},{.45,0x143954},{.68,0x092541},{.89,0x256778},{1,cream}});fill();
   M(-45,-3);C(4,-40,42,-70,71,-94);C(103,-118,122,-135,151,-142);stroke(0xbfefdd,1.6);
   for(int j=1;j<=7;j++){
      M(-19,j*2-8);C(23,-42+j*4,119,-55-j*4,146,-140);stroke(j%3?0x6dc9c5:gold,.7,.61);
      M(2,j*2-2);C(67,j*3,116,-15+j*7,185,37);stroke(j%3?0x63bdbf:cream,.88,.64);
   }
 }
 auto path=[&](){
   M(2,-11);C(12,-50,90,-91,151,-98);C(234,-124,399,-119,525,-86);
   C(566,-79,617,-57,657,-79);C(648,-58,647,-57,705,-48);
   C(754,-40,816,-44+h*.40,865,-56+h*.62);C(877,-57+h*.67,884,-47+h*.64,874,-34+h*.54);
   C(774,2+h*.25,714,9,653,35);C(531,75,449,127,314,134);C(202,149,99,125,61,85);C(28,57,-5,22,2,-11);X();
 };
 path();
 grad(315,-114,346,149,{{0,0x6acecc},{.043,0x2b829a},{.18,0x134964},{.38,0x0c2b49},{.59,0x061a33},{.72,0x164565},{.846,0x428e98},{.93,0xc1e5d5},{1,cream}});fill();
 { Scope inside;path();clip();
   rad(195,-44,312,{{0,0x253664,.26},{1,0x184b68,0}});rect(0,-120,910,281);fill();
   for(int i=0;i<34;i++){
      double kk=139*rnd(i,911),xb=297*rnd(i,912),
          yp=-132+i*3.55;
      M(xb-190,yp+82-kk*.18);C(xb+23,yp-56,509,yp+.65*kk,844,yp*.2+19+h*.6);
      stroke(i%8==0?0x9ce8d7:0x65caca,.33+1.26*rnd(i,913),.075+.135*rnd(i,914));
   }
   // The ventral plates converge just ahead of the pectoral joint.
   M(-14,2);C(36,41,98,60,180,62);C(256,66,302,80,365,82);C(508,92,695,7,864,-16+h*.56);L(889,176);L(-10,180);X();
   grad(135,27,126,145,{{0,0x255372},{.22,0x28637c},{.69,0x83c8c1},{1,0xfde1ae}});fill();
   for(int j=0;j<19;j++){
      double f=j/17.;M(-13,3+f*22);C(68,66+62*f,126,46+107*f,275,73+76*f);
      C(442,93+43*f,603,48+2*f,776,-7+h*.44);
      stroke(0x042845,.92+1.25*(1-f*.33),.84);
      M(-13,5+f*22);C(68,68+62*f,126,48+107*f,275,75+76*f);stroke(cream,.74,.68);
   }
   for(int i=0;i<606;i++){
      double x=rnd(i,20)*887,y=rnd(i,21)*212-118,m=rnd(i,22);
      double r=.2+1.26*pow(m,3.6);
      dot(x,y,r, i%7?mint:gold,.19+.60*abs(sin(T*1.41+i)));
   }
   // Pilgrimage across the whale: hand-laid asterisms and engraved gold lines.
   for(int i=0;i<3;i++){
     double lastX=0,lastY=0;
     for(int j=0;j<8;j++){
       double x=73+i*199+j*31.+rnd(j,80+i)*12;
       double y=-10-43*rnd(j,49+i)+13*sin(j*1.64+i);
       if(j)line(lastX,lastY,x,y,0xbffdee,.55,.48);
       lastX=x;lastY=y;
       double spark=.48+.43*cos(j*1.4+i-T*2.4)+.36*Ding;
       glow(x,y,11+15*spark,gold,.31*spark);
       dot(x,y,1.64,cream,.92);star(x,y,3.3+7*spark,cream,.5+spark*.43,.64);
     }
   }
   for(int i=0;i<8;i++){
       M(288,-115+i*4.5);C(389,-114+i*3.4,483,-93+i*5.,683,-50+i*1.05);stroke(0xadf4e9,.62,.39);
   }
   for(int j=0;j<4;j++){double p=T*.17+j*.24;double x=fract(p)*906;double y=-52+22*sin(x*.021);glow(x,y,35,0x6df1da,.16);}
 }
 // Warm reflected horizon, knobbly leading edge, two folds.
 M(2,-11);C(12,-50,90,-91,151,-98);C(234,-124,399,-119,525,-86);C(566,-79,617,-57,657,-79);stroke(0xd1fbdf,1.7,.89);
 M(7,-6);C(40,32,148,33,194,26);C(225,26,233,43,244,42);stroke(0x020e20,3.1,.99);
 M(8,-2);C(41,36,148,36,194,29);C(225,29,233,46,244,45);stroke(seafoam,1,.8);
 for(int i=0;i<31;i++){
    double x=16+162*rnd(i,8),y=10*sin(x*.063)-62+rnd(i,16)*54;
    if(x<50)y=29*rnd(i,111)-35;
    double r=1+rnd(i,112)*1.91;dot(x,y,r,0x082039,.9);arc(x,y,r,3.23,5.52);stroke(mint,.86,.78);
 }
 iris(214,7,8.45,phase0*.03,lantern?1:0);
 flipper(305,57,1.092,fin+.083,0x174a65);
}
void tassel(double x,double y,double len,double w,double flutter,bool crimson=true){
    const int N=48;V up[N+1],lo[N+1];
    for(int j=0;j<=N;j++){
       double u=j*1./N;
       double yy=y-u*len*.057+u*(.039*len*sin(u*8.-T*4.3+flutter)+.023*len*sin(u*14.-T*3.0+flutter)+.048*len*cos(u*3.3+T*2.5));
       double h=w*(.52+.19*sin(u*8.4-T*4+flutter)+.11*sin(T+u*12))*(1-.9*pow(u,4));
       up[j]={x+len*u,yy-h};lo[j]={x+len*u,yy+h};
    }
    M(up[0]);for(auto p:up)L(p);for(int j=N;j>=0;j--)L(lo[j]);X();
    grad(x,y,x+len,y+22,{{0,crimson?0x94132b:0x040c22},{.22,crimson?0xff4a22:0x0a1832},{.57,crimson?0xc81c2d:0x0b1d39},{1,crimson?0xff9861:0x20516b}});fill();
    M(up[0]);for(auto p:up)L(p);stroke(crimson?0xffb36e:0x8de4e4,.84,.68);
}
void paperlight(double x,double y,double k,double tilt,double intensity=1.){
 Scope z;place(x,y,k,tilt);
 glow(0,0,126,0xff5821,.31*intensity);glow(0,0,57,0xff8f31,.54*intensity);
 for(int j=-1;j<=1;j++)line(4*j,23,4*j+3*sin(2*T+j),31+12*rnd(j,91),0xff6036,1.54);
 rect(-7,18,14,6);fil(0x56172a);
 ellipse(0,0,17,22);rad(-3.,1.,24,{{0,0xfffeed},{.44,0xffdf71},{.77,0xff6f26},{1,0xca251d}});fill();
 for(int j=-2;j<=2;j++){
   M(3*j,-20);C(j*8,-9,j*8,9,3*j,20);stroke(0x9d2f1a,.67,.71);
 }
 rect(-8,-23,16,5);fil(0x33203b);line(-9,-21,9,-21,gold,1.12);
 {Scope s;screenAdd();glow(0,0,31,0xff961a,.37+intensity*.16);}
}
void voyager(double x,double y,double k,double lean=0){
 Scope sc;place(x,y,k,lean);
 for(int i=0;i<4;i++)tassel(-11,-132+i*4,102-9*i,6,.64+i*.37,false);
 // loose hair, kimono-like layers and trailing ribbon, looking back over one shoulder
 M(-30,-103);C(-37,-85,-64,-38,-75,0);C(-55,9,47,12,71,-2);C(43,-26,29,-70,16,-103);X();
 grad(-45,-97,51,-11,{{0,0x61142a},{.27,0xd42622},{.57,0xfa4023},{1,0x571835}});fill();
 M(-39,-73);C(-21,-64,-39,-16,-52,4);L(-10,6);L(4,-85);fil(0xff9b53,.61);
 M(-29,-95);L(24,-89);L(18,-55);L(-17,-58);X();fil(0x0d2940);
 M(-32,-99);C(-60,-87,-56,-60,-79,-33);C(-56,-36,-40,-47,-28,-60);L(-21,-83);fil(0xe94725);
 M(-67,-54);C(-49,-64,-39,-76,-34,-81);stroke(gold,1.35,.83);
 M(-15,-107);C(13,-107,31,-98,40,-86);C(54,-64,54,-50,70,-45);C(51,-38,19,-43,7,-54);L(-3,-89);X();
 grad(0,-92,54,-42,{{0,0xffb055},{.28,0xff5731},{1,0x8b1428}});fill();
 for(int i=0;i<4;i++){
   M(-22+i*14,-45);C(-21+i*13,-29,-23+i*21,-11,-34+i*22,4);stroke(0xffc86b,.89,.81);
 }
 M(-31,-65);C(-13,-61,7,-61,25,-69);stroke(0xffc35f,3.67);
 for(int n=0;n<26;n++){double x1=28+rnd(n,64)*34,y1=-85+rnd(n,10)*34;
    if(x1-30 < (y1+85)*.82)star(x1,y1,1+rnd(n,13)*1.77,gold,.71);}
 for(int i=0;i<6;i++){
   M(-8+i*3.24,-100);C(-13+i*3.24,-82,-21+i*3.7,-66,-26+i*5,-57);stroke(0xf9c16d,.46,.6);
 }
 M(-12,-60);C(-14,-42,0,-35,-26,-9);stroke(0xffc468,.73,.9);
 for(int i=1;i<4;i++){
   arc(-9,-50,4.1*i,-.5,1.7);stroke(0xffda79,.42,.78);
 }

 M(-13,-145);L(-27,-119);L(-10,-99);L(10,-105);L(4,-144);X();fil(0xed8d5b);
 M(-28,-150);C(-47,-126,-35,-121,-30,-115);L(-16,-112);L(14,-129);L(5,-151);X();fil(0xffdab3);
 M(-38,-139);C(-39,-163,-17,-170,5,-158);C(34,-141,13,-119,42,-111);C(23,-106,-23,-107,-28,-130);L(-31,-149);X();fil(0x050d21);
 arc(-11,-141,24,PI,4.99);stroke(0xffbc72,1.7,.91);
 dot(6,-160,11,0x0a1729);line(-4,-159,25,-154,0xffcb57,2.12);dot(21,-154,3,cream);
 for(int i=0;i<9;i++){
    M(-33+i,-146-i*1.41);C(-19+i,-155-i*1.5,-11+i*1.2,-113.,17+i*2,-113+1.83*sin(i));stroke(i%3?0x6ea3b4:0xfce6c1,.49,.34);
 }
 M(-30,-130);L(-32,-128);stroke(0x721026,1);
 line(17,-155,19,-131,gold,1);dot(19,-131,2.75,0xe53a22);
 M(-33,-115);C(-20,-104,4,-115,9,-112);L(13,-100);L(-26,-103);fil(0xe51e13);
 tassel(5,-108,232,11,.1);tassel(8,-106,179,7,.92);
 for(int i=0;i<6;i++){double x0=-2+13*rnd(i,381),y0=-42+34*rnd(i,382);star(x0,y0,2.7,gold,.8);}
}
void skiff(double x,double y,double k,double tilt,double release=0){
 Scope q;place(x,y,k,tilt);tr(0,3*sin(2.27*T));
 M(-221,-55);C(-118,-19,112,-17,226,-55);C(168,7,-133,20,-221,-55);fil(0x4f1d23);
 for(int j=0;j<10;j++){double x=-129+j*28;line(x,-29,x,-13,0xdf8b48,2);}
 voyager(9,-18,.925,.016*sin(T*2));
 M(-225,-61);C(-178,-31,100,-1,220,-47);C(189,-19,169,4,143,10);L(-120,10);C(-157,10,-204,-21,-225,-61);X();
 grad(0,-36,0,10,{{0,0xac5132},{.3,0x50202a},{1,0x0a1426}});fill();
 for(int j=0;j<4;j++){M(-225+12*j,-61+16*j);C(-178,-31+7*j,100,-1+7*j,220-10*j,-47+12*j);stroke(j==0?gold:0xe09246,j==0?3.45:1.02,j==0?.92:.68);}
 M(-91,-31);C(-122,-127,-169,-152,-178,-117);stroke(0x382336,4.23);
 M(-92,-32);C(-124,-128,-164,-153,-178,-119);stroke(0xffbd64,.94);
 line(-177,-117,-177,-96,0x532230,1.72);
 paperlight(-177-29*release,-75-224*release,1.,.11*sin(3.4*T),1+.2*Ding);
 glow(-150,-24,82,0xff5e18,.17);
}
void swallows(double x,double y,double s1,int count=11,double phase=0,U co=ink){
 for(int i=0;i<count;i++){
   double b=T*4.2+i*1.49+phase;
   Scope p;place(x+(rnd(i,101)-.4)*670*s1,y+s1*((-rnd(i,105)*196)+20*cos(i+.9*T)),s1*(.62+.53*rnd(i,210)),.12*sin(.77*T+i));double dy=12*cos(b);
   M(-24,dy-6);C(-10,dy-14,-3,-3,0,1);C(9,-10,17,dy-16,28,dy-8);C(11,dy-6,10,-3,2,4);L(0,7);L(-3,3);C(-8,-5,-10,dy-7,-24,dy-6);fil(co,.91);
 }
}
void jelly(double x,double y,double k,double s,double angle,U col=seafoam){
 Scope w;place(x,y,k,angle);
 double t=.95*T+s,beat=sin(2.5*t);
 scale(1+beat*.091,1-beat*.091);
 glow(0,2,182,col,.139);glow(0,-14,98,col,.213+.075*beat);
 for(int i=-8;i<=8;i++){
   double r=i*6.8,gy=122+rnd(i,71)*132;
   M(r,0);for(int j=1;j<=24;j++){double p=j/24.;L(r*(1-.30*p)+p*(19*sin(t*3.-p*7+i*.37)+13*sin(p*9+t+2*i*.12)+p*27),gy*p);}
   grad(0,0,0,gy,{{0,col,.83},{.45,col,.50},{1,col,0}});st(i%4==0?3.42:.91);
 }
 M(-83.,4);C(-78.,-103,79,-98,83,4);C(28,21,-38,23,-83,4);X();
 grad(0,-73,0,13,{{0,col,.91},{.27,col,.45},{.59,col,.14},{.88,col,.59},{1,col,.10}});fill();
 for(int i=-6;i<=6;i++){M(0,-69);C(i*11,-69,i*14,-32,i*13,6+9*cos(i*.287));stroke(col,1.23,.46);}
 ellipse(0,5,82,13);stroke(cream,1.17,.82);
 for(int i=0;i<32;i++){double x0=rnd(i,981)*119-60,y0=rnd(i,971)*43-45;dot(x0,y0,.41+1.73*rnd(i,220),cream,.66);}
 star(0,-13,9+6*Ding,cream);glow(0,-13,33,gold,.75);
}

