void Film::rain(float power){
 for(int i=0;i<2180;i++){
  float z=sq(R(i,10)),x=frac(R(i,73)+t*(.028f+.038f*z))*2010.f-45.f,y=frac(R(i,7)+t*(.44f+.73f*z))*1180.f-50;
  float h=5.f+17.f*z;V c=Ice*(power*(.02f+.22f*R(i,7))*(.51f+.49f*z));
  line({x,y},{x+h*.118f,y+h},c);
  if(i%13==2)dot({x,y+h},c*.81f,2.6f);
 }}
void Film::hud(float u,float alpha){
 float k=S(0,2.7f,u);
 float x=1184+25*sinf(.62f*u),y=482-13*u;
 P o{x,y};
 for(int i=0;i<2;i++){
  P a=o.off(453*(i*2-1),0);
  spark(a,Sun*alpha,5);
  circle(a,18,18,Gold*alpha,u*.4f,u*.4f+4.46f);circle(a,28,28,Sun*(.75f*alpha));
  for(int j=0;j<20;j++){
   float r=TAU*j/20+u*.36f;line(a.off(32*cosf(r),32*sinf(r)),a.off(36*cosf(r),36*sinf(r)),Ice*.8f*alpha);
  }
 }
 float vis=S(.0f,2.7f,u);
 for(int j=0;j<74;j++){
  P a=o.off(-453+906.f*j/74,0);if(j/74.f>vis)break;
  line(a,a.off(7,0),Gold*alpha*(.77f+.37f*sinf(.71f*j-u)));
 }
 for(int i=0;i<5;i++){float h=frac(u*.16f+i*.2f);if(h>vis)continue;P p=o.off(-453+906*h,0);spark(p,Gold*alpha,2.4f);}
 text("e12",o.x,o.y-209,.82f,alpha,Gold*1.42f);
 text("c24",o.x,o.y-152,1.23f,alpha,Milk*3.f,sat(u*.9f));
 text("c18",o.x,o.y+129,.86f,alpha*S(1.76f,2.58f,u),Gold*2.f);
 for(int j=0;j<8;j++){
  P a=o.off(483.f*(j%2?1:-1),239.f*(j%4<2?1:-1));P b=a.off(j>=4?54.f*(j%2?-1:1):0,j<4?41.f*(j%4<2?-1:1):0);
  line(a,b,Ice*alpha);
 }
 for(int i=0;i<73;i++){float offset=-449+i*12.3f;
  float amp=7.f+29.f*sq(sinf(i*.135f-u*5))*sinf((i*.022f)*PI*.63f);
  line(o.off(offset,218-amp),o.off(offset,218),Cyan*alpha*1.48f);
 }
}
void Film::pods(float u,float alpha){
 float k=gate(-.3f,23.3f,u,.85f);float pack=S(15.66f,19.25f,u);
 float theta=.19f*sinf(.85f*u)+pack*1.3f;
 V dotc[6]={Ice,Sun,Cyan,Ice,Gold,Ice};
 for(int i=0;i<6;i++){
  float a=i*TAU/6+theta;
  float d=1-.92f*pack;
  P hub{960,496},q{960+640*cosf(a)*d,496+320*sinf(a)*d};
  float vis=alpha*S(.12f*i,.12f*i+1.03f,u+.07f)*(1-S(.4f,.85f,pack));
  V c=dotc[i];
  for(int j=0;j<13;j++){
   float angle=a+rn(j)*.25f,mag=115*(.28f+R(j+43*i));
   P old=hub;float shift=frac(.67f*u+.064f*j+.095f*i);
   for(int m=0;m<=75;m++){
    float h=m/75.f,curl=sinf(h*PI)*mag*cosf(u*.88f+i*.42f+.15f*j);
    P p={mix(hub.x,q.x,h)-curl*sinf(angle),mix(hub.y,q.y,h)+curl*cosf(angle)};
    float b=frac(h+shift);
    if(m)line(old,p,c*(vis*(.124f+.93f*sq(sq(sq(b))))));
    if(b>.987f&&j%3==0)spark(p,c*vis,2.2f);
    old=p;
   }
  }
  if(vis<.01f)continue;
  disk(q,103,{.009f,.033f,.07f},vis*.91f);dot(q,c*vis*.12f,244);
  circle(q,105,105,c*.86f*vis);circle(q,123,123,c*.75f*vis,theta*2+i+u*.62f,theta*2+i+u*.62f+2.6f,2.f);
  circle(q,113,113,c*.59f*vis,u*.3f,u*.3f+4.4f);
  for(int j=0;j<50;j++){
   float h=j*TAU/50-u*.16f;line(q.off(126*cosf(h),126*sinf(h)),q.off(131*cosf(h),131*sinf(h)),c*vis*.8f);
  }
  for(int j=0;j<70;j++){
   float f=j/70.f;P r=q.off((f-.5f)*142,-8);
   if(i==0)for(int k=0;k<4;k++)dot(r.off(0,22*sinf(f*TAU+u*3+.36f*k)-15+11*k),Ice*1.42f*vis,1.8f);
   if(i==1&&j%5==0)line(r.off(0,36),r.off(0,-46*sq(sinf(u*.91f+.14f*j))+8),Sun*vis,3.6f);
   if(i==2&&j%10==0)text("code"+to_string(j/10),q.x,q.y-37+j*1.18f,.29f,.89f*vis,Ice*2);
   if(i==3){float h=f*TAU;for(int k=0;k<8;k++)dot(q.off((63-4*k)*cosf(h),12*sinf(h)+21*cosf(h*2+u)+7*(k-4)),c*vis,1.55f);}
   if(i==4&&j%2==0){
    float h=f*TAU;dot(q.off(43*cosf(h),43*sinf(h)),Sun*vis,2);
   }
   if(i==5&&j%7==0){float h=f*TAU+u*.36f;line(q.off(68*cosf(h),68*sinf(h)),q,c*vis*.57f);spark(q.off(61*cosf(h),61*sinf(h)),c*vis,3.26f);}
  }
  if(i==4){float y=sin(u*2.4f)*38;line(q.off(-56,y),q.off(56,y),Sun*vis,1.64f);circle(q,29,29,c*.84f*vis);}
  float side=q.x>960?1:-1;float x=q.x+side*202;
  text("c"+to_string(i),x,q.y-18,.97f,vis,Milk*3);
  text("e"+to_string(i),x,q.y+24,.65f,vis,c*1.89f);
 }
 core(.48f*u,.54f+.61f*pack,1.34f,960,496,pack>.8f);
}
void Film::simulation(float u){
 int phase=u<1.85f?0:u<3.68f?1:u<5.8f?2:u<8.41f?3:4;
 if(phase==0){
  haze({960,472},Ind*.38f,680);
  field(2*u,.89f,1.4f,true);
  Cam c({-4,6,-6},{},1190);
  for(int j=0;j<99;j++){
   P p=c(V{rn(j)*6,0,rn(j,4)*4});if(j%6==0)circle(p,17,11,Ice*.41f);spark(p,Gold*.93f,2.1f);
  }
 }else if(phase==1){
  haze({1048,484},Ind*.31f,583);city(5+u*2,1061,6);
  for(int i=0;i<77;i++){
   float h=frac(.51f*u+i*.121f);float dx=i%2?1:-1;
   P a={960+dx*(h*1900-950),540+61.f*rn(i)+dx*91*sinf(h*TAU)};
   spark(a,(i%3==0?Ice:Sun),3.f);
  }
 }else if(phase==2){
  haze({990,603},Ind*.23f,650);stars(5120,2,.71f);
  for(int j=0;j<12;j++){
   float h=35+74.f*j-58*(u-3.68f);
   text("code"+to_string(j),715.f-29*cosf(.67f*j+u),h,1.45f+.09f*sinf(j+u),gate(-92,1020,h,146)*.92f,(j==1||j==5?Sun:Ice)*1.2f,sat((u-3.68f)*1.55f+.56f-.14f*j));}
  mesh(u*.5f,{1413,490},333,.81f,1);
 }else if(phase==3){
  float v=u-5.8f;haze({989,548},Cyan*.33f,618);Cam c({-8+3*v,4,-11-v},{},1114+25*v,.17f-.089f*v);
  sea(c,-1.67,.98f);bridge(c,1.14f*u,.0f,1.34f,S(-.68f,1.54f,v));
 }else{
  float v=u-8.41f;haze({960,470},Ind*.32f,560);
  Cam c({1.69f*sinf(v),.91f,-8.41f+v},{},1430,.09f);
  bridge(c,1.41f+u,.0f,.88f,1);
  float dx=260+1419.f*S(-.25f,2.79f,v);
  for(int j=0;j<87;j++){
   float g=expf(-.041f*j);
   line({dx-j*2,223},{dx-j*2,802},Cyan*(.101f*g));
  }
  line({dx,223},{dx,802},Ice*1.73f,2);sun({dx,489},Ice*.84f,45);circle({dx,482},131,131,Sun*.88f);
  text("c14",dx,269,.95f,.87f,Sun*2.3f);
 }
 dust(580,.48,.64f);
 P l={195,164};text("c"+to_string(phase),l.x,l.y,1.26f,1,Milk*2.7f);text("e"+to_string(phase),l.x,l.y+60,.93f,.93f,Sun*1.73f);
}
void Film::act3(){
 if(t<70.01f){
  float q=t-65,zz=1.018f+.037f*q;
  plate("office",.5f-.013f*q,.503f+.004f*q,zz,2.06f*q,1.f,1);rain(.29f);dust(370,.46f,.44f);
  sun({960+(.318f-.5f+.013f*q)*W*zz,540+(.56f-.503f-.004f*q)*H*zz},Gold*.52f,46);
  flash=1.56f*expf(-q*6.2f);
  marker(2,65.66,69.93);
  text("c12",1611,842,.97f,gate(65.84,69.88,t,.61),Sun*2.22f);
 }else if(t<73.96f){
  float u=t-70.01f;float z=1.05f+.34f*S(-1,5,u);
  float ax=.50f-.035f*u,ay=.497f;
  plate("eye",ax,ay,z,3,1.04f); 
  P a={960+(.439f-ax)*W*z,540+(.451f-ay)*H*z};
  sun(a,Ice*(.46f+.44f*sinf(u*2)),27);dust(108,.3f,.42f);
  for(int i=0;i<11;i++){float f=frac(u*.22f+.09f*i);dot(a.off((-230+310*f)*z,(75-93*f+12*sinf(f*7))*z),Sun*.74f,3.f);}
 }else if(t<80.94f){
  float u=t-73.96f;plate("office",.47f+.006f*u,.487f-.007f*u,1.19f-.009f*u,-8+u*1.7f,.87f,1);
  rain(.22f);hud(u,gate(0,7.9,u,.68f));dust(430,.31,.63f);
  float f=S(79.71f,80.94f,t);if(f>0){sun({1186,465},Ice*(f*f*1.6f),210*f+.5f);flash=.53f*f;}
 }else if(t<85.08f){
  float u=t-80.94f;haze({930,494},Ind*.34f,664);stars(6870,2,.95f,.09f*u);dust(1110,.9f,.82f);pods(u,1.f);
  flash=.53f*expf(-4.83f*u);
 }else if(t<96.64f)simulation(t-85.08f);
 else if(t<100.42f){
  float u=t-96.64f;haze({960,515},Cyan*.27f,720);stars(7040,3,.94f,.06f*u);
  pods(15.56f+u,1);dust(1100,1.63f,.76f);text("c5",218,152,1.23f,gate(0,3.6f,u,.45f),Milk*2.7f);
  text("e5",218,206,.85f,gate(0,3.6f,u,.45f),Sun*1.6f);
  flash=.58f*S(99.91f,100.42f,t);
 }else if(t<106.1f){
  float u=t-100.42f;
  haze({920,439},Ind*.29f,630);stars(4090,.53,.75); 
  Cam c({-9+2.35f*u,4.4f-.38f*u,-8.89f-u*.9f},{0,-.5f,0},1114+32*u,.04f-.013f*u);
  sea(c,-1.7f,1.76f);bridge(c,u,.0f,1.38f,S(-.5f,1.43f,u));
  text("c13",960,184,.96f,gate(0,6,u,.69f),Milk*3.f);
  text("e7",960,238,.89f,gate(.26f,6,u,.72f),Sun*1.67f);
  dust(890,.46,.74);flash=.58f*expf(-4.1f*u);
 }else {
  float u=t-106.1f;float k=S(-.33f,1.94f,u);
  float z=1.01f+.54f*k,ax=.50f+.11f*k,ay=.50f-.03f*k;
  plate("hands",ax,ay,z,1.5f*k,.98f);
  P a={960+(.634f-ax)*W*z,540+(.44f-ay)*H*z};sun(a,Gold*(.68f+.56f*(1-k)),55);
  for(int i=0;i<3;i++){
   float f=frac(u*.62f+i*.33f);circle(a,12+149*f,12+149*f,Gold*(.76f*(1-f)));}
  dust(270,.39f,.56f);fade=S(109.89f,109.03f,t);
 }
}
