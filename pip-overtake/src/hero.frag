#version 330
in vec3 world,normal,tint,local;
in vec2 uv;
flat in int surface;
out vec4 frag;
uniform float t;
uniform int seq;
uniform vec3 cam;
uniform vec4 p;
uniform int rim;
void main(){
 vec3 n=normalize(normal),v=normalize(cam-world);
 vec3 light=normalize(vec3(-.621,.64,-.45));
 float cold=smoothstep(8.,12.,t)*(1.-smoothstep(54.9,56.65,t));
 float flare=smoothstep(17.98,18.48,t)*(1.-smoothstep(21.8,22.9,t));
 float warm=max(flare,smoothstep(33.5,35.8,t)*(1.-smoothstep(43.,44.9,t)));
 light=normalize(mix(light,vec3(.73+sin(t*1.28)*.2,.573,-.53),cold));
 float up=.5+.5*n.y,d=max(0.,dot(n,light)),r=1.-clamp(dot(v,n),0.,1.);
 float spec=max(0.,dot(n,normalize(light+v)));
 float gloss=surface==2?.995:(surface==1?.57:(surface==4?.89:.036));
 vec3 sunTint=mix(vec3(1.,.747,.404),mix(vec3(.59,.852,1.),vec3(1.,.512,.213),warm),cold);
 vec3 bounce=mix(vec3(.19,.429,.513),vec3(.168,.221,.405),cold);
 vec3 base=mix(bounce+vec3(.119,.055,.03),vec3(.761,.84,.955),up)*(.992-.219*cold);
 float ambient=1.-.25*exp(-dot(world,world)*4.);
 vec3 col=tint*(base+.743*d*sunTint+vec3(.192,.096,.022))*ambient;
 float edge=pow(r,2.58);
 col+=gloss*(sunTint*pow(spec,28.)*.65+vec3(.98)*pow(spec,119.)*.89);
 col+=mix(vec3(.326,.588,.81),sunTint,d)*edge*(.29+.48*d+gloss*.18);
 col+=vec3(.022,.191,.24)*pow(1.-up,3.)*(1.-cold);
 float hr=pow(max(dot(n,normalize(vec3(-.53,-.24,.81))),0.),4.);
 col+=hr*vec3(.08,.34,.53)*cold*(.63+.65*gloss);
 col+=mix(vec3(.89,.435,.128),sunTint,.25)*pow(max(dot(-v,light),0.),3.)*edge*.89;
 if(surface==3)col+=vec3(.16,.095,.038)*edge;
 if(surface==5)col=vec3(1.);
 if(rim==1){
  float a=length(local.xy);
  float gap=abs(a-.302),speed=p.z;
  if(gap<.025)col+=vec3(.15,1.,1.1)*speed*(1.-smoothstep(.003,.022,gap));
  col+=vec3(.066,.297,.442)*speed*edge;
  if(a>.322&&a<.346&&tint.r>.72)col+=vec3(.44,.35,.18)*speed;
 }
 frag=vec4(col,1.);
}
