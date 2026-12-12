// Double slit. Independent arrivals sampled from an idealized screen distribution.
// No human observer is represented as part of the apparatus.
void optics(float q){
 Cam C(V{-.2f+q*4.f,5.7f-1.43f*q,-9.1f+3.f*q}.ry(q*.38f),{0,.6f,.23f},1478.f,-.139+.23f*q);
 fill(px.begin(),px.end(),dark*.63f);
 haze({540,341},Cyan*.11f,676);
 for(int i=-19;i<=19;i++){
  line(C({i*.71f,0,-4}),C({i*.71f,0,9}),aqua*.114f);
  line(C({-14.f,0,.66f*i}),C({14.f,0,.66f*i}),Ice*.064f);
 }
 P source=C({-5,.65f,0});
 for(int k=0;k<20;k++)cube(C,{-5.94f+.047f*k,.67f,0},{.018f,.28f,.31f},V{.21f,.26f,.29f},Ind*.17f,Ice*.47f);
 sun(source,Sun,78);
 for(int i=0;i<19;i++){
  float f=frac(R(i,6)+t*.65f);
  V from={-5.f+3.67f*f,.65f,.027f*rn(i)};
  float e=(.38f+.23f*R(i,1))*gate(0,1,f,.09f);
  line(C(from),C(from+V{-.41f,0,0}),Sun*.36f,2);
  dot(C(from),Sun*e,12);
 }
 for(int k=-1;k<=1;k++){
  float a=k?1.557f:.748f,z=2.537f*k;
  cube(C,{-1.36f,.85f,z},{.105f,.85f,a},Ice*.49f,Cyan*.153f,V{.039,.068,.086});
  line(C({-1.27f,1.71f,z-a}),C({-1.27f,1.71f,z+a}),Ice,1.89f);
 }
 for(int d=-1;d<=1;d+=2){
  V o={-1.24f,.68f,d*.864f};sun(C(o),Ice*.7f,45);
  for(int k=0;k<29;k++){
    float gain=frac(k/29.f+t*.177f);
    float r=6.97f*gain;
    P prior;bool ok=false;
    for(int i=0;i<=72;i++){
      float th=(i/72.f-.5f)*2.74f;
      V v=o+V{r*cosf(th),.011f*sinf(6*th+k),r*sinf(th)};
      if(v.x>3.92f||fabsf(v.z)>4.17f){ok=false;continue;}
      P h=C(v);if(ok)line(prior,h,(d==1?Ice:Cyan)*(.57f-.33f*gain),1.7f);
      prior=h;ok=true;
    }
  }
 }
 for(float z=-4.2f;z<4.2f;z+=.017f){
  float h=sq(cosf(z*3.5f))*fall(z*.43f);
  line(C({3.93f,0,z}),C({3.93f,2,z}),Ice*h*.72f,2);
 }
 dust(780,.4f,.38f);
}
void detector(float q,int mode){
 float ya= mode==2?.07f*cosf(q*4):(.54f-.48f*sm(q*2.03f));
 Cam C(V{0,.37f-1.12f*q,-11.f+q*1.5f}.ry(ya),{},1410.f,-.056f+.108f*q,960,478);
 int count=mode==0?1:2;
 for(int d=0;d<count;d++){
  bool path=d==1;
  V col=path?Gold:Ice;
  float span=mode==0?5.45f:2.72f,h=2.27f;
  V centre={mode==0?0.f:(d?3.04f:-3.04f),0,0};
  cube(C,centre,{span+.09f,h+.09f,.068f},col*.23f,col*.12f,col*.083f);
  cube(C,centre+V{0,0,-.09f},{span,h,.045f},Ink*.12f,Ink*.28f,Ink*.17f);
  int maxdots=mode==0?68000:27000;
  float p=mode==0?(.00009f+.99991f*powf(sat(q*1.28f),4.33f)):(d==0?1.f:S(.13f,.75f,q));
  int n=maxdots*p;
  for(int i=0;i<n;i++){
    float u=rn(i,8),v=rn(i,51);
    float prob=fall(1.9f*u)*S(1,.68f,abs(v));
    if(!path)prob*=sq(cosf(17.1f*u));
    if(R(i,path?811:176)>prob)continue;
    V pt=centre+V{u*span,v*h,-.154f};
    P hit=C(pt);
    dot(hit,col*(.6f+.8f*R(i,11)),2.85f);
    if(n-i<17&&p<.999f)spark(hit,col*1.43f,5.f);
  }
  if(mode!=0){
    text(d?"which":"both",C(centre).x,91,1.f,gate(134.2f,145.6f,t,.56f),col*2.19f);
  }
 }
 dust(625,.49f,.4f);
}
void pairstate(float q){
 constellation(t,.55f,.94f,.89f);
 for(int d=-1;d<=1;d+=2){
  P p={955+d*(32+482*sm(q*2.44f)),490+d*83*sin(q*4)};
  V col=d>0?Sun:Cyan;
  float k=1.f+.28f*sinf(4*t);
  for(int i=0;i<4400;i++){
   float a=R(i,2)*TAU,h=rn(i,11),r=sqrtf(1-h*h);
   V z=V{r*cosf(a),h,r*sinf(a)}*(147.f+79.f*sq(R(i,3)));
   z=z.ry(t*1.13f*d).rx(.78f);
   dot(p.off(z.x,z.y),col*(.08f+.46f*sq(z.z*.004f)),2.f);
  }
  for(int j=0;j<11;j++){
   float ra=124.f+j*4;
   P last;
   for(int i=0;i<=118;i++){
    float a=TAU*i/118.f;
    V z=V{ra*cosf(a),ra*sinf(a),0}.ry(.88f+j*.028f).rz(d*t*.87f+.025f*j);
    P h=p.off(z.x,z.y);
    if(i)line(last,h,col*.24f,1.4f);
    last=h;
   }
  }
  float a=t*1.14f;
  V r=V{45*cosf(t*.83f),135,49}.rz(a);
  P m=p.off(r.x*d,r.y*d);
  line(p,m,col*2,4.f);sun(m,col,34);
  sun(p,col,62*k);
 }
}
void act3(){
 if(t<124){
  optics(section(116,124));
  flashcut(116,.12f,.16f);
 }else if(t<134){
  detector(section(124,134),0);
  flashcut(124,.12f,.23f);flashcut(134,.21f,.24f);
 }else if(t<146){
  detector(section(134,146),1);flashcut(134,.21f,.24f);
 }else{
  pairstate(section(146,156));
  flashcut(146,.21f,.09f);
  fade=1-.79f*S(155.23f,156,t);
 }
}
