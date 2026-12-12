// Landscape painting in motion: five independent planes of eroded jade,
// gilded observatories, the moving surface and its reflection all share one sun.
void Frame::sky(){
 float u=t-30;
 bool along=u>=5.f&&u<10.f, chase=u>=10.f&&u<15.f;
 float v=fmodf(u,5.f)*.2f,glide=S(0,1,v),pan=along?3.31f+v*3.8f:(chase?6.12f+v*.58f:(u>=15?8.1f+v*1.43f:.84f+1.36f*v));
 int horizon=(int)(along?819.f-54*glide:(chase?735.f-99*glide:(u>=15.f?737.f+321*glide:767-102*glide)));
 float sunx=along?1610-322*v:(chase?890+159*glide:(u>=15?1210-247*glide:1398-188*glide));
 float suny=along?285+39*glide:(chase?351-42*glide:(u>=15?301+215*glide:368-139*glide)),sunr=along?179:(chase?103+32*glide:(u>=15?165+330*sq(glide):129));
 float high=S(16.96f,19.81f,u);
 float dark=high*.52f;
 V sunlight{1.33f,1.032f,.705f};
 // Soft moving cumuliform cloud volume sampled at 3-pixel intervals, disk and terrain at full resolution.
 static constexpr int D=3, m=W/D+2,n=H/D+2;vector<V>skyTex(m*n);
 for(int j=0;j<n;j++)for(int i=0;i<m;i++){
 float x=i*D,y=j*D,h=y/horizon,dist=(sunx-x)/785.f;
 float px=x*.0029f+pan*.39f,py=y*.0064f+.12f*sinf(.006f*x+pan*.3f)-u*.017f;
 float l=ns(px,py,551),shape=.54f*l+.21f*ns(2.36f*px,py*1.86f,42)+.136f*ns(4.7f*px,4.8f*py,25)+.074f*ns(10*px,8.3f*py,453)+.04f*ns(18.5f*px,16*py,498);
 float cl=S(.451,.682,shape-.052f*dist*dist);
 V base=mix(V{.043f,.178f,.267f},V{.995f,.673f,.384f},S(-.22f,.9f,h)); 
 float warm=bell(dist*1.57f)*bell((suny-y)/360.f);
 base=mix(base,V{1.25f,.73f,.365f},.71f*warm);
 V clouds=mix(V{.094f,.222f,.245f},V{1.15f,.777f,.43f},S(.15f,.97f,cl+h*.34f));
 base+=clouds*((.24f+.26f*warm)*cl);
 base+=honey*(warm*(.026f+.21f*ns(22*atan2f(y-suny,x-sunx),.22f*u,139)));
 skyTex[j*m+i]=base*(1-dark);
 }
 for(int y=0,k=0;y<=min(H-1,horizon);y++){
 int j=(y/D)*m;float frac=(y%D)/float(D);
 for(int x=0;x<W;x++,k++){
 V* p=skyTex.data()+j+x/D;float f=(x%D)/float(D);img[k]=mix(mix(p[0],p[1],f),mix(p[m],p[m+1],f),frac);
 }}
 halo(sunx,suny,1040,honey*(.41f+.25f*high));halo(sunx,suny,sunr*2.55f,ivory*.49f);
 dot2(sunx,suny,sunr,V{2.02f,1.77f,1.12f},false,.95f);
 // Hairline brass orrery tracks high above the horizon.
 for(int j=0;j<6;j++){
  float rad=sunr*(1.11f+.137f*j)+.009f*sq(sunr/3),a0=.57f*j-.02f*t;
  V last{};
  for(int i=0;i<=690;i++){float a=i*tau/690+a0;
   V now{sunx+rad*cosf(a),suny+rad*sinf(a),0};
   if(i>0&&j%3!=1)seg(last,now,1.21f,ivory*.38f); 
   if(i%69==0&&j%3==1)dot2(now.x,now.y,1.6f,ivory*.82f);
   last=now;}
 }
 for(int i=0;i<392;i++){
  float x=fr(r(i+901)-pan*.02f)*2400-200,y=r(i+444)*674;
  float h=r(i+812)*(3+16*sq(r(i+772)));if(h>1.7f)halo(x,y,130+260*r(i-545),ivory*(.093f*r(i+335)),h/330);
 }
 auto temple=[&](float x,float y,float size,int tiers,V col,int id){
  if(x+78*size<0||x-78*size>W)return;
  float leftW=39*size;
  seg({x,y,0},{x,y+43*size,0},leftW*1.13f,col,false);
  for(int i=0;i<tiers;i++){
   float l=(50-3.64f*i)*size,h=(29-1.64f*i)*size;
   seg({x,y,0},{x,y-h,0},l*.82f,col,false);
   for(int k=-2;k<=2;k++)seg({x+k*.125f*l,y-10*size,0},{x+k*.125f*l,y-h+3*size,0},.098f*l,honey*(.24f+.43f*r(id+i*42+k)));
   for(int k:{1,-1}){
    P prev{{x,y-h,0},col};
    for(int j=1;j<=12;j++){
     float q=j/12.f;
     P p{{x+k*l*q,y-h+.52f*h*(1-sq(q*2-1))+.1f*q*h,0},col};
     tri({{x,y-h*1.36f,0},col},p,prev,false);
     tri({{x,y-.18f*h,0},col},p,prev,false);
     seg(p.q,prev.q,max(.69f,size*1.73f),honey*(.36f+.41f*size));prev=p;
    }
   }
   for(int k=-3;k<=3;k++){
    float xw=x+k*l*.122f;
    seg({xw,y-h*.52f,0},{xw,y-h*.23f,0},1.26f*size,honey*(.46f+.57f*r(227+i*31+k)));
   }
   seg({x-.51f*l,y-h*.13f,0},{x+.51f*l,y-h*.13f,0},.81f*size,ivory*.38f); 
   y-=h*1.19f;
  }
  seg({x,y+17*size,0},{x,y-38*size,0},2.5f*size,col,false);dot2(x,y-38*size,2.1f*size,ivory*.82f);
 };
 // Five parallax ridges; convex faces get a fine golden contour and drifting wisps of mist.
 for(int l=0;l<5;l++){
  float sp=.211f+.128f*l+.108f*l*l,step=.0017f+.00019f*l;
  float xbase=pan*sp*.46f+7*l;
  int seed=76097+237*l;
  V fog=mix(V{.841f,.543f,.352f},V{.042f,.183f,.211f},l*.25f);
  V stone=mix(V{.525f,.463f,.383f},V{.008f,.048f,.072f},S(-.43f,3.94f,l));
  float peaks[W+1];
  for(int x=0;x<=W;x++){
   float pos=x*step+xbase; float h=noise(pos,seed)*.58f+noise(pos*2.77f,seed+111)*.28f+noise(pos*7,seed+73)*.13f+noise(pos*21,seed+27)*.062f;
   h+=noise(pos*57,seed+331)*.032f+noise(pos*143,seed+73)*.017f;
   float valley=chase?.5f+.6f*S(230,790,fabsf(x-960.f)):.7f+.43f*S(193,780,fabsf(sunx-x));
   float height=(56+441*sq(h)+121*S(.54f,.73f,h))*(1+.045f*l)*valley;
   if(l>=3){float split=S(chase?372:578,965,abs(x-901));height*=.25f+.69f*split+.48f*noise(.46f*pos,seed+477);}
   float elev=horizon-(137-l*35)-height*(1-.047f*l);
   peaks[x]=elev;
  }
  for(int x=0;x<W;x++){
   float pos=x*step+xbase;float peak=peaks[x],angle=peaks[min(W,x+7)]-peaks[max(0,x-7)];
   float q=(sunx>x?1.f:-1.f)*angle;
   float detail=noise(pos*31,seed+19)*.50f+noise(pos*83,seed+731)*.34f+noise(pos*225,seed-472)*.16f;
   float light=S(-10,24,q)*(.19f+.55f*detail);
   V face=stone*(.86f+.26f*detail)+V{.21f,.133f,.074f}*(light*(1.1f-.177f*l));
   float d=1/max(46.f,horizon-peak),intens=.11f+.3f*bell((x-sunx)/432.f);
   for(int y=max(0,int(peak));y<=min(horizon,H-1);y++){
    float h=(y-peak)*d;
    float a=h*(1.52f-.54f*h);V col=mix(face,fog*(.825f+.115f*detail),.66f*a);
    col+=ivory*(sq(a)*.052f)+honey*(intens*(1-l*.18f)*(.14f+.73f*h));
    if(h<.006f)col+=honey*(light*.24f);
    img[y*W+x]=col;
   }
  }
  if(l<4)for(int k=0;k<8;k++){
   float x=fr(r(20*k+17*l)-xbase*.152f)*2600-340;
   halo(x,horizon-45*(5-l)+61*r(k*50+l),448+291*r(k+37*l),ivory*(.05f+.104f*(4-l)/4),.096f+.084f*r(k*33+l+4));
  }
  if(l>0&&l<4){
   // Tiny silhouette cities have world coordinates, not screen-space random positions.
   for(int j=-2;j<20;j++){
    float base=j*.71f+.35f*r(j*74+46*l),x=(base-(xbase-7*l)) / step;
    if(x<0||x>=W)continue;
    float y=peaks[int(x)]+12;float sc=(.189f+l*.08f)*(.47f+.75f*r(j+74*l));
    if(r(j+7*l)>.41f)temple(x,y,sc,4+int(3*r(40*j+l)),stone,j);
    for(int k=-5;k<=5;k++){float xx=x+22*k*sc;if(xx<0||xx>=W)continue;
     float yy=peaks[int(xx)],hh=3+36*r(k+j*20);
     seg({xx,yy,0},{xx,yy-hh*sc,0},.8f,stone,false);
    }
   }}
 }
 // The gates read as pieces of the iris from the opening sequence.
 auto ring=[&](float x,float y,float R,float w,float vib,V metal,float power){
  if(R<=0)return;
  for(int layer=0;layer<10;layer++){
   float ra=R*(1+.012f*layer);V prev{};
   int count=int(clamp(ra*1.11f,80.f,1200.f));
   for(int i=0;i<=count;i++){
    float a=i*tau/count+vib*.21f;
    V q{x+ra*cosf(a)*w,y+ra*sinf(a),0};
    float l=.46f+.5f*cosf(2*a+vib);
    if(i&&layer<7)seg(prev,q,1.77f+.013f*R,metal*(.57f+.6f*l),false);
    if(i&&(layer==7||layer==9||layer==0))seg(prev,q,1.41f+.0018f*R,honey*(power*(.28f+.73f*l)));
    prev=q;
   }}
  for(int i=0;i<120;i++){float a=tau*i/120+vib;float h=i%10==0?.94f:.99f;
   V p{x+R*w*cosf(a),y+R*sinf(a),0};seg(p,{x+h*R*w*cosf(a),y+h*R*sinf(a),0},.82f+.0021f*R,ivory*power*.53f);if(i%10==0)dot2(p.x,p.y,.006f*R,ivory*(.82f*power));}
 };
 if(chase){
  float R=128/(1.17f-1.086f*v),cx=930+54*glide,cy=478-73*glide;
  ring(cx,cy,R,.942f+.05f*glide,-.71f*v,ink,1.f);
  for(int dir:{-1,1})temple(cx+dir*R*.99f,cy+.57f*R,R*.0041f,6,ink,dir+40);
 }else if(u<15){
  float q=along?1.33f:1.f,tx=along?1220-1580*v:444-117*v,ty=horizon-180*q;
  float shift=along?441:337;
  ring(tx,ty,shift,along?.67f:.72f,.34f*v,iron*.54f,1.f);
  for(int j=-3;j<=3;j++){float x=tx+j*69*q;int h=4+(3-abs(j));float z=-21.f*abs(j)+18*sinf(j*28.7f);
   temple(x,horizon+z, (j==0?1.29f:.72f)*q,h,ink*.75f,j+32);
  }
 }
 for(int i=0;i<39;i++){
  float x=fr(r(i*45+69)-.056f*pan)*2470-225;
  float y=horizon-73*r(i*25+11),w=147+321*r(i*33+4);
  halo(x,y,w,honey*(.012f+.044f*r(i*33+6)),.037f+.074f*r(i*71+677));
 }
 // Water-limited reflection: displaced vertically and sideways at a bounded sampling distance.
 for(int y=horizon+1;y<H;y++){
  float h=(y-horizon)/float(H-horizon),p=(y-horizon)*.5f/(.24f+1.77f*h);
  float a=noise(23*p+.73f*t,331),b=noise(4*p+.69f*t,671),wave=(a-.5f)*54*h+(b-.5f)*64*h;
  for(int x=0;x<W;x++){
   float dist=fabsf(x-sunx),w=noise(x*.012f+v*8+floorf(p),778);
   int yy=clamp(int(horizon-(y-horizon)*1.46f+wave+w*h*39),0,horizon);
   int xx=clamp(int(x+wave+.08f*(x-960)*h),0,W-1);
   float e=sat(.56f-.26f*h+.18f*b);
   V col=mix(ink*.48f,img[yy*W+xx],e)+honey*(.042f*(a+b+w));
   col+=sunlight*(bell(dist/(98.f+h*198.f))*(.17f+.57f*S(.58f,.97f,.44f*w+.56f*a)));
   img[y*W+x]=col;
  }}
 for(int i=0;i<1200;i++){
 float a=fr(r(i+1671)+.22f*u),x=2100*fr(r(i*8+2541)+.015f*u)-81,y=horizon+(H-horizon)*a*a;
 seg({x,y,0},{x+(5+57*a)*r(i*218),y,0},.42f+1.27f*a,ivory*(.09f+.79f*bell((x-sunx)/187)*r(i+471))*(.42f+.39f*sinf(4*u+i)));
 }
 // Darker birds in a traveling flock establish the scale.
 for(int i=0;i<55;i++){
 float x=fr(r(i+187)*.95f+.021f*u)*2290-130,y=221+196*r(i*412+88)+85*sinf(x*.004f+1.17f*i)+35*sinf(t*1.08f+.35f*i);
 float d=2.31f+12*sq(r(i*21+94)),w=sinf(5*t+4.31f*i),h=w*d*.52f;
 for(int k:{-1,1}){V x0{x,y,0},x1{x+.49f*d*k,y-.12f*d-h*.43f,0},x2{x+.92f*d*k,y+.11f*d-h,0};
 seg(x0,x1,.86f+.057f*d,ink,false,false,.74f);seg(x1,x2,.67f+.031f*d,ink,false,false,.73f);}}
 if(u<5.f){
  cam.set(-1.19f+.67f*glide,.24f+.07f*sinf(5*v),21-8*glide,1310,686+371*v,552-133*glide+32*sinf(t*2.37f),.008f);
  bird(u*4.21f,.66f,1,-.23f+.26f*sinf(4.5f*v),.1f+.05f*sinf(2.1f*t),0,.61f);
  for(int j=790;j<H;j++){float z=S(790,958,j)*S(31.11f,31.72f,t)*S(34.95f,34.31f,t);for(int i=0;i<W;i++)img[j*W+i]*=1-.67f*z;}
  say(5,31.11f,34.95f,960,927,1.086f);
 }else if(along){
  float k=4*v*(1-v);
  cam.set(-.47f+.66f*glide,.14f+.19f*k,7.99f-2.62f*k,1260,720+425*v,509-47*k+51*cosf(t*3.19f),.08f*sinf(5*v));
  bird(u*3.42f,.62f,1,-.17f+.096f*sinf(3.15f*t),.075f+.078f*sinf(3.1f*t),0,.61f);
 }else if(chase){
  cam.set(-1.57f-.27f*cosf(t*2.08f),.24f+.18f*v,11-2.05f*v,1420,931+139*sinf(4.27f*v),521-124*glide+39*cosf(t*2.9f),-.09f*sinf(t*1.1f));
  bird(t*4.25f,.54f,1,-.34f*sinf(8.2f*v),.064f,0,.44f);
 }else{
  float h=S(.14f,1.f,v);cam.set(-.22f-.86f*v,.47f+(1.f-v)*.28f,8+33*h,1372,638+360*glide,564-121*glide+29*sinf(t*3.93f),0);
  bird(t*4.53f,.61f,1,.41f+.16f*sinf(t*1.4f),.31f+.73f*v,0,.49f);
 }
 // Foreground dust, glints, and a gentle white wash traveling across the cut.
 for(int i=0;i<320;i++){
  float h=r(i*17+451),v=fr(r(i*152+832)-(.11f+.48f*h)*u),z=fr(r(i*21+8)-.056f*u+.056f*sinf(t*2+i));
  float x=2140*v-104,y=1190*z-56;dot2(x,y,.49f+1.62f*h,ivory*(.1f+.47f*r(i*676)));
  if(i<24)halo(x,y,14+58*h,honey*.21f);
 }
 if(t<30.87f||t>48.91f){
  float e=1.26f*max(S(30.88f,29.96f,t),S(48.91f,50.10f,t));
  halo(1020,520,2020,ivory*(2.74f*e));if(t>49.3f)halo(961,539,720,ivory*e);
 }
}


