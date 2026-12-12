// Compressed tour from the Sun via Jupiter and Saturn to the ice giant.
vec3 solar(vec2 q,vec3 bg){
 float a=ss(0.,.975,u);
 vec2 center=vec2(-.06-.96*a,.056+.327*a);
 float radius=.423*(1.-a)+.071;
 vec2 d=(q-center)/radius;
 float r=length(d),th=atan(d.y,d.x)/6.283185;
 vec4 wisps=texture(clouds,vec2(th*4.+t*.036,r*.474-u*.93));
 vec4 flames=texture(clouds,d*.734+vec2(.081*t,.028*t));
 float heat=ss(1.184+.033*wisps.r,.942+.11*wisps.b,r);
 float cor=gs((r-1.)*6.8);
 vec3 light=vec3(1.,.407,.102)*(.157+.496*wisps.r)*gs(r*.742);
 vec3 surf=mix(vec3(.917,.396,.052),vec3(1.,.877,.549),ss(.123,.926,flames.b*.61+flames.r*.58));
 vec3 c=mix(bg,surf,heat)+light;
 c+=vec3(1.,.521,.18)*(cor*wisps.r+.594*gs((r-1.)*1.98)*sq(wisps.a));
 c+=vec3(.353,.147,.057)*gs((q.y-center.y)*83.)*gs((q.x-center.x)*1.5);
 return c;
}
vec3 gas(vec2 q,vec2 pos,float radius,float angle,int kind,vec3 sky){
 vec2 v=rot(angle)*(q-pos)/radius;
 float r=length(v);
 vec3 N=vec3(v,sqrt(max(0.,1.-r*r)));
 vec3 L=normalize(vec3(-.89,.31,.26));
 float sunlight=dot(N,L);
 float day=ss(-.12,.742,sunlight);
 vec3 air=kind==2?vec3(.094,.417,1.):vec3(.974,.702,.379);
 float halo=gs((r-1.)*31.);
 vec3 col=sky+air*(.5*halo+.139*gs((r-1.)*6.418))*sat(sunlight+.31);
 if(r<1.){
  vec2 p=vec2(.463+.04*u+.15915494*atan(N.x,N.z),.5-.318309886*asin(clamp(N.y,-1.,1.)));
  vec3 stripes=texture(jupiter,p).rgb;
  vec3 base=stripes;
  if(kind==1)base=mix(vec3(.551,.393,.242),vec3(.978,.885,.659),stripes.g);
  if(kind==2)base=vec3(.081,.257,.567)+vec3(.086,.26,.362)*stripes.b;
  col=base*(.055+1.059*pow(day,.652))+.045*vec3(.244,.367,.524);
  col+=air*(.24*halo+pow(1.-N.z,3.)*.48)*sat(sunlight+.31);
  if(kind==1)col*=1.-.32*gs((v.y+.339-.139*N.z)*17.);
 }
 if(kind==1){
  vec2 q=vec2(v.x,v.y*3.24);
  float f=length(q);
  float a=ss(1.081,1.32,f)*ss(2.42,2.36,f);
  a*=1.-.994*ss(1.925,1.936,f)*ss(2.01,1.984,f);
  if(v.y>0.&&r<1.)a=0.;
  float lines=.78+.136*sin(31.35*f)+.079*sin(68.*f)+.062*sin(321.*f)+.055*sin(156.*f);
  float shadow=ss(.28,1.,q.x)*ss(1.167,.947,abs(q.y-.493*q.x));
  vec3 rings=vec3(1.013,.84,.593)*lines*(1.-.84*shadow);
  col=mix(col,rings,a*.91);
 }
 return col;
}
void main(){
 vec2 q=(uv-.5)*aspect;
 vec3 c=starmap(rot(.071*sin(t))*q+vec2(.11,-.17*u));
 if(seq==7){
  c=solar(q,c);
  float e=pow(u,2.2);
  c=gas(q,vec2(.521-.889*e,-.123+.603*e),.071+1.085*pow(u,3.03),-.105-.173*u,0,c);
 }else{
  c=gas(q,vec2(.44-1.723*pow(u,1.93),.182-1.425*pow(u,1.815)),.135+.634*pow(u,1.73),-.397+.144*u,1,c);
  float e=ss(.29,1.,u);
  c=gas(q,vec2(.736-.38*e,.243-.279*e),.014+e*.211,.241,2,c);
  vec2 w=q-vec2(.284,.19);
  c+=vec3(.16,.335,.53)*gs((length(w)-.276-.17*u)*200.)*.088;
 }
 frag=vec4(c,1.);
}
