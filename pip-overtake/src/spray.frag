#version 330
in vec4 tint;
out vec4 frag;
void main(){
 vec2 q=gl_PointCoord-.5;
 float d=dot(q,q);
 if(d>.25)discard;
 frag=vec4(tint.rgb,tint.a*(1.-smoothstep(.037,.25,d)));
}
