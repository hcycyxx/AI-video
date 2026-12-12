// Matter → lattice → orbital → dimension. No object in this chapter represents an observed spacetime pixel.
void constellation(float t0,float v,float lightmag=1.f,float dots=0.45f){
 fill(px.begin(),px.end(),V{.0011f,.0035f,.0093f});
 haze({438+440*cosf(t0*.048f),362+212*sinf(.043f*t0)},V{.022,.055,.103}*(lightmag*dots),850.f);
 for(int i=0;i<int(7800*lightmag);i++){
  float z=frac(R(i,4)-t0*v*.053f);
  if(z<.078f)continue;
  float x=(rn(i,11)*1050.f+.082f*cosf(t0*.119f+i*.11f)*100)/z,y=(rn(i,8)*600.f+3*sinf(t0*.2f+i))/z;
  P p{960+x,536+y};if(x<-970||x>976||y<-562||y>557)continue;
  float a=R(i,71),k=(.021f+2.f*sq(sq(a*a)))*(.91f+.13f*sinf(i+t0))*(.7f+.24f/z)*gate(.05f,1.f,z,.09f);
  V color=mix(Ice,Sun,R(i,91))*k;
  if(a>.983f)spark(p,color*.5f,2.1f);
  else if(a>.79f)dot(p,color,2.3f);
  else point(p.x,p.y,color);
 }
}
void mineral(float q){
 float mag=1.f+.48f*q+powf(q,5)*6.f;
 P p={991-142*q,498+46.f*sinf(5*q)};
 float a=-.12f+q*.35f;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float u=(x-p.x)/(492.f*mag),v=(y-p.y)/(340.f*mag);
  float X=u*cosf(a)+v*sinf(a),Y=-u*sinf(a)+v*cosf(a);
  float h=tile(513+X*248,632+Y*318),g=tile(428+X*542,510+Y*538);
  float r=sq(X)+sq(Y)+.7f*(h-.5f)+.14f*(g-.5f)+.06f*sinf(12*X+4*h-7*Y);
  if(r>=1.35f)continue;
  float z=sqrtf(max(.001f,1.f-r));
  float tx=513+X*248+z*12,ty=632+Y*318+z*11;
  float k=tile(tx,ty),dx=tile(tx+2.f,ty)-k,dy=tile(tx,ty+2.f)-k;
  float s=-.59f*X-.46f*Y+.23f*z+dx*2+dy*3;
  float rim=fall((r-.93f)*16);
  V color=mix(V{.024,.021,.02},V{.31,.41,.43},k*k);
  float vein=fall((tile(tx*.47f,ty*.71f)-.533f)*130);
  color=color*(.041f+2.7f*sat(s))*(.28f+g);
  color+=Sun*sq(sat(s))*sq(sat((g-.21f)*2))*rim;
  color+=Ice*(.45f*rim*sat(-Y+.38f)+.91f*sq(sq(sat(1.6f*s)))*sq(g));
  color+=Gold*((.016f+sq(sat(s)))*vein*(1+S(.48f,.93f,q)));
  px[x+y*W]+=color*S(1.f,.98f,r)+Ice*.024f*rim;
 }
 dust(1900,.58f,.44f);
}
void crystal(float q,float alpha){
 float e=S(.03f,.88f,q);
 Cam C(V{.7f+.51f*cosf(q*7),1.14f-.72f*q,-12.f+11.58f*e}.ry(-.5f*(1-q)),{.12f,.15f,.1f},1230.f+360.f*q,.31f-.84f*q);
 for(int j=-9;j<=9;j++)for(int i=12;i>=-9;i--)for(int k=-7;k<=7;k++){
  V g={j*1.36f,k*1.36f,i*1.36f};
  float d=.038f*sinf(4.f*t+i*15+k*21+j*7);
  V p=(g+V{.042f*sinf(t+2*k+j),d,d*.5f});
  P h=C(p);if(!h.good()||h.x<-450||h.x>2370||h.y<-320||h.y>1400||h.z<.34f)continue;
  float f=0.08f+fall((h.z-(-C.o.z+1))*.54f),lim=gate(.34f,24.f,h.z,1.54f);
  V col=((i+j+k)&1?Gold:Ice)*alpha*f*lim;
  for(int axis=0;axis<3;axis++){
   V r=p;if(axis==0)r.x+=1.36f;else if(axis==1)r.y+=1.36f;else r.z+=1.36f;
   line(h,C(r),(Ice*.34f+Gold*.09f)*alpha*f*lim,clamp(14.f/h.z,1.f,3.7f));
  }
  float scale=min(148.f,160.f/h.z);
  dot(h,col*.17f,scale*3.45f);
  if(f>.24f)disk(h,scale*.57f,Ink*.75f,alpha*lim*.95f);
  dot(h.off(-.27f*scale,-.25f*scale),col*2.33f,scale*.65f);
  if(scale>7)circle(h,.57f*scale,.57f*scale,col*.68f,-3.12f,.46f,1.7f);
 }
}
void atom(float q){
 constellation(t,.42f,.43f,.33f);
 Cam C(V{0,1.f,-12.f+7.f*q+3.f*sinf(2*PI*q)}.ry(1.4f*q),{},1304.f,q*.89f-.25f);
 for(int i=0;i<79500;i++){
  float h=rn(i,4),a=TAU*R(i,14)+t*.13f;
  float scale=(.73f+2.66f*(R(i,94)+R(i,17))*.5f);
  float b=sqrtf(1-h*h);
  V p={cosf(a)*b,h,sinf(a)*b};p=p*(scale*(.44f+1.16f*abs(p.y)));
  if(i%4==0)p=p.rz(PI*.5f);
  p=p.rz(t*.123f).rx(.31f);
  P f=C(p);
  float opacity=.25f+.63f*R(i,157);
  V c=(i%4==0?Lilac:Ice)*opacity;
  if(i%68==0)spark(f,c*.71f,2.f);
  else dot(f,c*(.61f+.71f*R(i,7)),i%12==0?3.3f:1);
 }
 for(int i=0;i<203;i++){
  float a=TAU*R(i,3)+t*.38f,h=rn(i,71),b=sqrtf(1-h*h);
  V p=V{b*cosf(a),h,b*sinf(a)}*(.244f*R(i,33));
  P f=C(p);
  dot(f,(i%2?Gold:Milk)*.63f,43.f/max(f.z,.3f));
 }
 sun(C({}),Sun*.91f,88+19*cosf(t*2));dust(370,.22f,.35f);
}
void matrix(float q){
 float glide=1.f+18*q+12*sm(q);
 Cam C({0,4.5f-4*q,-9+glide},{1.1f-.8f*q,0,3+glide},1352,1.17f*q-.34f);
 for(int y=0;y<2;y++){
 for(int i=-30;i<31;i++){
   P last{};
   for(int j=-10;j<68;j++){
     float x=i*.71f,z=(j+floorf(glide/.71f))*.71f;
     float d=sqrtf(sq(x-1)+sq(z-glide-6.f));
     float v=-2.3f*fall(d*.6f)+.12f*cosf(d*3-t*4);
     V p{x,v+y*7.f,z};
     P h=C(p);if(!h.good())continue;
     float k=fall(.057f*h.z)*gate(.81f,46.f,h.z,3)*(y?.44f:1);
     V c=mix(Cyan,Gold,S(4,.7,d))*k;
     if((i+j)%11==0)spark(h,c*1.3f,2.43f);else dot(h,c*.81f,2.3f);
     if(j>-10&&last.good())line(last,h,c*.56f);
     last=h;
     line(h,C(p+V{.71f,.02f*cosf(t+i),0}),c*.55f);
   }
 }}
 dust(1800,1,.64f);
}
void act1(){
 if(t<58){
  float q=section(40,50);
  if(t<50.f){mineral(q);grade(1.f-S(47.94f,50,t));}
  crystal(section(47.5f,58),S(47.63f,50,t));
  fade=.07f+.93f*S(40,41.24f,t);
  flashcut(50,.24f,.17f);
  flashcut(58,.21f,.29f);
 }else if(t<69){
  atom(section(58,69));
  flashcut(58,.21f,.29f);flashcut(69,.22f,.5f);
 }else{
  matrix(section(69,82));flashcut(69,.22f,.5f);
  float b=gate(69.41f,76.6f,t,.69f);
  text("plname",958,321,1,b,Gold*2);
  text("plnum",958,437,1,b,Milk*4);
  bitshatter(gate(80,81.2f,t,.44f)*.62f,9,int(t*12));
  fade=1-.84f*S(81,82,t);
 }
}
