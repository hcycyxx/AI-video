// Eye test. During the whole observation the target is a constant-radius static disk.
void fieldtest(){
 float u=section(278,298);
 fill(px.begin(),px.end(),V{.019,.033,.046});
 float w=1075;
 for(int d=-1;d<=1;d+=2){
  P v{960+d*w,544};
  dot(v,Cyan*(.054f+.022f*sinf(.8f*t)),670);
  for(int j=0;j<24;j++)line({74.f+77.f*j,754},{74.f+77.f*j,760},Ice*.19f);
 }
 P x{574,501},dotp{1346,501};
 rod(x.off(-26,0),x.off(26,0),6.f,Milk*4);
 rod(x.off(0,-26),x.off(0,26),6.f,Milk*4);
 disk(dotp,24,{4.29f,.047f,.023f});
 float a=gate(278,280.88f,t,.57f);
 text("blind0",960,168,1,a,Ice*2.12f);
 text("blind1",960,168,1,gate(281,296.3f,t,.6f),Milk*2.72f);
 text("blind2",960,853,1,gate(283.4f,295.97f,t,.62f),Ice*2.26f);
 line({58,760},{1862,760},Ice*.095f,1.f);
 line({58,760},{58+1804*u,760},Gold*.5f,2.f);
}
void neurons(float q){
 Cam c(V{.3f,2.f,-13.f+16*q}.ry(0),{0,.45f,12+q*10},1270,-.39f+q*.84f);
 fill(px.begin(),px.end(),V{.003,.013,.024});
 haze({1231.f-344*q,416},V{.046,.111,.144},889);
 for(int k=0;k<100;k++){
  float z=24.f-30.f*k/97;
  V core{rn(k,6)*9.6f,rn(k,7)*6.9f,z};
  if(k==50)core={1.6f,.7f,9};
  P center=c(core);
  if(!center.good()||center.z<1.43f||center.x<-420||center.x>2340||center.y<-321||center.y>1400)continue;
  float depth=1320.f/center.z;
  V col=mix(Cyan,Ice,R(k,17))*(.3f+R(k,12)*.52f);
  if(k%6==0)col=Sun*.63f;
  float active=fall(41*(frac(q*2.5f+z*.029f+k*.142f)-.5f));
  for(int h=0;h<14;h++){
    int seed=k*113+h;
    float a=R(seed,9)*TAU;
    V v{cosf(a),sinf(a),rn(seed,71)};
    V prev=core,v1=v;
    P before=center;
    float phase=frac(q*5.61f+R(k,9)+.022f*h);
    for(int j=0;j<27;j++){
     float f=j/27.f;
     v1=(v1*.92f+V{rn(seed,j)*.59f,rn(seed+3,j)*.59f+.028f*cosf(t*.83f+j*.08f),rn(seed+1,j)*.67f}).unit();
     V v2=prev+v1*(.21f+.19f*f);
     P b=c(v2);if(!b.good()||b.z<.47f)break;
     float ray=fall(26*(f-phase));
     float energy=(1-f)*gate(.27f,31.f,b.z,3);
     float w=clamp(depth*(.024f-.021f*f),.51f,5.6f);
     line(before,b,col*(.42f+ray*1.71f)*energy,w);
     if(ray>.28f)dot(b,Gold*(energy*ray*.73f),w*3+2);
     if(j%6==1){
       P v3=c(v2+V{.75f*rn(seed+72,j),rn(seed+20,j),.29f});
       line(b,v3,col*.37f*energy);
       dot(v3,col*energy,3.27f);
     }
     before=b;prev=v2;
    }
  }
  dot(center,col*.34f,.69f*depth);
  dot(center,col*1.8f,.21f*depth);
  sun(center,Sun*active,.47f*depth);
 }
 dust(1620,1.f,.29f);
}
void act7(){
 if(t<278){
  float q=section(268,278);
  observer(t-268,898.f-509*sm(q),.05f*sinf(t*.4f),0,.32f+.12f*sm(q),gate(276.89f,277.87f,t,.4f));
  fade=.13f+.87f*S(268,269.48f,t);
 }else if(t<298){
  fieldtest();
 }else{
   neurons(section(298,309));
   flashcut(298,.24f,.18f);
   fade=1-.76f*S(308,309,t);
 }
}
