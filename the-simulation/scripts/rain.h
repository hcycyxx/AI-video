// À six heures douze. A single red umbrella crosses the street.
// Every solid and every reflected solid is projected from the world camera.
inline void umbrella(P p,float r,float lean,bool red,float haze,float br=1){
  if(r<2||p.x+r*1.2f<0||p.x-r*1.2f>W||p.y+r<0||p.y-r>H)return;
  auto c=[&](float x,float y){return p.off(r*(x-y*lean),r*(y+x*lean));};
  V rim=red?V{1.51f,.071f,.013f}:V{.036f,.061f,.077f};
  V lit=red?V{2.92f,.147f,.034f}:V{.079f,.106f,.135f};
  auto ac=[&](V v){return mix(v*br,{.25f,.392f,.443f},haze);};
  auto rimy=[&](float x){return .19f-.21f*x*x;};
  auto height=[&](float x){return -.602f*sqrtf(max(0.f,1-x*x));};
  ell(c(0,0),r*.994f,r*.208f,ac(red?V{.35f,.018f,.009f}:V{.008f,.012f,.019f}));
  int panels=9;
  for(int k=0;k<panels;k++){
   float a=2.f*k/panels-1,b=a+2.f/panels,d=(a+b)*.5f;
   float q=(d*.36f+.5f)*(k%2?.73f:.99f);V s=ac(mix(rim,lit,q));
   if(k==7)s=ac(lit);
   P A=c(a,rimy(a)),B=c(b,rimy(b)),D=c(d,rimy(d)-.035f);
   P O=c(0,-.611f),L=c(.82f*a,-.25f-.146f*(1-a*a)),K=c(.82f*b,-.25f-.146f*(1-b*b));
   tri(O,L,K,s*1.11f);quad(L,K,B,D,s*.96f);tri(L,A,D,s*.98f);
   rod(O,L,max(.7f,r*.005f),s*.64f);rod(L,A,max(.7f,r*.006f),s*.58f);
   rod(A,D,.86f,s*1.42f);rod(D,B,.86f,s*1.39f);
   if(r>30){
    for(int z=0;z<24;z++){
     float x=mix(a,b,R(k*99+z,4)),h=mix(height(x)*.32f,rimy(x)-.14f,R(k*99+z,8));
     point(c(x*.91f,h).x,c(x*.91f,h).y,Ice*(.38f*R(z,7)));
    }
   }
  }
  for(int k=0;k<2;k++){
   int sg=k?1:-1;
   P q=c(sg,0),E=c(sg*.82f,-.25f),F=c(sg*.49f,-.466f),T=c(0,-.61f);
   V ql=ac(lit*(k?.83f:.59f));tri(q,E,c(sg*.92f,-.163f),ql);tri(E,F,c(sg*.73f,-.375f),ql);
   tri(T,E,F,ql);tri(T,F,c(sg*.3f,-.565f),ql);
   line(q,c(sg*.92f,-.163f),Ice*.19f);line(c(sg*.92f,-.163f),E,Ice*.18f);
   line(c(sg*.73f,-.375f),F,Ice*.27f);line(c(sg*.3f,-.565f),T,Ice*.28f);
  }
  rod(c(0,-.673f),c(0,-.6f),max(1.f,r*.019f),dark);
  line(c(.002f,-.666f),c(.002f,-.616f),Ice*.45f);
}
void person(const Cam&C,V ground,float ht,float phase,int seed,bool red=false,float turn=1,bool reflection=false){
 P p=C(ground);if(!p.good())return;float s=C.zoom*ht/p.z;
 if(p.x+s*.52f<0||p.x-s*.52f>W||s<5)return;
 float x=p.x,y=p.y,h=1.f+.009f*cosf(phase*2);
 float fog=(1-expf(-.034f*(p.z-1)))*.65f;
 auto f=[&](V v){return mix(v,{.214f,.38f,.411f},fog);};
 auto pt=[&](float u,float v){return p.off(u*s*turn,-v*s);};
 V ink=f({.006f,.016f,.024f}),jacket=f(mix(V{.01f,.027f,.043f},V{.04f,.073f,.083f},R(seed,19)*.61f)),edge=f({.12f,.164f,.157f}),sole=f({.004f,.009f,.014f}),skin=f({.275f,.167f,.099f});
 if(red){jacket=f({.016f,.046f,.063f});edge=f({.151f,.211f,.188f});}
 float stride=.171f*(red?1:.91f);
 for(int side:{-1,1}){
  float step=sinf(phase)*side,lift=max(0.f,-side*cosf(phase)),dx=stride*step;
  P hip=pt(.019f*side,.49f*h),knee=pt(.02f+.5f*dx+.033f*lift,.267f+.027f*lift),foot=pt(dx,.049f+.07f*lift);
  V cloth=side==1?ink:sole;
  stroke(hip,knee,.115f*s,.067f*s,cloth);disk(knee,.034f*s,cloth);stroke(knee,foot,.067f*s,.039f*s,cloth);
  P toe=foot.off(.076f*s*turn,(.032f+.03f*lift)*s);
  stroke(foot.off(-turn*.011f*s,.008f*s),toe,.062f*s,.029f*s,sole);
  line(foot.off(.02f*s*turn,.012f*s),toe,edge*.46f,.8f);
  line(knee.off(.027f*s*turn,0),foot.off(.013f*s*turn,0),edge*.46f,.81f);
 }
 float loose=.014f*sinf(phase);
 // Coat in four panels, scarf, collar, profile
 P L=pt(-.075f,.82f*h),R0=pt(.081f,.824f*h),L0=pt(-.082f,.62f*h),R1=pt(.091f,.62f*h);
 P L1=pt(-.162f+loose,.301f*h),R2=pt(.113f,.318f*h);
 quad(L,R0,R1,L0,jacket);quad(L0,R1,R2,L1,jacket*.91f);
 tri(L1,pt(-.026f,.69f),pt(-.062f,.307f),ink);
 tri(R2,pt(.061f,.6f),pt(.084f,.315f),edge*.6f);
 stroke(L,L1,.019f*s,.002f*s,ink);line(R1,R2,edge*.53f);
 rod(pt(-.091f,.61f*h),pt(.086f,.612f*h),.013f*s,ink);
 ell(pt(.002f,.765f*h),s*.094f,s*.088f,jacket);
 P head=pt(.026f,.917f*h);
 rod(pt(-.003f,.814f*h),head,.065f*s,ink);
 ell(head,s*.065f,s*.081f,ink);
 ell(pt(.055f,.91f*h),s*.043f,s*.064f,skin);
 tri(pt(.093f,.931f*h),pt(.107f,.903f*h),pt(.092f,.898f*h),skin);
 ell(pt(.011f,.941f*h),s*.074f,s*.06f,ink);
 tri(pt(.05f,.968f*h),pt(.12f,.951f*h),pt(.08f,.93f*h),ink);
 if(red){ell(pt(-.043f,.882f*h),s*.032f,s*.039f,ink);stroke(pt(-.033f,.94f*h),pt(-.023f,.804f*h),.062f*s,.113f*s,ink);}
 line(pt(.093f,.937f*h),pt(.103f,.915f*h),Sun*.16f);
 P el=pt(-.075f+.025f*sinf(phase),.65f*h),hand=pt(.119f,.714f*h);
 stroke(L,el,.082f*s,.071f*s,jacket*.65f);ell(el,.035f*s,.035f*s,jacket*.67f);
 stroke(el,hand,.074f*s,.054f*s,jacket*.85f);
 line(el.off(0,-.031f*s),hand.off(0,-.023f*s),edge*.45f);
 P u=pt(.074f+.008f*sinf(phase),1.018f*h);
 rod(u,pt(.139f,.653f*h),max(.81f,.007f*s),sole);line(u,pt(.139f,.653f*h),Ice*.082f);
 disk(hand,.023f*s,skin);
 umbrella(u,s*(red?.375f:.33f),-.145f*turn+.023f*cosf(phase),red,fog,.86f+.22f*R(seed,8));
}
void streetBlock(const Cam&C,float X,float Z,int sign,int id,bool mirror,bool wire){
 const float d1=Z-C.o.z,d2=Z+11.3f-C.o.z;if(d1<.12f)return;
 float u1=C.cx+(X-C.o.x)*C.zoom/d1,u2=C.cx+(X-C.o.x)*C.zoom/d2;
 float ht=10+R(id,42)*26,ro=1.55f+2*R(id,78);
 V plaster=air(mix(V{.055f,.093f,.107f},V{.158f,.185f,.173f},R(id,67)),d1,.012f);
 V pane=air({.012f,.041f,.064f},d1,.012f);
 V metal=air({.015f,.031f,.046f},d1,.009f);
 for(int side=0;side<2;side++){
  if(side&&((sign<0&&u1<0)||(sign>0&&u1>W)))continue;
  if(!side&&(u1<0&&u2<0||u1>W&&u2>W))continue;
  auto p=[&](float a,float h,float div=0){
   return C({X+sign*(side?a*9.3f:-div),h,Z+(side?-div:a*11.34f)});
  };
  float h=ht;V co=plaster*(side?.91f:.62f);
  quad(p(0,0),p(1,0),p(1,h),p(0,h),co);
  int m=side?5:7, n=int((ht-3.34f)/2.64f);
  for(int i=0;i<m;i++){
   float l=(i+.076f)/m,r=(i+.92f)/m;
   for(int j=0;j<n;j++){
    float q=3.39f+2.64f*j,top=q+2.01f;
    P a=p(l,q),b=p(r,q),c=p(r,top),v=p(l,top);
    if(a.y<=0&&b.y<=0)break;
    if(max(a.x,b.x)<0||min(a.x,b.x)>W)continue;
    float f=R(id+i*7+j*311,12);
    bool lit=f<.22f;
    V window=lit?mix(V{.75f,.411f,.14f},V{1.76f,1.03f,.48f},R(id+331*i+711*j,121)):pane*(.666f+.52f*f);
    quad(a,b,c,v,window);
    if(!mirror&&!wire){
      quad(a,b,p(r,q+.58f),p(l,q+.58f),metal,.71f);
      quad(v,c,p(r,top-.23f),p(l,top-.23f),metal,.74f);
      line(a,v,Ice*.058f);
      rod(p((l+r)/2,q),p((l+r)/2,top),max(.67f,C.zoom*.031f/d1),metal);
      rod(p(l,q+.61f),p(r,q+.61f),max(.61f,C.zoom*.037f/d2),metal);
      if(lit){P z=p((l+r)/2,top-.29f);dot(z,Gold*.085f,C.zoom/d1*1.9f);}
    }
    if(wire){
     line(a,b,Cyan*.72f);line(c,b,Ice*.56f);line(v,a,Cyan*.73f);
    }
   }
   auto gl=p(l,.1f),gr=p(r,.1f);
   quad(gl,gr,p(r,3.03f),p(l,3.03f),metal);
   float lum=R(i+id,16);
   V inside=lum>.51f?V{.92f,.542f,.237f}:pane*1.39f;
   quad(p(l+.004f,.15f),p(r-.004f,.15f),p(r-.004f,2.21f),p(l+.004f,2.21f),inside,.72f);
   if(lum>.51f)dot(p((l+r)/2,1.67f),Sun*.11f,C.zoom*2.3f/d2);
   for(int k=0;k<3;k++){
    float x=mix(l,r,R(i+id,k));float h=.37f+.94f*R(id+i*4+k,7);
    rod(p(x,.13f),p(x,h),C.zoom*.148f/d2,metal,.71f);
   }
  }
  for(int j=0;j<=n;j++){
   float q=3.17f+j*2.64f;
   quad(p(0,q),p(1,q),p(1,q+.112f),p(0,q+.112f),metal);
   if(!mirror)line(p(0,q+.17f),p(1,q+.17f),Ice*.084f);
  }
  quad(p(0,2.69f,.63f),p(1,2.69f,.63f),p(1,2.98f,.63f),p(0,2.98f,.63f),metal*.64f);
  line(p(0,2.65f,.64f),p(1,2.65f,.64f),R(id,42)>.4f?Gold*.82f:Ice*.51f,1.28f);
  if(wire){line(p(0,0),p(0,h),Ice*.52f);line(p(0,h),p(1,h),Cyan*.51f);}
 }
 if(id%3){
  float d=C.zoom/d1;P l=C({X-1.01f*sign,3.49f,Z-.13f});
  if(l.x<-d||l.x>W+d)return;
  box(l.x-.44f*d,l.y-2.39f*d,l.x+.38f*d,l.y,metal);
  box(l.x-.389f*d,l.y-2.34f*d,l.x+.32f*d,l.y-.08f*d,id%5==1?V{.72f,.113f,.054f}:pane);
  for(int j=0;j<3;j++){
   auto k=l.off(-.012f*d,-(.48f+.704f*j)*d);
   line(k.off(-.204f*d,.135f*d),k.off(.176f*d,-.195f*d),Sun*.72f,.021f*d);
   line(k.off(-.076f*d,-.167f*d),k.off(.098f*d,.167f*d),Sun*.78f,.022f*d);
   line(k.off(-.204f*d,-.01f*d),k.off(.20f*d,-.01f*d),Milk*.92f,.026f*d);
  }
  dot(l.off(0,-.99f*d),Gold*.08f,d*1.53f);
 }
}