void Frame::afterglow(){
 float u=t-50,release=S(.52f,4.37f,u),logo=S(4.57f,5.66f,u);
 starfield(.69f);halo(1160,419,1580,azure*.047f,.37f);halo(889,661,950,honey*.083f,.32f);
 // A pair of vast, counter-rotating arcs at the edge of the lens.
 for(int side:{-1,1})for(int j=0;j<89;j++){
 float s=j/88.f,arc=(1010+.16f*j*j-.47f*sq(j))*(.65f+.35f*release);arc=862+s*318;
 V prev{};
 for(int k=0;k<=252;k++){
 float a=k/252.f*tau+.083f*t+side*.168f*s,phase=2.46f*a+.21f*t;
 float da=1+.43f*(1-release)*sinf(a*3-.85f*t);
 V p{960+(arc*cosf(a)-72*s*side)*da,
 491+(side*(418+166*s)*sinf(a)+133*sinf(.96f*a+t*.29f)+44*sinf(phase+1.44f*s))*da,0};
 float light=(.14f+.87f*power8(cosf(phase+.43f*s)))*(.31f+.58f*r(64*j+262));
 V C=side<0?honey:azure;
 if(k&&k<248){
 float q=S(0,.42f,j/88.f)*S(1,.56f,j/88.f);
 float d=1-S(240,827,abs(p.x-960));
 float f=1-logo*d*(1-S(286,460,abs(p.y-478)));
 seg(prev,p,j%17==0?1.45f:.67f,C*(light*q*(.08f+.73f*(j%17==0))*f));
 }
 prev=p;
 }}
 // Constellation resolves into the actual inked counters of ASTRA.
 auto &g=caption[8];float sc=.936f+.049f*S(4,10,u);
 for(int j=1;j<g.h-1;j+=2)for(int i=1;i<g.w-1;i+=2){
  int k=j*g.w+i;if(g.d[k]<47)continue;
  float ro=r(k*5+51),rr=r(k*23+41),a=r(k+27)*tau;
  float stage=S(.96f+ro*2.02f,4.51f+.97f*rr,u),fade=S(6.03f+rr*.72f,3.95f,u);
  if(fade<.001f) continue;
  float phase=a+3*release+.68f*u;float z= (147+633*r(k*71))*(1+.32f*sinf(phase*3-u*.63f));
  V dest{960+(i-g.w*.5f)*sc,471+(j-g.h*.5f)*sc,0};
  V src{960+z*cosf(phase),468+.61f*z*sinf(phase)+58*sinf(4*phase+2.19f*t+rr*.68f),0};
  V p=mix(src,dest,stage);
  V c=mix(azure,honey,rr);V tail=p+(1-stage)*V{sinf(phase)*12,-cosf(phase)*8,0};
  float v=(.28f+.69f*ro)*fade;
  dot2(p.x,p.y,.52f+.82f*rr,c*v);seg(tail,p,.75f,c*v*.24f);if(ro>.992f)halo(p.x,p.y,19,c*(.22f*v));
 }
 if(u<4.f){
  float flew=S(.09f,3.91f,u);
  cam.set(-1.49f+.17f*flew,.36f+.51f*flew,7.4f+200*flew*flew,1220,960,491-287*flew,.14f*sinf(u));
  bird(4.7f*t,.53f,1,-.18f+.44f*flew,.22f+.38f*flew,0,.42f);
  shine(960,219+269*(1-flew),2*flew*S(3.9f,2.41f,u),ivory,1.85f);}
 float flash=S(.91f,-.12f,u);if(flash>.001f)halo(1020,520,2020,ivory*(2.97f*flash));
 say(6,50.91f,53.91f,960,876,1.1f);
 float bloom=bell((u-5.28f)*3.5f);
 halo(960,452,895,honey*(.18f*bloom),.42f);
 label(8,960,471,mix(ivory,white,.56f)+ivory*(1.3f*bloom),logo,sc);
 label(10,960,258+7*(1-logo),honey*1.29f,S(4.96f,5.87f,u),1.03f);
 label(9,960,656,ivory*1.06f,S(5,6.1f,u),.91f+.056f*logo);
 if(logo>0){float x=960;for(int side:{1,-1}){float z=S(4.75f,6.07f,u);
  V p{x+side*153,256,0},q{x+side*(153+184*z),256,0};
  seg(p,q,.96f,honey*(.66f*logo));dot2(q.x,q.y,2.28f,honey*logo);}}
 if(u>4.5f&&u<6.6f)shine(463+1024*S(4.5f,6.6f,u),485+23*sinf(3*u),bloom,ivory,1.6f);
 label(7,960,861+6*S(7.6f,6.58f,u),ivory*1.21f,S(6.42f,7.65f,u),1.04f);
}
void Frame::cover(){
 t=13.12f;starfield(1.16f);orbit(.5f,1);
 halo(1448,554,894,honey*.34f);
 cam.set(2.68f,.52f,8.1f,1347,1190,510,-.11f);
 bird(2.1f,.62f,1,-.13f,.16f,0,.21f);
 for(int j=0,k=0;j<H;j++)for(int i=0;i<W;i++,k++)img[k]*=.43f+.57f*S(420,964,i);
 label(10,451,302,honey*1.27f,1,1.05f);
 label(12,451,472,ivory*1.38f,1,1);
 label(9,451,624,ivory,1,.865f);
 label(11,451,781,ivory,1,.93f);
 for(int side:{1,-1}){
  seg({451+side*155.f,301,0},{451+side*270.f,301,0},.96f,honey*.86f);dot2(451+side*270.f,301,1.88f,honey);
 }
 shine(746,414,.66f,honey,1.24f);
}

