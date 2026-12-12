// A camera without an operator.
static constexpr V ruby={2.34f,.053f,.027f};
float section(float a,float b){return sat((t-a)/(b-a));}
void prismatic(P s,float amount){
 if(amount<.001f)return;
 px.swap(scratch);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int u=i+j*W;float x=(i-s.x)/960,y=(j-s.y)/540,d=(x*x+y*y)*amount;
  int dx=roundf(x*d),dy=roundf(y*d);
  int b=clamp(i-dx,0,W-1)+W*clamp(j-dy,0,H-1),m=clamp(i+dx,0,W-1)+W*clamp(j+dy,0,H-1);
  px[u]={scratch[b].x,scratch[u].y,scratch[m].z};
 }
}
void rainrings(float u){
 for(int j=0;j<82;j++){
  float life=frac(u*(1.18f+R(j))+.5423f*j),x=2100.f*R(j,89)-60.f,y=544.f+R(j,11)*633.f;
  float r=(life*(2-life))*(42.f+82*R(j)),h=(y-500)*.00029f+.029f;
  for(int k=0;k<2;k++)circle({x,y},r*(1+k*.42f),r*(1+k*.42f)*h,Ice*(sq(1-life)*.56f),0,TAU,1.36f);
  if(life<.35f)for(int k=0;k<4;k++){float f=life/.35f;dot({x+r*rn(j,k),y-54*f*(1-f)*R(k,j)},Milk*((1-f)*.9f),2.1f);}
 }
}
void observer(float u,float proximity,float angle,float presence=1,float aperture=.39f,float blink=0){
 // iris: 6,400 independent fibres, each part of a moving, transparent aperture.
 float rr=proximity*(1+.013f*sinf(.8f*u));
 P p{960.f+proximity*.049f*cosf(.66f*u),493.f+35*sinf(.36f*u)};
 if(presence>0){
  rainScene(2.94f+.16f*u,sat(.35f+u*.06f),0,true,sat(.38f+u*.035f),.24f);
  px.swap(scratch);
 }
 float iris=rr*(aperture+.021f*cosf(.9f*u));
 for(int y=0;y<H;y++){
  float v=(y-p.y)/rr;V *a=px.data()+y*W;
  for(int x=0;x<W;x++){
   float h=(x-p.x)/rr, r=sqrtf(h*h+v*v);
   float grain=tile(330+h*350,511+v*329);
   float c=fall((r-.783f)*3.6f);
   V z=mix(V{.006,.009,.016},V{.032,.18,.22},c*(grain+.15f)*.8f)*S(.94f,.81f,r);
   if(r>.94f)z+=mix(V{.11,.094,.088},V{.081,.195,.23},sq(sat((h+2)*.7f)))*S(.94f,1.33f,r)*(.33f+grain)*sat(1-.48f*fabsf(v)-.13f*h*h);
   if(r<1.39f&&presence>0){
     int sx=clamp(int(960.f+1280.f*h/(.78f+r*.6f)),0,W-1),sy=clamp(int(500.f+1130.f*v/(.78f+r*.6f)),0,H-1);
     z+=scratch[sx+sy*W]*(S(1.39f,.62f,r)*presence*(.54f+.76f*S(.39f,.08f,r)));
   }
   a[x]=z;
  }
 }
 for(int i=0;i<6200;i++){
   float a=TAU*R(i,3)+angle,aa=a;
   float c=cosf(a),s=sinf(a);
   float ri=iris*(1.f+.031f*R(i)),ro=rr*(.74f+.19f*R(i,11));
   float gain=(.034f+.41f*sq(sq(R(i,12))))*(1+.5f*s)*(.16f+tile(125*c+181,175*s+261)*1.3f);
   V col=mix(Ice,aqua,R(i,8))*gain;
   float k=.05f*cosf(23*a)+rn(i,24)*.016f;
   P prev=p.off(c*ri,s*ri);
   for(int j=1;j<10;j++){
     float q=j/9.f;
     float r=mix(ri,ro,q);
     aa=a+q*k+.012f*sinf(q*16+a*79)+.004f*rn(i,j)+.029f*sin(5*q+19*a);
     P h=p.off(r*cosf(aa),r*sinf(aa));
     V g=mix(Gold*gain*.92f,col,S(.08f,.35f,q))*S(1.09f,.53f,q);
     if(j==1)g=g*.42f;
     line(prev,h,g*(.32f+R(i,j)),1.f);
     prev=h;
   }
 }
 for(int j=0;j<86;j++){
  float a=R(j,1)*TAU,r=iris*(.993f+.063f*rn(j));
  circle(p,r,r,Gold*(.095f*R(j)),a,a+R(j,2)*.42f,2.3f);
 }
 P key=p.off(-rr*.39f,-rr*.24f);
 dot(key,Milk*.24f,rr*.53f);dot(key,Sun*.8f,rr*.125f,1.3f);
 for(int j=-1;j<=2;j++)for(int i=0;i<2;i++){
  P o=key.off(j*rr*.046f-i*rr*.007f,i*rr*.042f+.002f*j*j*rr);
  V c=(i==1?Sun:Milk)*1.6f;
  quad(o,o.off(.038f*rr,0),o.off(.031f*rr,.032f*rr),o.off(-.007f*rr,.032f*rr),c,.94f);}
 dot(p.off(rr*.42f,-rr*.28f),Ice*.33f,.21f*rr);
 for(int j=0;j<3;j++)dot(p.off(rr*(.35f+.062f*j),rr*(-.34f+.03f*j)),Ice*1.23f,rr*(.028f-.005f*j));
 // wet eyelids and eyelashes
 for(int i=0;i<W;i++){
   float h=(i-p.x)/(2.02f*rr),a=1-h*h;
   float upper=rr*(.839f*a-.055f*h)*(1-blink),lower=rr*(.921f*a+.062f*h)*(1-blink);
   float u=p.y-upper,v=p.y+lower;
   for(int y=0;y<H;y++){
    float k=(y-u)/rr,m=(v-y)/rr;
    if(k>.16f&&m>.05f)continue;
    float a=tile(.85f*i,.86f*y);
    V&z=px[i+y*W];float shine=S(-.44f,-.04f,k)*S(-.016f,-.072f,k)+.68f*fall((m+.04f)*8);
    V skin=mix(V{.049,.027,.021},V{.034,.085,.10},sat(h+.41f))*shine*(a+.25f);
    z=mix(skin,z,S(-.03f,.11f,k)*S(-.028f,.024f,m));
   }
   if(i%13==0)stroke({(float)i,u},{i+rr*h*.129f,u-rr*(.11f+.17f*R(i))},5,1,Ink*.23f,.87f);
 }
}
void cityFrame(float q,float lum=1){
 haze({1350-360*q,620},Cyan*.16f,510);
 float yaw=-.84f+1.28f*q;
 Cam C(V{0,15.f+47.f*q,-24.f+q*4}.ry(yaw),{0,4,0},1390,-.083f+.19f*q);
 for(int j=-26;j<=26;j++){
  line(C({j*3.f,0,-112}),C({j*3.f,0,94}),Cyan*(.26f*lum));
  line(C({-81,0,j*3.f}),C({76,0,j*3.f}),Cyan*(.29f*lum));}
 for(int n=0;n<1000;n++){
  int i=n%25-12,j=n/25-20;if(i==0||j%7==0||j==3)continue;
  float x=4.9f*i+rn(n,4)*.5f,z=4.8f*j,b=.94f+R(n,2),a=1.3f+R(n,1)*.7f;
  float h=3+26*sq(R(n,9));V col=mix(Ice,aqua,R(n,4))*(lum*fall(.019f*(fabsf(x)+fabsf(z)))*.4f);
  float ly=0;
  for(int d=-1;d<=1;d+=2)for(int k=-1;k<=1;k+=2){
    V p{x+a*d,h,z+b*k};P w=C(p);if(!w.good()||w.x<-300||w.x>2220||w.y<-1200)continue;
    line(C({p.x,0,p.z}),w,col*.6f);
    line(w,C({x-a*d,h,p.z}),col*.97f);line(w,C({p.x,h,z-b*k}),col*.78f);
    if(k==1&&d==1&&R(n,81)>.71f)spark(w,Gold*(lum*(.82f+.34f*cosf(t*3+n))),1.92f);
    for(int f=0;f<int(h);f++)if(R(n*41+k*7+d,f)>.35f){
     V r=p;r.y=f+.24f;P e=C(r);
     if(e.good())line(e,C(r+V{-.73f*d,0,0}),(R(n,f)>.93f?Gold*.43f:col)*lum*.9f);
    }
  }
 }
 for(int i=0;i<1085;i++){
  V z={rn(i,4)*71,max(0.f,26.f*(frac(t*.17f+R(i,9))-.06f)),rn(i,23)*83};
  P m=C(z);if(m.good())line(m,C(z+V{0,-.65f,0}),Ice*.48f*lum);
 }
 for(int i=0;i<146;i++){
  float a=(frac(.082f*t+R(i,16))-.5f)*104.f;
  V r={rn(i,12)*1.4f,.13f,a};
  line(C(r),C(r+V{0,0,-1.72f}),ruby*.87f*lum,2.f);
  spark(C(r),ruby*lum,2);
 }
}
void act0(){
 if(t<9){rainScene(t,t/9.f,0,true);fade=.16f+.84f*S(0,1.2f,t);}
 else if(t<15.5){
   float q=section(9,15.5);
   rainScene(9.f+q*3,q,1,false);
   rainrings(t*.48f);
   fade=1-.81f*S(15.03f,15.5f,t);
 }
 else if(t<26){
   float q=section(15.5,26);
   observer(t-16,309+306*q+2280*powf(q,8),.08f*cosf(q*4),1.33f-.47f*q,.38f+.1f*q,S(16.34f,15.47f,t)*.96f);
   prismatic({960,530},2.f*S(.67f,1,q));
   fade=1-.74f*S(.88f,1,q);
 }
 else{
   float q=section(26,40);
   cityFrame(q,1.63f);
   dust(1500,.57f,.45f);
   float a=gate(28,37.27f,t,1.51f);
   if(a>.001f){
    dot({960,514},Ink*.27f,492,2);
    grade(1-.58f*a);
    text("title",960,477,1+.131f*q,a,Milk*4.1f,S(28.43f,30.67f,t));
    text("name",960,607,1+.05f*q,a*gate(29,37,t,.83f),Gold*2);
   }
   bitshatter(gate(37.23f,38.08f,t,.21f)*.63f,14,int(t*13));
   fade=S(26,26.75f,t)*(1.f-.98f*S(38.91f,40,t));
 }
}
