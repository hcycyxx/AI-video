void planet(float cx,float cy,float radius,float nx,float ny,float dz,float spin,float ex=1,bool dark=true){
 V sun=norm({nx,ny,dz});
 int x0=max(0,int(cx-radius*1.25)),x1=min(W,int(cx+radius*1.25)),y0=max(0,int(cy-radius*1.25)),y1=min(H,int(cy+radius*1.25));
 float ir=1.f/radius;
 for(int j=y0;j<y1;j++){
 float y=(j-cy)*ir;
 for(int i=x0;i<x1;i++){
 float x=(i-cx)*ir,d=x*x+y*y;if(d>1.53f)continue;
 float z=sqrtf(max(0.f,1.f-d));float h=x*sun.x+y*sun.y;float v=h+sun.z*z;
 float rel=sat(h/sqrtf(sq(sun.x)+sq(sun.y)));
 V at=mix(mix(BLUE,ICE,rel),V(1,.44,.135),sat(sq(sq(sq(rel)))*1.7f-.56f));
 V atm=at*(.14+sq(rel)*.86);
 V&p=frame[j*W+i];
 float edge=fabsf(d-1);
 float sca=.014f/(edge+.007f);
 if(d>1.f){
  p+=atm*(sq(sca)*.36f+sca*.18f)*sq(sat(1-edge*2));continue;}
 float u=1700+1029*(x+z*spin),s=1052+982*(y+(1-z)*.035);
 V txc=tx(earth,u,s);
 float lit=sat(.0162f+v*1.64f);
 float land=txc.x*txc.x*(txc.y*1.59f+.205f);
 V light=mix(V(.47,.65,.795),V(.99,.795,.62),sat(rel*rel*rel)); 
 V day=light*(lit*(land*1.25f+.085f)*ex);
 V night=DARK*.89+V(.026,.055,.091)*((.028+land)*(.24f+rel*.74f)*ex);
 if(dark)night+=AMBER*(txc.z*txc.z*1.7*(1-lit)*ex);
 V mid=(day+night)*(1-.28*sca)+atm*((1+land)*(.58*sca+sq(sca)*.64f)+.18f*sat(1-9*smooth(z)));
 float aa=sat((1-d)*radius*.6f);p=mix(p+atm*1.85f,mid,aa);
 }}
}
void drift(float s,int count,float speed,V hue,float factor=1,float rot=.12){
 state=3411;
 for(int i=0;i<count;i++){
 float d=fract(39*rnd()+speed*s*.072);
 float x=2230*fract(rnd()+.13*s*speed*sq(d))-1100,y=1530*fract(rnd()+s*speed*.002)-765;
 float k=.07+.88f*sq(d);
 float r=0;
 R turn(rot);turn(x,y);
 r=.6f+6.4f*sq(sq(k));float amp=uni(.12,.76)*.09f*(1.f-.53f*k);
 blob(x+960,y+540,r,r,hue*(factor*amp*(.55+.45f*sinf(2*s+d*75))));
 }}
