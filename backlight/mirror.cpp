struct Vertex {V xyz;V col;};
void triangle(Vertex a,Vertex b,Vertex c){
 V v=b.xyz-a.xyz,u=c.xyz-a.xyz;
 float det=v.x*u.y-v.y*u.x;
 if(abs(det)<.13 || min({a.xyz.z,b.xyz.z,c.xyz.z})<=.08)return;
 float r=1.f/det;
 int x0=max(0,int(min({a.xyz.x,b.xyz.x,c.xyz.x}))),x1=min(W-1,int(ceilf(max({a.xyz.x,b.xyz.x,c.xyz.x}))));
 int y0=max(0,int(min({a.xyz.y,b.xyz.y,c.xyz.y}))),y1=min(H-1,int(ceilf(max({a.xyz.y,b.xyz.y,c.xyz.y}))));
 if(y0>y1||x0>x1)return;
 V ac=c.col-a.col,ab=b.col-a.col;
 for(int y=y0;y<=y1;y++){
  float py=y-a.xyz.y,px=x0-a.xyz.x;
  float e=r*(u.y*px-u.x*py),f=r*(v.x*py-v.y*px);
  for(int x=x0;x<=x1;x++,e+=r*u.y,f-=r*v.y){
   if(e<-.001f||f<-.001f||e+f>1.001f)continue;
   int ix=y*W+x;float z=a.xyz.z+e*v.z+f*u.z;
   if(z<dep[ix]){dep[ix]=z;frame[ix]=a.col+ac*f+ab*e;}
  }
 }
}
void tri(V a,V b,V c,V co){triangle({a,co},{b,co},{c,co});}
void quad(V a,V b,V c,V d,V co){tri(a,b,c,co);tri(a,c,d,co);}
struct MirrorArray{
 float radius,time,tilt,angle,pitch,az,hot,open,shine,close,seq,skyLight,focused;
 Camera cam;
 R xy{0},xz{0},yz{0};bool hotSky=false;
 V toWorld(V p)const{return yz.yz(xz.xz(xy.xy(p)));}
 V xyproj(V p){return cam(toWorld(p));}
 V copper=V(.278f,.112f,.028f);
 void truss(float a,float z,float rad,float size,V color){
  V p{cosf(a),sinf(a),z};
  V ang(-sinf(a),cosf(a),0);
  V A=xyproj(p*rad),B=xyproj(p*(rad+size)),C=xyproj((p+ang*.045f)*(rad+size)),D=xyproj((p+ang*.045f)*rad);
  quad(A,B,C,D,color);ln(A,B,ICE*.09f);ln(C,D,AMBER*.07f);
 }
 void chassis(bool face){
  float z=face?.08f:-.29f;
  int n=282;
  for(int k=0;k<(face?2:3);k++){
   float b=face?(k?.68f:4.51f):(k==0?4.36f:(k==1?2.71f:3.9f));
   float w=face?(k?.105f:.164f):.23f;
   if(!face)z=-.25f-.21*k;
   else z=k?.21f:-.07f;
   V a={0,0,0},u=a;
   for(int i=0;i<=n;i++){
    float th=TAU*i/n;float f=cosf(th),g=sinf(th);float l=w*(.86f+(i%9==0?.33f:0));
    V p=xyproj({b*f,b*g,z}),q=xyproj({(b+l)*f,(b+l)*g,z+.016f});
    if(i>0){
     V col=mix(V(.011,.026,.036),V(.092,.141,.181),.5f+.5f*cosf(th-1.6f+time));
     if(i%12==0)col=copper;
     quad(a,p,q,u,col*(i%2?.63f:1.02f));
     V h=xyproj({(b+l)*f,(b+l)*g,z-.264f});
     V j=xyproj({(b+l)*cosf(th-TAU/n),(b+l)*sinf(th-TAU/n),z-.264f});
     quad(u,q,h,j,col*.287f);
     if(face){
      if(i%7!=0)ln(a,p,(k?AMBER:ICE)*(.46+.21*cosf(time*2+th*19)),1.2);
      if(i%4!=0)ln(u,q,(i%13==0?GOLD:ICE)*.38f);
      if(i%4==0)ln(q,h,ICE*.12);
      if(i%12==0){
       float w=1+.72*sinf(time*3+th*12);star(q.x,q.y,1.73f,AMBER*w);
       ln(q,p,AQUA*.98f);}
     }else{
      ln(a,p,TEAL*.071f);ln(q,h,ICE*.038f);
     }
    }
    a=p;u=q;
   }
  }
  if(!face){
   for(int i=0;i<30;i++)truss(i*TAU/30,-.08f,.44f,4.03f,V(.024,.041,.064));
  }else{
   // structural sensor nacelles outside the rim
   for(int i=0;i<18;i++){
    float th=i*TAU/18;
    R rot(th);
    float h=i%3==0?.382f:.14f;
    V a=xyproj(rot.xy({4.59,-.087f,-.04f})),b=xyproj(rot.xy({4.61,.087f,-.04f})),c=xyproj(rot.xy({4.67f+h,.062f,.00f})),d=xyproj(rot.xy({4.67f+h,-.062f,.00f}));
    quad(a,b,c,d,V(.075,.098,.12));ln(a,d,ICE*.24);ln(c,b,copper);ln(a,b,AMBER*1.38f,1.94);
    V j=xyproj(rot.xy({4.66f+h*.96f,0.f,.01}));
    if(i%3==0){star(j.x,j.y,3.1f,ICE*2.04f);flare(j.x,j.y,ICE,38.6,.21f);}
   }
   for(int i=0;i<13;i++){
    float d=.022f+.033f*i;
    V last;
    for(int j=0;j<=68;j++){
     float q=TAU*j/68;
     V a=xyproj({cosf(q)*d,sinf(q)*d,.29f+i*.017f});
     if(j)ln(a,last,mix(GOLD,ICE,1-hot)*((i%4==0?.51f:.069f)+.09f*beat()));last=a;
    }
   }
   V core=xyproj({0,0,.63});
   if(core.z>.5){
    flare(core.x,core.y,mix(ICE,GOLD,hot),72,1.13f);
    blob(core.x,core.y,5,5,WHITE*8);
   }
  }
 }
 struct Tile{int i=0,j=0;V pos;float d,b;};
 void plate(Tile k){
  V O=k.pos;float dd=k.d,rndv=n1(k.i*813+k.j*23+33141),a=atan2f(O.y,O.x);
  int id=(k.i+10)*310+k.j*4+1130;
  float eg=(dd*.24f);
  float release=ease(.0,1.67,open-eg*1.64f-rndv*.25f);
  float ripple=ease(-.46f,.39f,shine-(O.y*.873f-rndv*.17f));
  float pivot=(1-release)*1.44+.19f*cos(a*4-time*.41)*eg;
  pivot+=.14f*eg;
  float phase=sin(time+dd*.95f);
  R spin0(.035f*phase+.17f*(1-release));
  R spin1(pivot-.14f*O.x);
  R spin2(.12f*O.y-.68f*hot-.54f+.95f*ripple+.117f*phase);
  V Q(O.x,O.y,O.z+(1-release)*(.231f+sin(dd+time)*.284f));
  auto worldp=[&](V p){
   V v=spin2.yz(spin1.xz(spin0.xy(p)));
   return toWorld(Q+v);
  };
  auto proj=[&](V p){return cam(worldp(p));};
  V center=proj({0,0,0});
  if(center.z<.58f||center.x<-580||center.y<-580||center.x>W+580||center.y>H+580)return;
  V n=norm(worldp({0,0,1})-worldp({})),d=norm(cam.eye-worldp({}));
  V ref=n*(2*dot(n,d))-d;
  V albedo={.035,.068,.089};
  float mask=sat(1.73f*dot(n,d));
  float sep=abs(shine-O.y*.873f+rndv*.17f);
  float band=1/(1+sq(sep*3.21f));
  bool radiant=seq>=.5;
  V src=norm(V(-.74,.21,.57));
  float direct=dot(ref,src);float glint=sq(sat(direct));glint=sq(sq(glint));glint=sq(sq(glint));
  auto shade=[&](float x,float y){
   float px=ref.x+x*.093f+O.x*.03f,py=ref.y+y*.135f+O.y*.04f;
   float m=(py-.46f*px+skyLight*.7f+.13f*phase)*3.41f;
   V sharp=V(.075,.24,.39)*(.8+.28f*ref.z);
   V light=mix(V(.006,.014,.032),V(.12,.25,.34),sq(sat(m*.31f+.39f)));
   light+=sharp*(.35/(.13f+sq(m-.25f)))*.13f;
   light+=copper*(.05f+(.73f/(.064f+sq(m+1.52f)))*.121f);
   light+=V(.023,.081,.141f)*(.024f/(.015f+sq(m-1.1f)));
   light+=GOLD*(glint*2.16f);
   if(!radiant)light+=AMBER*(hot*(.14+.14*rndv));
   else light*=.63f;
   V co=mix(albedo*.28f,light,mask*(.29+.71*release));
   float charge=ripple*(.62+.38*rndv);
   co+=V(1,.42,.066)*(charge*(radiant?1.73f:1.64f));
   co+=V(1,.82,.34)*(band*3.38f*sat(.67f+.27f*(x+y)));
   return co;
  };
  V p[6],q[6],b[6],h[6],cs[6];
  float r=.304f;
  V cap=shade(0,0);
  for(int i=0;i<6;i++){
   float an=TAU*i/6+pi/6;
   float x=cosf(an),y=sinf(an);
   p[i]=proj({r*x,r*y,0});q[i]=proj({r*.946f*x,r*.946f*y,.0002f});
   b[i]=proj({r*x,r*y,-.094f});
   h[i]=proj({r*.824f*x,r*.824f*y,.003f});
   cs[i]=shade(x,y);
  }
  for(int j=0;j<6;j++){
   int l=(j+1)%6;
   V metal=j%2?V(.089f,.119,.15f):V(.014,.033,.055);
   quad(p[j],b[j],b[l],p[l],metal*.42f);
   quad(q[j],p[j],p[l],q[l],metal*(.13f+.69f*mask));
   triangle({center,cap},{q[j],cs[j]},{q[l],cs[l]});
  }
  float near=1.0f-ease(8.5,17,center.z);
  for(int j=0;j<6;j++){
   int l=(j+1)%6;
   V e=p[j],f=p[l];if(e.z<.45||f.z<.45)continue;
   V edge=mix(ICE,GOLD,sat(.07+.83*ripple+.21*band));
   float light=.06f+.07f*near+.12*sq(sat(.46f+.44f*cosf(j+a+time)));
   ln(e,f,edge*light); 
   if(near>.18){
    ln(q[j],q[l],(WHITE*.41f+edge*.58f)*(.023f+.028f*near));
    ln(h[j],h[l],edge*(.027f*near));
    ln(mix(e,f,.26),mix(e,f,.35),edge*(.24f+.68*glint));
    ln(mix(e,f,.4),mix(e,f,.7),edge*.071f);
    ln(h[j],q[j],AMBER*.21f);
   }
  }
  if(sep<.038f){
   star(center.x,center.y,6.31f,GOLD*((.038f-sep)*71));
  }
 }
 void draw(){
  fill_n(dep,N,10000.f);
  xy=R(angle);xz=R(az);yz=R(pitch);
  chassis(false);
  Tile tiles[600];int n=0;
  for(int i=-10;i<=10;i++)for(int j=-11;j<=11;j++){
   float x=(i+j*.5f)*.561f,y=j*.486f,d=sqrtf(x*x+y*y);
   if(d>.69f&&d<4.17f){
     V loc(x,y,.036f*d*d+.11f*sin(i+j+t)*.14f);
     tiles[n++]={i,j,loc,d,xyproj(loc).z};
   }
  }
  sort(tiles,tiles+n,[](auto&a,auto&b){return a.b>b.b;});
  for(int i=0;i<n;i++)plate(tiles[i]);chassis(true);
 }
};
void mirror(float s){
 bool morning=s<8;float v=(morning?s:s-8);
 MirrorArray m{};
 float k2=v/(morning?8:12);
 float xcam=morning?-2.38f+4.71f*ease(0,7,v):2.66f-2.71f*ease(.4,9,v);
 float ycam=morning?1.54f-.68f*v:-1.77+1.77*ease(1,8.7,v);
 float zcam=morning?4.3f+9.f*ease(0,6.21,v):12.3+4.7f*ease(2.3,10.2,v);
 V target=morning?V(-.68f+.16f*v,1.85f*ease(5.18,.00,v),0):V(1.45*ease(6,0,v),.22,0);
 float phi=morning?.13f+.17f*v:.37*sinf(v*.52)-.27*ease(11,7,v);
 m.cam=Camera({xcam,ycam,zcam},target,morning?1338:1451,phi);
 m.time=s;m.seq=morning?0:1;
 m.az=morning?.63f-.69f*ease(0,7,s):-1.18f+1.1f*ease(0,9,v);
 m.pitch=morning?.07f+.94*ease(.73,5.66,s):-.34f+.40f*ease(0,9,v);
 m.angle=morning?.57f*s:-.91f+.91f*ease(.22,7.33,v);
 m.focused=0;
 m.open=morning?(s+.44f):5.2f;
 m.shine=morning?-5.13f+10.34f*ease(3.79,7.9f,s):-4.83f+9.26f*ease(4,11.57,v);
 m.skyLight=.54f*sinf(s*.929);
 m.hot=morning?ease(3.21,7.2,s):0;
 space(1690+113*k2,981,1.24-.08*k2,.146,.17-.18*k2);
 if(morning){
  planet(1410+168*k2,1710-377*k2,1013-106*k2,-.63,-.79,-1.94,.81-.6*k2,.95);
  sunfire(-548.6f,411,623-41*k2,s*.41f);
 }else{
  planet(591-938*k2,1710+240*k2,1551-364*k2,.49,-.87,-2.45,-.47+.71*k2,.78);
 }
 m.draw();
 if(morning){
  flare(110+216*k2,355-56*k2,AMBER,265,1.24f+.31*sinf(s));
  float edge=ease(5.5,7.62,s);
  if(edge>0){
   V a=m.xyproj({1.65f,1.1f,.31f}),b=mix(a,V(1980,213,3),edge);
   ray(a,b,GOLD*(2.4f*edge),2.8);
   flare(a.x,a.y,GOLD,245,edge*.98);
  }
 }else{
  V hit=m.xyproj({-.67,.72f,.27f}),dest(254,976,1);
  V start(-217,80,3);
  float a=ease(.43,1.22,v),b=ease(1.23,2.2,v),pulse=1-ease(3.33,4.73,v);
  if(a>0)ray(start,mix(start,hit,a),GOLD*(pulse*1.74),2.69f);
  if(b>0&&pulse>0)ray(hit,mix(hit,dest,b),GOLD*(pulse*.86),2.16f);
  flare(hit.x,hit.y,AMBER,190,b*.64f*pulse);
  flare(254,976,GOLD,134,b*pulse*.79f);
  if(v>8.2f){
   float hot=ease(8.22,11.9,v);
   flare(960,603,GOLD,261+370*hot,hot*.91f);
   if(v>11)for(auto&c:frame)c+=V(1,.72,.28)*(2.4f*sq(ease(11.04,12,v)));
  }
 }
 drift(s,810,.116,morning?GOLD:AQUA,1.02);
 bloom=morning?.23f:.29f;
}
