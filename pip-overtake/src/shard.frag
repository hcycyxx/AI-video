#version 330
in vec3 stone;
in vec3 color;
flat in float glow;
out vec4 frag;
void main(){
 vec3 n=normalize(cross(dFdx(stone),dFdy(stone)));
 float l=max(0.,dot(n,normalize(vec3(-.83,.61,.326))));
 float k=max(0.,dot(n,normalize(vec3(.73,-.494,.236))));
 vec3 c=color*(vec3(.087,.11,.18)+vec3(.966,.931,.891)*l);
 c+=vec3(.978,.457,.127)*k*.925+vec3(.931,.392,.026)*glow*(.47+.73*l);
 frag=vec4(c,1.);
}
