// Fourth act: a wheelchair wheel in profile becomes the circle redrawn by the architect.
// Fifth act: the virtual curve is match-cut to a real bridge. The echo of the original cursor closes the film.
void Film::act4(){
 if(t<117.1f){
  float u=(t-110.f)/7.1f;
  float x=.43f+.117f*u,y=.54f+.047f*u,z=1.24f+.22f*u;
  plate("stairs",x,y,z,-11.f+19.f*u,.86f);rain(.78f);
  P tip={960+(.591f-x)*W*z,540+(.687f-y)*H*z};dot(tip,Sun*(.26f+.1f*sinf(u*7)),49);
  marker(3,110.34,115.37);fade=S(110,111.02,t)*S(117.1,116.57,t);
 }else if(t<132.18f){
  float u=t-117.1f;
  float x=.49f-.076f*S(0,8,u)+.085f*S(8,15,u);
  float y=.499f+.018f*sinf(.34f*u);
  float z=1.052f+.183f*S(0,7.5f,u)+.21f*S(7.5f,15.1f,u);
  plate("boundary",x,y,z,4.5f*sinf(u*.34f),.94f-.31f*S(9,15,u),3);
  auto map=[&](float nx,float ny){return P{960+(nx-x)*W*z,540+(ny-y)*H*z};};
  for(int i=0;i<9200;i++){
   float d=R(i,7),a=R(i,11)*TAU;
   float e=frac(R(i,62)+u*.013f);
   float q=.47f+.61f*e+.042f*sinf(3*a+u*.13f),p=.39f+.52f*d*sinf(a)+.035f*cosf(11*e+a+u*.77f);
   float glow=gate(0,1,e,.085f)*.63f*sq(R(i,8))*(.61f+.39f*sin(u*1.75f+i*.8f));
   P loc=map(q,p);if(i%44==1)spark(loc,(i%7==2?Sun:Ice)*glow,1.98f);else point(loc.x,loc.y,Ice*glow);
  }
  P glint=map(.499f,.211f);dot(glint,Ice*(.27f+.12f*cosf(.73f*u)),65);
  float h=113.f+.47f*sinf(.38f*u);P center=map(.325f,.805f);
  sun(center,Sun*(.43f+.14f*cosf(1.344f*u)),29);
  dust(370,.25f,.38f);
  for(int i=0;i<5;i++){
   float k=gate(5.9f+i*.82f,15.3f-i*.22f,u,.78f);
   if(k<=0)continue;
   float v=.104f+i*.05f;
   P q=map(.234f-.009f*i,.2f+i*.069f-.0018f*u);
   text("c"+to_string(6+i),q.x,q.y,.91f,k*.88f,(i==2?Gold:Ice)*1.78f);
  }
  fade=S(117.1,118.24,t);
 }else if(t<136.62f){
  float u=t-132.18f;
  float z=1.89f-.14f*u,ax=.39f+.012f*u,ay=.471f;
  plate("eye",ax,ay,z,-.5f*u,.94f-.089f*u);
  P q={960+(.418f-ax)*W*z,540+(.45f-ay)*H*z};
  for(int i=0;i<161;i++){
   float a=i*TAU/161+u*.13f; P p=q.off(112*z*cosf(a),103*z*sinf(a));
   if(i%3==0)line(p,q.off((118.f+i%15)*z*cosf(a),(109.f+i%15)*z*sinf(a)),Ice*(sq(sinf(a))*.49f));
   else point(p.x,p.y,Ice*.72f);
  }
  circle(q,109*z,99*z,Sun*.6f,-1.6f*u,.91f-1.6f*u);
  dot(q,Ice*.13f,126.f);
  fade=S(136.55,136.14,t);
 }else{
  float u=t-136.62f;float mov=S(.1f,3.68f,u),arrive=S(3.7f,5.92f,u);
  haze({1060,641},(Ind*.19f+Gold*.053f),502.f);dust(710,.43,.69f);
  float walk=761*mov;
  float bx=1043+(1-mov)*389, by=736,rd=195;
  P hub={81+walk,by-rd};
  float radius=rd*(1+.24f*arrive);
  float f=S(8.38f,7.f,u);
  float tilt=S(4.43f,6.61f,u);walk+=550.f*S(6.56f,8.51f,u);hub.x=81+walk;
  auto slope=[&](float x){return 736.f-S(392.f,1744.f,x)*249.f;};
  hub.y=mix(hub.y,slope(hub.x)-rd,tilt);
  for(int j=0;j<71;j++){
   float theta=j*TAU/71-walk/rd;
   P p=hub.off(rd*cosf(theta),rd*sinf(theta)),q=hub.off(35*cosf(theta+.13f),35*sinf(theta+.13f));
   line(p,q,Ice*(.16f*f));if(j%2==0)dot(p,Ice*f,1.73f);
  }
  for(float rr:{190.f,193.f,196.f,205.f,174.f,28.f,36.f})circle(hub,rr,rr,(rr<30?Gold:Ice)*(.76f*f));
  sun(hub,Sun*(f*.82f),36);
  P q;
  for(int j=0;j<=620;j++){
   float x=j*3.13f;float y=by-(x>=bx?83:0)-(x>=bx+178?83:0)-(x>=bx+356?83:0);
   P p={x,mix(y,slope(x),tilt)};
   if(j>0)line(q,p,mix(Ice,Sun,tilt)*1.6f,2);
   if(j%9==3)line(p,p.off(0,10),Ice*.78f);
   q=p;
  }
  P wall{bx,by-78};dot(wall,Gold*(mov*(1-tilt)*.48f),92);spark(wall,Sun*(mov*(1-tilt)),4);
  text("c29",bx+61,by-167,.77f,(1-tilt)*mov,Sun*2);
  text("c19",1439,289,1.25f,S(3.84f,5.5f,u),Milk*2.9f);
  text("e10",1439,357,.76f,S(4,5.65f,u),Gold*2.3f);
  float omega=S(5.7f,8.74f,u);
  if(omega>0){
   float x=mix(71,1760,omega);P pos{x,slope(x)};
   sun(pos,Gold*1.21f,35+omega*23);
  }
  flash=.47f*S(144.54f,145.f,t);fade=S(136.55f,136.86f,t);
 }
}
void Film::shore(float u){
 float r=S(.08f,3.2f,u);
 float z=1.33f-.243f*r;
 float ax=.547f-.041f*r,ay=.507f-.017f*r;
 plate("ramp",ax,ay,z,11-20.f*r,1.02f,2);
 auto map=[&](float x,float y){return P{960+(x-ax)*W*z,540+(y-ay)*H*z};};
 P sunspot=map(.734f,.141f);sun(sunspot,Sun*(.66f+.36f*sinf(u*1.33f)),82);
 for(int i=0;i<1400;i++){
  float x=R(i,109),y=R(i,28),k=.78f+.74f*sinf(i+u*2.4f);
  P p=map(.73f+(x-.5f)*(.08f+.18f*y),.265f+y*.35f);
  if(y>.66f&&x<.44f)continue;
  line(p,p.off(2.5f+4*R(i),0),Sun*(.34f*k*sq(R(i,104))));
 }
 for(int i=0;i<14;i++){
  float x=.04f+i*.029f+u*.063f,y=.14f+.021f*sinf(i)+u*.006f;
  P v=map(x,y);float theta=3.9f*sinf(i*2+u*8);
  line(v,v.off(-5,theta),Ink*4);line(v,v.off(4,theta),Ink*4);
 }
}
void Film::act5(){
 if(t<150.15f){
  float u=t-145;float k=S(.28f,3.7f,u);
  Cam c({-1-5.4f*k,12-6.69f*k,-4.f-6.9f*k},{0,-.61f,0},1040+270*k,-.32f+.18f*k);
  haze({897,529},Ind*.39f,598);sea(c,-1.7f,1.69f);bridge(c,u*.77f,1.13f*k,1.85f);
  for(int i=0;i<2300;i++){
   float x=rn(i,3)*7.3f;float z=rn(i,12)*4.6f;
   float d=1.42f*k+R(i,81);
   P j=c({x,-1.3f+d*R(i,1),z});
   dot(j,(i%5==0?Sun:Ice)*(.29f+.38f*R(i,10)),1.25f);
  }
  marker(4,145.34,149.84);text("c20",960,176,1,gate(145.48,150,t,.71f),Sun*2);
  flash=.47f*expf(-4.5f*u)+.94f*S(149.54f,150.15f,t);tint={1,.72f,.52f};
 }else if(t<153.65f){
  float u=t-150.15f;shore(u);flash=.94f*expf(-3.8f*u);tint={1,.72f,.52f};
 }else if(t<157.61f){
  float u=t-153.65f;float f=S(-1.,4.92,u);float z=1.37f-.35f*f,ax=.515f-.016f*f,ay=.504f;
  plate("home",ax,ay,z,3.f*(1-f),1.03f);
  P spot{960+(.243f-ax)*W*z,540+(.204f-ay)*H*z};
  sun(spot,Gold*(.63f+.44f*f),112);dust(125,.49,.48f);
  for(int j=0;j<5;j++){float h=j*.27f+.63f;P p={spot.x+(960-spot.x)*h,spot.y+(540-spot.y)*h};dot(p,(j%2?Sun:Ice)*.06f,42+115*R(j));}
  flash=.22f*S(157.22,157.61,t);tint={1,.73f,.59f};
 }else if(t<162.1f){
  float u=t-157.61f,f=S(-.5f,4.82f,u),z=1.57f-.538f*f,ax=.598f-.086f*f,ay=.546f-.041f*f;
  plate("lab",ax,ay,z,7*(f-.5f),1.02f);
  P tip{960+(.665f-ax)*W*z,540+(.564f-ay)*H*z};
  sun(tip,Sun*(.74f+.26f*sinf(3.42f*u)),47);
  for(int j=0;j<370;j++){
   float h=frac(R(j,53)+u*.493f),a=PI*R(j,81);
   P p=tip.off(cosf(a)*h*99,-sinf(a)*h*71+h*h*52);
   dot(p,Gold*((1-h)*R(j,41)),1.72f);
  }
  dust(211,.34,.77f);flash=.22f*expf(-3*u);
 }else if(t<165.85f){
  float u=t-162.1f;
  stars(7556,1.28f,.76f);
  haze({976,260},Ind*.42f+Gold*.08f,624);
  city(13.f+.71f*u,1876-108*u,-4.18f+u*.51f);
  for(int j=0;j<68;j++){
   float x=rn(j,51)*1170,y=R(j,23)*650;
   P p={960+x,740-y};
   float f=frac(u*.29f+R(j,2));line(p,p.off(0,-179*f),Ice*(.35f*(1-f)));spark(p.off(0,-179*f),Sun*(1-f),2.12f);
  }sun({1256-54*u,304-33*u},Sun*.96f,101);dust(310,.85,.74f);
 }else if(t<169.55f){
  float u=t-165.85f;float h=S(-.27f,3.62f,u);
  haze({957,467},Lilac*.18f,440);stars(7300,1.23f,.83f,.19f*u);
  Cam cm({0,0,-9.42f+2.2f*h},{},1180,.44f*u);
  for(int j=0;j<29600;j++){
   float a=TAU*R(j,3),b=R(j,2),w=TAU*R(j,57);
   float r=(.92f+3*b)*(.72f+.42f*sinf(7*a+3*b+1.4f*u));
   float y=.33f*cosf(a*5-u)+.32f*sinf(a*4-4*u+b*11);
   V v=V{r*cosf(a),y,b*.3f+r*sinf(a)}.rx(.67f+.176f*u+.13f*sinf(b*PI)).ry(.26f*u);
   P p=cm(v);V col=mix(Sun,mix(Lilac,Cyan,b),h*sq(b))*(1.33f*R(j,22));
   if(j%121==3)spark(p,col,2.7f);else dot(p,col,1.1f+1.44f*R(j,42));
  }
  sun({960,540},Sun*(.63f+.53f*h),65);flash=.88f*S(169.04,169.55,t);
 }else if(t<175.19f){
  float u=t-169.55f;float f=S(-.22f,6.4f,u),z=1.37f-.31f*f,ax=.586f-.07f*f,ay=.538f-.04f*f;
  plate("orbit",ax,ay,z,1.f,1.03f);
  auto map=[&](float x,float y){return P{960+(x-ax)*W*z,540+(y-ay)*H*z};};
  sun(map(.837f,.529f),Sun*(.92f+.32f*f),82);
  for(int j=0;j<13;j++){
   float x=R(j,81)*.54f,dx=.18f+R(j,61)*.31f,v=R(j,118)*.16f,y=.16f+R(j,116)*.25f;
   P p;
   for(int i=0;i<127;i++){
    float g=i/126.f;
    P q=map(x+g*dx,.63f+v-.88f*y*sinf(PI*g)+.1f*g);
    float a=frac(g+.079f*j-u*.277f);if(i)line(p,q,Ice*(.07f+.58f*sq(sq(sq(a)))));
    if(a>.992f)spark(q,Sun*.97f,2.56f);p=q;
   }
  }
  flash=.88f*expf(-3.71f*u)+.37f*S(174.74,175.19,t);
 }else if(t<186.83f){
  float u=t-175.19f;float k=S(.22f,3.16f,u);float m=S(5.29,10.9,u);
  haze({956,475},Ind*.24f+Gold*.071f,581);stars(9660,2.11f,1.1f-.84f*m,-.044f*u);
  float scale=(2.25f-1.53f*k)*(1-.8f*m);
  core(u*.76f,scale,1.25f,960,490-153*k+188*m,true);
  float alpha=gate(.76f,7.2f,u,.82f);
  text("astra",960,678,.98f,alpha,Milk*3.74f);text("astra2",960,769,.94f,alpha,Sun*2);
  dust(660,.57f,.53f);flash=.37f*expf(-u*4);fade=S(186.83f,186.27f,t);
 }else{
  float k=gate(186.83f,190,t,.38f);
  float q=(t-186.83f)/3.17f;
  haze({966,527},Ind*.061f,489);stars(1800,.31f,.25f);
  text("finalen",960,457-.95f*q,.98f+.027f*q,k,Sun*2.2f);
  text("final",960,554,.99f+.025f*q,k,Milk*3.5f);
  float a=92*S(.0f,.39f,q);line({960-a,644},{960+a,644},Sun*k,1.7f);
  fade=S(190,189.66,t);
 }
}
