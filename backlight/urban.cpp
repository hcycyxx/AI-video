float n1(int x){return (hash32(x)>>8)*(1.f/16777216);}
float vn(float x){int k=floorf(x);return lerp(n1(k),n1(k+1),smooth(x-k));}
float mountain(float x){
 float v=0,k=.49;
 for(int i=0;i<9;i++){
 v+=k*abs(vn(x)-.56f);k*=.59f;x=x*2.104f+4.431f;}
 return v;}
struct City{
 float xcam,zcam,water,horizon,sunx,suny,hot,base,s,time,illum;
 V haze,sky0;
 void skyline(float x,float y,float width,float height,float depth,int style,int kind,bool landmark=false){
  float w=width,h=height,le=x-w*.5f,ri=x+w*.5f;float bottom=y+h;
  if(le>W+10||ri<-10)return;
  V baseV=V(.0016,.0041,.0101)*(1.+style*.056f)*(.30f+.95f*depth);
  V atmosphere=haze*(sq(sq(depth))*.57+.011*depth);
  float towards=sunx>x?1:-1;
  float heat=hot*sat(1-abs(x-sunx)/1190)*(.51f+.49f*depth);
  V c0=baseV+atmosphere+AMBER*(heat*.035f);
  V lightbase=mix(V(.043,.115,.2),V(.83,.34,.044),hot)*(.14f+.1f*depth);
  V shade=c0*.45+atmosphere*.55f;
  float wedge=kind==0?.022f:(kind==1?.24f:(kind==2?.08f:.11f));
  float split=.48f*(.7+.0051*style);
  float hstep=(landmark?.23f:.13f),drive=(style%2==0?.22f:.085f);
  int yb=min((int)ceilf(bottom),(int)water+1),yt=max(0,int(y));
  V col=(style%10<3?AMBER:(style%10==7?TEAL:ICE));
  float x0=le+w*split;
  for(int j=yt;j<yb;j++){
   float f=(j-y)/h;
   if(f<0)continue;
   float cap=kind==3?sat((hstep-f)/hstep)*.83f:(kind==1?sat((.17f-f)/.17f)*.48f:0);
   float delta=w*(wedge*sat(1-f)+cap*.36f);
   float l=le+delta,r=ri-delta; 
   if(r<0||l>W)continue;
   float row=fmodf(f*(4+int(h*.067f)),1.f);
   V* p=frame+j*W;
   float led=(row<.08f||row>.95f)?1.f:0.f;
   float v=smooth((f-.69f)/.31f);
   V cc=c0+lightbase*(.052+.076f*cosf(13*f+style)+.049*led+.082*sq(f));
   V warm=GOLD*(heat*sat(1-(j-suny)/520));
   V left=cc+(towards<0?warm*.061f:V());
   V right=shade+(towards>0?warm*.048f:V());
   int ia=max(0,(int)ceilf(l)),ib=min(W,(int)floorf(r));
   int ic=int(max(l,min(x0,r)));
   if(ia>=ib)continue;
   int k=clamp(ic,ia,ib);
   fill(p+ia,p+k,left);
   fill(p+k,p+ib,right);
   if(ia>0)p[ia-1]=mix(p[ia-1],left,ia-l);
   if(ib<W-1)p[ib]=mix(p[ib],right,r-ib);
   if(w>20){
    float tt=towards>0?r:l;
    pt(tt,j,warm*(.76f*(1-v))+col*(.025f*(1-hot)));
    for(int k=1;k<6;k++){float xx=le+w*(k/6.f);
     if(xx>l&&xx<r)pt(xx,j,mix(ICE,AMBER,hot)*(.008+.008f*led));}
   }
  }
  state=10763+style*37199;
  float pitch=max(2.60f,w*.056f);
  int rows=landmark?81:max(7,int(6+23*(1-depth))+style%9),cols=landmark?14:7+style%3;
  V lit=mix(ICE,GOLD,style*.001f);
  for(int j=1;j<rows;j++){
   float cy=y+j*(h/rows),v=(cy-y)/h;
   if(cy<1||cy>water-1)continue;
   float u=wedge*(1-v);
   if(v<.18f&&kind>0)u+=kind==3?.27*sat(1-v/.18):.17*sat(1-v/.18);
   state=hash32(style*1933+j*53);
   float lng=uni(.16,.8);
   float rowm=uni(.08,.68)*depth;
   V cool=style%5==2?GOLD:mix(col,WHITE,rnd()*.24f);
   if(j%21==3&&w>25&&v>.19)line(le+1+w*u,cy,ri-1-w*u,cy,cool*(rowm*.45f));
   for(int k=1;k<cols;k++){
    if(rnd()>lng)continue;
    float ix=(float)k/cols;
    if(ix<=u||ix>1-u)continue;
    V co=(rnd()>.86?GOLD:cool)*(.042f+rowm*sq(rnd())*(1.26+.43f*depth))*(1-hot*.23);
    float xx=le+ix*w;
    if(pitch>4.5f)line(xx,cy,xx+.4f*pitch,cy,co,1.27f);else pt(xx,cy,co);
   }
  }
  if(w>16){
   line(x,y+1,x,bottom-2,col*(.018f+drive));
   if(kind==1||style%3==1){
    float ah=h*(landmark?.21f:.097f);
    line(x,y+2,x,y-ah,shade+lightbase*.27,landmark?3:1);
    line(x,y+ah*.09,x,y-ah*.47,lightbase*.89,landmark?4.5f:1);
    float blink=.21f+.76f*(1-ease(0,.18f,fract(time*.84+style*.06)));
    star(x,y-ah,landmark?3.2:1.5,CORAL*(.17f+blink*.78f));
   }
   if(kind==2||kind==3){
    float l=le+w*.158f,r=ri-w*.158f;
    line(l,y+h*.18,r,y+h*.18,col*.58f,1.4);
    if(style%3){line(r-1,y+h*.18,r-1,y+h*.64,col*.31f,1.5);}
   }
   if(landmark){
    for(int ii=0;ii<19;ii++){
     float br=0.012f+.25f*n1(ii+style),dx=(.05f+.90f*(ii/18.f))*w;
     float top=y+h*(.20+.44*n1(ii*7+style));
     float tail=top+h*.22;
     line(le+dx,top,le+dx,tail,mix(ICE,GOLD,hot)*br*.32f,1.5f);
     star(le+dx,top+fract(n1(ii)+.112f*time)*(tail-top),1.17f,mix(ICE,GOLD,.68f)*.81);
    }
   
    float a=y+h*.248,b=y+h*.46;
    for(int i=0;i<4;i++){
     float X=le+w*(i+1)/5;
     line(X,b,X,y+h*.82,ICE*.076f,1.6);}
    for(int lang:{-1,1}){
     float l=x+lang*w*.28;
     line(l,a,l,y+h*.738,col*.4,1.8);
     line(l,a,l-lang*w*.25,y+7,col*.53,1.08);
     star(l,a,1.9f,AMBER*1.14);
    }
    for(int i=0;i<4;i++){
     float rr=w*(.91f-.04f*i);
     ellipse(x,a+i*h*.01,rr,rr*.108,-.109,0,TAU,i?V(.004,.009,.018):col*.66,2.45f,90);
     ellipse(x,b+i*h*.01,rr*.79,rr*.0675,-.109,0,TAU,i?V(.004,.009,.018):col*.26,1.85f,90);
    }
    for(int i=0;i<11;i++){
     float ph=i*TAU/11+t*.36;
     star(x+cosf(ph)*w*.91f,a+.1*w*(sinf(ph)-cosf(ph)),1.41,AMBER*.72);}
   }
  }
 }
 void hover(float u,float v,float radius,float angle,int dir,float phase){
  float dx=radius*dir,dy=radius*.17;
  for(int j=0;j<3;j++){
   float yo=v-j*dy*.53f;
   line(u+dx*.94,yo+1,u-dx*(.82-j*.32f),yo+3,V(.002,.003,.006),5.21);
   line(u+dx*.6,yo-1,u-dx*.36f,yo+1,ICE*.036f,1.56);
  }
  line(u-dx*.72,v-1,u-dx*1.17,v-dy*.42,AMBER*1.31);
  star(u+dx*.93,v,4.4f,ICE*3);
  blob(u-dx*.89,v,radius*.47,radius*.036f,AQUA*.38);
  line(u-dx*.69,v,u-dx*2.9,v-2,ICE*.34f);
  line(u-dx*.72,v+2,u-dx*3.45,v+1,AMBER*.13f);
 }
 void draw(){
  float dawn=hot;
  haze=mix(V(.028,.107,.184),V(.77,.26,.055),dawn);
  space(1820+xcam*.31f,1020+3.93f*s,1.12f-.021*s,.12,-.23f+.006*s,V(.0018,.007,.021));
  float px=339-xcam*.115f,py=255+.65f*s;
  planet(px,py,185+zcam*12,.9,-.3,-1.02,-.35+.008*s,.86,false);
  float radius=169.f+zcam*52;
  for(int y=0;y<water;y++){
   V*p=frame+y*W;
   float yy=sq((y-suny)/radius),dy=(horizon-y)/H;
   for(int x=0;x<W;x++){
    float xx=(x-sunx)/radius;
    float rad=xx*xx+yy;
    float ae=1/(1+.51f*rad);
    float m=1/(1+34*dy*dy);
    float high=sat(dy*1.42);
    float atmo=ae*dawn;
    V blue=V(.037,.19,.41)*m;
    V air=mix(blue,V(.412,.116,.027)*m,dawn);
    V far=V(.118,.052,.116)*(high*hot);
    V glow=AMBER*(.81*dawn*ae+dawn*m*.124)+GOLD*(.44*sq(atmo));
    V sm=V(1,.73,.28)*(13.f*ease(1.009,.993,rad))*dawn;
    float clx=x*.94f+960.f-19*s;float cly=y*1.24f+x*.171f+161+.0511f*s;
    V tr=tx(earth,clx,cly);
    float cloud=sat((tr.x-.53f)*2.3f)*sat(.19+2*dy);
    p[x]=p[x]*(1-.57*dawn)+air+far+glow+sm;
    p[x]=mix(p[x],mix(ICE*.046f,GOLD*.229f,dawn),cloud*.38f);
   }
  }
  state=19333;
  // towers and sky traffic at different virtual depths
  for(int layer=0;layer<5;layer++){
   float f=(float)layer/4;
   float push=(.92f+f*.3f)/(1.04f-.39f*zcam*f);
   for(int x=0;x<W;x++){
    float j=(x-960)/push+xcam*(.12f+.15f*layer);
    float b=mountain(j*.005f+layer*81+100);
    float raw=horizon+(75*f-25)-(50+136*min(1.f,(float)sq(j*.0018f)))*b*2.12*(1-.25*f)+sin(j*.005+f*6.4)*37;
    V hue=mix(V(.014,.048,.088),V(.324,.093,.045),dawn)*(1-.79f*f);
    float elem=sat(1-abs(x-sunx)*.00114); 
    float m=mountain(j*.008f+layer*32+9);
    V shade=hue+mix(ICE,AMBER,dawn)*((1-f)*(.022f+.29*dawn*elem))*.67f;
    for(int y=max(0,int(raw));y<water;y++){
     float h=(y-raw)*.009f;
     frame[y*W+x]=shade*(.87+.15*m+.32f*sat(h));
    }
   }
  }
  for(int k=0;k<7;k++){
   float f=k/6.f,depth=1-.81*f;
   float push=(.8f+.58f*f)/(1.04-.41f*zcam*f);
   float channel=1.f+.06f*k;
   int step=int(12+5*k);
   for(int i=-129;i<=129;i++){
    state=hash32(3001+5467*k+i);
    float x0=i*step+uni(-.47f,.47f)*step;
    float x=960+push*(x0-xcam*(.15f+f*.74f)); 
    if(x<-200||x>2120)continue;
    float w=push*uni(6+4*k,23+9*k),h=(uni(.2,.93)*(.51+f))*85*push*(.58f+smooth(abs(x0)*.0039f));
    int style=abs(k*1203+i*61)%127;
    if(rnd()>.75)h*=1.38;
    if(abs(x0)<119)h*=.49f;
    if(f>.35&&abs(x0)<161+96*f)continue;
    if(k>4&&rnd()>.45f)continue;
    float base=water-(1-f)*64;
    skyline(x,base-h,w,h,depth,style,style%4);
   }
   if(k==3||k==5){
    float a0=833-(k-3)*39-zcam*21;
    for(int j=0;j<2;j++){
     float base=water-25-42*j;
     float arc=13+36*j;
     for(int x=0;x<W;x++){
      float y=base-arc*sq((x-a0+.03f*xcam)/1140);
      for(int i=0;i<7;i++)frame[(int(y)+i)*W+x]=V(.002,.006,.013)*(1.f+depth*.67f);
      pt(x,y,ICE*.11f);pt(x,y+6,AMBER*.079f);
      if((x+int(xcam))%114<5)rect(x,int(y)+7,3,int(water-y-6),DARK);
     }
     for(int i=0;i<69;i++){
      float x=2100*fract(n1(437*i+k)+(j?.13f:-.11f)*time)-94,y=base-arc*sq((x-a0+.03f*xcam)/1140);
      float r=n1(437*i+6);
      line(x,y-2,x+r*9,y-2,(j?GOLD:AQUA)*(.27f+.51*r));}
    }
   }
  }
  for(int i=0;i<6;i++){
   float xx[]={-665,-359,-287,285,431,698},width[]={108,48,85,125,50,165},height[]={430,274,454,364,310,623};
   float f=(i==2||i==3?.93f:1.2f);
   float scale=(i==2||i==3?.96f:1.16f)/(1-zcam*.41f);
   float x=960+(xx[i]-xcam*f)*scale;
   skyline(x,water-height[i]*scale,width[i]*scale,height[i]*scale,.177,14+i*7,i==2?3:1,i==2||i==3||i==0);
  }
  for(int i=0;i<250;i++){
   float x=1920*fract(i*.671418f+xcam*.00081f);
   int h=4+int(65*sq(n1(i*3+107)));
   skyline(x,water-h,13+n1(i)*21,h,.113f,i%66,1);
  }
  state=193;
  for(int i=0;i<110;i++){
   float x=2120*fract(rnd()+uni(-.15f,.15f)*s)-100,y=uni(230,water-80);
   float h=uni(1.7,22);
   float r=rnd();V c=(r>.37?ICE:AMBER)*(.17f+.37f*sq(r));
   line(x-h,y+h*.056,x,y,c*.52);pt(x,y,c*2.6f);
  }
  float left=fract(.74f+s*.145f);
  hover(left*2510-340,420+76*cosf(4*left),33,.04,1,s);
  if(t>91){
    float u=s-11, center=2400-474*u; 
    for(int i=0;i<5;i++)
     hover(center+abs(i-2)*142,333+(i-2)*68.8+82*cosf(.51*u),38+i*6,.08,-1,s);
  }
  // bay reflection with wind ripples
  for(int y=water;y<H;y++){
   float dst=y-water;
   for(int x=0;x<W;x++){
    float g=(x+124*t)*.041f+dst*.255;
    float j=n1((y<<7)+31);
    float u=sin(g)*.39f+sin(3*g+x*.035f+t*2.4)*.18f+(j-.5f);
    float rip=u*(.021f*dst+1.7);
    float yy=water-1-(dst*1.34f+rip*2.5f);
    float xx=x+rip*5;
    int a=clamp(int(xx),0,W-2),b=clamp(int(yy),0,(int)water-2);
    V c=mix(frame[b*W+a],frame[b*W+a+1],sat(xx-a));
    float spec=1.f/(1.f+sq((x-sunx+31*u)/(111+dst*.47f)));
    frame[y*W+x]=c*(.21+.21*j)+DARK+mix(ICE,AMBER,hot)*.1f*(.163f+.67*dawn*spec)*(.5f+.37f*u)+GOLD*(spec*hot*sq(sq(sat(.47f+u)))*.24f);
   }
  }
  if(t>94){for(int y=866;y<H;y++){
   float u=ease(863,1010,y)*ease(95,99,t);
   for(int x=0;x<W;x++)frame[y*W+x]*=(1-.86f*u);}}
  // forward deck, parallax. Steel spars sweep past the lens. 
  float sw=(s<10?s:23-s);
  for(int dir:{-1,1}){
    float bank=1.22+(.76f-zcam)*.52f;
    float mid=960+dir*1094*bank-2.14f*xcam;
    float y=water+147;
    skyline(mid,y-847,215,847,.018f,24,2);
  }
  if(hot>.012){
   float k=ease(603,524,suny);
   flare(sunx,suny,GOLD,364,hot*(.37f*k));
   blob(sunx,suny,810,240,AMBER*(.065f*k));
  }
  drift(s,885,.23,mix(ICE,GOLD,dawn),1.07f,.12);
 }
};
void urban(float s,bool final){
 City ci{};
 float dawn=final?ease(2.5,9.37,s):0;
 ci.xcam=final?(-158+16.22*s):(-63+17.91*s);
 ci.zcam=final?.22+.0023*s+.58*ease(9,20.5,s):.02+.092f*s;
 ci.water=791;ci.horizon=661;ci.sunx=964-(ci.xcam*.52);
 ci.suny=final?984-538*ease(.2,12.8,s)-66*ease(12,20.5,s):1144;
 ci.hot=dawn;ci.time=t;ci.s=s;
 ci.draw();
 if(!final){float a=ease(.36,0,s);if(a>0)for(auto&c:frame)c+=V(1,1.31,1.5)*a;}
 luminosity=(final?(.73f+.17f*dawn):1.03f);
 bloom=final?.26f:.49f;
}
