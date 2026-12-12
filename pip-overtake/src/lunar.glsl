vec3 crackedMoon(vec2 q,vec3 c){
 vec4 mo=moonSize(t,seq,u);
 vec2 pr=(q-mo.xy)/mo.z;
 float r=length(pr);
 float outr=length(q-mo.xy);
 vec3 key=normalize(vec3(-.82,.47,.393));
 float gl=1.-ss(1.,1.159,r);
 float above=sat(dot(vec3(pr,0.),key));
 c+=vec3(.448,.675,.846)*(gs((r-1.)*31.)*.55+gs((r-1.)*5.)*.11)*above;
 if(r<=1.){
  vec3 n=vec3(pr,sqrt(max(0.,1.-r*r)));
  vec2 tex=vec2(.478+.016*u+atan(n.x,n.z)/6.283185,.542-asin(clamp(n.y,-1.,1.))/PI);
  vec3 z=texture(moon,tex).rgb;
  vec3 b=normalize(n+vec3((.5-z.y)*.72,(z.z-.5)*.79,0.));
  float d=dot(n,key),v=dot(b,key);
  float source=sat(.184+v*.81)*ss(-.22,.4,d);
  vec3 albedo=vec3(1.02,.963,.858)*z.r;
  vec3 col=albedo*mix(vec3(.095,.122,.197),vec3(1.128,1.114,1.091),pow(source,.641));
  col+=vec3(.25,.398,.537)*(.08+.57*above)*gs((r-1.)*25.);
  col+=vec3(.078,.116,.221)*ss(.72,1.,r)*sq(1.-above);
  float fault=mo.w;
  if(fault>.001){
   vec2 a=texture(clouds,pr*.37+vec2(.57,.83)).ra;
   float theta=atan(pr.y,pr.x);
   float fringe=.247+.019*cos(11.*theta+.39)+.011*sin(23.*theta+1.83)+.167*(a.r-.5)+.014*sin(17.*theta+1.97);
   float raw=r-fault*fringe;
   float norm=min(1.,r/max(.001,fault));
   float fork=theta+sin(r*32.)*.027+(a.x-.5)*.339;
   float line=abs(sin(fork*6.5+.41+.115*sin(17.*r)));
   float sub=abs(sin(12.5*fork+1.93-.18*sin(13.*r)));
   float light=(gs(line*12.)+.56*gs(sub*16.))*ss(.88,.192,norm);
   float lineglow=gs(line*3.3)*ss(.95,.289,norm);
   vec3 core=vec3(1.49,.51,.064),gold=vec3(1.,.836,.23);
   col+=core*(light+.324*lineglow)*1.16;
   col+=core*.68*gs(raw*10.)+gold*.86*gs(raw*64.);
   vec3 cavity=c*1.38+vec3(.272,.066,.022)*gs(raw*18.);
   if(seq==4)cavity=mix(cavity,vec3(1.,.818,.434),ss(18.25,18.53,t));
   col=mix(cavity,col,ss(-.006,.001,raw));
  }
  c=col;
 }
 float pop=seq==4?gs((t-18.115)*7.1):seq==6?ss(21.4,21.,t):gs((t-54.6)*5.6);
 c+=vec3(.91,.587,.18)*pop*(.16+gs(outr*3.1)+gs((q.y-mo.y)*115.)*gs((q.x-mo.x)*1.53));
 if(seq==6||seq==13){
  float phase=seq==6?u:1.-u;
  float shock=gs((outr-mo.z*(.17+2.49*phase))*119.);
  c+=vec3(.79,.562,.332)*shock*.58*(1.-phase)*mo.w;
 }
 return c;
}
void main(){
 vec2 q=(uv-.5)*aspect;
 vec3 c=starmap(rot(.116*sin(1.62*u))*q+vec2(-.052*u,.025));
 if(seq!=5)c=crackedMoon(q,c);
 else{
  vec2 d=q-vec2(.13*sin(u*5.77),.061*cos(u*7.2));
  float r=length(d);
  float angle=atan(d.y,d.x)/(2.*PI)+.5;
  float phase=1./(r+.018);
  vec2 st=vec2(angle*3.+.393*u,.242*phase-2.94*u);
  vec3 topo=texture(moon,st*.652).rgb;
  vec4 a=texture(clouds,st);
  vec3 b=texture(clouds,st*1.73).rgb;
  float rock=.146+.542*a.r+.25*topo.x;
  float rough=ss(.35,.85,topo.y*.75+.42*a.y+.18*b.g);
  vec3 crag=vec3(.171,.145,.147)*rock*(.31+1.3*rough);
  float magma=.53*a.r+.45*b.r+.184*topo.y;
  float vein=gs((magma-.527)*39.);
  float surf=ss(.65,.4,rock);
  float dist=ss(.88,.037,r);
  vec3 metal=vec3(1.24,.286,.044)*(.69*vein+.55*surf+.38*dist)*(.42+.66*a.b);
  float lamp=ss(.05,.74,u)*ss(.052,.232,r);
  c=mix(c,crag+metal+vec3(.76,.448,.06)*pow(dist,4.),ss(.02+.075*u,.059+.161*u,r));
  c+=vec3(1.,.602,.142)*(gs((r-.218-.12*u)*17.)*.25+.128)*lamp;
  float exit=ss(.671,1.,u);float enter=ss(.23,0.,u);
  c+=vec3(1.31,1.21,.88)*(exit*(.282+gs(r*1.4)*1.17)+.93*enter*gs(r*2.1));
 }
 frag=vec4(c,1.);
}