void bus(const Cam&C,float x,float z,int k,float tm,bool mirror){
 P p=C({x,0,z});float h=C.zoom/p.z;
 if(!p.good()||p.x+1.5f*h<0||p.x-1.5f*h>W)return;
 bool big=k==0;auto P0=[&](float a,float b){return p.off(a*h,-b*h);};
 V ink=air({.004f,.011f,.018f},p.z,.0065f),panel=air(big?V{.24f,.29f,.268f}:V{.027f,.064f,.081f},p.z,.007f);
 for(int s:{-1,1})ell(P0(.81f*s,.22f),.177f*h,.26f*h,ink);
 box(p.x-1.09f*h,p.y-(big?2.8f:1.f)*h,p.x+1.09f*h,p.y-.24f*h,panel);
 quad(P0(-1.09f,.87f),P0(1.09f,.87f),P0(.75f,1.46f),P0(-.75f,1.46f),panel);
 float w=big?1.023f:.966f;
 quad(P0(-w,1.014f),P0(w,1.014f),P0(w*.933f,big?2.65f:1.37f),P0(-w*.918f,big?2.65f:1.37f),ink);
 if(big){
  for(int n=0;n<10;n++){P q=P0(-.73f+.131f*n,2.42f);rod(q,q.off(h*.066f,0),.084f*h,Sun*1.6f);}
  for(int n=0;n<4;n++)ell(P0(-.77f+.42f*n,1.57f+.19f*R(n,1)),.105f*h,.169f*h,panel*.36f);
 }
 box(p.x-h,p.y-.54f*h,p.x+h,p.y-.362f*h,ink);
 rod(P0(-.76f,.771f),P0(.76f,.771f),.09f*h,ink,.86f);
 for(int s:{-1,1}){
  P q=P0(.811f*s,.65f);rod(q.off(-.15f*h,0),q.off(.14f*h,0),.066f*h,Sun*2.51f);
  spark(q,Sun*.99f,.1f*h+1.91f);dot(q,Sun*.22f,.73f*h);dot(q,Sun*.22f,.029f*h,57);
 }
}
void town(const Cam&C,float tm,bool mirror,bool hero,float phase,int mode){
 bool wire=mode==3;
 for(int j=13;j>=0;j--){
  float z=6.62f+j*12.9f;
  for(int sign:{-1,1}){
   float x=sign*(8.76f+1.32f*cosf(j*.99f+sign*.3f));
   streetBlock(C,x,z,sign,3*j+25*sign,mirror,wire);
   V lock=air({.006f,.021f,.037f},z,.011f);
   auto q=[&](float a,float h){return C({sign*a,h,z});};
   float k=C.zoom/(z-C.o.z);
   rod(q(6.03f,0),q(6.03f,5.97f),max(1.f,k*.065f),lock);
   rod(q(6.03f,5.97f),q(4.29f,6.19f),max(1.f,k*.053f),lock);
   rod(q(4.28f,6.19f),q(3.71f,6.19f),max(1.f,k*.168f),lock);
   spark(q(3.91f,6.09f),Sun*.91f,.128f*k+1);dot(q(3.9f,6.08f),Sun*.18f,1.22f*k);
   if(j==0||j==1){
    rod(q(4.7f,.0f),q(4.7f,4.31f),.085f*k,lock);
    auto a=q(4.7f,3.46f);
    box(a.x-.28f*k,a.y-.802f*k,a.x+.28f*k,a.y+.802f*k,lock);
    for(int n=-1;n<=1;n++){auto b=a.off(0,.514f*n*k);ell(b,.209f*k,.209f*k,lock*1.36f);
     if(t>=327&&t<341){if(n==1){disk(b,.165f*k,{.016f,2.67f,.59f});dot(b,{.036f,1.3f,.19f},.76f*k);dot(b,{.012f,.35f,.097f},1.61f*k);}}else if(n==-1){disk(b,.165f*k,{1.62f,.044f,.009f});dot(b,{1.f,.079f,.015f},.68f*k);dot(b,{.223f,.037f,.018f},1.49f*k);}
    }
   }
   if(!mirror&&j<4){P a=q(6.03f,4.87f);for(int l=1;l<=36;l++){
    float f=l/36.f; P b=C({sign*6.03f,4.87f-f*(1.f-f)*1.78f,z+12.9f*f});rod(a,b,.91f,lock,.88f);a=b;
   }}
  }
  if(!mirror&&j%2==0){auto a=C({-6.03f,5.714f,z});for(int l=1;l<=24;l++){
   float f=l/24.f;auto b=C({-6.03f+12.06f*f,5.714f-f*(1-f)*2.61f,z});rod(a,b,.81f,air(dark,z,.016f));a=b;
  }}
  if(j>0)for(int k=-1;k<=1;k+=2)bus(C,(k*.84f+2.23f*k)+sinf(j*.88f),z+((k==-1)?2.7f:.6f)-1.89f*sinf(.48f*tm+j),j==1&&k<0?0:1,tm,mirror);
 }
 for(int i=0;i<28;i++){
  float z=7.7f+(27-i)*.58f;float x= (i%2?1:-1)*(5.42f+1.64f*R(i,2));
  person(C,{x,0,z},1.55f+.32f*R(i,12),tm*5+i,37+i,false,i%2?1:-1,mirror);
 }
 for(int i=0;i<17;i++){
  float z=6.53f-i*.223f;
  float tx=(i%2?1:-1)*(13.f*frac(tm*.067f+.214f*i+.103f*R(i,3))-6.5f);
  person(C,{tx,0,z},1.57f+.25f*R(i,21),tm*5.3f+.846f*i,43+i,false,i%2?1:-1,mirror);
 }
 if(hero)person(C,{mix(-5.62f,5.62f,phase),0,1.02f},1.71f,tm*6.13f+1.83f,83,true,1,mirror);
}
void rainScene(float tm,float q,int mode=0,bool hero=true,float pass=-1,float mult=1.f){
 float w=mix(-1.09f,.41f,q),h=1.14f+.074f*cosf(tm*.65f),z=mix(-5.3f,-3.89f,q),f=1324.f+94.f*q,hor=430+36*q;
 if(mode==1){w=.3f-.4f*q;h=.24f+.27f*q;z=-2.8f+.64f*q;f=1372.f;hor=335.f;}
 if(mode==2){w=-1.16f+1.35f*q;h=1.624f;z=-2.09f;f=1210.f+252*q;hor=693.f;}
 if(mode==3){w=.437f-.67f*q;h=1.41f+q*4.2f;z=-4.3f-6*q;f=1222.f;hor=385.f-116.f*q;}
 if(mode==4){w=.46f;h=1.4f;z=-2.58f-.071f*q;f=1746.f;hor=672.f;}
 if(mode==5){w=.46f;h=1.5f;z=-11.f-2.1f*q;f=1368.f;hor=511.f;}
 if(pass<0)pass=q;
 float cx=970.f+194.f*cosf(tm*.26f);
 auto cam=[&](float eye){return Cam({w,eye,z},{w,eye,31},f,0,cx,hor);};
 Cam C=cam(h),M=cam(-h);
 for(int y=0;y<H;y++){float a=sat(y/hor);V c=mix(V{.023f,.086f,.127f},V{.434f,.592f,.621f},a);
  fill(px.data()+y*W,px.data()+(y+1)*W,c);}
 haze({cx,hor-217},Ice*.48f,826.f);
 for(int j=0;j<2;j++){
  Cam &cc=j?C:M;
  if(j){
   swap(px,scratch);
   for(int y=0;y<=int(hor);y++)fill(px.data()+y*W,px.data()+(y+1)*W,mix(V{.029f,.096f,.155f},V{.57f,.65f,.61f},sat(y/hor)));
   haze({cx,hor-218},Ice*.78f,822.f);
   for(int y=int(hor)+1;y<H;y++){
    float dep=h*f/(y-hor),wy=dep+z;V*row=px.data()+y*W;
    float stripe=(S(.44f,.469f,frac((wy+.43f)*1.5f)))*(1-S(1.72f,1.79f,abs(wy-.41f)));
    float k=1.f+sat((y-hor)/348.f)*1.8f;
    int z0=2*int(hor)-y;
    for(int x=0;x<W;x++){
     float wx=w+(x-cx)*dep/f;
     int J=x+y*W;float a=R(J)*.37f+.63f*tile(x*.14f,y*1.59f),s=tile(x*.025f,y*.339f);
     int o=(int)(rn(J,5)*k*2.8f),u=clamp(x+o,0,W-1),v=clamp(z0+int((a-.5f)*24.f*k),0,H-1);
     V light=scratch[v*W+u];
     float white=stripe*S(6.82f,6.58f,abs(wx));
     white+=.85f*S(.08f,.03f,abs(abs(wx)-4.82f));
     V asphalt=mix(V{.014f,.044f,.057f},V{.193f,.255f,.27f},sat(white))*(.48f+.78f*a);
     float lum=R(J,9);
     row[x]=light*(.19f+.77f*s+.06f*lum)+asphalt;
    }
   }
  }
  town(cc,tm,!j,hero,pass,mode);
 }
 // Headlamp airglow and near-lens defocused pearls.
 dot({cx,hor-50},Sun*.108f,692.f);
 dot({cx+157,hor-87},Ice*.116f,567.f);
 for(int k=0;k<2300*mult;k++){
  float d=R(k,11);float x=2110*frac(R(k,3)+tm*.016f*(d+.5f))-80;
  float y=1240.f*frac(R(k,7)+(.32f+.69f*d)*tm)-77;
  float len=3.2f+29.f*d*d;
  line({x,y},{x-1.74f*d,y+len},Ice*(.057f+.23f*R(k,14)*d),.71f+d*.57f);
 }
 for(int k=0;k<68;k++){
  float x=R(k,8)*2268-134.f,y=frac(R(k,22)+tm*(.016f+.041f*R(k)))*1378-112;
  if(x<320||x>1560){
   float rad=9+71*R(k,9);V a=(k%3?Sun:Ice);
   disk({x,y},rad,a,.018f+.021f*R(k,23));circle({x,y},rad,rad,a*.022f);
  }
 }
}

