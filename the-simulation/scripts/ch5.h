// The two spirals. Geometric illustration, not measured strain samples.
void tides(float q){
 float merger=S(.81f,.916f,q),gap=(3.31f-2.71f*q)*(1-merger);
 float a=q*10.74f+8*sq(q)+17*powf(q,7);
 float y=8.43f+5.3f*q;
 Cam c(V{0,y,-10.f+6.5f*q}.ry(.34f-.53f*q),{},1400+230*q,-.36f+.37f*q,960.f,506.f);
 V a1={gap*cosf(a),0,gap*sinf(a)},a2=a1*-1;
 for(int j=0;j<2;j++)for(int k=-41;k<=41;k++){
  P last;
  for(int l=-80;l<=80;l++){
   V u=j?V{l*.15f,0,k*.3f}:V{k*.3f,0,l*.15f};
   float r1=(u-a1).len(),r2=(u-a2).len(),r=std::max(.001f,u.len());
   float w=2.f*a-r*3.93f+4.f*sinf(.5f*a-.53f*r);
   float tide=cosf(w)*((sq(u.x)-sq(u.z))/sq(r))+sinf(w)*(2*u.x*u.z/sq(r));
   u.y=-1.01f*(1.f/(.25f+r1)+1.f/(.25f+r2))+.39f*tide*fall(.19f*r)*S(0,2,r)*(1-.97f*merger);
   u.y+=merger*.74f*fall(3.f*(r-68*(q-.872f)));
   P p=c(u);
   V col=mix(Cyan,Ice,tide*.5f+.5f)*(.29f+(.67f+.58f*tide)*fall(.13f*r))*(.68f+.33f*cosf(r*6.87f-2*a));
   if(l>-80)line(last,p,col*.88f,1.14f);
   last=p;
  }
 }
 for(int k=0;k<2;k++){
  if(k&&gap<=.001f)break;
  P p=c(k?a2:a1);
  float r=(.411f+.17f*merger)*c.zoom/p.z;
  dot(p,Sun*.41f,r*3.2f);
  disk(p,r,Ink*.01f);
  circle(p,r,r,Milk*2.4f,0,TAU,2.63f);
  for(int j=0;j<71;j++){
    float a=.66f*t+TAU*R(j,6);
    float z=r*(1.012f+.23f*R(j));
    circle(p,z,z,Gold*.46f,a,a+.38f*R(j,23),1.4f);
  }
 }
 float ring=S(.847f,.94f,q);
 P center=c({0,0,0});
 for(int i=0;i<5;i++){
  float th=(q-.85f)*12-i*.13f;
  if(th>0)circle(center,902*th,830*th,Ice*(1-sat(.56f*th))*.61f,0,TAU,2.08f);
 }
 flashcut(207.8f,.24f,.11f);
}
float simulatedChirp(float x){
  float a=sat(x);
  if(a<.776f)return (.07f+.85f*powf(a/.776f,5))*sinf(22*a+12*a*a+23*powf(a/.776f,6));
  float d=a-.776f;return .92f*expf(-29*d)*sinf(22*.776f+12*.776f*.776f+23+207*d);
}
void act5(){
 constellation(t,.32f,1,.52f);
 if(t<198){
  float q=section(190,198);
  // Thin sheets, planes of the mathematical model
  for(int k=0;k<87;k++){
   P prev;
   for(int j=0;j<=166;j++){
    float x=j/166.f;
    float h=sinf(4*PI*x-7*q+k*.041f)+1.1f*cosf(6.5f*PI*x+9*q-k*.034f);
    P p={x*1988-34,532.f+1.87f*k+h*(65+25.f*q)};
    if(j)line(prev,p,Ice*(.071f+.16f*sq(sinf(k*.14f))),1.2f);prev=p;
   }
  }
  text("equation",960,324,.93f+.095f*q,gate(190.5f,197.4f,t,.69f),Milk*3.3f,S(190.47f,193,t));
  flashcut(190,.3f,.081f);
 }else if(t<209){
   tides(section(198,209));
   flashcut(198,.25f,.18f);
 }else{
   float q=section(209,222);
   float f=sat((q-.08f)*1.58f);
   for(int i=0;i<2;i++){
    V col=i?Gold:Ice;
    P prev;
    float w=i?676.f:458.f;
    line({191,w},{1735,w},col*.24f);
    for(int j=0;j<int(f*1790.f);j++){
     float x=j/1790.f;
     float u=simulatedChirp(x-i*.007f)+rn(j,3+i)*.036f;
     P p={191+1539*x,w+u*142.f};
     if(j)line(prev,p,col*1.35f,2.6f);
     if(j%3==0)dot(p,col*.114f,7.3f);
     prev=p;
    }
    if(f>.01f&&f<1)sun(prev,col,34.f);
   }
   text("ligo",960,203,1.f,gate(209.1f,221,t,.57f),Milk*3.8f);
   text("ligosub",960,277,1.f,gate(209.81f,221,t,.57f),Ice*1.73f);
   dot({1533.f,584.f},Sun*.081f*sq(sinf(4*t)),309);
   flashcut(209,.12f,.13f);
 }
}
