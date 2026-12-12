#version 330
in vec4 val;
in vec2 xy;
out vec4 frag;
void main(){
 float w=1.-abs(xy.y);
 frag=vec4(val.rgb,val.a*w*w*(1.-xy.x));
}