void orbit(float s){
 float k=s/8;
 float x=1510-210*k,y=1320-590*k,r=1370-735*k;
 float a=3.84+.46*k,nx=cosf(a),ny=sinf(a);
 space(1640+115*k,910-56*k,1.16+.15*k,.128,-.28+k*.152);
 planet(x,y,r,nx,ny,-2.28-.1*k,-.46+k*.59,1.0);
 float sep=(.997+.031f*sin(pi*k));
 float sx=x+nx*r*sep,sy=y+ny*r*sep; 
 planet(170+140*k,607-315*k,79-30*k,.78,-.46,-1.47,.66,.85,false);
 float power=.45f+1.05f*sq(sinf(pi*k))+.27*ramp(7.13,7.38);
 flare(sx,sy,{1,.54,.225},225+30*cosf(k*pi),power);
 drift(s,320,.16,ICE,.62);
 // ring sunrise edge
 for(int i=0;i<8700;i++){
 float aa=uni(3.35,4.6),dr=1.f+.004*(rnd()-.45)+.34f*sq(sq(rnd()));aa+=s*.018/dr;
 float c=cosf(aa),ss=sinf(aa);
 float br=sq(sq(sat(c*nx+ss*ny)))*.88f;
 if(dr<1.004)pt(x+r*c*dr,y+r*ss*dr,mix(GOLD,ICE,sat(2.8f*abs(a-aa)))*(uni(.09,.75)*br));
 }
 luminosity=(.48+.52*ramp(0,.58))*(1-.94*ramp(7.53,7.99));
}
void hyper(float a,float q,float powr,V light,int n=2650){
 state=7123;
 for(int i=0;i<n;i++){
 float ang=TAU*rnd()+a*.25;
 float rr=.017+fract(rnd()-.63f*a+.14f*cosf(rnd()*6.283+a));
 float r=19/rr;
 float x=cosf(ang)*r,y=sinf(ang)*r;
 float size=uni(.58,1.36);
 V co=mix(light,WHITE,sq(rnd())*.57f)*(sat(r/470.f)*(.52f+rnd())*powr);
 float l=.01f+q*(.066f+.33f*size)+.08f*sq(r/460);
 if(r<1900){line(x+960,y+540,x*(1+l)+960,y*(1+l)+540,co,size);pt(x+960,y+540,co*2.6f);}
 }
}
void iris(float s,bool end){
 float en=end?ease(0,.75,s):ease(0,.8,s),zoom=end?1.09f-.065*s:1.085f-.24*ease(.2,3.7,s)+.29f*ease(6.5,10,s)+5.3f*powf(sat((s-10)/4),4);
 float p=end?.2:ease(8.3,13.95,s);
 float kick=beat(2,3.2)*.035f;
 float w=(end?1.f:.85f+.15f*ease(0,1,s))*(1+kick);
 space(1950,1070,1.1-.19*p,.025,.056*t,V(.00034,.00146,.005f));
 int shift=end?0:-5;
 float lens=420*zoom,tilt=(end?.23:.83)*cosf(.65*s-.25)*(end?.38:1-.86f*ease(1.6,4.3,s));
 if(!end)tilt+=.44f*sin((s-7)*1.1)*ease(7,8,s);
 V base=end?GOLD:AQUA;
 V inner=end?GOLD:ICE;
 float turn=.34f*s;
 float rotate=.16*s+1.38*sinf(.38*s),cf=cosf(tilt);R rr(rotate);
 float dim=(end?1.12f:2.60f)*(1-.54*ease(10,13,s));
 // architecture: orbit marks & film leader
 state=14200;
 for(int i=0;i<180;i++){
  float r=uni(.59,1.14)*lens,l=uni(.015,.51);
  float a=uni(0,TAU)+uni(-.32,.32)*s;
  V col=(rnd()<.17?GOLD:inner)*(uni(.025,.43)*dim);
  if(i%30==0)l=TAU;
  ellipse(960,540,r,r*cf,rotate,a,l,col,i%17==0?2:1,int(7+l*58));}
 for(int i=0;i<600;i++){
  float a=i*TAU/600-.24f*s,r=lens*1.147f;
  float dx=cosf(a),dy=sinf(a)*cf;rr(dx,dy);float h=((i%50==0)?37.f:(i%10==0)?17.f:6.f);
  line(960+dx*r,540+dy*r,960+dx*(r+h),540+dy*(r+h),(i%50==0?GOLD:AQUA)*((i%10==0?.79f:.22f)*dim),1);}
 // light fibres, pulsing iris. Each strand is its own vortical helix. 
 float close=1-.91*ease(10.7,13.91,s),form=end?.90:ease(-.22,1.73,s);
 for(int layer=0;layer<2;layer++){
  int total=layer?114:144;
  for(int i=0;i<total;i++){
   float A=i*TAU/total+turn*(layer?1:-1);
   float out=layer?.79f:.695f;
   float j=A*9+s*(layer?1.76:-1.13);
   float off=cosf(j)*.75f+cosf(A*5-3.72*s)*.13f+sinf(11*A+1.44*s)*.15f;
   V light=mix(ICE,base,sat(.5+off*.72f));
   if((layer==0&&i%12<2)||(layer&&i%59<5))light=GOLD;else if(!end&&i%7<4)light=mix(BLUE,ICE,.74);
   float rf=uni(.62,.94);
   float env=(.25f+.74f*sq(sat(sinf(13*A+2.77*s))))*dim;
   V last;float ph=uni(0,8);
   for(int i2=0;i2<=93;i2++){
    float u=i2*(1.f/93);
    float r=out-.18f*cosf(u*TAU+j)-.032*sinf(u*TAU*3.0f+j)*sin(8*A+s*.8f);
    r+=.059f*off-.138f*close;
    r=.28f+.63f*r+(layer?.07f:-.01f)+rf*.076f;
    r+=.15f*(1-form)*sin(A*5+u*9);
    float a=A+(.175f+.49f*u)*(layer?1.f:-1.f)+.11f*cosf(A*4+s+u*5);
    float x=cosf(a)*r,y=sinf(a)*r*cf+.074*sin(u*6.28+off+j)*sinf(tilt);
    rr(x,y);V cur(960+x*lens,540+y*lens,1);
    if(i2){float v=sat((.6f+.4f*cosf(ph+u*TAU))*1.14);ln(last,cur,light*(env*(.095f+.39f*sq(v))));}
    if(i2%31==0)pix(cur,light*env*2);
    last=cur;
   }
  }
 }
 // Particle jets as convective lines in the iris
 state=3811;
 for(int i=0;i<49300;i++){
 float a=TAU*rnd(),seed=rnd();float z=fract(rnd()-.084f*s*(.3f+seed));
 float b=a+.7f*z-turn*.89f;float h=sin(7*a+s*1.66f);
 float r=(.545f+.19f*z+.093f*h+.31f*sq(rnd())+.07*sin(23*a+3*s))*(1.0+p*.09);
 if(i<3300)r+=rnd()*.81;
 float x=cosf(b)*r,y=sinf(b)*r*cf+.058*(rnd()-.5f);rr(x,y);float l=rnd();
 V col=(i%13==1?GOLD:mix(ICE,AQUA,l))*(sq(sq(l))*.77f+.012);
 float intensity=.75f*sat(6*z*(1-z))*(.52+.48*sin(t*(.72f+l*2.57f)+seed*361));
 if(i%253==15)star(x*lens+960,y*lens+540,1+1.6*l,col*(1.4*intensity));else pt(x*lens+960,y*lens+540,col*(2.1*intensity));
 }
 float pause=end?1:span(9.65,10.43,13.8,14);
 if(!end){
 float k=span(-1,0,1.83,3.08)+ramp(17.03,18.26);
 float q=ease(0,1,k);
 blob(960,540,lens*.9,lens*.9,ICE*(.035*q));
 flare(960,540,mix(ICE,GOLD,ease(10,13,s)),94+62*q+294*sq(p),.13*q+1.3f*sq(p));
 }
 if(end)flare(960,764,GOLD,56,.45*en);
 hyper(s*(.15f+1.18f*p),p,(.017f+1.8f*sq(p))*w,mix(ICE,GOLD,p),11600);
 if(!end&&s>13.71f){V c=V(.8,1,1.45)*(.85*ease(13.71,13.98,s));for(auto&v:frame)v+=c;}
 luminosity=.84*en*(end?1-ease(5.1,6.0,s):1);
}
