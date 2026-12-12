// Independent temporal stages share one moon geometry.
vec4 moonSize(float t,int seq,float u){
 if(seq==4){
  float k=pow(u,3.6);
  return vec4(.273-.239*k,.141-.19*k,.098+.091*u+.952*pow(u,6.),clamp((t-17.865)*2.175,0.,1.));
 }
 if(seq==6){
  float k=1.-exp(-3.74*u);
  return vec4(.013-.342*k,.051+.074*u,.234+1.15*exp(-5.33*u),1.);
 }
 if(seq==13){
  float m=clamp((54.75-t)*.48,0.,1.);
  return vec4(.04+.226*u,.022+.045*u,.381-.115*u,m*m*(3.-2.*m));
 }
 return vec4(.0,.0,.38,1.);
}
