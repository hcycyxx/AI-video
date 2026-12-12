
// Epilogue: after the last projector motor goes off.
void act11(){
 if(t<443){
  float q=section(431,443);
  observer(2+q*7.6f,372+q*230,-.17f*q,S(.02f,.78f,q)*1.37f,.31f+.115f*sm(q),
     .78f*S(431.62f,431,t)+.93f*gate(437.27f,437.61f,t,.13f)+S(.956f,1,q));
  fade=.03f+.97f*S(431,432.62f,t);
 }else if(t<451){
  float q=section(443,451);
  rainScene(1.f+5.02f*q,.71f+.04f*q,5,true,.02f+.41f*q,.92f);
  fade=.12f+.88f*S(443,443.72f,t);
 }else if(t<460.5f){
  float q=section(451,460.5);
  rainScene(4.1f+2.7f*q,.19f+.72f*q,2,true,.283f+.253f*(1-powf(1-q,1.63f)),.59f);
  dot({1243,570},Sun*(.021f+.134f*q),790);
 }else if(t<468){
  float q=section(460.5,468);
  float a=sm(q);
  rainScene(6.8f+.32f*q,.49f+.48f*q,4,true,.536f+.011f*q,.21f);
  for(auto&v:px){v.x*=1+.53f*a;v.y*=1+.15f*a;v.z*=1-.19f*a;}
  haze({226+156*q,213+136*q},Sun*(.146f*a),780);
  float k=1-.998f*S(466.09f,467.86f,t);
  fade=k; 
 }else{
  float q=section(468,480);
  fill(px.begin(),px.end(),V{.0008f,.0008f,.0009f});
  dust(237,.32f,.19f,.8f);
  float a=gate(468.19f,471.2f,t,.45f);
  text("wakeup",960,536,.94f+.123f*q,a,Milk*3.6f);
  float alpha=gate(471.57f,479.27f,t,.77f), beta=gate(473.57f,479.27f,t,.74f);
  float zoom=.927f+.067f*q;
  text("whom1",960,459,zoom,alpha,Milk*3.6f);
  text("whom2",960,616,zoom,beta,Sun*2.86f);
  // A final red point runs in a small orbit where the lamp used to be.
  float f=section(473.57f,479);
  P o={960.f+18.f*cosf(f*TAU),777.f+9.f*sinf(f*TAU)};
  dot(o,ruby*(beta*.19f),33.f);dot(o,ruby*(beta*1.23f),4.f);
  fade=S(480.f,479.15f,t);
 }
}
