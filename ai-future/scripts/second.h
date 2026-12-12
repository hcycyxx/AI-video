void Film::field(float u,float amp,float k,bool top){
 float phi=top?u*.19f:.08f*sinf(.47f*u);
 Cam cam(top?V{4.f*sinf(phi),9.f,5.f*cosf(phi)}:V{1.7f*sinf(u*.6f),2.2f+1.6f*sinf(u*.71f),-10.f},{0,.03f,0},1060,top?.21f:phi);
 for(int j=-40;j<=40;j++){
  float z=j*.105f;P a={};for(int i=-135;i<=135;i++){
   float x=i*.083f+cosf(u*.38f),l=amp*(.24f+.76f*expf(-sq(.14f*x)));
   float y=l*(.72f*sinf(.73f*x+1.82f*u+1.18f*z)+.4f*sinf(1.73f*x-.32f*u+.86f*z)+.28f*cosf(.82f*x+u+z*2.74f));
   P p=cam(V{x,y,z});float v=1.f-abs(j)/43.f;
   float c=frac(x*.081f-u*.19f+z*.087f);
   V col=mix(Cyan,Gold,sq(sq(sq(c))))*(k*(.52f+.36f*y)*v);
   if(i!=-135)line(a,p,col*(j%4==0?1.22f:.55f));
   if(i%5==0)dot(p,col*2.f,1.53f);if(c>.996f&&j%6==0)spark(p,Sun*(k*v),2.3f);
   a=p;
  }
 }
}
void Film::mesh(float u,P anchor,float size,float energy,int mode){
 float rot=u*.48f;
 Cam cam({0,1,-10},{},size*3.f,.17f,anchor.x,anchor.y);
 auto pt=[&](float a,float b){
  float r=1.76f+.26f*cosf(a*3+u);float s=.64f+.21f*sinf(3*a-.84f*u);
  V p{(r+s*cosf(b))*cosf(a),s*sinf(b)+.61f*cosf(a*3+.83f*u),(r+s*cosf(b))*sinf(a)};
  if(mode==1){
   float k=1.6f+.5f*sinf(b);p=V{cosf(a)*k,cosf(a*6)*.08f+cosf(b)*.2f,sinf(a)*k}; p.y+=.5f*cosf(a*2);
  }
  return p.ry(rot).rz(.42f+.45f*sinf(u)).rx(.53f*sinf(u*.61f));
 };
 for(int i=0;i<86;i++){
  float a=i*TAU/86.f;P last;for(int j=0;j<=58;j++){
   float b=TAU*j/58.f;P p=cam(pt(a,b)),q=cam(pt(a+TAU/86,b));
   float w=S(13.f,7.8f,p.z);
   float f=frac(i*.023f+j*.008f-.28f*u);
   V c=(i%7==0?Sun:mix(Ice,Gold,sq(sq(f))))*(energy*(.18f+w*.72f));
   line(p,q,c*(.31f+.44f*sq(sq(f))));if(j)line(last,p,c*(j%3==0?.83f:.47f));
   if(j%3==0)point(p.x,p.y,c*.86f);if(j%21==0&&i%10==0)spark(p,c,1.7f);last=p;
  }}
}
void Film::city(float u,float zoom,float lift,float cool){
 float a=u*.137f;
 Cam c({sinf(a)*13.f,5.2f+lift,-cosf(a)*13.f},{0,.44f,0},zoom,.09f*sinf(u*.55f),960,593);
 for(int x=-16;x<=16;x++)for(int z=-16;z<=16;z++){
  int k=(x+17)*37+z+17;float dist=sqrtf(x*x+z*z);if(R(k,16)<.07f||dist>17.f||abs(x)%6==0||abs(z)%5==0)continue;
  float y=(.36f+sq(sq(R(k,3)))*4.8f)*S(18,3,dist)*(.18f+.82f*S(-.8f+R(k)*2.1f,.5f+R(k)*2.1f,u));
  V home={x*.88f,-1.28f,z*.88f};P pt=c(home);if(!pt.good()||pt.x<-70||pt.x>1990||pt.z<=2)continue;
  float amp=S(2,5,pt.z)*S(29,7,pt.z);float border=.10f+.175f*R(k,71);
  V col=mix(Ind,Ice,.23f+.28f*R(k))*(amp*1.26f);
  for(int i=0;i<4;i++){
   V w=home+V{(i==0||i==3?-border:border),.0f,i<2?-border:border};
   V q=w+V{0,y,0};V r=home+V{(i==0||i==1?border:-border),y,(i%3==0?-border:border)};
   P p=c(w),tip=c(q);line(p,tip,col*.66f);line(tip,c(r),col*1.23f);
   if(i==0) {
    if(y>1.1f)spark(tip,(k%9==0?Hot:Sun)*amp,1.92f);
    if(pt.z<21.f)for(int floor=0;floor<min(32,int(y*10));floor++){
     if(R(k*37+floor,5)<.58f)continue;
     V cc=(floor%3==1||k%7==1?Ice:Sun)*(.89f*amp);
     V f=w+V{.017f,.08f+.099f*floor,0};
     line(c(f),c(f+V{border*1.66f,0,0}),cc);
    }
   }
  }
 }
 for(int i=-16;i<=16;i++){
  for(int l=0;l<2;l++){
   V a=V{float(i),-1.34f,-15};V b=V{float(i),-1.34f,15};
   if(l){swap(a.x,a.z);swap(b.x,b.z);}
   line(c(a),c(b),Ind*.37f);
   for(int j=0;j<7;j++){
    float f=frac(.044f*u*(i%2?1:-1)+R(i*22+j,57)+l*.314f);P p=c(mix(a,b,f));
    V col=(i%2==1?Gold:Ice)*.87f;if(p.good())line(c(mix(a,b,f-.032f)),p,col*.87f);
    spark(p,col,1.82f); 
   }
  }
 }
 for(int i=0;i<38;i++){
  V a{rn(i,71)*12,-.55f,rn(i,88)*10},b{rn(i,124)*10,-.5f,rn(i,369)*10};P q;
  for(int j=0;j<=55;j++){
   float h=j/55.f;V p=mix(a,b,h);p.y+=sinf(h*PI)*(.4f+2.6f*R(i,181));
   P v=c(p);float f=frac(h-.23f*u+R(i));V col=(i%3==0?Gold:Cyan)*(.1f+.9f*sq(sq(sq(f))));
   if(j)line(q,v,col);if(f>.982f)spark(v,col,2.45f);q=v;
  }
 }
}
void Film::tunnel(float u,float vel,float bend,float power){
 P v={960+392*bend*sinf(u*.84f),490+133*bend*cosf(.67f*u)};
 auto loc=[&](float a,float z){
  float d=111.f/(.025f+z);
  return P{v.x+cosf(a)*d+(960-v.x)*d/1300,v.y+sinf(a)*d+(540-v.y)*d/1160};
 };
 for(int j=0;j<2570;j++){
  float a=TAU*R(j,9)+u*(.05f+.03f*R(j,3));
  float z=frac(R(j)-u*vel*(.18f+R(j,3)*.8f));
  P b=loc(a,z),d=loc(a,z+.008f+.032f*R(j,77));
  V col=(j%8==2?Sun:mix(Ind,Ice,R(j)))*(power*.83f*S(0,.22f,z)*S(1,.24f,z)*(.24f+R(j,92)));
  if(j%6==0)spark(b,col*.8f,2.f);
  line(b,d,col*.82f,j%9==0?2.f:1.f);
 }
 for(int i=0;i<13;i++){
  float z=frac(i/13.f-u*vel*.53f),a=.35f*u+i*.31f;P prev;
  float k=S(1,.32f,z)*S(0,.09f,z);
  for(int j=0;j<=192;j++){
   P h=loc(a+j/192.f*TAU,z);if(j>0&&j%12!=4)line(prev,h,(i%5==0?Gold:Ice)*(k*power*.44f));
   if(j%16==0)dot(h,Ice*(power*k),1.95f);prev=h;
  }
 }
 sun(v,Ice*(.68f*power),66);
}
void Film::act2(){
 if(t<34.34f){
  float u=t-30,k=S(.05f,1.32f,u);
  haze({870,565},Cyan*.19f,641);dust(1300,.92,.82);field(u,.16f+.88f*k+.38f*sinf(u*3.15f),1.38f);
  sun({100+1770*frac(u*.22f),535+83*sinf(u*3.15f)},Sun*(.23f*k),48);
  fade=S(30,30.8,t);
  marker(1,30.55,34.56);
 }else if(t<38.55f){
  float u=t-34.34f;plate("slabs",.525f-.021f*u,.495f-.015f*u,1.14f+.095f*u,9*u,.61f); haze({630,467},Cyan*.09f,620);stars(2100,1,.43);dust(390,.67,.84f);
  Cam c({.55f*sinf(.44f*u),0,-7+.76f*u},{.71f*sinf(.78f*u),.30f*cosf(.7f*u),.5f},1020,-.115f+.06f*u);
  for(int i=-2;i<=2;i++)for(int j=-11;j<=11;j++){
   float x=i*3.5f-.18f*cosf(u);float y=j*.29f+u*.5f;
   V a={x,y,2.8f*sinf(i*2.f+.48f*u)};
   P p=c(a);if(!p.good()||p.x<-260||p.x>2180||p.y<-12||p.y>1092)continue;
   float opacity=(i==0?.94f:.46f)*S(.1f,4.f,p.z);
   int id=(11-j+abs(i)*3)%18;
   text("code"+to_string(id),p.x,p.y,min(2.7f,5.f/p.z),opacity,(j%4==0?Sun:Ice)*1.42f);
  }
  dot({990,540},Ind*.11f,511);
  flash=.2f*expf(-u*7);
 }else if(t<43.12f){
  float u=t-38.55f;haze({960,497},Lilac*.16f,440);stars(5800,.81f,.86f,.11f*u);
  float zoom=366.f+187*S(.09f,2.2f,u);
  mesh(u*1.4f,{960,529},zoom,1.62f);dust(480,.67,1);
  sun({960+125*sinf(u*1.4f),530-89*sinf(u*1.82f)},Gold*(.75f+.41f*cosf(3.f*u)),42);
 }else if(t<48.05f){
  float u=t-43.12f;float pulse=S(0,1.8,u);
  haze({1000,580},Ind*.27f,710);neurons(.52f*u+1.45f,.64f);
  for(int j=0;j<12;j++){
   P z={960+cosf(j*TAU/12+.11f*u)*(159+sq(R(j,98))*838),495+sinf(j*TAU/12+.11f*u)*(184+R(j,73)*285)};
   float f=frac(j*.072f+u*.43f);P center={960,494};
   line(z,center,Ice*.36f);
   P p={mix(z.x,center.x,f),mix(z.y,center.y,f)};
   spark(z,Gold*.52f,5.42f);spark(p,Sun,3.9f);
  }
  disk({960,494},104,{.023f,.051f,.085f},.94f);
  circle({960,494},106,106,Ice*.88f);circle({960,494},130,130,Gold,u,u+3.7f,2.f);circle({960,494},143,143,Ind*.89f);
  text("c27",960,494,1.03f,pulse,Milk*3);text("e12",960,548,.73f,pulse,Sun);
  dust(650,.84,.4);
 }else if(t<53.02f){
  float u=t-48.05f;haze({1167,349},Cyan*.25f,578);stars(5900,.33,.7);
  city(u,1120-185*u*.19f,1.5f+.49f*u);dust(790,.43,.73f);flash=.18f*expf(-u*3.6f);
 }else if(t<61.76f){
  float u=t-53.02f,ex=S(4.8f,6.1f,u),correct=S(6.46f,7.7f,u);float k=ex-correct;
  haze({1140,510},mix(Ind,Hot,k)*.23f,690);dust(940,.68,.73f);
  Cam c({6*sinf(.3f*u),3-1.49f*sinf(.52f*u),-7.4f-.73f*u},{},1290-80*sinf(u),-.22f+.026f*u,1178-206*ex,547);
  for(int j=-24;j<=24;j++){
   P q;for(int i=-43;i<=43;i++){
    float x=i*.132f,z=j*.14f;
    float a=sin(.63f*x-.4f*u),b=sin(.73f*z+.17f*u),r=sq(x-.47f)+sq(z+.22f);
    float y=(a*.77f+b*.47f)*(.53f+.47f*S(-.1f,2.46f,u))+k*3.2f*expf(-r*1.41f);
    P p=c({x,y,z});
    float v=expf(-r*.71f);V color=mix(mix(Cyan,Ice,sq(a)),Hot,k*v);
    if(i>-43)line(q,p,color*.79f);
    if(i%2==0){float y2=sin(.73f*(z+.14f)+.17f*u)*.47f-b*.47f;
     line(p,c({x,y+y2,z+.14f}),color*.47f);
    }
    if((i+42)%6==0&&j%4==0)spark(p,color*1.12f,1.78f);q=p;
   }
  }
  if(u<5.2f)for(int j=0;j<9;j++) {
    float fade=gate(j*.23f,5.2f,u,.46f);
    text("code"+to_string((j+10)%18),315.f,327+42*j,.81f,fade*.81f,(j%3==0?Sun:Ice)*1.15f,sat(3.2f*(u-j*.23f)));
  }
  P p=c({.47f,3.2f*k,-.2f});sun(p,Gold*k,53);
  circle(p,57+82*ex,33+64*ex,Gold*k);text("c14",p.x,p.y-116,.73f,k,Sun*3);
  flash=.31f*S(8.28,8.74,u);
 }else{
  float u=t-61.76f;haze({1047,431},Ind*.38f,617);tunnel(u,.58f,.46f,1.23f+.18f*u);
  flash=.28f*expf(-u*3.3f)+1.6f*powf(S(64.31,65,t),2);
 }
}
