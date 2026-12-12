in vec2 uv;
uniform vec4 p,lens;
uniform vec3 cam;
uniform mat4 iv,vp;
uniform float t,u;
uniform int seq;
uniform sampler2D colormap,waves,clouds,stars,land,mist,moon,jupiter;
out vec4 frag;
const vec2 aspect=vec2(1.77777778,1.);
const float PI=3.14159265;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float gs(float x){return exp2(-x*x);}
mat2 rot(float x){float a=cos(x),b=sin(x);return mat2(a,b,-b,a);}
float ss(float a,float b,float x){float k=sat((x-a)/(b-a));return k*k*(3.-2.*k);}
vec3 starmap(vec2 q){return texture(stars,(q/aspect)*.64+.5).rgb;}
vec3 splash(vec2 q,float phase){
 float r=length(q);
 float a=texture(clouds,vec2(q.x*.86,q.y*.35-.61*phase)).r;
 float z=exp2(-r*r*13.)*(.2+.8*a);
 return vec3(.916,.977,1.)*z;
}
