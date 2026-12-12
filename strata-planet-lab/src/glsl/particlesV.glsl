uniform float uT,uSize,uScale,uOn,uSide;
uniform vec2 uC;
attribute vec4 aOrbit;
attribute float aSize;
varying float vAlpha;
varying vec3 vTint;
void main(){
  float speed=.30+.58*aOrbit.y;
  float t=aOrbit.x*6.28318+uT*speed;
  float r=(1.273+3.85*aOrbit.z*aOrbit.z);
  float th=aOrbit.w*6.283185+uT*.085;
  float h=sin(t)*r;
  float x=cos(t)*r;
  float y=h*cos(th);
  float z=h*sin(th);
  vec2 p=vec2(x,y);float c=.918,s=.396;
  p=mat2(c,s,-s,c)*p;
  vec3 pos=vec3(p*uSize+uC,1.);
  float vis=uSide>=0.?smoothstep(-.045,.065,z):1.-smoothstep(-.045,.065,z);
  gl_PointSize=min(22.,max(1.5,(1.95+4.25*aSize*aSize)*uScale*(1.+z*.18)));
  vAlpha=uOn*vis*(.33+.67*aSize)*(.7+.3*sin(t*4.+aSize*82.));
  vTint=mix(vec3(1.,.32,.061),vec3(1.,.88,.58),aSize*aSize);
  gl_Position=projectionMatrix*modelViewMatrix*vec4(pos,1.);
}
