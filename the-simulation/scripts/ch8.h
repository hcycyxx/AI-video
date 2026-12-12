// Dream and memory. The splice occurs in the film, not in the physical world.
void wing(P p,float size,float phase,V col){
 P a=p.off(-size*.6f,sinf(phase)*size*.28f-.08f*size);
 P b=p.off(size*.62f,sinf(phase)*size*.24f-size*.09f);
 stroke(p,a,.129f*size,1.f,col);stroke(p,b,.103f*size,.4f,col);
 stroke(a,a.off(-size*.33f,cosf(phase)*size*.34f),.087f*size,.4f,col);
 stroke(b,b.off(size*.37f,cosf(phase)*size*.32f),.093f*size,.2f,col);
}
void impossible(float q){
 rainScene(5.f+q*1.13f,q,5,false);
 px.swap(scratch);
 float yaw=.07f*sinf(q*5);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float dx=(x-960.f),dy=(y-540.f);
  float u=(dx*cosf(yaw)+dy*sinf(yaw)),v=dy*cosf(yaw)-dx*sinf(yaw);
  int xx=clamp(int(960+u*.91f+81*q),0,W-1),yy=clamp(int(742-abs(v)*.96f-77*q),0,H-1);
  V h=scratch[xx+yy*W];
  px[x+y*W]=h*(v>0.f?V{.69,.77,.94}:V{.46,.66,.79})+Ice*fall(v*.014f)*.49f;
 }
 for(int j=0;j<24;j++){
   float x=rn(j,87)*401+2130*q-110,y=422+rn(j,19)*146+121*sinf(q*4.88f+j*.41f);
   wing({x,y},21+39*R(j,17),j+t*3.32f,Ink*.33f);
 }
 dust(810,.41f,.55f);
}
void fissure(float q){
 float x[1080];
 for(int j=0;j<H;j++){
  x[j]=953+81*cosf(.011f*j)+42*sinf(.026f*j)+19*sinf(.069f*j)+8*cosf(.134f*j)+2.5f*rn(j,3);
 }
 px.swap(scratch);fill(px.begin(),px.end(),Ink*.22f);
 cityFrame(q*.7f,1.42f);
 for(int y=0;y<H;y++){
   float step=S(-.2f,.55f,q-.38f*y/H);
   float aperture=(.82f+.25f*sin(y*.017f)+.13f*cosf(y*.046f))*45.f*step + 1472*S(.16f,.99f,q);
   float l=x[y]-aperture,r=x[y]+aperture;
   if(l<0&&r>=W)continue;
   int dx=int(31.f*step);
   for(int i=0;i<W;i++){
    if(i<l)px[i+y*W]=scratch[clamp(i+dx,0,W-1)+y*W];
    if(i>r)px[i+y*W]=scratch[clamp(i-dx,0,W-1)+y*W];
   }
   if(step>.02f){
    point(l,y,Ice*(step*4));point(r,y,Sun*(step*4));
    dot({l,(float)y},Ice*(.12f*step),7);dot({r,(float)y},Sun*(.12f*step),7);
    if(y%30==0){dot({l,(float)y},Ice*(.32f*step),80);dot({r,(float)y},Sun*(.32f*step),80);}
   }
 }
}
void act8(){
 if(t<318.f){
  impossible(section(309,318));
  fade=.14f+.86f*S(309,310.29f,t);
  bitshatter(gate(317.11f,317.99f,t,.31f),14,int(t*12));
 }else if(t<331.5f){
  float u=t-318;
  int cycle=int(u/4.5f);
  float q=frac(u/4.5f);
  float w=mix(1.08f,7.4f,q);
  rainScene(w,w/9,0,true);
  text("clock"+to_string(int(q*4.99f)),970,108,1,.71f,Milk*2.78f);
  bitshatter(.42f*gate(.888f,1.f,q,.027f),14,int(t*16));
  if(cycle>0)flashcut(318.f+4.5f*cycle,.13f,.11f);
 }else if(t<341){
  float q=section(331.5f,341);
  // the world stops; the camera can still move
  rainScene(4.169f+.083f*S(0,.23f,q),.43f+.49f*q,0,true,.461f);
  for(int i=0;i<172;i++){
    float a=R(i,4);P p{2178*R(i,7)-109.f-q*a*441,1286*R(i,9)-107+91*q};
    float s=2.f+15*sq(a);
    ell(p,s*.68f,s,Ice*.34f,.36f);
    dot(p.off(s*.18f,s*.38f),Milk*.91f,s*.51f);
    dot(p.off(-s*.19f,-s*.47f),Milk*.43f,s*.33f);
  }
  if(q>.39f)fissure((q-.39f)/.61f);
  flashcut(331.5f,.14f,.16f);flashcut(335.54f,.21f,.181f);
 }else if(t<346.5f){
  float q=section(341,346.5);
  cityFrame(.7f+.3f*q,1.42f);dust(1741,.56f,.69f);
  bitshatter(gate(345.67f,346.47f,t,.31f),26,int(t*13));
 }else{
  float q=section(346.5f,352);
  float w=1.32f+6.6f*q;
  rainScene(w,w/9,0,true);
  text("replay",969,104,1,gate(346.5f,351.55f,t,.41f),Milk*2.4f);
  flashcut(346.5f,.18f,.17f);
  fade=1-.94f*S(350.97f,352,t);
 }
}
