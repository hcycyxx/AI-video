// Exact orthographic ray through a clipped spherical shell. q.xy is position in
// units of this layer's radius. The camera is on its positive z axis.
precision highp float;
varying vec2 vQ;
uniform sampler2D uDay,uCloud,uNight,uTile;
uniform vec3 uAxis;
uniform float uTime, uSpin, uTilt, uSlice, uInner, uSpread, uFocus, uDive;
uniform mat3 uRot;
uniform float uWidth,uRadius,uDepth;
const float TAU=6.28318530718;
const vec3 sun=vec3(-.716,.602,.352);
vec4 tile(vec2 p){return texture2D(uTile,p);}
float sat(float x){return clamp(x,0.,1.);}
float sq(float a){return a*a;}
float fres(float z){float v=1.-abs(z);return v*v*v;}
vec3 fire(float a){
  vec3 low=mix(vec3(.045,.007,.024),vec3(.74,.104,.021),smoothstep(.04,.51,a));
  vec3 middle=mix(low,vec3(1.05,.53,.112),smoothstep(.42,.82,a));
  return mix(middle,vec3(1.1,1.0,.78),smoothstep(.74,1.1,a));
}
vec3 surface(vec3 p) {
  vec3 g=uRot*p;
  vec2 uv=vec2(.5+atan(g.x,g.z)/TAU,.5+asin(clamp(g.y,-1.,1.))/3.14159265);
  vec3 day=texture2D(uDay,uv).rgb;
  float water=smoothstep(-.009,.083,day.b-day.r);
  float layer=texture2D(uCloud,uv+vec2(.00185*uTime,.001)).r;
  float cloud=smoothstep(.10,.94,layer);
  float atoll=smoothstep(.1,.38,day.g);
  vec3 sea=vec3(.015,.128,.27)+vec3(.047,.139,.29)*day.b+vec3(.02,.25,.19)*atoll;
  vec3 soil=day*vec3(1.14,1.24,1.24)+vec3(.03,.04,.06);
  vec3 albedo=mix(soil,sea,water);
  float shadow=texture2D(uCloud,uv+vec2(.00185*uTime-.0013,.0023)).r;
  albedo*=1.-.35*shadow;
  float a=dot(p,sun);
  float lit=smoothstep(-.23,.34,a);
  float shine=pow(max(0.,dot(p,normalize(sun+vec3(0.,0.,1.)))),47.);
  float edge=fres(p.z);
  vec3 litCol=albedo*(1.02+.3*max(a,0.))+water*shine*vec3(.93,.83,.66);
  litCol=mix(litCol,vec3(.95,.98,1.05),cloud*.95);
  vec3 night=texture2D(uNight,uv).rgb;
  float glow=max(0.,night.r-night.b*.64-.035);
  vec3 nightCol=vec3(.013,.048,.094)+.074*albedo+vec3(2.14,1.26,.43)*pow(glow,.8)*(1.-cloud*.66)+vec3(.08,.115,.16)*cloud;
  vec3 outCol=mix(nightCol,litCol,lit);
  outCol+=vec3(.013,.09,.20)*pow(1.-p.z,1.4)+vec3(.21,.66,1.)*edge*(.42+.54*lit);
  outCol+=vec3(.58,.9,1.)*pow(1.-p.z,9.);
  return outCol;
}
vec3 strata(vec3 p, float plane, float radial, float rim, float cavity){
  vec2 p2=p.xy*vec2(.83,1.)+p.z*vec2(.31,.075);
  vec3 n=mix(p,uAxis,plane);
  vec2 tc=mix(p2,vec2(dot(p,vec3(uAxis.z,0.,-uAxis.x)),p.y),plane);
  float nd=.5+.5*dot(n,sun);
  vec4 sampleA=tile(tc*.67+vec2(.18,.48));
  vec4 b=tile(tc*2.11+sampleA.gr*.057);
  float detail=(b.b-.5)*.135;
  float grain=sampleA.r+.38*(b.r-.5)+detail;
  float fault=smoothstep(.72,.97,sampleA.g+.19*b.g);
  float stratum=radial+(.55-sampleA.r)*.021;
  float lithic=.5+.5*sin(stratum*180.+b.r*5.);
  float glow=1.-smoothstep(uInner,uInner+.25,radial);
  float top=.5+.5*dot(mix(p,uAxis,plane),normalize(vec3(-.81,.53,.19)));
  float back=1.-smoothstep(.13,.8,abs(n.z));
  float layerEdge=exp(-rim*200.);
  vec3 col;
#if SHELL == 0
  if(plane<.5&&cavity<.5) return surface(p);
  col=mix(vec3(.047,.092,.17),vec3(.67,.80,.89),grain*.77+.18*lithic);
  col+=vec3(.27,.48,.69)*smoothstep(.978,1.,radial)+vec3(.55,.36,.25)*(1.-smoothstep(.947,.961,radial));
  col+=vec3(.50,.59,.70)*exp(-abs(radial-.981)*620.);
  if(cavity>.5)col=mix(vec3(.014,.041,.074),vec3(.49,.145,.048),grain*.6+(.64+.5*grain)*sq(radial));
#elif SHELL == 1
  // Rock matrix: hot striated cut face, dim fissured outer rind.
  float f=.34+.29*grain+.31*(grain-.5)+.16*lithic+.145*glow+.06*sampleA.g;
  float bands=.10*sin(stratum*30.+sampleA.r*2.)+.04*cos(stratum*287.+b.r);
  float grad=(1.-smoothstep(.55,.98,stratum))*.23;
  float v=.089+.49*grain+.095*lithic+grad+bands+detail*1.2+.049*sampleA.g;
  col=fire(v)*vec3(1.,.76,.61);
  col+=vec3(.58,.27,.08)*(exp(-abs(radial-.84)*280.)+exp(-abs(radial-.925)*330.)+.58*exp(-abs(radial-.815)*370.));
  vec3 rough=fire(sat(.036+.35*grain+.14*sampleA.g+.31*fault+.08*nd))*(.46+.50*nd);
  rough+=vec3(.12,.082,.095)*grain+vec3(.27,.13,.043)*back;
  col=mix(rough,col,plane);
  if(cavity>.5)col=vec3(.096,.019,.013)+fire(.29+.39*grain+.2*sq(radial))*.71;
#elif SHELL == 2
  // Tangential advection in the liquid shell.
  float a=atan(tc.y,tc.x);
  vec2 drift=vec2(.026,-.012)*uTime;
  vec2 adv=vec2(radial*1.28,0.)+tc*vec2(.48,.43);
  vec4 fu=tile(adv+sampleA.gr*.108+drift);
  vec4 side=tile(adv*1.65+fu.gr*.085-drift*.82);
  float rip=.5+.5*sin(91.*radial+22.*fu.r+7.*side.r+uTime*1.37);
  col=fire(.31+.387*fu.r+.26*side.r+.14*rip+.13*fu.g+detail+.019*plane+.063*glow);
  col+=vec3(.21,.14,.08)*layerEdge*plane;
  if(cavity>.5)col=fire(.54+.37*fu.r+.22*side.g+.06*rip);
#else
  vec3 g=uRot*p;
  vec2 st=g.xy*.45+vec2(.11,-.26)*g.z;
  vec4 stone=tile(st+vec2(.21,.87));
  vec4 flake=tile(st*3.7+stone.r*.05);
  float g1=.57+.42*dot(p,normalize(vec3(-.64,.5,.49)));
  float shine=pow(sat(dot(p,normalize(vec3(-.41,.29,.86)))),8.);
  float ice=stone.a*.46+flake.a*.29+flake.g*.24+detail;
  float crack=smoothstep(.7,.91,stone.g+flake.g*.24);
  float faceted=.22+.56*g1+.30*(ice-.46)+.11*crack+shine*.23;
  col=mix(vec3(.30,.063,.025),vec3(.98,.59,.18),smoothstep(.18,.64,faceted));col=mix(col,vec3(1.08,.97,.78),smoothstep(.53,.9,faceted));
  col+=vec3(.035,.095,.15)*ice+vec3(.63,.40,.16)*(.62+.41*ice)*fres(p.z);
#endif
  float edgeGlow=(1.-cavity)*layerEdge*plane;
  return col+edgeGlow*vec3(.33,.18,.058)+uFocus*.038;
}
void main(){
  vec2 q=vQ;
  float r2=dot(q,q);
  if(r2>1.)discard;
  float z=sqrt(max(0.,1.-r2));
  float cap=(uSlice-dot(q,uAxis.xy))/uAxis.z;
  if(cap < -z)discard;
  float face=step(cap,z);
  float zo=min(z,cap);
  vec3 p=vec3(q,zo);
  float rr=length(p),cavity=0.;
  if(rr<uInner){
    p.z=-sqrt(max(0.,uInner*uInner-r2));
    cavity=1.;face=0.;
  }
  float rim=min(abs(rr-uInner),abs(1.-rr));
  vec3 colour=strata(p,face,rr,rim,cavity);
#if SHELL < 3
  float border=abs(rr-uInner);
  colour+=vec3(.25,.16,.1)*exp(-280.*border);
  colour+=vec3(.39,.24,.12)*exp(-abs(cap-z)*uWidth*0.55);
#endif
  if(cavity>.5)colour*=.57+.26*smoothstep(.14,.85,uSpread);
  gl_FragDepth=.5-.19*(p.z*uRadius+uDepth);gl_FragColor=vec4(colour,1.);
}
