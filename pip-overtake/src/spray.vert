#version 330
uniform vec4 p,lens;
uniform vec3 cam;
uniform mat4 vp;
uniform float t,width;
uniform int seq;
out vec4 tint;
float rnd(uint n){n^=n>>16u;n*=0x7feb352du;n^=n>>15u;n*=0x846ca68bu;n^=n>>16u;return float(n)/4294967296.;}
float ss(float a,float b,float x){float q=clamp((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q);}
void main(){
 uint id=uint(gl_VertexID);float a=rnd(5u*id),b=rnd(5u*id+1u),s=rnd(5u*id+2u),d=rnd(5u*id+3u),z=rnd(5u*id+4u);
 float time=t>55.?t-60.:t;
 float phase=time;
 float roll=ss(57.,57.87,t)*ss(59.79,58.45,t);
 phase+=roll*.931;
 // Droplet clocks wind backwards together with the seconds hand.
 if(t>55.){float d=abs(t-58.23);phase=(d<.53?.5*(d*d/.53+.53):d)-1.77;}
 float f=fract(a+phase*(1.69+d*1.056)),k=1.-f;
 float side=b<.5?-1.:1.;
 float booster=ss(6.41,7.19,t)*ss(8.51,7.45,t)+ss(56.13,56.75,t)*ss(57.98,57.,t);
 vec3 v=vec3((s<.59?-.671:.64)-f*(5.+3.*s)+.091*(a-.5),p.x+4.*f*k*(.11+1.24*z*z)+.041*d,side*f*(.68+2.*d)+.151*(b-.5));
 v.y+=3.7*booster*f*k*(.68+3.*d);v.z+=side*booster*f*(3.*b);
 vec4 clip=vp*vec4(v,1.);
 float alpha=ss(-26.,-3.,p.x)*k*(.23+.71*z);
 if(clip.w<.72)clip=vec4(2.,2.,2.,1.);
 gl_Position=clip;
 float size=(.009+.025*d*d)*(1.+.69*booster);
 gl_PointSize=clamp(width*size/clip.w,1.,31.);
 tint=vec4(.755+.24*b,.945+.045*d,1.,alpha*ss(.72,1.75,clip.w));
}
