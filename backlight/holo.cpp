// Holographic orbital atlas, an illuminated track line over a synodic globe.
void globe_at(float cx,float cy,float r,float tilt,float phi,float s,bool fac){
 R tor(tilt),ax(phi);
 auto project=[&](V p){V a=tor.xy(ax.xz(p));return V(cx+r*a.x,cy-r*a.y,2-a.z);};
 for(int k=0;k<2;k++){
   float rad=1.1+.03*k;
   V last;
   for(int i=0;i<=540;i++){
    float a=i*TAU/540;V p=project({rad*cosf(a),.18f*sinf(a),rad*sinf(a)});
    if(i&&p.z>1.8)ln(last,p,AQUA*(k?.09:.24));last=p;
   }
 }
 for(int i=0;i<250;i++){
  float a=i*TAU/250-.16*s;float b=1.174f+.026f*(i%5?0:1);
  line(cx+r*1.15f*cosf(a),cy+r*1.15f*sinf(a),cx+r*b*cosf(a),cy+r*b*sinf(a),ICE*(i%5?.13:.56));}
 ellipse(cx,cy,1.125f*r,1.125f*r,0,.061*s,5.2,ICE*.23,1,390);
 // dark volume with rim
 int x1=max(0,int(cx-r)),x2=min(W,int(cx+r)),y1=max(0,int(cy-r)),y2=min(H,int(cy+r));
 for(int y=y1;y<y2;y++){float k=sq((y-cy)/r);
 for(int x=x1;x<x2;x++){
  float h=(x-cx)/r;float d=h*h+k;
  if(d<1){
   V &v=frame[y*W+x];
   v=v*.12f+V(.0012,.004,.011)+mix(AMBER,ICE,sat(.66f+1.6f*h))*(.009f/(1.026f-d));
  }
 }}
 for(int k=-11;k<=11;k++){
  float phi=k*pi/24,rs=cosf(phi);V prev,curr,pre2;
  for(int i=0;i<=240;i++){
   float a=i*TAU/240;V q=project({rs*cosf(a),sinf(phi),rs*sinf(a)});
   V p=project({cosf(phi*2)*cosf(a),sinf(a),sinf(phi*2)*cosf(a)});
   if(i>0){if(q.z<2.02)ln(prev,q,ICE*(k==0?.33:.079));if(p.z<2.02)ln(pre2,p,ICE*(k==0?.10:.059));}
   prev=q;pre2=p;
  }}
 // sunward scattering surface points
 state=73192;
 for(int i=0;i<138900;i++){
  float y=uni(-1,1),l=sqrtf(1-y*y),angle=rnd()*TAU;
  float qx=cosf(angle),qz=sinf(angle);
  V p={l*qx,y,l*qz};V a=project(p);
  if(a.z>2.03)continue;
  int u=790+int(angle*278.3),v=1020+int(y*875);auto px=earth+4*(v*MX+u);
  float z=px[0]*(1.f/255.f),b=px[1]*(1.f/255);
  float bright=.14+.86f*abs(p.x);
  float weight=(.014f+sq(z)*1.32f)*(b+.27)*(.55f+.55*n1(i));
  V c=mix(ICE,AMBER,ease(-.05,-.24,p.x));c*=weight*bright*2.19f;
  if(p.x>.1f&&px[2]>108)c+=AQUA*(.37f+sq(sinf(t*2+y*77)));
  pix(a,c);
 }
 ellipse(cx,cy,r,r,0,0,TAU,ICE*.86f,1.54,750);
 for(int k=0;k<2;k++){
   float rad=1.1+.03*k;
   V last;
   for(int i=0;i<=540;i++){
    float a=i*TAU/540;V p=project({rad*cosf(a),.18f*sinf(a),rad*sinf(a)});
    if(i&&p.z<=1.8)ln(last,p,AQUA*(k?.17:.35));
    last=p;
   }
 }
 V city=project({.87,.105,.485});
 float u=fac?1:ease(3.49,4.17,s);
 if(u>.001f){
  float l=fract(s*.77f);
  for(float a:{l,fract(l+.5f)})ellipse(city.x,city.y,12+83*a,12+83*a,0,0,TAU,AQUA*(u*sq(1-a)),2,110);
  star(city.x,city.y,5.6,AQUA*.98);flare(city.x,city.y,AQUA,51,.43f*u);
 }
 if(fac){
  float speed=(s-11.34)*.49f;
  V A=project({-4.85,1.01,0}),B=project({-.23,1.34,.455}),E=project({1.77,1.08,.71});
  V vv[]={A,B,E,city};
  for(int i=0;i<3;i++){
    V a=vv[i],b=vv[i+1];float f=ease(i*.30f,i*.30f+.35f,speed);
    V k=mix(a,b,f);
    if(f>.001){ray(a,k,GOLD*.57,2.35);star(k.x,k.y,5.77,GOLD*1.86);}
    if(i<2&&f>=.94f){
     ellipse(b.x,b.y,24,24,0,0,TAU,GOLD*1.23f,1,120);
     line(b.x-14,b.y+6,b.x+14,b.y-6,WHITE*1.82f,6);
    }
   }
 }
}
void sunfire(float x,float y,float r,float a){
 for(int j=0;j<H;j++){
  float yy=(j-y)/r;
  for(int i=0;i<min(W,int(x+2.5*r));++i){
   float xx=(i-x)/r,d=yy*yy+xx*xx;
   V &c=frame[j*W+i];
   if(d<1.12f){
    V n=tx(earth,1250+xx*903+47*a,1027+871*yy+12*sinf(a));
    float z=n.x*.55+n.y*.45;
    float f=ease(1.018,.995,d);
    c+=AMBER*(.24f/(.044f+abs(1-d))*(.68f+z))+V(1,.245,.03)*(f*(.38+2.4f*z*z));
   }else{
    c+=AMBER*(.17f/(d-.93f)*sat(1-.16f*d));
   }
  }
 }
 state=3993;
 for(int j=0;j<1360;j++){
  float j0=uni(-1.42,1.42),b=j0+(.14f+.047f*a)*sinf(7*j0+a*.561f);
  float rr=(1+.34*sq(rnd())),k=rnd(),hh=uni(.014,.322);V last;
  for(int i=0;i<=36;i++){
   float v=i/36.f,ang=b+hh*v,dr=1+(rr-1)*sinf(v*pi)*(.68+.29*cosf(a+37*b));V loc(x+cosf(ang)*r*dr,y+sinf(ang)*r*dr,1);
   if(i)ln(loc,last,AMBER*(.017+.26*sq(sq(k))));last=loc;
  }
 }
}
void world(float s){
 bool f=s>=10;
 float k=f?(s-10)/6:s/10;
 space(1330+260*k,939,1.24f,.084f,.055f+.06f*k);
 if(!f)sunfire(-251-160*k,493+130*k,596-129*k,s*.34);
 else sunfire(-313-219*k,676-392*k,451+25*k,s*.25);
 float c=f?927+47*k:1280-360*ease(1,9,s);
 float y=f?597:543;
 float rad=f?259*(1.08f+.08f*ease(0,1,k)):284+163*ease(2.3,9,s);
 float a=f?-.34+.41f*k:-.14f+.30f*k;
 float p=f?-.16f+.39*k:-.47f-.18f*ease(1.64,8,s);
 for(int i=0;i<17;i++){
  float ang=(i-8)*.17f;float oy=540+ang*rad*.99f,xx=c-rad*sqrtf(sat(1-ang*ang));
  xx=abs(ang)>1.012?2100:xx;
  float x0=0;line(x0,oy,xx,oy,AMBER*(.075f+.019f*sinf(ang+t)));
  float h=fract(s*(.39+.087*sin(ang*5))+.16f*i);
  int n=5;for(int j=0;j<n;j++){
   float x=fract(h+j*.191f)*xx;
   line(x-64,oy,x,oy,GOLD*(.16*sat(x/90.f)));
   pt(x,oy,GOLD*2.1);
  }
 }
 globe_at(c,y,rad,a,p,s,f);
 if(!f)flare(313-204*k,448,AMBER,312,.25+.12*sin(t));
 drift(s,532,.37f,AQUA,.42,.15);
 if(!f){luminosity=(.3+.7*ease(.0,.38,s))*(1-.71*ease(9.73f,10,s));}
 else luminosity=1-.58f*ease(15.6,16,s);
}
static V word[2][44000];
void dialog(float s){
 static bool once=false;
 if(!once){FILE*f=fopen("words.raw","rb");fread(word,1,sizeof(word),f);fclose(f);once=true;}
 space(1670,942,.76f,.025f,s*.035f,V(.00088,.002,.007));
 float q=ease(2.21f,3.65f,s);
 V bright=mix(AQUA,GOLD,q);
 float en=ease(-.3,.93,s)*ease(8,7.33,s),k=1-en+sq(sin(q*pi))*.7;
 float camZ=1560-139*en+138*sin(.51*s);
 Camera cam({sinf(s*1.51f)*132.f,91*cosf(s*1.68f),camZ},{},1410,sin(s)*.03);
 // modulated strands
 for(int side:{-1,1}){
  for(int n=0;n<77;n++){
   float v=float(n)/77,step=(side==1?1.5:-1.5)*s;
   V last;
   for(int j=0;j<=290;j++){
    float u=j/290.f,ang=u*TAU*3.1+step+1.2f*v;
    float power=.64f+.3f*sin(.75f*s+u*5.5+v*2);
    float amp=(.2f+.92f*v)*(.87f-.055f*sin(6*s));
    float y=264*side+amp*171*sinf(ang)*power;
    float z=235*cosf(ang+v*.92),x=-1410+2820*u;
    float t1=step+v*17,pk=sat(.23f+sin(u*8.21f+t1)*.76);
    V now=cam({x,y,z});
    if(j)ln(now,last,bright*((.017+.22f*pk*pk)*(.7f+.24f*sinf(u*6.28-v*11))*(1-.68f*sin(u*pi))));
    last=now;
   }
  }
 }
 state=7901;
 for(int i=0;i<44000;i++){
  float l=sat(q*1.32f-.29f*rnd());
  V e=mix(word[0][i],word[1][i],l)*.825f;
  float an=uni(0,TAU)+s*(.7f+(.06f+.44f*ease(1.73,3,s))*e.x/340);
  float rad=uni(87,1206)*k;
  V p=e+V(cosf(an)*rad,sinf(an)*rad*.687f,uni(-.87,.87)*rad);
  float m=.54+1.18*sq(rnd());m*=.66+.28f*sinf(s*5.3+an);
  V c=mix(bright,WHITE,.41f*rnd());
  V proj=cam(p);
  if(i%349==0)star(proj.x,proj.y,2.f,c*m);else pix(proj,c*(1.86f*m));
 }
 drift(s,1700,.3,bright,1.3);
 float fl=en*(.16+.73*k);
 flare(932+475*cosf(1.47*s),691+sinf(2*s)*91,bright,130,fl);
 luminosity=.61f+.39f*en;bloom=.61;
}
#include "terrain.cpp"
