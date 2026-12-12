vec3 sky(vec3 ray,vec3 sun,float h,float time){
 float horizon=sat(1.-abs(ray.y)*1.81);
 float spot=max(dot(ray,sun),0.);
 vec3 day=mix(vec3(.059,.278,.505),vec3(.378,.694,.842),sq(horizon));
 day=mix(day,vec3(.982,.775,.531),sq(horizon)*sat(.283+.813*spot));
 vec3 c=day;
 vec2 q=ray.xz/(abs(ray.y)+.115);
 vec2 travel=vec2(time*.014,h*.136);
 vec4 a=texture(clouds,q*.168+travel);
 vec4 e=texture(clouds,q*.061+travel*.63);
 float cover=ss(.40,.686,a.x*.62+e.r*.55-.06)*(1.-sq(sq(horizon)));
 vec3 dark=vec3(.349,.547,.69);
 vec3 cumulus=mix(dark,vec3(1.,.872,.723),sat(.25+.94*a.y+.33*spot*spot-.25*e.r));
 cumulus+=vec3(.253,.165,.094)*ss(.45,.91,a.z)*sq(spot);
 c=mix(c,cumulus,cover*.77);
 c=mix(c,vec3(.047,.147,.295),h*.83);
 c+=vec3(.974,.521,.246)*(.49*pow(spot,7.)+.67*pow(spot,141.));
 c+=vec3(1.,.826,.527)*ss(.99855,.99957,spot);
 return c;
}
void main(){
 vec2 q=(uv-.5)*aspect;
 vec4 far=iv*vec4(uv*2.-1.,.98,1.);
 vec3 ray=normalize(far.xyz/far.w-cam);
 float time=t>55.3?t-60.:t;
 float rev=ss(56.,57.6,t)*ss(59.81,58.5,t);
 float seaTime=time;
 if(t>55.){float d=abs(t-58.23);seaTime=(d<.53?.5*(d*d/.53+.53):d)-1.77;}
 float h=ss(7.5,10.25,t)*ss(13.,11.,t);
 vec3 sun=normalize(vec3(-.422,.126,-.846));
 float spot=max(dot(ray,sun),0.);
 vec3 c=sky(ray,sun,h,time);
 vec3 horizon=mix(vec3(.637,.795,.847),vec3(1.,.785,.567),sq(sq(spot)));
 c=mix(c,mix(horizon,vec3(.294,.586,.74),h),.62*ss(.078,.0,abs(ray.y)));
 float Y=p.x;
 if(ray.y<.001){
  vec3 hit=cam+ray*((cam.y-Y)/max(.0007,-ray.y));
  vec2 v=hit.xz;
  vec2 ocean=v+vec2(seaTime*16.25,seaTime*1.43);
  float fade=ss(.012,.23,-ray.y);
  vec4 big=texture(waves,ocean*.033+vec2(seaTime*.024,.018*seaTime));
  vec4 mid=texture(waves,ocean*.161+vec2(-.051*seaTime,-.031*seaTime)+.006*big.xy);
  vec4 small=texture(waves,ocean*.645-vec2(.065,0.)*seaTime);
  vec2 sl=(big.xy-.50)*.72+(mid.xy-.50)*.49+(small.xy-.50)*.32;
  sl*=max(.23,fade);
  // A swept, forked wake and contact plumes at the wheels.
  float behind=.64-v.x,tail=max(behind,0.);
  float off=abs(v.y+.098*sin(behind*1.96+time*5.)+.046*(mid.x-.5));
  float surf=ss(-8.,-1.13,Y);
  float wake=gs((off-.182*tail)/(.093+.073*tail))*ss(0.,.29,behind)*ss(17.,3.,behind)*surf;
  float near=gs(off/.32)*gs((v.x+.73)/1.56)*surf;
  sl.y+=.42*sign(v.y)*wake;
  vec3 n=normalize(vec3(sl.y,1.,sl.x));
  vec3 r=reflect(ray,n);
  float fres=pow(1.-max(0.,dot(n,-ray)),4.);
  vec3 body=mix(vec3(.016,.134,.241),vec3(.013,.452,.518),sat(.11+.79*big.z+.22*mid.z+.88*sl.y));
  float g=max(0.,dot(sun,r));float spec=pow(g,58.)+.74*pow(g,470.);
  vec3 specCol=vec3(1.,.71,.395)*spec+vec3(.71,.846,.896)*ss(.868,.94,big.a*.69+mid.z*.44);
  body=mix(body,vec3(.357,.702,.777),.23*ss(.54,.89,mid.z));
  vec3 water=mix(body,horizon,fres*.84)+specCol;
  vec4 mirror=texture(colormap,uv+sl*vec2(.067,.11));
  water=mix(water,mirror.rgb,.56*mirror.a*surf);
  float tire=ss(.0,1.,near)*(.58+.25*big.a);
  water*=1.-.39*tire;
  float foam=sat(wake*1.17+near*.59)*ss(.26,.653,.45*mid.a+.47*small.x+.26*big.z);
  foam+=.37*ss(.712,.88,small.z*.43+mid.z*.46+big.z*.26);
  water=mix(water,vec3(.809,.966,.98)+vec3(.15,.083,.029)*spec,sat(.871*foam));
  float shore=ss(.001,.096,-ray.y)*ss(-180.,-15.,Y);
  c=mix(mix(c,mix(horizon,vec3(.294,.586,.74),h),ss(.001,.044,-ray.y)),water,shore);
 }
 float flare=ss(6.4,7.26,t)*ss(8.53,7.52,t);
 float cone=ss(7.15,7.5,t)*ss(8.74,8.,t);
 vec2 wake=q-lens.xy;
 float fg=texture(clouds,vec2(wake.x*3.1,wake.y*.98+t*1.24)).x;
 float ring=length(vec2(wake.x,wake.y*.78));
 c+=vec3(.46,.72,.8)*flare*gs((ring-(t-6.94)*.95)*39.)*(.21+fg*.78);
 c+=vec3(.62,.872,.98)*cone*ss(-.12,-.52,wake.y)*gs((wake.x+.059)*5.)*fg;
 float launch=ss(7.03,8.77,t)*(1.-ss(10.,11.,t));
 if(launch>.0001){
  vec2 w=rot(.17)*q;
  vec4 pack=texture(clouds,vec2(w.x*.76+.4,w.y*.48+t*.527));
  vec4 streak=texture(clouds,vec2(w.x*.327+.621,w.y*.32+t*.315));
  float bottom=ss(.13,-.43,w.y);
  float bank=ss(.37,.733,pack.r*.57+streak.z*.376+.24*bottom);
  vec3 puff=mix(vec3(.18,.413,.704),vec3(.973,.952,.896),sat(pack.y*.68+.17+.238*pack.r));
  c=mix(c,puff,launch*bank*.86);
  c+=vec3(.09,.24,.335)*launch*gs(w.x*5.2)*ss(.04,-.28,w.y);
 }
 if(t>55.29){
  c+=vec3(.31,.331,.327)*ss(56.19,55.31,t);
  float fold=ss(56.34,56.8,t)*ss(58.12,57.61,t);
  float horizon=length((q-lens.xy-vec2(0.,-.181))*vec2(.77,1.48));
  c+=vec3(.48,.87,1.)*fold*(gs((horizon-(58.1-t)*.544)*61.)+.22*gs((horizon-(58.1-t)*.575)*13.));
 }
 float glare=pow(spot,9.)*gs(ray.y*43.-5.3);
 c+=vec3(.528,.219,.091)*glare;
 frag=vec4(c,1.);
}
