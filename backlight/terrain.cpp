float terrainZ(float x,float z){
 // ground profile embedded into the scans 
 float ax=x+1.25f-sin(z*2.1f)*.37f;
 float f=1.f/(1.f+ax*ax*1.44f)+.21f/(1.f+sq((ax+1.9f)*2.3f));
 float v=.0;
 for(int i=0;i<6;i++){
 float k=(1<<i)*.824f;float a=vn(19+z*.72f*k);
 float b=vn((x+.57)*k-z*.77f*k+22.4f);
 float c=vn(x*1.82f*k+z*.45f*k+26.3f);
 v+=abs(a+b+c-1.65f)*.36f/k;
 }
 float d=sat(1-.47f*abs(x-3.19)) *sat(1-.91f*abs(z));
 float raw=(v+.42f)*f*2.32f+(.14+sat(abs(z)*.49f)*.51f)*v;
 return -1.52f+lerp(raw,.019f,smooth(d));
}
void beacon(Camera&cam,V pos,V c,float s){
 V p=cam(pos);
 float r=fract(.78*s);
 for(int k=0;k<2;k++){
  float h=fract(r+k*.5);
  ellipse(p.x,p.y,9+h*67,9+h*67,0,0,TAU,c*sq(1-h),1.66f,104);}
 flare(p.x,p.y,c,58,.33);star(p.x,p.y,3.4,c*1.7);
}
void terrain(float s){
 bool co=s>=10;if(co)s-=10; 
 float k=s/10;
 float zoom=co?(.8f+1.23*ease(1.8,9.5,s)):(.4f+.6f*ease(0,3.6,s));
 float rot=co?.96-.28*s:(-.96f+.82*ease(0,3.73,s)+.49f*ease(3.65,10,s));
 float dist=co?9.8-4.71*ease(1,10,s):10.1f+.9f*ease(0,3,s);
 V target(co?-.81f-.88f*ease(1,10,s):.0f,co?-.51f:-.12f,.0f);
 V eye(sinf(rot)*dist,co?4.41f-3.46f*ease(0,9.43,s):(1.94f+4.49*ease(3.92,0,s)+.68*sinf(.72*s)),cosf(rot)*dist);
 Camera cam(eye,target,co?1333:1560,.115f*sin(s*.69f+.41));
 space(1768+113*sinf(s*.53),1063,.87,.038,-.18+.04*s,V(.00066,.0018,.0051));
 for(int i=-60;i<=60;i++){
   float k=.5*i;
   V hue=(i%10==0?ICE*.09:ICE*.029); 
   ln(cam({-28,-1.58f,k}),cam({28,-1.58f,k}),hue);
   ln(cam({k,-1.58f,-29}),cam({k,-1.58f,6}),hue);
 }
 // baked data heights, samples over the projection plane
 const int na=417,nb=212;
 static bool once=false;static V pts[nb][na];
 if(!once){
  for(int j=0;j<nb;j++)for(int i=0;i<na;i++){
   float x=(i-na/2)*.042f,z=(j-nb*.59)*.053f;
   pts[j][i]={x,terrainZ(x,z),z};}
  once=true;
 }
 V prev[na],last;
 float sweep=fract(s*.237f)*16-8,move=co?ease(7.4,9.5,s):0;
 for(int j=0;j<nb;j++){
  float fi=j/(float)nb;
  for(int i=0;i<na;i++){
   V pt0=pts[j][i];
   float f=co?1:ease(.0,1.39,s+.35f*pt0.z-.125f*pt0.x);
   f=.17+.83*f;
   float fade=sat(5.f*fi)*sat(4.f*(1-fi))*.89f+.09f;
   float weight=sq(sat(.53f*pt0.y+.84f))*.74f+.15f;
   float qr=pt0.x;
   float em=1.68f*sat(.17f/(.074f+abs(qr-sweep)));
   pt0.y=-1.52f+(pt0.y+1.52f)*f;
   if(co){
    pt0.y+=.65f*cosf(j*.27f+s*3)*ease(3.3,8.2,s);
    float r=cosf(qr*3+s*.3),d=pt0.x*.77f+t;
    pt0=R(move*3.35f+sin(qr+t)*.1f).xz(pt0+V(move*4*r,-move*4*sin(d),move*9));
   }
   V p=cam(pt0);
   V col=(co?mix(AMBER,AQUA,ease(1,5,s)):mix(ICE,AQUA,sat(weight)));
   col=mix(col,co?ICE:WHITE,.34f*sat(em-.24f));
   col*=.19f*fade*f*(.38f+weight*1.38f+em)*((j%10==0)?1.98f:1);
   if(j%2==0 &&i>0&&p.z>.2)ln(p,last,col);
   if(j&&i%5==0&&p.z>.2)ln(p,prev[i],col*.38);
   if(i%2==0&&p.z>.2)pix(p,col*(.49f+sq(weight)*1.8f));
   last=p;prev[i]=p;
  }
 }
 if(!co){
  V station{3.18f,-1.23f,0};V p=cam(station);
  for(int i=0;i<28;i++){
   float x=2.64f+n1(i*19)*1.12,z=(n1(i*29)-.5)*.69;
   float h=-1.51f+.37f*sq(n1(i*13))+.34f/(1+77.f*sq(x-3.18f));
   V a=cam({x,-1.52f,z}),b=cam({x,h,z});
   ln(a,b,AQUA*.37f,2);star(b.x,b.y,1.25,AQUA*1.72);
  }
  for(float r:{.48f,.58f,.87f}){
   V last;
   for(int i=0;i<=90;i++){
     float a=TAU*i/90;V u=cam({station.x+cosf(a)*r,-1.47f,sinf(a)*r});
     if(i)ln(u,last,AQUA*.48f);last=u;
   }
  }
  beacon(cam,station,AQUA,s);
  float which=ease(4.89,5.69,s);
  V start(-7.8,1.26f+which*1.61f,0),stop(-1.89f,.63,0),over(6.59,2.64,0),bounce(2.258f,2.71f,0);
  float newlink=ease(7.77,8.82,s);V aim=mix(stop,mix(over,bounce,newlink),which);
  float ph=ease(2.36,3.58,s);
  V j=mix(start,aim,ph);
  if(ph>.001){
   V a=cam(start),b=cam(j);V co=mix(GOLD,CORAL,span(3.52,3.91,4.8,5.68));
   ray(a,b,co*.88f,2.36);
   if(s>=3.55&&s<=5.3)beacon(cam,j,CORAL,s);
   if(s>7.95){
     V q=mix(j,station,ease(8.28,9.15,s));ray(b,cam(q),GOLD*.91f,2.76);
     beacon(cam,j,GOLD,s);
   } 
   star(b.x,b.y,5.78f,co*1.42);
  }
 }
 if(co)hyper(.14f*s,move,move*1.06,ICE,11600);
 drift(s,1501,.19,AQUA,.833);
 luminosity=1.34f*(1-.62f*ease(co?9.14:9.76,co?9.49:10,s));bloom=.62;
}
