vec3 sphereEarth(vec2 q,vec3 center,float roll){
 vec2 pr=rot(roll)*(q-center.xy)/center.z;
 float r=length(pr);
 vec3 L=normalize(vec3(-.78,.526,.23)),n=vec3(pr,sqrt(max(0.,1.-r*r)));
 vec3 v=starmap(rot(.11*u)*q+vec2(.014,-.16*u));
 float ice=gs((r-1.)*33.);
 float glint=ss(-.81,.86,dot(pr,L.xy));
 vec3 rim=vec3(.097,.448,1.)*(.4+.87*glint);
 v+=rim*(.47*ice+.317*gs((r-1.)*9.));
 if(r<=1.){
  vec2 tex=vec2(.775+.029*u+atan(n.x,n.z)/6.283185,.46-asin(clamp(n.y,-1.,1.))/PI);
  vec3 base=texture(land,tex).rgb*vec3(.95,1.22,1.45);
  vec3 cloudsX=texture(mist,tex+vec2(.004*t,.001)).rgb;
  base=mix(base,vec3(.917,.938,.969),cloudsX.r*.868);
  float l=dot(n,L); float fres=1.-n.z;
  v=base*(.084+1.11*ss(-.184,.717,l))+rim*(.036+.83*fres*fres);
  v+=vec3(.88,.723,.59)*gs((pr.x+.548)*7.1)*gs((pr.y-.31)*5.4)*.34;
  v+=vec3(.58,.816,1.)*ice*.61*glint;
 }
 return v;
}
void main(){
 vec2 q=(uv-.5)*aspect;
 float z=ss(0.,.989,u);
 float size=.32+2.2*exp(-4.21*z);
 vec2 center=vec2(.041+.27*z,.052-.265*z-size*(1.-z*.87));
 vec3 c=sphereEarth(q,vec3(center,size),-.014-.19*z);
 vec2 d=q-vec2(-.521+.28*z,.136+.148*z);
 float sun=length(d);
 c+=vec3(1.,.733,.46)*(.85*gs(sun*18.)+.67*gs(sun*6.)+.12*gs(sun*3.)+.52*gs(d.y*224.)*gs(d.x*2.8));
 float blue=ss(.51,.0,u);
 vec4 a=texture(clouds,vec2(q.x*.46+.37,q.y*.475+t*.486));
 vec3 blueSky=mix(vec3(.15,.42,.78),vec3(.841,.884,.854),ss(.13,.793,a.r+.14*a.y));
 c=mix(c,blueSky,sat(.59*blue+.105*blue*a.g));
 c+=vec3(.12,.37,.47)*gs((q.x+.19)*9.)*ss(.09,-.61,q.y)*blue;
 frag=vec4(c,1.);
}
