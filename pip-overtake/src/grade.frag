#version 330
in vec2 uv;out vec4 frag;
uniform sampler2D beauty;
uniform int seq;
uniform float t;
uniform vec4 lens;
void main(){
 vec2 off=uv-.5;
 vec3 b=texture(beauty,uv).rgb;
 vec3 lo=textureLod(beauty,uv,3.).rgb;
 vec3 hi=textureLod(beauty,uv,5.).rgb;
 float glow=smoothstep(7.,10.,t)*(1.-smoothstep(55.,57.1,t));
 vec3 haze=max((.59*lo+.41*hi)-.33,vec3(0.));
 vec3 c=b+haze*(.132+.39*glow);
 c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.073);
 c=1.037*c-.019;
 c*=1.022-.307*dot(off,off);
 vec3 d=1.-max(c-.85,vec3(0.));
 c=mix(c,1.0-.15*exp2(-max(c-.85,vec3(0.))*10.),smoothstep(.85,1.06,c));
 frag=vec4(clamp(c,0.,1.),1.);
}
