// The theatre and its audience form a single nesting unit.
void auditorium(float zoom,float u,int number=0){
 px.swap(scratch);
 fill(px.begin(),px.end(),V{.001,.0025,.0054});
 float b=zoom*960,hh=zoom*540;
 P p={960.f+(1-zoom)*32*cosf(u*.218f),540.f-340*(1-zoom)};
 V wall=V{.072f,.013f,.011f};
 for(int x=0;x<W;x++){
   float a=fabsf(x-p.x);
   if(a<b)continue;
   float q=(a-b)/(960.3f-b);
   float d=.03f+.23f*sq(sinf(171.f*q+u*.04f))+.46f*sq(sinf(29*q));
   V color=wall*(d*(1+q*.23f));
   for(int y=0;y<H;y++)px[x+y*W]=color*(.11f+fall((y-p.y+20*q)*.003f));
 }
 // The previous render is the projector texture. Only linear-light data leaves that scene.
 int x0=max(0,int(p.x-b)),x1=min(W,int(p.x+b)),y0=max(0,int(p.y-hh)),y1=min(H,int(p.y+hh));
 for(int y=y0;y<y1;y++){
  float v=clamp((y-p.y+hh)/zoom,0.f,1078.96f);int sy=int(v);
  for(int x=x0;x<x1;x++){
   float k=clamp((x-p.x+b)/zoom,0.f,1918.96f);int sx=int(k);
   V*z=&scratch[sx+W*sy];
   px[x+y*W]=mix(mix(z[0],z[1],frac(k)),mix(z[W],z[W+1],frac(k)),frac(v))*(1.05f+.06f*sinf(t*8))+Ice*.019f;
  }
 }
 float power=sat((1-zoom)*2.8f);
 for(int j=0;j<18;j++){
   float o=j*.064f;
   tri({960,-325},{p.x-b*o,p.y+hh*.86f},{p.x+b*o,p.y+hh*.86f},Ice*.036f,.026f*power);
 }
 dot(p,Ice*(.086f*power),1081,1.7f);
 for(int i=0;i<2100;i++){
  float z=R(i,4),x=960.f+rn(i)*1145+54*cosf(.4f*u+9*i),y=1147*frac(R(i,8)+u*.023f*z);
  if(y<34.f||abs(x-960)>159+.83f*y)continue;
  dot({x,y},Ice*(power*.28f*(.5f+z*.53f)),1+1.8f*z);
 }
 // Rows with occasional viewers. One figure remains clearly outlined even as the projector dims.
 for(int j=0;j<10;j++){
   float r=(58+19.f*j+3.8f*j*j)*power;
   float y=p.y+hh+186-163.f*power+23*j+6.4f*j*j;
   if(y>1230||r<1)continue;
   for(int i=-18;i<=18;i++){
     float x=p.x+i*r+rn(i,j)*r*.01f;
     if(x<-r||x>W+r)continue;
     bool focus=i==0&&j==6;
     bool adult=focus||(number>0&&R(i,4+j)>.82f);
     V velvet={.022f,.0074f,.0083f}, edge={.069f,.016f,.014f};
     if(adult){
       P m={x+cosf(.83f*u+i*.75f)*r*.02f,y-.56f*r};
       V jacket=focus?V{.237f,.017f,.018f}:V{.016,.027,.04};
       ell(m.off(0,r*.614f),r*.47f,r*.43f,jacket);
       ell(m.off(-r*.007f,-r*.006f),.199f*r,.247f*r,Ice*.42f);
       ell(m,.20f*r,.249f*r,Ink*.13f);
       rod(m.off(0,.17f*r),m.off(0,.34f*r),r*.227f,Ink*.19f);
       ell(m.off(0,r*.31f),r*.29f,r*.071f,jacket*.67f);
       line(m.off(.14f*r,.08f*r),m.off(.151f*r,.028f*r),Ice*.12f,1.64f);
     }
     P back={x,y+.132f*r};
     ell(back,.451f*r,.231f*r,edge);
     ell(back.off(0,.021f*r),.451f*r,.231f*r,velvet);
     box(x-.451f*r,y+.14f*r,x+.45f*r,y+r*.59f,velvet);
     line({x-.411f*r,y+.079f*r},{x-.409f*r,y+.37f*r},edge*.91f,1.35f);
   }
  }
}
void monolith(float q){
 fill(px.begin(),px.end(),V{.004,.009,.016});
 haze({1391-321*q,180},V{.042,.17,.24},803);
 Cam c({-1.24f+2.8f*q,1.9f+.83f*q,-5.f+8.5f*q},{0,4,19},1297,.08f-.15f*q);
 for(int i=31;i>=0;i--){
  float z=2.f+2.1f*i;
  for(int d=-1;d<=1;d+=2){
   float x=d*4.61f;
   cube(c,{x,4.52f,z},{1.64f,4.51f,.793f},Ice*.15f,Ink*.23f,dark*.72f);
   line(c({d*3.f,0,z-.8f}),c({d*3.f,9,z-.8f}),Ice*.53f,2);
   line(c({d*3.f,0,z+.8f}),c({d*3.f,9,z+.8f}),Ice*.24f);
   for(int k=0;k<45;k++){
    float h=.125f+k*.194f;
    float bright=.067f+.9f*R(i*78+k,99)*S(.79f,.27f,q+.011f*i);
    P a=c({d*2.97f,h,z-.731f}),b=c({d*2.97f,h,z+.73f});
    line(a,b,Cyan*.49f,1.21f);
    if(k%4==0||R(k,i+34)>.58f){P u=c({d*2.96f,h+.084f,z-.534f});spark(u,(k%12?Ice:Gold)*bright,2.29f);}
    if(k%18==0){
     P u=c({d*2.97f,h+.085f,z-.5f});
     line(u,c({d*2.97f,h+.084f,z+.55f}),Gold*bright,4.f);
    }
   }
   P m=c({d*2.91f,.08f,z});
   dot(m,Ice*.14f,74,2.f);
  }
  line(c({-3.f,8,z}),c({3.f,8,z}),Ice*.21f,5);
  line(c({-3.f,.045f,z}),c({3.f,.045f,z}),Ice*.16f,2);
 }
 sun(c({0,3,64}),Ice*.95f,152);
 dust(1118,.49f,.32f);
}
void worlds(float q,float zoom,int repetitions=1){
 Cam c(V{.41f*cosf(t*.47f),1.13f*sinf(t*.093f),-zoom}.ry(.58f*q),{},1363,-.56f*q+.4f,962,490);
 int len=repetitions*2+1;
 for(int z=repetitions;z>=-repetitions;z--)for(int x=-repetitions;x<=repetitions;x++)for(int y=-repetitions;y<=repetitions;y++){
  V v={x*5.63f,y*5.63f,z*5.63f};P h=c(v);
  if(!h.good()||h.z<.9f||h.x<-551||h.x>2471||h.y<-580||h.y>1650)continue;
  bool special=!x&&!y&&!z;
  float rad=min(1081.f,2527.f/h.z);
  if(x<repetitions)line(h,c(v+V{5.63f,0,0}),Ice*.36f);
  if(y<repetitions)line(h,c(v+V{0,5.63f,0}),Ice*.32f);
  if(z<repetitions)line(h,c(v+V{0,0,5.63f}),Ice*.28f);
  float a=R(x*33+y*9,z*6)*PI;
  if(special)disk(h,rad,dark*.66f);
  V col=special?Sun:Ice;
  circle(h,rad,rad,col*.63f,0,TAU,1.6f);dot(h,col*.093f,rad*2);
  float pitch=.74f*cosf(t*.44f+a);
  int density=clamp((int)(6*rad),80,1321);
  for(int j=0;j<density;j++){
   float rot=TAU*R(j,11)+q*a;
   float d=rad*.86f*sqrtf(R(j,66));
   V u=V{d*cosf(rot),d*sinf(rot),rn(j,8)*d*.27f}.rx(pitch).ry(.89f*sinf(q+4*a)).rz(a+q*1.54f);
   dot(h.off(u.x,u.y),mix(Ice,Sun,R(j,8))*.73f,1.32f+1.12f*R(j,7));
  }
  sun(h,col*.87f,rad*.129f);
 }
}
void act9(){
 if(t<365){
  float q=section(352,365);
  rainScene(1.2f+5.3f*q,.2f+.47f*q,0,true,.16f+.66f*q);
  auditorium(1.f-.639f*S(0,.82f,q),t);
  fade=.034f+.966f*S(352,353,t);
  text("bostrom",957,130,1,gate(357.08f,365,t,.83f),Milk*3.f);
 }else if(t<374.5f){
  float q=section(365,374.5);
  cityFrame(.33f+.45f*q,1.73f);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   float k=R(x/38,y/75);
   px[y*W+x]=px[y*W+x]*(1-.98f*S(.23f,.79f,q+.31f*k-.19f*y/H));
  }
  dust(1432,.3f,.38f);flashcut(365,.28f,.154f);
  text("tr1",960,224,1.f,gate(365.49f,373.79f,t,.5f),Gold*2.31f);
 }else if(t<384){
  monolith(section(374.5f,384));
  text("tr2",960,224,1.f,gate(374.78f,383.9f,t,.5f),Gold*2.31f);
  flashcut(374.5f,.31f,.17f);
 }else{
  float q=section(384,395);
  constellation(t,.09f,.81f,.43f);
  worlds(q,6.1f+34*q*q,3);
  text("tr3",960,145,1.f,gate(384.3f,394.2f,t,.62f),Gold*2.31f);
  flashcut(384,.32f,.24f);flashcut(395,.21f,.11f);
 }
}
