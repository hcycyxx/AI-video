// The limit of a message. Painted by a camera in motion.
void world(P p,float radius,float angle,float phase=0,float mag=1){
 // Two terrain fields, independent wind-sheared clouds, rim and population at the terminator.
 float r=radius*1.09f;
 int xa=max(0,int(p.x-r)),xb=min(W,int(p.x+r+1)),ya=max(0,int(p.y-r)),yb=min(H,int(p.y+r+1));
 V key=V{cosf(phase),.16f+sinf(phase),-.37f}.unit();
 float co=cosf(angle),si=sinf(angle);
 for(int y=ya;y<yb;y++){
  float v=(p.y-y)/radius;
  for(int x=xa;x<xb;x++){
   float u=(x-p.x)/radius,d=u*u+v*v;
   V &c=px[y*W+x];
   float f=key.x*u+key.y*v,edge=d-1.f;
   if(edge>0){c+=Ice*((.11f+.83f*sat(f+.16f))*fall(68*edge)*mag*S(.173f,.062f,edge));continue;}
   float z=sqrtf(max(0.f,1-d)),nl=f+key.z*z;
   float m=u*co-z*si,n=z*co+u*si;
   float a=509+405*m+70*n,b=511+452*v-61*n;
   float continent=tile(a,b)*.84f+.16f*tile(813*v,302*n);
   float h=tile(1.31f*a+41,1.57f*b);
   float land=S(.493f,.549f,continent);
   float ice=S(.78f,.92f,abs(v)+.26f*(continent-.47f));
   float sunlit=S(-.09f,.13f,nl);
   float cloud=tile(.86f*a+6.8f*t,1.38f*b+54.f*tile(.28f*b,.73f*a)+34.f*n);
   float cloudmass=S(.488f,.766f,cloud+.12f*(h-.53f))*.81f;
   V ocean={.019f,.081f,.18f};
   V terrain=mix(V{.058f,.167f,.134f},V{.43f,.335f,.194f},S(.421f,.67f,h));
   V col=mix(mix(ocean,terrain,land),Milk,ice);
   col=mix(col,V{1.07f,1.17f,1.25f},cloudmass)*(.02f+1.82f*sat(.13f+nl)*sunlit);
   float coast=fall(34*(continent-.534f));
   if(nl<.15f&&land>.13f){
     float city=sq(sat((tile(6*a,6*b)-.473f)*4.8f))*S(.35f,.64f,h);
     col+=Gold*city*coast*sat(.22f-.83f*nl)*(1.34f-.95f*cloudmass);
   }
   col+=V{.024f,.114f,.24f}*(sat(nl+.54f)*sq(d));
   col+=V{.21f,.57f,1.08f}*((.27f+2.08f*sat(nl+.22f))*sq(sq(1-z)));
   col+=Gold*fall(96*edge)*sat(nl+.34f);
   c=col*mag;
  }
 }
}
void ship(P p,float angle,float r,float burn){
 // four nacelles, hinged ceramic panels and a Copper insulating blanket
 Cam C(V{1.2f,2.61f,-8.8f}.ry(angle),{},r*3.1f,.06f+.39f*sinf(t*.27f),p.x,p.y);
 V hi={.91f,1.26f,1.61f},g={.405,.54,.641},shade={.037,.063,.08};
 for(int d=-1;d<=1;d+=2){
  V v={d*1.f,0,0};
  cube(C,v*1.68,{1.28f,.058f,.076f},hi,shade,g);
  for(int k=0;k<4;k++)for(int j=0;j<5;j++){
   V cell={d*(1.58f+.486f*k),.091f,-.81f+.45f*j};
   cube(C,cell,{.229f,.022f,.213f},V{.014f,.084f,.183f}*(.42f+.33f*cosf(k-j+t)),g*.69f,hi*.23f);
   line(C(cell+V{-.212f,.023f,.21f}),C(cell+V{.213f,.023f,.21f}),Ice*.35f);
  }
  P from=C(v*1.39f),to=C(v*3.65f);
  line(from,to,Ice*.53f,1.7f);
  cube(C,{d*.613f,.047f,-.32f},{.202f,.214f,1.37f},hi*.38f,shade,g*.84f);
  for(int j=0;j<7;j++)cube(C,{d*.61f,.054f,-1.63f+.118f*j},{.237f,.257f,.037f},j%2==0?g:Hot*.62f,shade,g*.6f);
  P m=C({d*.612f,.022f,-1.73f}),a=C({d*.612f,0,-2.4f-.46f*burn});
  V c=Ice*(.7f+.54f*burn);
  dot(m,c*.57f,r*.45f);
  for(int j=0;j<31;j++){
   float f=j/31.f;dot({mix(m.x,a.x,f),mix(m.y,a.y,f)},c*.36f*sq(1.f-f),r*.102f*(1-f*.64f));}
  if(r>9)spark(C({d*3.22f,.09f,-1}),d<0?Hot:Ice,1.8f+2.1f*burn);
 }
 cube(C,{0,0,.32f},{.52f,.39f,1.86f},g,shade,g*.33f);
 cube(C,{0,.405f,1.03f},{.392f,.147f,.83f},hi*.47f,g*.51f,shade);
 for(int j=0;j<15;j++){
  float a=j*.214f-1.45f;
  cube(C,{0,.067f,a},{.514f,.36f,.081f},j%6==0?Gold*.65f:hi*(.42f+.21f*R(j)),g*.32f,shade);
  line(C({-.494f,.456f,a}),C({.494f,.456f,a}),Ice*.31f);
 }
 P s=C({0,0,-1.57f});dot(s,Ice*1.3f,r*.132f);
 sun(s,Ice*(.79f+burn),r*.17f);
}
void chase(float q){
 float power=sm(q*1.34f),fov=399.f+527.f*power;
 P p={966+145*cosf(t*.36f),497+93*sinf(t*.58f)};
 fill(px.begin(),px.end(),Ink*.31f);
 haze(p,Ice*.085f,684.f);
 for(int j=0;j<5100;j++){
  float a=R(j,7)*TAU+.012f*t;
  float z=frac(R(j,3)-(.31f*power+.06f)*t);
  float r=(39.f+114.f*R(j,8)+516.f*sq(R(j,1)))/(.035f+z);
  if(r>1860)continue;
  float len=(.007f+.217f*power)*r*R(j,72);
  V c=(j%6==0?Gold:Ice)*(.04f+sq(sq(R(j,6)))*1.85f)*gate(.035f,1.f,z,.17f);
  P from=p.off(cosf(a)*r,sinf(a)*r);
  line(from,p.off(cosf(a)*(r+len),sinf(a)*(r+len)),c);
  if(j%38==0)spark(from,c,1.9f);
 }
 float x=224*sq(1-q)+139;
 ship(p.off(-x*(1-q),196*q),-.82f*(1-q),331-228*q,power);
 sun(p.off(128,-54),Sun,.035f*fov+90);
}
void act2(){
 if(t<94.5f){
  float q=section(82,94.5f);
  constellation(t,.83f,.95f,.62f);
  float r=1180.f-731.f*q;
  P p{412+254*q,1340-672*q};
  world(p,r,q*1.03f,1.06f-q*.56f);
  float a=1.17f-.68f*q;
  sun(p.off(cosf(a)*r,-sinf(a)*r),Sun*(.64f+.49f*sinf(PI*q)),188.f+58*q);
  ship({mix(23,1653,q),705-276*sm(q)},-1.18f+.56f*q,239-172*q,.17f);
  fade=S(82,82.97f,t);flashcut(94.5f,.27f,.33f);
 }else if(t<106.f){
  float q=section(94.5f,106);
  chase(q);flashcut(94.5f,.27f,.33f);
  prismatic({960,520},4*q);
  flashcut(106,.14f,.48f);
 }else{
  float q=section(106,116);
  constellation(t,-.11f,1.16f,.41f);
  P m={936+61*sinf(t*.74f),659};
  float r=512+116*q;
  for(int j=1;j<23;j++){
   float k=frac(.04f*j+.062f*t),r2=r*k;
   circle(m,r2,r2*.24f,Ice*.34f*gate(0,1,k,.25f),0,TAU,1.4f);
  }
  line(m.off(-860,0),m.off(860,0),Ice*.6f);
  float s=sin(PI*t*.7f);
  sun(m.off(s*492,0),Sun,56);
  text("cnum",960,404,1.f+.031f*q,gate(106.41f,115.16f,t,.7f),Milk*4.f);
  text("cname",960,304,1.f,gate(106.72f,115.19f,t,.94f),Gold*1.96f);
  flashcut(106,.14f,.48f);
  bitshatter(gate(114.91f,115.87f,t,.3f)*.45f,10,int(t*17));
 }
}
