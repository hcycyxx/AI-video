// A planetarium of observers. Scale changes are logarithmic, so a single generation
// disappears inside the next at the same angular speed from micro to cosmic.
void orrery(P focus,float s,float phase,float intensity,int depth,int key){
 if(intensity<.015f||s<2||focus.x<-s*1.58f||focus.x>1920+s*1.58f||focus.y<-s*1.58f||focus.y>1080+s*1.58f)return;
 float d=phase+R(key,33)*6.28f;
 V col=mix(Ice,Sun,key==63?.91f:.41f*R(key,31));
 dot(focus,col*(.117f*intensity),s*.76f);
 if(s>23){
  circle(focus,s,s,col*(.43f*intensity),0,TAU,1.46);
  circle(focus,s*.991f,s*.991f,col*(.42f*intensity),d,d+1.57f,2.1f);
 }
 for(int j=0;j<(s>120?3:1);j++){
  P prev;
  int n=clamp(int(s*.96f),34,352);float rotation=j*PI/3+phase,v=.7f*cosf(rotation+.15f);
  for(int k=0;k<=n;k++){
   float u=TAU*k/n+d;
   V a=V{s*cosf(u),s*sinf(u)*v,0}.rz(rotation);
   P bl=focus.off(a.x,a.y);
   if(k)line(prev,bl,col*(.16f*intensity));
   if(!(k%29))dot(bl,col*(.9f*intensity),2.45f);
   prev=bl;
  }
 }
 if(s<28||!depth){
   if(s>42)sun(focus,col*intensity,s*.2f);
   else dot(focus,col*(3.6f*intensity),2.f+s*.093f);
   return;
 }
 for(int i=0;i<8;i++){
   float a=d+i*TAU/8;
   P f=i?focus.off(.728f*s*cosf(a),.728f*s*sinf(a)):focus;
   float r=i?.194f:.391f;
   if(i)line(focus,f,col*(.26f*intensity));
   orrery(f,s*r,phase*-1.27f+.33f,.87f*intensity,depth-1,key+7*i);
 }
}
void act10(){
 if(t<405){
  float q=section(395,405);
  constellation(t,.13f,1.04f,.75f);
  Cam c(V{-7.f+4.7f*q,3.7f+5.8f*q,-3.f-2.f*q}.ry(-1.f+q*.86f),{},1252,.28f-q*.56f,960,480);
  arms(c,{},.028f+q*.45f,.91f,92847,q*1.22f);
  float z=S(.27f,.97f,q);
  P o={960,480};
  orrery(o,731.f-286*z,.066f*t,z,3,63);
  flashcut(395,.34f,.43f);
 }else if(t<416){
  float q=section(405,416);
  constellation(t,.057f,1.3f,.62f);
  haze({870+390*q,551-191*q},Ice*.045f,1170);
  float r=443.f*expf(-4.53f*q),turn=.066f*t;
  for(int j=2;j>=0;j--){
   float sc=r*powf(9.2f,(float)j);
   if(sc<2120.f)orrery({960,480},sc,turn+.7f*j,1.06f*S(2120,981,sc),4,j?221*j:63);
  }
  sun({960,480},Sun*.99f,17.f+33.f*S(.78f,1,q));
  dust(581,.28f,.89f);
 }else{
  float q=section(416,431);
  rainScene(2.f+4.31f*q,.23f+.35f*q,0,true,.31f+.48f*q);
  auditorium(1-.68f*S(.04f,.37f,q),t,1);
  if(q>.33f)auditorium(1-.71f*S(.33f,.62f,q),t+31.57f);
  if(q>.59f)auditorium(1-.59f*S(.59f,.85f,q),t+73.7f,2);
  if(q>.78f)auditorium(1-.51f*S(.78f,.995f,q),t+119.7f);
  flashcut(416,.19f,.43f);
  fade=1-.974f*S(430.41f,431,t);
 }
}
