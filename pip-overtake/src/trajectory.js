// "Overtake" — camera angles and relative scales are keyed independently of the rider.
const cuts=[0,3.2,6.25,10.25,14.6,18.35,21,24.5,29.15,33.4,39,44.65,49.5,52.5,55.3];
const camera=new T.PerspectiveCamera(46,16/9,.041,120);
const rad=d=>d*pi/180,span=(t,a,b,u=.32)=>ss(a,a+u,t)*(1-ss(b-u,b,t));
function motion(t){
 let j=cuts.findLastIndex(c=>t>=c),u=(t-cuts[j])/((cuts[j+1]||60)-cuts[j]);
 // Fold the last frame towards the same bike position as the very first.
 let time=t>55.3?t-60:t,loop=ss(58.8,60,t);
 let angle=90,el=10,d=4,fov=46,b=0,X=0,Y=0,yaw=0,tilt=0,pitch=0,fly=0,bank=0,stare=0,crouch=0;
 let lift=ss(6.92,7.94,t),up=ss(7.01,8.4,t);
 let alt=0,wave=.034*sin(time*12.8)+.026*cos(time*6.4)+.023*sin(time*3.25);
 let waterHeight=-1.069-wave;
 let engines=.023+.68*ss(3.5,7.15,t)+.23*ss(6.95,8.2,t);
 if(j<3){
  pitch=.038*sin(7*time)+.023*cos(10*time)-.092*span(t,5.45,6.79)+1.556*lift;
  tilt=.175*sin(time*2.92)*(1-up);
  yaw=.093*sin(time*2.19)*(1-up);
  engines*=.84+.16*sin(time*29);
  alt=.51*lift+Math.pow(max(t-7.07,0),2.42)*8.51;waterHeight-=alt;
  stare=.39*span(t,.02,1.99,.63);
  crouch=.049+.057*span(t,4.6,7.4,.67);
  fly=.98*span(t,7.45,9.94,.83);
 }
 if(j===0){
  angle=tween(t,0,50,1.33,75,3.2,118);
  el=tween(t,0,4,1.35,-7,3.2,13)+1.76*sin(4*t);
  d=tween(t,0,3.24,1.35,3.09,3.2,4.72);
  X=tween(t,0,-.08,1.35,-.151,3.2,-.206);Y=.045-.047*u;
  b=.042*sin(t*3.25);
 }else if(j===1){
  angle=tween(t,3.2,162,4.5,129,6.25,112);
  el=tween(t,3.2,18,4.46,54,6.25,6);d=tween(t,3.2,4.2,4.7,7.1,6.25,3.61);
  X=-.05-.19*ss(3.4,6,t);Y=-.087;b=.23*sin(t*2.6-.5);
  fov=52;
 }else if(j===2){
  angle=tween(t,6.25,87,7.2,98,9.3,115,10.25,91);
  el=tween(t,6.25,3,7.01,-4,8.6,3,10.25,-14);
  d=tween(t,6.25,4.31,7.14,5.66,8.8,6.87,10.25,4.27);
  X=tween(t,6.25,-.32,7.67,.0,10.25,-.09);Y=tween(t,6.25,.0,7.58,-.21,9.77,.01,10.25,.14);
  b=.038*sin(t*3)+.159*up;fov=49+4*up;
 }else if(j===3){
  angle=78+48*ss(10.3,14.6,t);d=tween(t,10.25,3.94,12.59,6.99,14.6,4.27);el=7+5*sin(6*u);
  b=-.25+.53*u;pitch=tween(t,10.25,1.48,11.78,1.24,13.92,.35,14.6,.16);
  fly=.84*span(t,10.56,13.93,.73);X=-.19;Y=.06-.11*cos(u*TAU);
 }else if(j===4){
  angle=tween(t,14.6,135,16.47,171,18.35,155);d=tween(t,14.6,4.3,16.7,6.2,18.35,4.4);el=13+4*sin(t*2);
  b=.14*sin(5.9*u);pitch=.121*sin(3*u);X=-.27+.21*u;Y=-.211+.066*u;tilt=.14*sin(t*4);crouch=ss(17.2,18.4,t)*.1;
 }else if(j===5){
  angle=tween(t,18.35,34,19.45,63,21,127);el=-3+17*u;d=tween(t,18.35,4.65,19.56,3.75,21,5.08);
  b=.39*sin(u*6);pitch=.218*sin(t*4.2);tilt=.65*sin(t*5);crouch=.127;
  X=-.185*sin(u*pi);Y=.04*sin(u*6);
 }else if(j===6){
  angle=23+74*ss(21.17,24.5,t);d=tween(t,21,7.25,22.1,4.08,24.5,4.13);el=13*cos(5.6*u);
  b=-.17+.24*sin(u*5.1);
  X=.42-.63*u;Y=.023+.115*sin(5.75*u);
  pitch=TAU*ss(21.83,23.87,t)+.169*sin(u*8.1);tilt=.22*sin(u*11);fly=span(t,22,23.86,.48);
 }else if(j===7){
  angle=105+52*ss(24.5,29.15,t);d=tween(t,24.5,3.6,26.8,7.05,29.15,5.27);el=12*cos(5.5*u);
  b=.21-.47*sin(u*5.1);
  X=-.19-.084*sin(u*5.17);Y=.251*sin(5.24*u-.81);
  pitch=.27*cos(u*6.6);tilt=.36*sin(u*8);crouch=.053;
 }else if(j===8){
  angle=173-69*ss(29.15,33.4,t);d=tween(t,29.15,4.61,30.6,6.29,32.5,5.34,33.4,4.08);el=18*sin(u*5);
  b=-.24+.34*sin(u*4.9);tilt=TAU*ss(29.99,31.91,t);
  X=.196*cos(u*5)-.05;Y=.176*sin(5.4*u-1.27)+.069;
  pitch=.12*cos(u*7.6);
 }else if(j===9){
  angle=71+85*ss(33.5,39,t);d=tween(t,33.4,3.53,35,5.35,37.62,9.12,39,8.42);el=-6+18*sin(u*4.07);
  b=.061-.11*sin(u*4.94);
  X=-.14-.252*ss(33.4,36.19,t);Y=-.064-.148*u;
  pitch=.24*sin(u*4.1);fly=span(t,35.65,38.79,.89);stare=-.22*cos(u*5);
  engines=.69-.46*u;
 }else if(j===10){
  angle=tween(t,39,107,40.81,145,43.4,173,44.65,185);el=14*cos(u*7.43);
  b=-.15+.49*sin(u*5.14);
  d=tween(t,39,4.32,41.1,3.98,43.47,6.39,44.65,8.8);
  X=-.38*(1-u);Y=-.21+.134*sin(7.032*u);pitch=.075+.18*sin(6*u);tilt=.376*sin(u*11);
  engines=.13+.87*ss(39.27,42.18,t);crouch=.104*ss(39,43,t);
 }else if(j===11){
  angle=tween(t,44.65,169,46.8,113,49.5,32);
  el=21*sin(u*6);b=.72*cos(6*u);
  X=.12-.23*sin(6*u);Y=.088*sin(u*6.39)+.018;d=tween(t,44.65,6.52,46.96,3.66,48.8,4.42,49.5,6.13);
  pitch=.16*sin(u*11.2);fly=span(t,46.73,49.81,.75);
  tilt=TAU*ss(44.86,46.65,t);crouch=.05;
 }else if(j===12){
  angle=tween(t,49.5,34,51.6,89,52.5,101);
  d=tween(t,49.5,5.95,50.22,4.64,52.5,6.72);el=12*cos(4*u);
  b=.16-.31*u;pitch=.3-.63*u;tilt=.46*sin(u*8);X=-.192+.21*u;Y=.086;fly=1-.71*u;
  engines=.68*(1-u);
 }else if(j===13){
  angle=91+51*ss(52.5,55.3,t);d=5.48+2.75*sin(u*2.86);el=6+14*cos(4*u);X=-.51+.21*u;Y=.16*cos(3*u);
  pitch=-.2+.21*sin(6*u);engines=.195;
 }else{
  angle=tween(t,55.3,145,56.7,102,58.6,29,60,50);
  el=tween(t,55.3,29,56.9,5,58.6,-4,60,4)+1.76*sin(4*time)*loop;
  X=tween(t,55.3,-.135,56.9,-.26,58.6,.021,60,-.08);Y=tween(t,55.3,-.11,57.23,.08,58.14,-.02,60,.045);
  b=.042*sin(time*3.25);d=tween(t,55.3,6.47,57.1,4.66,58.1,3.88,60,3.24);
  pitch=-(1-ss(55.3,56.95,t))*1.06+.038*sin(7*time)+.023*cos(10*time);
  alt=3.95*max(56.9-t,0)**2;waterHeight-=alt;
  tilt=.175*sin(time*2.92);yaw=.093*sin(time*2.19);
  fly=1-ss(55.4,57,t);engines=.023+.79*(1-ss(55.3,57,t));
  crouch=.049+.086*span(t,56.61,57.53,.25);
 }
 if((j<3||j===14)&&alt<5){
  // Snug contact patch up to the rotation of the nose.
  let h=(.695*cos(pitch)+.66*abs(sin(pitch)))*cos(tilt)+.375;
  waterHeight=-h+.052+wave*.69-alt;
 }
 let jerk=.073*span(t,18.06,18.84,.32)+.085*span(t,20.62,21.66,.26)+.04*span(t,6.92,8.15,.41)+.059*span(t,43.65,45.21,.31)+.036*span(t,56.72,57.12,.167);
 X+=jerk*.52*sin(72*t);Y+=jerk*.48*cos(65.2*t);
 spin.rotation.set(tilt,yaw,pitch,'YZX');
 follow.position.set(0,0,0);
 let pedal=-11.03*time-.31*sin(time*4);
 if(j>=12&&j<14)pedal=11.03*(t-49.5)+.31*sin((t-49.5)*4);
 for(let q of wheels)q.rotation.z=pedal*4.71+.58*sin(.64*time);
 crank.rotation.z=pedal;
 bird.position.y=1.124+.021*sin(pedal*2)-crouch;
 bird.position.x=-.207-.042*sin(.76*time)-.072*fly;
 bird.rotation.z=-.053+.045*sin(time*6)+.051*fly+.16*stare;
 head.rotation.z=-.012+.022*cos(pedal*2)+.033*sin(5*time)+.12*fly;
 head.rotation.y=-stare-.089*sin(4.23*time);
 bill.rotation.z=-.11+.027*sin(4*time)+.037*fly;
 for(let {s,thigh,shin,foot} of legs){
  let f=[-.085+.151*cos(pedal)*s,.385+.151*sin(pedal)*s,s*.169],hip=[bird.position.x+.04,bird.position.y-.079,.153*s];
  let knee=[.108+.061*cos(pedal)*s,(hip[1]+f[1])*.5+.13,.184*s];
  along(thigh,hip,knee);along(shin,knee,f);foot.position.set(...f);foot.rotation.z=.12*sin(pedal)*s
 }
 for(let {s,arm,hand} of wings){
  let e=fly,h=[bird.position.x+.159,bird.position.y+.213,.229*s],mid=[mix(.24,-.155,e),mix(bird.position.y+.096,bird.position.y+.46+.092*sin(11*time),e),mix(.391,.879,e)*s];
  let end=[mix(.526,-.29,e),mix(1.03,bird.position.y+.433+.327*sin(11*time-.84),e),mix(.346,1.601,e)*s];
  along(arm,h,mid);along(hand,mid,end)
 }
 for(let j=0;j<ribbons.length;j++){
  let w=ribbons[j];
  for(let i=0;i<w.length;i++){
   w[i].rotation.z=(i===0?-.242+.101*j+.114*sin(time*7):.114*sin(time*15-i*1.27+j))+.045*sin(time*11+.6*i);
   w[i].rotation.y=(i===0?-.22+j*.49:.083*cos(time*9-i*1.05));
   w[i].rotation.x=.094*sin(time*8-i*.82)
  }
 }
 let ca=cos(rad(angle)),sa=sin(rad(angle)),yy=sin(rad(el)),rr=sqrt(1-yy*yy);
 camera.position.set(ca*d*rr,yy*d,sa*d*rr);
 camera.up.set(0,1,0);camera.lookAt(V());camera.rotateZ(b);
 camera.fov=fov;camera.updateProjectionMatrix();camera.projectionMatrix.elements[8]=-X;camera.projectionMatrix.elements[9]=-Y;
 camera.updateMatrixWorld();scene.updateMatrixWorld(true);
 let proj=camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse),inv=proj.clone().invert();
 return {t,j,u,cam:camera.position.toArray(),vp:proj.elements,iv:inv.elements,p:[waterHeight,pitch,engines,fly],lens:[X*8/9,Y*.5,d,b],mat:objects.flatMap(o=>o.matrixWorld.elements)}
}
