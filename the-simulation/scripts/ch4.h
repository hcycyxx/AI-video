// Birth of a possibility. Schematic alternatives, deliberately not numbered predictions.
void arms(const Cam&C,V p,float scatter,float light,int n,float spin,float size=1,float disposition=0){
 for(int i=0;i<n;i++){
   float rho=powf(R(i,22),1.52f);
   float ph=R(i,17)*TAU;
   float h=(rn(i,11)+rn(i,14)+rn(i,31))*.33f;
   float v=(i%3)*TAU/3+rn(i,6)*.19f+rn(i,8)*.11f+rn(i,11)*.21f+4.38f*sqrtf(rho)+spin*(1.12f-rho*.78f)+.07f*sinf(rho*88);
   float a=mix(v,ph,scatter);
   float d=(rho+rn(i,12)*.034f)*(5.7f+scatter*2.7f);
   V u={d*cosf(a),h*(.57f+1.62f*sq(1-rho)+8*scatter),d*sinf(a)};
   u=u.rz(disposition);
   P f=C(p+u*size);if(!f.good()||f.x<-10||f.x>1930||f.y<-10||f.y>1090||f.z<.27f)continue;
   float mag=sq(sq(R(i,18)))+.045f;
   V c=mix(Sun,Ice,sat(rho*1.34f+.33f*rn(i,7)))*light*mag;
   if(i%160==0)spark(f,c*1.35f,2.04f);
   else if(i%12==0)dot(f,c*.055f,8.3f);
   else dot(f,c*(.96f-.47f*scatter),1.4f);
 }
 sun(C(p),Sun*(1-scatter)*light,98.f*size);
}
void solar(P o,float r,float q,V col,float gain=1.f){
 dot(o,col*.84f*gain,3.21f*r);
 float a=q*1.31f,si=sinf(a),co=cosf(a);
 int ya=max(0,int(o.y-1.36f*r)),yb=min(H,int(o.y+1.36f*r)),xa=max(0,int(o.x-1.36f*r)),xb=min(W,int(o.x+1.36f*r));
 for(int y=ya;y<yb;y++){
  float v=(y-o.y)/r;
  for(int x=xa;x<xb;x++){
   float u=(x-o.x)/r,k=u*u+v*v;
   if(k>1.72f)continue;
   float z=sqrtf(max(0.f,1-k));
   float j=420+290*(u*co-z*si)+62*v+15*q,l=392+311*v-38*(z*co+u*si);
   float texture=tile(j,l),body=tile(2.73f*j+11.f*q,2.27f*l+17.f*texture); 
   float one=(texture*.69f+body*.31f);
   if(k<1){
     V warm=mix(col,ruby,.67f*sq(1-one));
     px[x+y*W]=warm*(.041f+gain*3.21f*sq(one)) + Sun*(gain*(sq(body)*sq(one)*3+fall((k-1.f)*40)));
   } else px[x+y*W]+=mix(col,Sun,.37f)*((1.9f+tile(381*u,373*v)*2.8f)*gain*fall((k-1)*25)*S(1.67f,1.23f,k));
  }
 }
 // arching coronal loops
 for(int h=0;h<28;h++){
  float a=R(h,2)*TAU+q*.47f;
  float life=gate(0,1,frac(q*1.39f+R(h)),.35f);
  float reach=r*(.083f+.24f*R(h,6))*life;
  for(int j=0;j<7;j++){
   P last;
   for(int i=0;i<=46;i++){
    float f=i/46.f;
    float r1=.995f*r+reach*sinf(f*PI)*(.53f+.051f*j);
    float k=a+.193f*cosf(PI*f)+.004f*rn(h,j)+.012f*sinf(10*f+q*11+j*.24f);
    P p=o.off(r1*cosf(k),r1*sinf(k));
    if(i)line(last,p,(j%2?Sun:col)*life*.37f*gain,1.26f);
    last=p;
   }
  }
 }
 for(int j=0;j<4300;j++){
  float a=R(j,91)*TAU,f=frac(q+R(j,63)),k=r*(1+(1.24f*R(j,28))*f*f);
  dot(o.off(cosf(a)*k,sinf(a)*k),col*(sq(1-f)*gain),1+R(j,27)*2);
 }
}
void dials(P p,float size,float f,float a){
 for(int i=0;i<184;i++){
   float b=TAU*(i/184.f)+.06f*t,k=size+(i%23==0?34:i%4==0?14:7);
   V c=i/184.f<f?Sun:Ice*.62f;
   line(p.off(cosf(b)*size,sinf(b)*size),p.off(cosf(b)*k,sinf(b)*k),c*a,1.28f);
 }
 circle(p,size-6,size-6,Ice*.43f*a);
 circle(p,size+49,size+49,Gold*.38f*a,t*.417f,t*.417f+3.49f);
 float ang=TAU*f+.06f*t;
 spark(p.off(size*cosf(ang),size*sinf(ang)),Sun*a,5);
}
void act4(){
 float q=section(156,166);
 constellation(t,.18f,.79f,.47f);
 if(t<166){
  Cam c(V{0,7.2f-4*q,-16.f+7.f*q}.ry(1.44f*q),{},1560,.44f*q-.32f);
  arms(c,{},1.f-S(.03f,.78f,q),1.31f,93000,q*1.51f);
  fade=.18f+.82f*S(156,156.8f,t);flashcut(166,.24f,.47f);
 }else if(t<175.5f){
   float q=section(166,175.5);
   float r=589.f-357.f*sm(q);
   P p={369.f+590.f*sm(q),576-93*sm(q)};
   solar(p,r,q,Hot);
   dials(p,r+86,.56f+.13f*sinf(5*q),S(.28f,.88f,q));
   flashcut(166,.24f,.47f);
 }else if(t<182){
   float q=section(175.5f,182);
   P p{959.f+16.f*q,483+29.f*q};
   solar(p,232-219*sm(q),1.f+.53f*q,mix(Hot,Ice,sm(q)),1.f-sm(q)*.932f);
   dials(p,318+.74f*sinf(t),.435f-.43f*sm(q),1.f-.83f*S(.7f,.98f,q));
   for(int i=0;i<3500;i++){
    float a=TAU*R(i),r=(171.f+991*R(i,3))*sm(q);
    dot(p.off(r*cosf(a),r*sinf(a)),Sun*(R(i,8)*.85f*gate(.12f,1,q,.32f)),1.4f);
   }
 }else{
  float q=section(182,190);
  P p{903+148*q,449+148*q};
  V origin={-4.f+q*8,5.6f-q*2.47f,-13.f+q};
  Cam c(origin,{},1420,-.39f+.72f*q,p.x,p.y);
  arms(c,{},.014f,1.76f,137000,q*.63f);
  haze(p,Sun*.129f,640);
  world({1931.f-532.f*q,823.f+73.f*q},291+92*q,t*.082f,3.2f,.91f);
  flashcut(182,.395f,.22f);flashcut(190,.3f,.081f);
 }
}
