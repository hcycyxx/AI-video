// Lens, fiery emitting disk, thermal fluctuations. Stylized full-HD ray remapping,
// a visual analogy rather than a numerical general relativity integration.
void singularity(P p,float r,float incl,float roll,float spin){
 float co=cosf(roll),si=sinf(roll);
 px.swap(scratch);
 for(int y=0;y<H;y++){
   float v=(y-p.y)/r;
   for(int x=0;x<W;x++){
    float u=(x-p.x)/r,d2=u*u+v*v;
    V &out=px[x+y*W];
    if(d2<.966f){out=V{.00047f,.00048f,.00063f};continue;}
    float d=sqrtf(d2),a=u*co-v*si,b=u*si+v*co;
    float ua=a/d,va=b/d;
    float degree=1.f-2.64f/(d2-.28f);
    float sx=clamp(p.x+(x-p.x)*degree,0.f,W-1.02f),sy=clamp(p.y+(y-p.y)*degree,0.f,H-1.02f);
    int old=int(sx)+int(sy)*W;V *z=scratch.data()+old;
    out=mix(mix(z[0],z[1],frac(sx)),mix(z[W],z[W+1],frac(sx)),frac(sy));
    float side=1.15f-.63f*ua,hot=1.0f+.61f*abs(ua);
    float edge=fall((d-1)*115.f);
    float photon=fall((d-1.047f)*54.f);
    float rim=fall((d-1)*9.1f);
    V bright=mix(V{1.16f,.306f,.073f},Sun,sat(side*.76f));
    out+=bright*(edge*3.16f+photon*.73f+rim*.24f)*side;
    // two lensed branches above and below the shadow
    float w=.94f+.54f*sq(ua)+.18f*va;
    float middle=d-(1.201f+(.47f+.46f*incl)*sq(ua)-.105f*va);
    float broad=.106f+.31f*sq(ua);
    float belt=S(broad*1.29f,.02f*broad,abs(middle));
    float tr=fall((b-incl*(1.54f+.111f*d))*(8.3f/(.52f+d*.24f)));
    float front=S(.75f,1.43f,abs(a))*.84f+.16f;
    float disk=tr*front*fall(.35f*d)*S(5.11f,3.38f,d);
    float aperture=1-.70f*S(.07f,.69f,va);
    out+=Hot*(.14f+.31f*side)*fall(6.f*(d-1.18f));
    if(belt>.001f||disk>.009f){
      float k=523.f*ua+spin*130.f/(.7f+d)+64.f*va;
      float h=va*.57f;
      float tu=sin(123.f*middle+5.f*tile(k,507.f*middle)+h)+1.f;
      float glow=tile(k*.53f,329.f*middle+7.3f*tu);
      float plume=(.19f+1.37f*sq(glow))*(.47f+.82f*tu)+.38f*fall((middle+.021f)*53.f);
      float shift=398*(b-incl*(1.54f+.111f*d)) +18*tile(k,d*183);
      float stream=tile(496+83*a+(spin-12)*44.f/(.8f+d),480+shift*.61f);
      float ray=tile(489+79*a+9.f*(spin-12),422+shift*.84f);
      float brightness=(belt*aperture*plume+disk*(.036f+4.16f*sq(stream)+ray))*side;
      V ember=mix(V{1.54f,.339f,.039f},V{1.98f,1.48f,.82f},sat(.37f*brightness));
      out+=ember*brightness*hot;
    }
    out+=Gold*(.11f*tr*fall(d*.27f));
    out=out*S(.987f,1.009f,d);
   }
 }
 for(int j=0;j<5600;j++){
  float d=1.63f+3.11f*R(j,1),a=R(j)*TAU+spin*3.3f/(1+sq(d));
  float x=cosf(a)*r*d,y=-sinf(a)*r*d*incl+rn(j,6)*r*.055f;
  if(x*x+y*y<sq(r*1.06f))continue;
  P h=p.off(co*x+si*y,-si*x+co*y);
  dot(h,Sun*sq(R(j,3))*.82f,1.46f);
 }
}
void spherefield(P p,float r,float angle,float strength,int divisions,bool mask=true){
 if(mask)disk(p,r,Ink*.13f);
 for(int j=0;j<divisions;j++){
   float a=-PI*.49f+.98f*PI*(j+.5f)/divisions;
   int n=2*divisions;
   P prev;bool has=false;
   for(int i=0;i<=n;i++){
    float b=TAU*i/n+angle;
    V v=V{cosf(a)*cosf(b),sinf(a),cosf(a)*sinf(b)}.rx(.3f+.18f*cosf(angle)).rz(.27f);
    if(v.z>0&&mask){has=false;continue;}
    P m=p.off(v.x*r,v.y*r);
    float k=strength*(.41f+1.3f*sq(1-fabsf(v.z)));
    if(has)line(prev,m,Ice*.46f*k);
    if((i+j)%3==0)dot(m,Cyan*k,2.6f);
    if(R(i,j+68)>.81f)line(m,m.off(6+4*v.z,0),Gold*k,2.3f);
    if(j+1<divisions){
      float a2=a+.98f*PI/divisions;
      V w=V{cosf(a2)*cosf(b),sinf(a2),cosf(a2)*sinf(b)}.rx(.3f+.18f*cosf(angle)).rz(.27f);
      line(m,p.off(w.x*r,w.y*r),Ice*.34f*k);
    }
    prev=m;has=true;
   }
 }
 circle(p,r,r,Gold*1.3f*strength,0,TAU,1.64f);
}
void boundary(float q){
 float f=S(.148f,.81f,q);
 Cam c(V{3.f*sinf(q*4),8.f-8.1f*q,-14.31f},V{0,0,0},1352.f,-.25f+.31f*q);
 // Luminous model of a city unfolds onto a sheet
 for(int j=-32;j<=32;j++){
  line(c({j*.32f,-3.9f,0}),c({j*.32f,3.9f,0}),Cyan*.26f*f);
  line(c({-10,j*.12f,0}),c({10,j*.12f,0}),Cyan*.22f*f);
 }
 for(int i=0;i<32400;i++){
   int k=i/72;
   float x=rn(k,3)*6.7f,z=rn(k,6)*4.1f;
   float h=.83f+5.72f*sq(R(k,7));
   float xx=x+.21f*rn(i,31),zz=z+.21f*rn(i,78),yy=h*R(i,14)-1.98f;
   V pt{xx,yy,zz};
   float d=rn(i,922)*.08f;
   float a=sat((f-R(k,16)*.27f)*1.38f);
   V flat={.84f*xx+1.28f*zz,.51f*yy+.473f*zz,0};
   V pp=mix(pt,flat,sm(a));pp.y+=1.29f*sin(PI*a);
   P m=c(pp);
   V col=mix(Ice,Sun,a)*(.29f+.92f*R(i,85));
   float amp=.6f+4.f*a;
   if(i%13==0)line(m.off(-amp,0),m.off(amp,0),col,1.23f);
   else dot(m,col,2.4f);
   if(i%107==0)spark(m,col*.62f,2.45f);
 }
}
void act6(){
 constellation(t,.14f,1.78f,.98f);
 if(t<243){
   float q=section(222,243);
   P p{1536.f-686.f*sm(q*1.63f),478.f+97.f*cosf(4*q)};
   float r=111.f+184.f*S(0,.53f,q)+419.f*S(.67f,1.f,q);
   singularity(p,r,.21f-.17f*sm(q),-.23f+.57f*q,t-220);
   flashcut(222,.35f,.18f);
   fade=1-.74f*S(241.94f,243,t);
 }else if(t<255){
   float q=section(243,255);
   float r=157.f*(1+S(.17f,.73f,q));
   P p={960+31*cosf(5*q),484};
   dot(p,Ice*.19f,1.67f*r);
   spherefield(p,r,2.18f*q,1.f,31+int(31*S(.17f,.73f,q)));
   dials(p,r+38,q,1.f);
   text("entropy",960,114,1.0,gate(243.61f,254.73f,t,.68f),Gold*2.46f);
   flashcut(243,.39f,.18f);
 }else{
   float q=section(255,268);
   boundary(q);flashcut(255,.35f,.22f);
   bitshatter(gate(266.57f,267.83f,t,.51f)*.79f,19,int(9*t));
   fade=1-.86f*S(267.26f,268,t);
 }
}
