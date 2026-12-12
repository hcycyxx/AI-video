varying float vAlpha;
varying vec3 vTint;
void main(){
 vec2 p=gl_PointCoord*2.-1.;
 float s=dot(p,p);
 if(s>1.)discard;
 gl_FragColor=vec4(vTint,vAlpha*(exp(-s*3.74)+.8*exp(-s*12.)));
}
