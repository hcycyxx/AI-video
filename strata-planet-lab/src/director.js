// The scripted exhibition uses the same scene, axes, range and controls as the site.
// Every channel is a pure function of the 60 Hz presentation timestamp.
const timing=(t,a,b)=>smooth(a,b,t);
function exhibit(t){
 const s=(a,b)=>smooth(a,b,t);
 const w=(a,b,c,d)=>s(a,b)-s(c,d);
 let open=.60-.60*s(.65,3.0)+.98*s(5.8,11.85)-.22*s(16,19.25)+.24*s(20.6,23.7)-.43*s(47.4,50.52)-.57*s(51.4,54.5)+.60*s(55.7,59.7);
 const diving=w(34.0,39.,45.,49.);
 const layer=t<12.5?0:t<17?1:t<22?2:t<28?3:t<34?4:t<40?3:t<47?4:0;
 const sub= t<12.5?'':t<17?'':t<22?'':t<28?'':t<34?'':t<40?'':t<47?'':'';
 const spin=-.81+.146*t+1.06*s(2.7,5.42)+.48*s(11,16)+1.04*w(21,31,38,46)+.9*s(51,56);
 const angle=-.015+.08*sin(t*.61)+.16*w(12.5,16.5,17,19)-.18*w(22.4,25.7,28.2,31);
 const lean=-.12+.097*sin(t*.38)+.245*w(13.75,18,19.5,24.8)+.23*w(30,34,45,50);
 const zoom=1.+.112*w(0,1.9,3.3,5.25)+.043*w(8.8,12.3,15.2,17.2)+.046*w(17,18.5,19.5,21.3)+.067*w(25,29,32,34)+.167*w(34,38,40,44)+.07*w(50,53.3,54.1,56.1);
 const x=.055*sin(t*.39)+.086*w(9,12,14,17)-.135*w(25,29,32,34);
 return {t,open:clamp(open),spin,angle,lean,dive:diving,layer,zoom,x,y:-.02*sin(t*.63),sub};
}
function pointer(t,s,layout){
 const p=$('#pointer');let x=0,y=0,a=0,k=1;
 for(const el of $$('.active'))el.classList.remove('active');
 function touch(b,at,target=0){
   const phase=t-at;
   if(phase<-.66||phase>1.)return;
   const e=$(b),r=e.getBoundingClientRect(),q=smooth(-.66,-.015,phase);
   x=r.x+r.width*.5+82*(1.-q);y=r.y+r.height*.5-52*(1.-q);
   a=smooth(-.66,-.2,phase)*(1.-smooth(.28,.90,phase));k=1.0-.36*exp(-phase*phase*80);
   if(abs(phase)<.23)e.classList.add('active');
 }
 const {cx,cy,base}=layout;
 function finger(at,end,dx,dy,dor=0){
   const phase=t-at;if(phase<-.5||t>end+.6)return;
   const turn=smooth(at,end,t);
   x=cx+base*(dx*(turn-.5)+dor);y=cy+base*dy*(turn-.5);
   a=smooth(at-.52,at,t)*(1.-smooth(end,end+.51,t));k=.90+.125*(1.-smooth(0,.2,phase));
 }
 finger(.65,3,-.9,.04);finger(3.25,5.20,.025,-.94);finger(5.8,11.85,1.42,-.09);
 function rail(a0,a1){
   if(t<a0-.53||t>a1+.51)return;
   const r=$('#range').getBoundingClientRect();x=r.x+10+s.open*(r.width-20);y=r.y+r.height/2;
   a=smooth(a0-.53,a0,t)*(1.-smooth(a1,a1+.5,t));k=1.23;
 }
 rail(51.4,54.5);rail(55.7,59.7);
 for(let [at,i] of [[12.5,1],[17,2],[22,3],[28,4],[40,4]])touch('[data-layer="'+i+'"]',at);
 touch('#dive',34);touch('#dive',45);
 p.style.display=a>.001?'flex':'none';p.style.left=x+'px';p.style.top=y+'px';p.style.opacity=String(a);
 p.style.transform='translate(-50%,-50%) scale('+k+')';
}
