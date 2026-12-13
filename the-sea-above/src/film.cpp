#include "effects.hpp"
void photo(int frame){
  at(frame/60.);
  c=scene.canvas;Scope base;
  wash(ink);
  double t=T;
  auto u=[&](double a,double b){return sat((t-a)/(b-a));};
  auto easeT=[&](double a,double b){return ease(u(a,b));};
  auto flash=[&](double s,double a){return t<s?0.:a*exp((s-t)*8.);};
  auto bright=[&](double s,double a,double dur){return a*exp(-sqr((t-s)/dur));};
  double white=0.,dark=.56;
  if(t<4){
    double p=u(0,4),z=211+82*easeT(0,3.8);
    depth(0,810);
    double x=949+28*cos(p*2.36),y=512+15*sin(2.74*p);
    double k=z/8.45;
    whale(x+(468-214)*k,y-7*k,k,0,0,false,true);
    {
      Scope s;screenAdd();
      glow(x-60,y-35,z*1.98,0xffa539,.14+.07*Ding);
      star(x-.54*z,y-.39*z,26+11*Ding,cream,.82);
    }
    wind();dark=.79;white=bright(3.997,.68,.086);
    wash(0x020717,.87*sm(3.53,3.77,t)*sm(4.009,3.844,t));
  }else if(t<8){
    double q=u(4,8),mx=694-75*q;
    skyScene(mx,415+31*q,296+33*q,.0,.58,67*q);
    coast(781,0,31*q,true);water(781,mx,316,.0);
    swallows(260+473*q,487-146*q,.73,13,.0);
    skiff(761-143*q,890+6*cos(t*2),.69+q*.116,-.022+.024*sin(t*3.05));ruffle(761-143*q,893,.67);
    fire(608-32*q,837,.39,.4);wind(.84);
    meteor(t-5.57,1530,73,-428,.84);
    seals(sm(4.08,4.56,t)*sm(7.94,7.36,t),1375,452,1.+.045*q);
    white=flash(4,.57);
  }else if(t<12){
    double q=u(8,12);
    skyScene(1176-q*127,350+15*q,382+q*43,.12,.46,-32*q);
    coast(720,.1,-20*q);water(720,1088,380,.12);
    swallows(1521-460*q,457,.61,13);
    double x=841+83*q,y=866+10*sin(t*2);double k=2.02+.61*q;
    skiff(x,y,k,.016*sin(2.05*t));
    ruffle(x,y+27,k);
    fire(x-176*k,y-98*k,.89,.33);
    wind();
    current(1038,.44,13,88,0x092237,.84,3.);
  }else if(t<16){
    double q=u(12,16),x=1080+161*q,y=1035-74*q;
    skyScene(500+163*q,259+190*q,539,.085,.38,44);
    coast(860,.07);water(860,552,430,.07);
    skiff(x,y,4.75-.28*q,-.031+.022*sin(t*2.38));
    swallows(244+407*q,259,.35,7);
    fire(x-800,y-454,1.44,.44);wind(1.12);
    current(1116-1354*pow(q,12),.64,51,235,0x0b435b,.96,1.48);
  }else if(t<24){
    double q=u(16,24),p=easeT(16,24);depth(q*340,812+321*q);
    for(int i=0;i<4;i++)jelly(1668-i*454-271*q,405+475*rnd(i,614)-q*431,1.14+rnd(i,610)*.91,i*.67,.15*sin(i+.38*t),i==2?0xffbc9b:seafoam);
    shoal(1524-966*q,599-345*q,.68,.12,66);
    {Scope s;place(924+169*cos(2*p),1174-901*p,.55+.53*p,.26-.30*p);whale(0,0,1.41,.07); }
    fire(1118-533*q,890,1.41,.87,true);
    jelly(492-860*q,706-968*q,3.74,6,.21,mint);
    jelly(2370-719*q,1074-925*q,2.81,8,-.35,0xffc3a4);wind(.74);
  }else if(t<30){
    double q=u(24,30);
    skyScene(819+q*375,483,296+69*q,.085,.46,-30*q,true);
    coast(655,.085,q*114,true);water(655,819+q*375,286,.085,1.88);
    double h=sin(T*1.5);
    current(741+33*h,.74,28,162,0x0a3047,.53,6);
    skiff(547-194*q,726+27*h+36*q,1.06+.21*q,.10*cos(T*1.5));ruffle(547-194*q,738+27*h+36*q,1.);
    double x=2291-1012*q,y=1081-256*q;
    whale(x,y,1.53,.21+.15*sin(3*q),1.);
    current(900-q*49,.8,43,158,0x165b70,.91,4.);
    foam(1120,884,1.,.29+.5*q+(Tap+Kick)*.128,T);
    current(950+51*cos(T),.51,46,233,0x0a2e45,1.,.59);
    wind();
    meteor(t-25.2,1433,210,-491,1.25);meteor(t-27.2,763,143,-575,.83);
    white=flash(24,.12);
  }else if(t<32){
    double q=u(30,32);double k=18+26*easeT(30,31.84);
    skyScene(880,490,117,0,0);
    whale(954+254*k,522-7*k,k,0,0,false,true);
    wind(.64);dark=.84;wash(0x060d21,sm(31.48,31.87,t)*.76);
    for(int i=0;i<3;i++){Scope a;screenAdd();double a1=bright(31.625+.115*i,.78,.085);double x=805+i*122.;
      glow(x,511,148,0xff8e3a,a1);star(x,511,6+a1*56,cream,a1);}
    white=bright(32.,.96,.064);
  }else if(t<40){
    double q=u(32,40),p=easeT(32,40),mx=1146-291*p,y=828;
    double rise=1.-pow(1.-q,4.12);
    double z=1.18+.31*q+.022*Kick;
    double fishX=1341-784*q,fishY=915-514*rise+138*q+41*cos(5.5*q);
    skyScene(mx,402,379-37*q,.0,.63,168*q);
    coast(y,0,91*q,true);
    swallows(572+527*q,347-162*q,.96,19);
    whale(fishX,fishY,z,.75-.96*rise+.37*sin(q*3),0);
    water(y,mx,307,0,2.42);
    foam(1218-330*q,y+.0,1.19,(.11+.89*sin(pow(q,.65)*PI))*(1+.21*Kick),t);
    skiff(453-166*q,y+97+15*sin(t*2),.83+.14*q,.07*cos(t*3));ruffle(453-166*q,y+106+15*sin(t*2),.8);
    fire(fishX-163,fishY-133,1.38,1.17);wind();
    current(1052,.63,18,109,0x08355a,.87,3);
    white=flash(32,.83)+.022*Tap;
  }else if(t<44){
    double q=u(40,44);
    skyScene(1238,283,375,.12,.41);
    double z=3.19+.74*q;
    whale(2217-949*q,481+46*sin(3.4*q),z,.13-.11*q,.94,false,true);
    shoal(1575-990*q,964,.89,.26,28,true);wind();
    fire(422+40*q,633,.96,.19);white=flash(40,.23);
  }else if(t<48){
    double q=u(44,48);
    skyScene(1701-170*q,185,350,.2,.55);
    coast(865,.19,91*q);water(865,1432,362,.19);
    whale(500+394*q,301-144*q,1.84,.31-.59*q,.18,true);
    skiff(1219-250*q,969-72*q,1.8+.21*q,.023*cos(t*2));ruffle(1219-250*q,978-72*q,1.9);
    fire(901-263*q,794,1.2,.51);wind();
    lanterns(22,.58,.074);white=flash(44,.18);
  }else if(t<56){
    double q=u(48,56),p=easeT(48,56);
    skyScene(884,536,346+170*p,.19+.43*p,.52,140*p,q>.8&&false);
    {
      Scope s;place(924,529,1.0+q*.17,-.31+1.47*p);
      orbital(0,0,513,.87,t*.117);orbital(0,0,625,.57,-t*.145);
      for(int k=0;k<3;k++){
        Scope a;rot(k*TAU/3+t*.432);
        double r=456+57*sin(q*PI);
        whale(0,-r,.537,.095,k);
        for(int j=0;j<83;j++){
           double a1=-PI/2.+.45+1.26*rnd(j,181+k);double r1=r+24*sin(a1*9.+t)+32*(rnd(j,207)-.5);
           double size=.86+2.16*rnd(j,61);
           star(r1*cos(a1),r1*sin(a1),2.7*size,cream,.8);
        }
      }
    }
    lanterns(56,1.07,.083);fire(946,626,.77,.71);
    wind(1.12);white=flash(48,.27)+bright(56,.72,.13);dark=.66;
  }else if(t<64){
    double q=u(56,64);
    depth(q*180,1108-441*q);
    jelly(836+190*q,534-136*q,3.71+1.26*q,.3,.086*cos(t*.71),0x93fbf1);
    jelly(137+18*q,589-221*q,1.56,3,.12,0x99ddef);
    jelly(1501-157*q,724-239*q,1.34,5,-.22,0xffb5a6);
    shoal(1111-541*q,763,.59,.16,39,false);
    fire(902,616,.98,.81,true);wind();white=flash(56,.64);
  }else if(t<72){
    double q=u(64,72),p=easeT(64,72);
    depth(q*360,639+531*q);
    shoal(421+1900*q,378,.68,-.13,48,false,true);
    whale(1425-668*q,781-350*p,1.59-.52*p,.215+.18*sin(q*5));
    fire(914-294*q,652-336*p,1.2,.62,true);
    jelly(41-576*q,631-334*q,3.4,.06,-.29,0xffcfb8);jelly(2401-531*q,584-310*q,2.81,1.6,.33);
    {Scope a;place(936,100+64*q,.89,.07*sin(T));scale(1,-1);skiff(0,0,1,-.05);}
    wind();
  }else if(t<80){
    double q=u(72,80),p=easeT(72,79);
    skyScene(960,540,191+182*p,.13,.56+q*.35,57*q,true);
    orbital(960,540,474,.4+q*.4,.058*t+.56*q);
    double h=935+85*p;
    coast(h,.12);
    {Scope a;tr(1920,1080);rot(PI);coast(955+58*p,.14,28*q);}
    water(h,960,222,.15,1.);water(1080-(955+58*p),960,222,.15,1.,true);
    whale(1465+677*q,418-111*q,.74,.21,0,true);whale(412-622*q,654+163*q,.7,-.20,1.45);
    for(int j=0;j<95;j++){
      double rad=fract(.49*rnd(j,69)+q*2.83+.7*rnd(j,676)),angle=TAU*rnd(j,678)+sin(t*.43);
      double z=200+965*rad;
      line(960+cos(angle)*z,540+sin(angle)*z,960+cos(angle)*(z+86*rad),540+sin(angle)*(z+86*rad),mint,1.4,.5*(1-rad));
    }
    wind();
    wash(0x030517,sm(78.79,79.24,T)*.97);
    if(t>79.2){
       Scope f;screenAdd();double a=sm(79.33,79.93,t);
       line(960-735*a,540,960+735*a,540,cream,1.4+a*2,a*.73);glow(960,540,81+733*a*a,gold,a*.83);star(960,540,168*a,cream,a*.95);
    }
    white=bright(80.,.94,.088);
  }else if(t<88){
    double q=u(80,88),p=easeT(80,88),mx=730+545*p;
    skyScene(mx,536,360,.84,.58,106*p);
    double h=922+33*sin(q*PI);
    {Scope s;tr(1920,1080);rot(PI);coast(936,.7,73*p,true);}
    coast(h,.62,101*p,true);
    floatingTemple(1710-167*q,672+9*sin(t),.88,5);floatingTemple(257-160*q,624+12*cos(t),.44,3);
    whale(1548-966*q,550-121*sin(q*PI),1.04+.21*p,.21-.37*q,.6);
    whale(1843-913*q,734-104*sin(q*PI),.53+.041*p,.24-.32*q,2.4);
    water(h,mx,359,.69);water(144,mx,359,.73,.94,true);
    skiff(483-85*p,982,.56,.028*cos(t));ruffle(483-85*p,990,.57);
    fire(637+225*q,671,.78,.93);
    lanterns(47,.78,.047);swallows(219+642*q,422-35*q,.64,9);
    wind();white=flash(80,.94);
  }else if(t<96){
    double q=u(88,96),p=easeT(88,96);
    skyScene(1434-1142*q,345,302+63*q,.89,.73,85*q);
    coast(982,.72,200*q,true);
    floatingTemple(212+1131*q,595,.69,5);floatingTemple(1251+794*q,461,.42,3);
    double x=1092-341*p,y=722+76*sin(T*1.23);double z=1.95+.53*p;
    {Scope s;place(x,y,z,.08*cos(T*.9));
      whale(0,0,1,0);
      skiff(-111,-118,.58,.02*sin(2.31*T));
      fire(-213,-170,.35,.54);
    }
    wind();lanterns(39,.83,.073);shoal(1061-460*q,974,.83,-.14,53,true,true);
    white=flash(88,.21)+bright(96,.77,.14);
  }else if(t<104){
    double q=u(96,104),p=easeT(96,104);
    double mx=951+76*sin(q*PI);
    skyScene(mx,544,412+103*q,1,.62);
    double h=871+133*p;
    {Scope s;tr(1920,1080);rot(PI);coast(h,.88,-81*q,true);}
    coast(h,.88,-109*q,true);
    for(int i=0;i<5;i++){
       double angle=i*TAU/5.+T*.47;
       double x=mx+cos(angle)*648,y=540+sin(angle)*254;
       double k=.39+.16*cos(angle-1.57);
       whale(x,y,k,.26*cos(angle),i*1.4,sin(angle)<0);
    }
    water(h,mx,414,.97);water(1080-h,mx,437,.93,1.,true);
    skiff(mx,586+17*sin(2.7*T),.95+q*.27,.07*sin(t));
    fire(mx-170,465,1,.63);swallows(mx+143,414,.61,11);
    lanterns(142,.98,.067);wind();white=flash(96,.81)+.019*Kick;
  }else if(t<112){
    double q=u(104,112),p=easeT(104,112);double h=776,mx=830-266*p;
    skyScene(mx,399+171*p,343,.96-.61*p,.48,-126*q);
    coast(h,.76-.47*p,25*q,true);
    double x=415+1296*q,y=482-236*sin(q*PI)+542*pow(q,3.8);
    whale(x,y,1.35,.94*q-.46,1.04,true); 
    water(h,mx,360,.84-.43*p,1.3);
    double w=sm(.54,.86,q)*sm(.999,.84,q);
    if(w>.01)foam(1537,h,1.22,w,t*1.72);
    skiff(417+55*q,931,1.16+.12*q,.072*sin(t*2.4));ruffle(417+55*q,942,1.22);
    current(1034,.49,21,151,0x0d273a,.73,1.56);wind();
    swallows(1780-415*q,281+139*q,.66,12,-2);
    lanterns(41,.68,.084);
    white=flash(104,.27);
  }else if(t<116){
    double q=u(112,116);
    skyScene(832+176*q,425-157*q,319-52*q,.37-.32*q,.48,44);
    coast(863,.19);water(863,881,256,.34);
    skiff(1147-52*q,952,2.31-.61*q,.018*cos(t*1.6),easeT(112.3,116)*1.52);
    fire(731,563,1.2,.82);wind();
    white=flash(112,.25);
  }else{
    double q=u(116,120),p=easeT(116,120);
    skyScene(960,397,157-23*p,.01,.36);
    coast(855,0);water(855,960,140,.1);
    paperlight(957+27*sin(T*.84),416-131*p,.68-.48*p,.087*cos(T*2));
    glow(966,411-126*p,77,0xff8164,.36);
    skiff(1027-111*q,920,.34,-.016);
    wind(.63);seals(sm(116,116.68,t)*sm(119.62,118.73,t),948,690,1,true);
    white=flash(116,.12);
  }
  finalGrade(dark,white);
  if(T>118.84)wash(0x010410,sm(118.84,120.03,T));
}
int main(int argc,char **argv){
 readScore();for(int i=0;i<65536;i++)sintab[i]=sin(i*TAU/65536.);
 caches();c=scene.canvas;
 if(argc<2)return 0;
 if(string(argv[1])=="stills"){
    for(int i=2;i<argc;i++){
       int f=int(round(60*atof(argv[i])));photo(f);
       scene.png("frames/"+to_string(f)+".png");
    }return 0;
 }
 int start=atoi(argv[1]),end=atoi(argv[2]);double t=clock()/double(CLOCKS_PER_SEC);
 for(int i=start;i<end;i++){
   photo(i);scene.flush();
   if(fwrite(scene.px.data(),4,W*H,stdout)!=W*H)return 2;
 }
 cerr<<"frames "<<start<<" - "<<end<<": "<<(clock()/double(CLOCKS_PER_SEC)-t)<<" cpu s"<<endl;
 return 0;
}
