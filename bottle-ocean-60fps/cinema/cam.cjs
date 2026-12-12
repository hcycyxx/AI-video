/* The Sea Within | Camera score | 96 BPM. Units: seconds, metres, radians.
   A rack of old books, a four-chime music box and the sea folding back into glass. */
const mix=(a,b,f)=>a+(b-a)*f, clamp=v=>Math.min(1,Math.max(0,v));
const ease=f=>{let t=clamp(f);return t*t*(3-2*t)};
const coast=(t,a,b,c=.40)=>{let x=clamp((t-a)/(b-a));return mix(x,ease(x),c)};
module.exports=function camera(t){
 const theta=1.02-t*2*Math.PI/46; const x=-1.25+2.67*Math.cos(theta),z=1.15*Math.sin(theta);
 const dayPhase=.243 + .068*coast(t,0,10,.60)+.373*coast(t,10,33,.30)+.069*coast(t,33,40,.30)+.230*coast(t,40,54,.35)+.046*coast(t,54,60,.75);
 const storm=ease((t-37.25)/2.74)*(1-ease((t-48.22)/1.83));
 const cam=(azimuth,elevation,distance,a,b,c)=>({azimuth,elevation,distance,target:[a,b,c],storm,dayPhase});
 let u;
 if(t<5){
 // Wide: a first light on the Maker's table. Set down, orbit and slide toward the glass.
   u=coast(t,0,5,.46);
   return cam(mix(.277,.012,u),mix(.218,.120,u),mix(14.9,12.58,u),mix(.16,-.08,u),mix(-.26,-.16,u),0);
 }
 if(t<7.5){
   // A brief maker’s mark: wax, rope and a compass; leave on the rightward drift.
   u=coast(t,5,7.5,.36);
   return cam(mix(.704,.275,u),mix(.073,.178,u),mix(6.49,5.47,u),mix(4.171,3.786,u),mix(-.237,-.211,u),.225);
 }
 if(t<11.875){
 // Under sail: camera favours the leeward rig, leaving space for the first breach.
   u=coast(t,7.5,11.875);
   return cam(mix(-.641,-.862,u),.097+.088*Math.cos(u*Math.PI-.35),mix(5.32,5.12,u),x+.20,.426,z+.13);
 }
 if(t<17.5){
 // Reverse on the cut: ship runs across frame; lantern and palms turn in parallax.
   u=coast(t,11.875,17.5);
   return cam(mix(2.75,3.47,u),mix(.075,.385,u),mix(5.51,6.36,u),x-.67,.393,z+.23);
 }
 if(t<22.5){
 // Enter the harbour, rising off the jetty to see the roof and treetops.
   u=coast(t,17.5,22.5,.54);
   return cam(mix(-.52,.564,u),mix(.155,.531,u),mix(5.45,5.98,u),mix(-2.16,-2.06,u),mix(.59,.54,u),-.143);
 }
 if(t<28.75){
 // The submerged reliquary. Glide past anchor, coin-lit chest, fish and jars.
   u=coast(t,22.5,28.75,.375);
   return cam(mix(.264,-.217,u),mix(-.025,-.045,u),3.19-.25*Math.sin(Math.PI*u),mix(-2.97,.72,u),-1.179-.101*Math.sin(Math.PI*u),.70);
 }
 if(t<31.875){
 // Above the masts. Cresting swell at the end of the island.
   u=coast(t,28.75,31.875,.28);
   return cam(mix(-.442,.013,u),mix(.64,.388,u),mix(7.97,7.28,u),mix(-2.67,-2.10,u),.255,0);
 }
 if(t<36.875){
 // Low and close on the whale, the golden hour.
   u=coast(t,31.875,36.875,.445);
   return cam(mix(.116,.146,u),mix(.104,.167,u),4.81-1.24*Math.sin(Math.PI*u),mix(1.900,.792,u),.026+.084*Math.sin(Math.PI*u),.57);
 }
 if(t<41.875){
 // Squall overtakes the island. Let the rocking stopper and the level sea read together.
   u=coast(t,36.875,41.875,.385);
   return cam(mix(-.22,.265,u),mix(.255,.104,u),mix(13.58,12.28,u),mix(-.016,.175,u),-.18,0);
 }
 if(t<45.0){
 // Tight at the bow, brief inky silhouettes under the lightning.
   u=coast(t,41.875,45,.45);
   return cam(mix(.506,.023,u),mix(-.026,.177,u),mix(5.52,5.36,u),x+.25,.43,z-.035);
 }
 if(t<50.0){
 // Skimming back out of the squall as the warm windows take over.
   u=coast(t,45,50,.63);
   return cam(mix(.547,.073,u),mix(.31,.108,u),mix(12.93,8.245,u),mix(.26,-.91,u),mix(-.11,.136,u),.08);
 }
 if(t<55.0){
 // Beacon, crimson stripe, moon and cabin hearth.
   u=coast(t,50,55,.51);
   return cam(mix(-.43,.078,u),mix(.098,.21,u),mix(5.10,5.27,u),mix(-2.49,-2.26,u),.613,-.025);
 }
 // The bottle returns to the room, the ship sails on.
 u=coast(t,55,60,.92);
 return cam(mix(-.145,.295,u),mix(.108,.200,u),mix(10.41,14.875,u),mix(-.704,.121,u),mix(.08,-.26,u),0);
}
