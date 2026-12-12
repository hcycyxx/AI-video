uniform sampler2D dialTex,speedTex;
float hand(vec2 q,float angle,float len,float gauge){
 vec2 a=rot(angle)*q;
 float h=ss(-.149,-.122,a.y)*ss(len,len-.014,a.y);
 float w=gauge*(1.-.7*ss(.065,len,a.y));
 return h*(ss(w+.005,w-.002,abs(a.x))+.36*gs(a.x*26.));
}
vec3 clockwork(vec2 q,vec3 sky,vec2 center,float radius,float kt){
 vec2 pos=(q-center)/radius;
 pos.x+=.048*pos.y;
 float r=length(pos);
 vec2 sampleAt=pos*.5*vec2(1.,-1.)+.5;
 vec3 etch=texture(dialTex,sampleAt).rgb*ss(.994,.951,r);
 float t0=min(kt,1.);
 float a=.08+1.83*sin(t0*2.96)-17.16*t0*t0;
 vec2 orbit=rot(.461*a)*pos;
 float phase=atan(orbit.x,orbit.y);
 float tooth=ss(.39,.69,abs(sin(phase*31.)));
 float gear=ss(.564,.54,r)*ss(.453,.48,r);
 vec3 steel=mix(vec3(.061,.114,.174),vec3(.993,.461,.133),sat(.51+.55*cos(phase+.392*a)));
 vec3 c=sky*(.89-.53*ss(1.02,.731,r));
 c+=steel*gear*(.127+.351*tooth)+vec3(.462,.281,.129)*gs((r-.59)*137.);
 c+=etch*(.846+.19*cos(phase*3.))+vec3(.088,.369,.621)*gs((r-.918)*16.);
 c+=vec3(.73,.498,.218)*gs((r-.947)*36.)*.51;
 c+=vec3(.045,.268,.521)*gs((r-.567)*49.)*.67;
 float halo=gs((r-1.)*6.);
 c+=halo*vec3(.042,.182,.259);
 c+=vec3(1.,.807,.472)*hand(pos,.182*a+2.076,.546,.035);
 c+=vec3(1.,.879,.486)*hand(pos,.461*a+.143,.759,.024);
 c+=vec3(1.,.284,.064)*hand(pos,a,.918,.012);
 c+=vec3(.987,.609,.291)*gs((r-.057)*61.);
 c+=vec3(.753,.973,1.)*gs(r*28.);
 vec2 dotPos=pos-vec2(sin(a),cos(a))*.91;
 c+=vec3(1.,.174,.068)*gs(length(dotPos)*29.);
 return c;
}
float velocity(vec2 q,float ratio){
 vec2 pos=q-vec2(.652,.365);
 pos=rot(.019)*pos;
 float r=length(pos*vec2(1.,1.39));
 float g=ss(.004,.00087,abs(abs(pos.y)-.044))*ss(.125,.093,abs(pos.x))*.53;
 vec2 n=pos/vec2(.033,.056)+vec2(3.,.50);
 float num=floor(n.x);
 if(n.x>=0.&&n.x<6.&&n.y>0.&&n.y<1.){
  float slot=num==1.?10.:(num==5.?11.:mod(floor(ratio*pow(10.,max(0.,num-1.))),10.));
  g+=texture(speedTex,vec2((slot+fract(n.x))/12.,1.-n.y)).r;
 }
 float a=atan(pos.y*1.39,pos.x);
 float arm=ss(.104,.118,abs(pos.x))*ss(.176,.143,r);
 float ticks=ss(.39,.47,abs(fract(8.595*a)-.5));
 g+=arm*(gs((r-.155)*542.)+.89*ticks*ss(.128,.142,r));
 return g;
}
void main(){
 vec2 q=(uv-.5)*aspect;
 float kt=ss(48.7,52.72,t);
 vec2 center=vec2(.136*sin(2.84*u),.126*cos(u*5.8))*(1.-kt);
 if(seq==12)center=vec2(.12+.158*u,.031-.058*u);
 vec2 loop=q-center;
 float r=length(loop),rad=atan(loop.y,loop.x);
 float z=.333/(r+.076);
 float level=ss(44.61,46.736,t);
 float burst=gs((t-46.725)*5.46);
 float travel=t-44.65;
 float twirl=.019*z+.104*sin(travel*.94)+.081*travel;
 vec2 v=vec2(rad/6.283185307+twirl,z*.68-.574*travel);
 vec4 a=texture(clouds,v*vec2(6.,1.));
 vec4 b=texture(clouds,v*vec2(17.,.469)+vec2(-.081,.056));
 float dust=sat((a.r*.51+.21*a.a+.57*b.b)-.337);
 float strand=gs((a.b-.279)*23.)*.52+gs((b.r-.518)*28.)*.79;
 float ticks=pow(max(.0,cos(4.*rad+2.84*twirl+.76*z)),9.);
 float veins=gs((b.r-.172)*17.)+.79*strand+.434*ticks;
 vec3 blue=mix(vec3(.093,.206,.553),vec3(.233,.949,1.),ss(.36,.83,dust));
 vec3 hot=mix(vec3(.623,.096,.326),vec3(1.,.532,.106),ss(.21,.76,dust));
 float carrier=ss(-.16,.82,sin(rad*3.+u*7.)*.61+.68*a.a)*level;
 float echo=gs((fract(1.29*z-.791*travel)-.5)*23.)*.49;
 vec3 field=starmap(rot(.31*twirl)*q*.57)*.71;
 vec3 plasma=mix(blue,hot,carrier);
 field+=plasma*(.093+veins*dust+(.158+.43*dust)*echo);
 field+=vec3(.062,.425,.871)*gs((r-.151)*13.);
 field+=vec3(.582,.805,.987)*gs((r-.059)*16.)*level;
 field+=vec3(.423,.829,1.)*gs(r*8.)*ss(44.64,45.7,t);
 field+=vec3(.893,.714,.498)*gs((r-.04-2.45*(t-46.725))*83.);
 field+=vec3(.591,.774,.849)*burst*(.53+gs(r*2.41));
 if(seq==11){
  float alpha=ss(44.93,45.31,t)*ss(49.35,48.7,t);
  float g=velocity(q,.804+.196*ss(44.55,46.72,t)+.618*ss(46.723,49.25,t));
  float d=gs((q.x-.652)*6.87)*gs((q.y-.365)*9.76);
  field=mix(field,field*.17,d*alpha);
  field+=mix(vec3(.478,.956,1.),vec3(1.,.819,.436),level*level)*g*alpha;
  if(t>48.774)field=mix(field,clockwork(q,field*.51,vec2(.154,.021),.249+.158*ss(48.7,49.51,t),0.),ss(48.774,49.5,t));
 }else{
  vec3 sky=starmap(rot(.157*u)*q+vec2(.093,.125*u));
  vec3 ink=mix(field*.24,sky,ss(.01,.91,u));
  ink+=vec3(.021,.077,.172)*gs((r-.399)*4.);
  field=clockwork(q,ink,center,.404+.049*sin(3.1*u),u);
  float flash=gs((u-.984)*14.);
  field+=vec3(.431,.739,.963)*flash*gs((q.y-center.y)*7.);
 }
 frag=vec4(field,1.);
}
