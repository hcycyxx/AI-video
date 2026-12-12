// Feuille de rayons. Two intersections with the disk, plus the lensed background.
uniform sampler2D bending;
vec4 query(float x,float y){return textureLod(bending,vec2(x*.999720982+.00013951,y*.99875+.000625),0.);}
vec4 disk(float phi,float dist,vec2 e,float inc,float secondary){
 float size=max(dist,.01);
 float phase=atan(cos(phi)/cos(inc),e.x*sin(phi))*.15915494;
 float rr=log2(size);
 float angle=phase-t*.062/(.13+size*.051)+.114*rr;
 vec2 uv0=vec2(angle*3.,rr*.489);
 vec4 large=texture(clouds,uv0);
 vec4 small=texture(clouds,uv0*vec2(3.,4.)+vec2(.09,.373));
 float surf=large.b*.72+large.r*.45+small.r*.29;
 float heat=ss(11.,2.79,size);
 float plasma=ss(.39,1.09,surf);
 float streaks=.128*sin(71.*rr+11.*large.r)+.071*cos(133.*rr+5.*small.a);
 float bright=heat*(.374+plasma*.763+streaks+(.5-small.a)*.266)+.406*ss(18.,3.,size)*(.18+.59*large.g+.32*small.b);
 float l=e.x*sin(phi);
 float beam=(.982+.315*l)*(.929+.071*cos(2.*phi));
 float f=ss(2.53,3.31,size)*ss(14.6+3.16*large.r,8.23,size);
 vec3 hot=mix(vec3(1.87,.39,.071),vec3(1.73,.858,.349),plasma);
 hot=mix(hot,vec3(1.46,1.217,.852),ss(.42,1.11,heat*.791+plasma*.331+streaks));
 hot+=vec3(-.038,.139,.281)*ss(.4,1.,l);
 float glow=gs((size-3.53)*1.279);
 vec3 color=hot*bright*beam+vec3(.332,.194,.094)*glow;
 color*=mix(.753,.577,secondary);
 return vec4(color,clamp(f*(.692+.48*heat),0.,1.));
}
void main(){
 vec2 q=(uv-.5)*aspect;
 float approach=seq==9?ss(0.,1.,u):1.;
 float plunge=seq==10?u:0.;
 vec2 center=seq==9?vec2(.632-.47*approach,.111-.063*approach):vec2(.139-.17*u,.02+.022*sq(u));
 float size=seq==9?.051+.151*approach:.221+.154*plunge+.947*pow(plunge,5.);
 float tilt=seq==9?-.241+.349*approach:.197-.33*sin(4.74*plunge)-.64*plunge;
 float inc=seq==9?.091+.091*approach:.171+.114*sin(plunge*3.039)+.636*sq(plunge);
 vec2 s=rot(tilt)*(q-center)/size;
 float r=max(.00001,length(s));
 vec2 e=s/r;
 float phi=atan(sin(inc),-e.y*cos(inc));
 float lookup=min(.9999,sqrt(r/5.5));
 vec4 first=query(lookup,phi/6.283185307),second=query(lookup,.5+phi/6.283185307);
 float r1=1.87/max(dot(first.xy,vec2(.996109,.003891)),.0001);
 float r2=1.87/max(dot(second.xy,vec2(.996109,.003891)),.0001);
 vec2 end=first.zw*2.-1.;
 vec2 radi=rot(-tilt)*e;
 float bend=end.y*.457+max(0.,1.-end.x)*.39;
 bend=mix(bend,.667/max(1.,r),ss(5.,5.51,r));
 vec2 loc=q-(bend+.027)*radi;
 vec3 c=starmap(rot(.021*t)*loc*.82+vec2(.071+.015*(t-37.),.012));
 c*=.9+.65*ss(2.8,1.,r);
 c+=vec3(.132,.391,.72)*gs((r-1.139)*5.71)*gs((e.y-.637)*2.1);
 c*=ss(.994,1.006,r);
 float boost=ss(.83,1.12,r);
 if(r2>2.4&&r2<18.2){
  vec4 b=disk(phi+PI,r2,e,inc,1.);
  c=mix(c,b.rgb,b.a*.879);
 }
 c+=vec3(.72,.469,.27)*gs((r-1.033)*55.)+vec3(.487,.411,.374)*gs((r-1.012)*116.);
 if(r1>2.4&&r1<18.2){
  vec4 a=disk(phi,r1,e,inc,0.);
  c=mix(c,a.rgb,a.a);
 }
 float beam=gs(s.y*4.8)*gs((abs(s.x)-1.149)*.64);
 c+=vec3(.168,.069,.027)*beam;
 c+=vec3(.22,.099,.042)*gs((r-1.289)*1.68)*boost;
 c+=vec3(.129,.085,.036)*gs(s.y*37.)*ss(.69,1.17,r);
 vec2 iris=rot(-.18)*(q-center);
 c+=vec3(.186,.334,.65)*pow(abs(dot(e,vec2(.86,.497))),5.)*gs((r-1.01)*135.);
 if(seq==10){
  float rush=ss(.615,.994,u);
  float ph=texture(clouds,vec2(atan(e.x,e.y)/PI*3.,r*.451-t*.23)).x;
  float thread=gs((ph-.47)*12.);
  float border=gs((r-.88)*1.79);
  c+=vec3(.21,.41,.742)*(thread+.16)*rush*border;
  c+=vec3(.333,.632,1.)*rush*gs((length(q)-.116)*13.)*(.289+.64*ph);
  c+=vec3(.19,.61,.92)*rush*gs(length(q-lens.xy)*6.1);
 }
 c=1.09*(1.-exp2(-1.399*max(c,vec3(0.))));
 frag=vec4(c,1.);
}
