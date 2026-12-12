#version 330
uniform vec4 p,lens;
uniform vec3 cam;
uniform mat4 vp;
uniform float t,u,width;
uniform int seq,mode;
out vec4 val;
out vec2 xy;
const vec2 ratio=vec2(1.77777778,1.);
float rn(uint n){n^=n>>16u;n*=0x7feb352du;n^=n>>15u;n*=0x846ca68bu;n^=n>>16u;return float(n)/4294967296.;}
float ss(float a,float b,float x){float q=clamp((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q);}
void main(){
 int v=gl_VertexID,idx=v/6,k=v%6;
 float sx=(k==1||k==2||k==4)?1.:0.,sy=(k==0||k==1||k==3)?-1.:1.;
 uint id=uint(idx+102);
 float a=rn(5u*id),b=rn(5u*id+1u),s=rn(5u*id+2u),d=rn(5u*id+3u),z=rn(5u*id+4u);
 float clk=t>55.3?60.-t:t;
 float ion=seq==14?ss(56.88,55.42,t):ss(6.66,7.45,t)*ss(52.28,50.2,t)*p.z;
 vec3 dir=vec3(cos(p.y),sin(p.y),0.),root=vec3(dir.y,-dir.x,0.);
 xy=vec2(sx,sy);
 if(mode==0){
  int j=idx/42;
  float signSide=j%2==0?-1.:1.,f=float(idx%42)/42.+sx/42.;
  float col0=float(j%4);
  float h=float(j/4);
  vec3 w=dir*(j>=4?.665:-.665)+root*.694+vec3(0.,0.,signSide*.057);
  if(seq==6)w=dir*(j>=4?.665:-.665)+root*.694;
  vec3 eye=normalize(cam-w);
  vec3 side=normalize(cross(dir,eye)+vec3(.0,.0,.0001));
  float tail=f*(3.4+4.*ion);
  float r0=.033+.12*f;
  float pulse=sin(9.*t-tail*3.8+float(j)*.423);
  w+=-dir*tail+root*((j%4>=2?.158:-.128)+.125*f*pulse)+vec3(0.,0.,signSide*(.116+.24*f));
  w+=side*(r0*sy);
  vec4 clip=vp*vec4(w,1.);
  if(clip.w<.18)clip=vec4(2.,2.,2.,1.);
  gl_Position=clip;
  xy.x=f;
  val=vec4(j%4>=2?vec3(.116,.787,1.):vec3(.377,.968,1.),.75*ion*(1.-f)*ss(.0,.043,f));
  if(seq==6)val.w*=1.-ss(21.5,22.,t)*ss(24.,23.43,t);
 }else{
  // Three-depth stroke field. Camera-facing filaments glint during acceleration.
  float speed=seq==3?1.1:(seq<5?.57:1.37);
  if(seq==2)speed=.44;
  float phase=fract((a*.47+.45)*clk*speed+z*5.);
  float angle=(s*6.2831853)+.082*sin(t*.67)*d;
  vec2 axis=vec2(cos(angle),sin(angle));
  vec2 ori=vec2(.037*sin(t),.023*cos(1.4*t));
  vec2 start=(.063+phase*phase*1.26)*axis+ori;
  float L=(.009+a*.116)*(.024+phase*phase)*speed;
  float wide=(.00042+.00167*d*d)*(.44+phase);
  if(seq<=3){
   axis=normalize(vec2(-.96*dir.x-.16*dir.y,-dir.y));
   start=vec2((s-.5)*1.96,(d-.5)*1.19)+axis*(phase-.51)*.45;
   L=(.024+z*.137);
   wide=.00091;
  }
  if(seq==7||seq==8)ori=vec2(.18,.021);
  vec2 x=start+L*sx*axis+vec2(-axis.y,axis.x)*sy*wide;
  gl_Position=vec4(2.*x/ratio,.994,1.);
  float alpha=ss(0.,.26,phase)*ss(1.,.82,phase);
  alpha*=ss(.17,.366,length(start-lens.xy));
  if(seq<=3)alpha*=.23;
  if(seq==9)alpha*=.225;
  if(seq==5)alpha*=.39;
  if(seq==10)alpha*=.08+.73*ss(.31,.94,u);
  if(seq==12)alpha*=.14;
  vec3 color=mix(vec3(.36,.63,.99),vec3(1.,.79,.55),b);
  if(seq==5||seq==6||seq==10)color=mix(vec3(1.,.567,.19),vec3(1.,.9,.56),b);
  val=vec4(color,alpha*.72*ion*(.37+.64*b));
 }
}
