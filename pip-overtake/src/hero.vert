#version 330
uniform mat4 vp,model;
uniform vec3 cam;
uniform float reflectY;
in vec3 pos,nor,col;
in vec2 texcoord;
in float kind;
out vec3 world,normal,tint,local;
out vec2 uv;
flat out int surface;
void main(){
 vec4 p=model*vec4(pos,1.);
 world=p.xyz;local=pos;
 normal=normalize(transpose(inverse(mat3(model)))*nor);
 tint=col;uv=texcoord;surface=int(kind+.5);
 if(reflectY<0.)p.y=2.*reflectY-p.y;
 gl_Position=vp*p;
}
