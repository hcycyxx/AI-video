varying vec2 vQ;
void main(){
 vQ=position.xy;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}
