// Strata / Four Shells | original electronic chamber score + procedural foley.
// Every note and transition is scheduled on the same absolute clock as the film.
import {P,hash} from './build.mjs';
import {work,save} from './paths.mjs';
import path from 'node:path';
export const wav=path.join(work,'STRATA.wav');
const sr=P.sampleRate,n=sr*P.duration,tau=2*Math.PI;
const {sin,cos,min,max,abs,exp,floor,pow,round,tanh,sqrt}=Math;
const pitch=k=>440*pow(2,(k-69)/12);
const q=x=>min(1,max(0,x));
const fade=x=>q(x)**2*(3-2*q(x));
const beat=60/120;
export function score(){
 const left=new Float32Array(n),right=new Float32Array(n);
 let state=P.seed^1759943;
 const rng=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
 const noise=()=>2*rng()-1;
 function tone(start,life,gain,pan,play){
   const l=gain*sqrt(.5-.5*pan),r=gain*sqrt(.5+.5*pan);
   const a=round(start*sr),b=min(n,a+round(life*sr));
   for(let i=max(0,a);i<b;i++){
     const t=(i-a)/sr,v=play(t,i)*fade((life-t)*80);
     left[i]+=v*l;right[i]+=v*r;
   }
 }
 function air(start,len,gain,pan,cut=2200,attack=.1,release=.4){
   let lp=0,base=0;
   const c=1-exp(-tau*cut/sr);
   tone(start,len,gain,pan,t=>{
     lp+=c*(noise()-lp);base+=.18*c*(lp-base);
     return (lp-base)*fade(t/attack)*fade((len-t)/release);
   })
 }
 function key(start,key,gain,pan,len=3.4,cut=1.28){
   const w=tau*pitch(key);
   tone(start,len,gain,pan,t=>{
    let a=w*t;
    return fade(t/.008)*exp(-t*cut)*(
      .73*sin(a+.75*exp(-4.7*t)*sin(2.001*a))+.25*sin(a*.9981)+.19*sin(a*2.003)*exp(-1.4*t)
      +.109*sin(a*3.046)*exp(-2.53*t)+.042*sin(a*4.65)*exp(-4.1*t));
   })
 }
 function strings(start,len,key,gain,pan){
   const w=tau*pitch(key),ph=rng()*tau;
   tone(start,len,gain,pan,t=>{
     const s=sin(t*2.86+ph),a=w*t+ph+.121*s;
     return fade(t/min(1.61,.34*len))*fade((len-t)/min(2.42,len*.42))*(.94+.064*s)*(
       .52*sin(a)+.34*sin(a*1.003)+.187*sin(a*1.996)+.113*sin(a*3.007+.12*s));
   })
 }
 function chime(start,note,gain,pan=.0,len=1.46){
   const f=tau*pitch(note);
   tone(start,len,gain,pan,t=>fade(t/.003)*exp(-t*5.4/len)*
     (sin(f*t)+.29*sin(2.408*f*t)*exp(-5*t)+.118*sin(4.009*f*t)*exp(-12*t)));
 }
 function impact(start,base,gain=.33,len=1){
   tone(start,len,gain,0,t=>fade(t/.004)*exp(-5*t/len)*sin(tau*(base*t+1.65*(1-exp(-53*t)))));
   air(start,len*.42,.139,-.13,351,.003,len*.46);
   air(start,.063,.046,.23,6800,.002,.052);
 }
 function sweep(start,end,gain,low,high,pan){
   let a=0;
   tone(start,end-start,gain,pan,t=>{
     let u=t/(end-start);
     a+=tau*(low*pow(high/low,u))/sr;
     return sin(a)*fade(u*2.15)*fade((1-u)*9.2)*(1+.139*sin(121*u));
   })
 }
 // 30 measures at 120 bpm. Each shell pulls another voice into the arpeggio.
 const map={
   D:[38,50,57,64,66,69],A:[33,45,52,59,61,64],Ac:[37,45,52,57,59,64],
   Bm:[35,47,54,57,62,66],G:[31,43,50,57,59,66],Em:[40,47,52,55,62,66],
   Fm:[30,42,49,57,61,64],Ds:[38,45,52,57,62,67],As:[33,45,52,57,62,64],
   Dm:[38,50,57,64,65,69],Bb:[34,46,53,57,62,65],F:[29,41,48,53,57,64],
   C:[36,48,55,62,64,67]
 };
 const changes=['D','Ac','Bm','G','D','As','G','D','Em','Fm','Bm','G','D','As','Bm','Fm','G',
 'Dm','Bb','F','C','Dm','As','G','Bm','A','D','G','Ds','D'];
 for(let bar=0;bar<30;bar++){
   const a=bar*4*beat,notes=map[changes[bar]];
   const heat=bar>=17&&bar<23,strong=bar>=5&&bar<27;
   const room=bar<4?.83:heat?1.1:bar>27?.76:1;
   notes.forEach((note,k)=>strings(a-.64+(k%3)*.062,3.42,note,room*[.195,.105,.098,.079,.071,.059][k],[.04,-.36,.44,-.56,.61,-.19][k]));
   key(a,notes[0]+12,.115,-.04,2.1,1.70);
   if(strong){
     tone(a,1.79,.073,0,t=>sin(tau*(pitch(notes[0])*t+.17*(1-exp(-14*t))))*fade(t/.084)*fade((1.79-t)/.61));
   }
   if(bar>=3&&bar<28){
     const arr=bar%2?[1,2,4,5,3,4,2,3]:[1,3,4,2,5,4,3,2];
     for(let j=0;j<8;j++){
       const t=a+j*.25;
       if(bar<6&&j%2)continue;
       if(bar>=23&&j===3)continue;
       const value=notes[arr[j]]+(heat||bar===22?0:12);
       key(t,value,(.035+.014*(j%4===0)+.007*rng())*room,.58*sin(j*1.258+bar*.34),1.21,4.12);
       if(heat&&j%2)chime(t+.118,notes[4]+24,.024,(-1)**bar*.58,.69);
       if(strong&&j%4===0)impact(t,54.95,.09+.068*heat,.64);
       if(heat&&j%2===0)air(t+.125,.107,.046,-.29,5902,.003,.097);
       if(j===2||j===6){air(t,.225,.035,.31,1917,.02,.21);air(t+.006,.091,.029,.47,4307,.004,.086)}
     }
   }
 }
 const melody=[
   [.18,78],[1.25,76],[2.5,73],[3.25,69],[4.25,71],[5.5,74],[6.15,78],[7.62,83],[8.5,81],[9,78],[10.5,76],
   [12.5,71],[13.25,74],[14,78],[15,81],[16,79],[16.75,76],[18.25,73],[19,69],[20,71],[20.75,78],[21.5,76],
   [22,74],[23.5,71],[24.25,69],[25.5,66],[26,64],[27.25,69],[28.25,71],[29,74],[30,73],[31.5,69],[32.5,67],
   [34,65],[34.75,69],[35.5,74],[36,77],[36.75,81],[37.5,77],[38.25,76],[39.5,72],[40,79],[41,76],[42.5,74],[44.5,69],
   [46,71],[46.75,74],[47.25,78],[48.5,81],[49.5,83],[50,81],[50.75,76],[51.25,73],[52,74],[53.5,78],[54,79],[55.5,74],[56,76],[57,69],[58,74]
 ];
 for(const [start,note]of melody){
   key(start,note,.108+.014*rng(),.29*sin(start*1.86),3.5,1.071);
   if(start>=32&&start<50)strings(start-.1,1.48,note-12,.073,.31);
 }
 // Soft instrument transients share time with the travel ring and layer selector.
 for(const [at,note,pan] of [[.65,81,0],[3.25,73,-.2],[5.8,78,.1],[12.5,83,-.45],[17,79,-.36],[22,78,-.27],[28,78,-.17],[34,81,.49],[40,79,-.23],[45,76,.51],[51.4,81,.17],[55.7,78,.26]]){
   air(at,.085,.158,pan,4380,.004,.07);
   chime(at,note,.111,pan,.67);chime(at+.058,note+7,.039,pan,.52);
   impact(at,156,.076,.095);
 }
 for(let [from,to,g] of [[.64,3,.65],[3.25,5.2,.39],[5.79,11.85,.66],[11.72,12.5,.58],[33.81,39,1],[44.86,49,.89],[51.42,54.5,.49],[55.7,59.73,.48]]){
  const movingOut=(from<1||from===44.86||from===51.42);
  air(from,to-from,.133*g,-.39,1111,(to-from)*.73,(to-from)*.26);
  air(from+.15,to-from,.094*g,.62,1917,(to-from)*.63,(to-from)*.32);
  sweep(from,to,.039*g,movingOut?233:55,movingOut?61:193,-.16);
  if(to<50)impact(to,51,.17*g,.72);
 }
 // A slowly moving subharmonic below the liquid-core passage.
 for(let i=0;i<22;i++){
    const a=34.5+i*.499;
    air(a,1.22,.084,-.62*cos(.82*i),250+78*(i%3),.31,.82);
 }
 sweep(34.01,36.76,.094,41,77,.21);sweep(36.14,39,.086,130,47,-.23);
 air(34.7,10.9,.116,.2,160,2.9,4.6);
 impact(39,49,.26,1.6);impact(46.32,55,.22,1.8);
 chime(58.07,86,.087,.43,2.5);
 // Stereo crossfeed and three decaying room taps.
 let peak=0,l=0,r=0,pl=0,pr=0;
 for(let i=0;i<n;i++){
   if(i>1560){left[i]+=.11*right[i-1560];right[i]+=.132*left[i-1417]}
   if(i>12000){left[i]+=.162*right[i-12000];right[i]+=.159*left[i-12000]}
   if(i>18000){left[i]+=.143*left[i-18000];right[i]+=.157*right[i-18000]}
   const d=i/sr;
   const v=fade(d/.13)*fade((60-d)/1.615);
   l=.9983*l+left[i]-pl;r=.9983*r+right[i]-pr;pl=left[i];pr=right[i];
   left[i]=v*tanh(l*1.64);right[i]=v*tanh(r*1.64);
   peak=max(peak,abs(left[i]),abs(right[i]));
 }
 const data=Buffer.alloc(44+4*n);
 data.write('RIFF');data.writeUInt32LE(data.length-8,4);data.write('WAVEfmt ',8);
 data.writeUInt32LE(16,16);data.writeUInt16LE(1,20);data.writeUInt16LE(2,22);
 data.writeUInt32LE(sr,24);data.writeUInt32LE(sr*4,28);data.writeUInt16LE(4,32);
 data.writeUInt16LE(16,34);data.write('data',36);data.writeUInt32LE(n*4,40);
 const norm=.844*32767/peak;
 for(let i=0;i<n;i++){
   data.writeInt16LE(round(left[i]*norm),44+i*4);
   data.writeInt16LE(round(right[i]*norm),46+i*4);
 }
 save(wav,data);
 return {sr,channels:2,samples:n,music:'Strata / Four Shells · original JS score and foley · no voice',sha256:hash(data)}
}
