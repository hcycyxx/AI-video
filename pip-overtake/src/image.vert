#version 330
out vec2 uv;
void main(){
 vec2 q=gl_VertexID==0?vec2(0.):(gl_VertexID==1?vec2(2.,0.):vec2(0.,2.));
 uv=q;gl_Position=vec4(2.*q-1.,.999991,1.);
}
