#version 330
in vec3 pos;
uniform float t,u;
uniform int seq;
out vec3 stone;
out vec3 color;
flat out float glow;
float rn(uint n){n^=n>>16u;n*=0x7feb352du;n^=n>>15u;n*=0x846ca68bu;n^=n>>16u;return float(n)/4294967296.;}
mat2 rot(float x){float a=cos(x),b=sin(x);return mat2(a,b,-b,a);}
float ss(float a,float b,float x){float q=clamp((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q);}
void main(){
 uint id=uint(gl_InstanceID+83);
 float a=rn(5u*id),b=rn(5u*id+1u),s=rn(5u*id+2u),d=rn(5u*id+3u),z=rn(5u*id+4u);
 vec4 moon=moonSize(t,seq,u);
 float theta=6.2831853*b;float phase=0.;
 float rad=0.,size=.01,fade=1.;
 float rotTime=0.;
 if(seq==5){
  phase=fract(z+u*(1.7+a*1.81));
  theta+=.35*phase;
  rad=.046+((.21+.82*d)*phase*phase);
  size=(.003+.079*a*a)*phase*phase;
  fade=ss(.17,.33,phase)*ss(1.,.91,phase);
  rotTime=t*2.;
  moon.xy=vec2(.13*sin(u*5.77),.061*cos(u*7.2));
 }else{
  if(seq==4)phase=ss(17.85+.21*d,18.39,t)*.887;
  else if(seq==6)phase=.038+u*1.53;
  else phase=ss(54.651,52.62,t)*1.34;
  theta+=.138*phase*s;
  rotTime=phase*3.;
  rad=moon.z*(.193+.083*z)+phase*(.083+.85*z*z+.296*a);
  size=(.003+.054*pow(s,5.))*(.66+.57*phase);
  fade=ss(.0,.128,phase)*(seq==6?ss(1.49,.69,phase):1.);
 }
 vec2 ori=moon.xy+vec2(cos(theta),sin(theta))*rad;
 vec3 local=pos*vec3(.5+a,.3+.669*d,.64+s*.4);
 local*=.79+.251*fract(sin(dot(pos,vec3(1.93,6.73,3.1))+s*53.7)*41.2);
 local.xz=rot(rotTime*1.73+z*35.)*local.xz;
 local.yz=rot(rotTime*(1.+a)+s*21.)*local.yz;
 local.xy=rot(3.*b+rotTime)*local.xy;
 color=mix(vec3(.335,.411,.49),vec3(.848,.751,.661),d);
 stone=local;glow=ss(.74,.948,d);
 vec2 at=ori+local.xy*size*fade;
 gl_Position=vec4(2.*at/vec2(1.77777778,1.),.995-.0015*local.z,1.);
}
