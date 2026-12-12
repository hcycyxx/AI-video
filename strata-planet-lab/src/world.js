const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const {sin,cos,sqrt,PI,atan2,min,max,pow,round,floor,abs,exp}=Math, tau=2*PI;
const clamp=(v,l=0,h=1)=>max(l,min(v,h)),mix=(a,b,t)=>a+(b-a)*t;
function smooth(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
function randgen(seed){let s=seed;return ()=>((s=(Math.imul(1664525,s)+1013904223)>>>0)/4294967296)}
const $stage=$('#app'),$planet=$('#earth'),$back=$('#back'),$overlay=$('#overlay');
const back=$back.getContext('2d',{alpha:false}),fx=$overlay.getContext('2d');
const scene=new THREE.Scene(), camera=new THREE.OrthographicCamera(-1,1,1,-1,.1,200);
camera.position.z=20;
const filmMode=new URLSearchParams(location.search).has('render');
const motion=matchMedia('(prefers-reduced-motion: reduce)');
const portrait=matchMedia('(max-aspect-ratio:11/10),(max-width:760px) and (min-height:520px)');
let W=1,H=1,dpr=1,phone=false;
function makeTile(){
 // Tiled fractal field and Voronoi facets. Values are model data, not a raster asset.
 const size=512,random=randgen(project.seed+713),out=new Uint8Array(size*size*4);
 const waves=[];
 for(let d=4;d<=size;d*=2){
   const arr=Float32Array.from({length:d*d},random);
   waves.push((x,y)=>{
     const X=x*d/size,Y=y*d/size,l=floor(X),u=floor(Y),r=(l+1)%d,v=(u+1)%d;
     const a=smooth(0,1,X-l),b=smooth(0,1,Y-u);
     return mix(mix(arr[u*d+l],arr[u*d+r],a),mix(arr[v*d+l],arr[v*d+r],a),b);
   });
 }
 const d=34,cells=Array.from({length:d*d},()=>[random(),random(),random()]);
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
   let sum=0,weight=1,norm=0,ridge=0,detail=0,k=0;
   for(const noise of waves){
     const a=noise(x,y);
     sum+=weight*a;norm+=weight;
     if(k>0)ridge+=pow(1.-abs(a*2.-1.),3.)*weight;
     if(k>=4)detail+=a*.25;
     k++;weight*=.78;
   }
   const i=(y*size+x)*4;
   out[i]=round(clamp(.5+1.4*(sum/norm-.5))*255);
   out[i+1]=round(clamp(1.68*ridge/(norm-1))*255);
   out[i+2]=round(clamp(.5+1.63*(detail-.5))*255);
   let f=9,g=0;const X=x/size*d,Y=y/size*d;
   for(let U=floor(Y)-1;U<=floor(Y)+1;U++)for(let L=floor(X)-1;L<=floor(X)+1;L++){
     const p=cells[(U+d)%d*d+(L+d)%d],dx=X-L-p[0],dy=Y-U-p[1],h=dx*dx+dy*dy;
     if(h<f){f=h;g=p[2]}
   }
   out[i+3]=round(g*255);
 }
 const t=new THREE.DataTexture(out,size,size);
 t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;
 t.generateMipmaps=true;t.needsUpdate=true;
 return t;
}
async function texture(uri){
 const el=new Image(); el.src=uri; await el.decode();
 const t=new THREE.Texture(el);t.wrapS=THREE.RepeatWrapping;t.flipY=true;t.needsUpdate=true;return t;
}
const gl=$planet.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true,depth:true});
if(!gl)throw Error('WebGL 2 unavailable');
const R=new THREE.WebGLRenderer({canvas:$planet,context:gl,alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true});
R.setClearColor(0,0); R.autoClear=true;
const [day,cloud,night,tile]=await Promise.all([texture(imgs.earth),texture(imgs.cloud),texture(imgs.night),makeTile()]);
const layers=[1,.948,.545,.222], offsets=[-.644,.052,.735,1.423];
const uni=o=>Object.fromEntries(Object.entries(o).map(([key,value])=>[key,{value}]));
const planes=layers.map((rr,i)=>{
 const uniforms=uni({uDay:day,uNight:night,uCloud:cloud,uTile:tile,uTime:0,uSlice:1,
   uInner:i<3?layers[i+1]/rr:0,uSpin:0,uTilt:0,uAxis:new THREE.Vector3(),uRot:new THREE.Matrix3(),
   uFocus:0,uRadius:rr,uDepth:0,uSpread:0,uDive:0,uWidth:0});
 const mat=new THREE.ShaderMaterial({defines:{SHELL:i},depthTest:true,depthWrite:true,uniforms,vertexShader:shaders.quad,fragmentShader:shaders.slice});
 const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),mat);
 m.frustumCulled=false;m.renderOrder=i;
 scene.add(m);return m;
});
const rand=randgen(project.seed);
const dust=Array.from({length:1150},()=>[rand(),rand(),rand(),rand()]);
const streaks=Array.from({length:62},()=>[rand(),rand(),rand(),rand()]);
const cloudField=Array.from({length:74},()=>[rand(),rand(),rand(),rand()]);
const geometry=new THREE.BufferGeometry();
const count=2650;
geometry.setAttribute('position',new THREE.BufferAttribute(new Float32Array(count*3),3));
geometry.setAttribute('aOrbit',new THREE.BufferAttribute(Float32Array.from({length:count*4},rand),4));
geometry.setAttribute('aSize',new THREE.BufferAttribute(Float32Array.from({length:count},rand),1));
const particles=[-1,1].map(side=>{
 const mat=new THREE.ShaderMaterial({uniforms:uni({uT:0,uScale:1,uSize:1,uC:new THREE.Vector2(),uSide:side,uOn:0}),
   vertexShader:shaders.particlesV,fragmentShader:shaders.particlesF,transparent:true,blending:THREE.AdditiveBlending,
   depthTest:false,depthWrite:false});
 const m=new THREE.Points(geometry,mat);m.frustumCulled=false;m.renderOrder=side*20;scene.add(m);return m;
});
function size(){
 W=$stage.clientWidth;H=$stage.clientHeight;phone=portrait.matches;
 dpr=min(devicePixelRatio||1,2.25,2700/W,2600/H);
 const w=round(W*dpr),h=round(H*dpr);
 R.setSize(w,h,false);
 camera.left=0;camera.right=W;camera.top=H;camera.bottom=0;camera.updateProjectionMatrix();
 for(const c of [$back,$overlay]){c.width=w;c.height=h}
 for(const c of [back,fx])c.setTransform(dpr,0,0,dpr,0,0);
}
function halo(g,x,y,r,rgb,a,s=0){
 if(a<=.001||r<.01)return;
 const h=g.createRadialGradient(x,y,s*r,x,y,r);
 h.addColorStop(0,'rgba('+rgb+','+a+')');
 h.addColorStop(.49,'rgba('+rgb+','+a*.255+')');
 h.addColorStop(1,'rgba('+rgb+',0)');
 g.fillStyle=h;g.fillRect(x-r,y-r,r*2,r*2);
}
function line(ctx,pts,style,width=1){
 ctx.beginPath();for(let k=0;k<pts.length;k+=2)ctx.lineTo(pts[k],pts[k+1]);ctx.strokeStyle=style;ctx.lineWidth=width;ctx.stroke();
}
function arc(c,x,y,r,start,end,style,w=1){
 c.beginPath();c.arc(x,y,r,start,end);c.strokeStyle=style;c.lineWidth=w;c.stroke()
}
function drawingState(s){
 const h=$('.dock').offsetTop,w=W,small=H<525;
 const base=phone?min((h-(H*.10+98)-106)*.48,W*.422):min(H*(small?.27:.333),W*.229);
 const span=phone?min(W*.28,base*.88):base*.86;
 const spread=smooth(.46,1,s.open),breach=smooth(.0,.485,s.open), dive=s.dive;
 const hold=smooth(.09,.77,dive),tk=phone?-.12:-.218;
 const rad=base*mix(1,span/base,spread)*s.zoom;
 const h0=phone?(max(78,H*.10)+88+h-108)*.5:H*(small?.437:.443);
 const cx=(phone?.5:.60)*w+s.x*base,cy=h0+s.y*base;
 const pitch=clamp(.55+s.lean+.042*sin(s.t*.39),.32,.905),yaw=tk+.073*sin(s.t*.244)+s.angle;
 const q=sqrt(1.-pitch*pitch),ax=new THREE.Vector3(q*cos(yaw),-q*sin(yaw),pitch);
 const skew=phone?.88:1;
 const diveR=base*mix(.19,phone?.74:.79,smooth(.12,.97,dive));
 const objs=layers.map((v,i)=>{
   const slide=spread*offsets[i]*skew;
   let x=cx+slide*cos(yaw)*rad,y=cy+slide*sin(yaw)*rad,r=rad*v;
   if(i===3){
     x=mix(x,cx+base*.045*cos(s.t*.40),hold);y=mix(y,cy+base*.036*sin(s.t*.28),hold);
     r=mix(r,diveR*s.zoom,hold);
   }else{
     x-=hold*(2.5+(.84*i))*W;y+=hold*(.34-.12*i)*H;r*=1.+hold*2.2;
   }
   return {x,y,r,slice:i===3?2.5:(1.015-(1.015+.03)*breach)/v,layer:i};
 });
 return {cx,cy,w,h,base,rad,objs,ax,spread,breach,dive,hold,yaw};
}
function bgs(s,l){
 const {t}=s,{cx,cy,base,objs,ax,spread,hold,dive,rad,yaw}=l;
 const heat=smooth(.035,.8,dive);
 back.fillStyle='#040811';back.fillRect(0,0,W,H);
 back.globalCompositeOperation='lighter';
 halo(back,cx-.35*base,cy-1.0*base,W*.65,'31,65,107',.45*(1.-heat*.75));
 halo(back,cx-.8*base,cy+.12*base,base*2.2,'11,52,113',.32*(1.-heat));
 halo(back,W*.94,H*.36,base*1.55,'33,46,79',.32);
 if(heat>0){
   halo(back,cx,cy,W*(phone?1.4:.7),'80,14,4',heat*.76);
   for(let i=0;i<11;i++) {
     const f=cloudField[i],a=t*.090+tau*f[0],r=base*(1.3+.56*sin(a*2.+i)); 
     halo(back,cx+r*cos(a),cy+r*sin(a),base*(.52+f[1]*.85),'100,38,8',heat*(.12+.33*f[3]));
   }
 }
 for(let i=0;i<dust.length;i++){
   const d=dust[i],r=1+d[2]*d[2]*(phone?.65:1.08),x=(W*d[0]+(2.9+d[3]*5.8)*t+s.spin*d[3]*8+2*W)%W,y=d[1]*H+sin(t*.12+i)*6;
   const lum=(.25+.49*d[2])*(.82+.18*cos(t*1.69+i))*(1.-heat*.57);
   if(i%13===0)halo(back,x,y,r*4,'103,171,255',lum*.32);
   back.fillStyle='rgba(204,223,255,'+lum*.8+')';back.fillRect(x,y,r*.86,r*.86);
 }
 const e=objs[0],u=objs[2];
 if(e.x>-2*e.r){
   halo(back,e.x-.23*l.breach*e.r,e.y,e.r*1.58,'22,112,236',.25,.49);
   halo(back,e.x,e.y,e.r*1.10,'71,169,245',.39*(1.-l.breach),.82);
   halo(back,e.x-.62*e.r,e.y-.80*e.r,.54*e.r,'53,148,255',.46);
   halo(back,e.x-.612*e.r,e.y-.79*e.r,.24*e.r,'158,209,255',.52);
   halo(back,e.x-.612*e.r,e.y-.79*e.r,.053*e.r,'218,241,255',.86);
 }
 const o=objs[3];
 if(l.breach>.22){
   halo(back,o.x,o.y,o.r*(hold?2.9:2.1),'234,77,8',min(1.,.64*l.breach),.29);
   if(l.spread>0)halo(back,u.x,u.y,u.r*1.45,'255,81,11',.51*l.spread,.45);
 }
 back.save();back.translate(cx,cy);back.rotate(yaw);
 const scale=phone?.93:1.;
 const r=rad*(1.125+.525*spread)*scale;
 const weight=(1.-heat)*.9;
 if(weight>0){
   back.globalAlpha=weight;
   for(const a of [r,r*1.04])arc(back,0,0,a,0,tau,'rgba(158,204,242,.17)',.8);
   for(let i=0;i<180;i++){
     let x=cos(i*PI/90+t*.021),y=sin(i*PI/90+t*.021),b=r*1.04;
     let w=i%15===0?12:i%5===0?7:3;
     line(back,[b*x,b*y,x*(b+w),y*(b+w)],i%15?'#a2bada5e':'#c8e7ffbf',i%15?1:1.35)
   }
   let a=-1.45+.22*t;
   arc(back,0,0,r,a-.27,a,'#b9deffaf',1.3);
   halo(back,r*cos(a),r*sin(a),12,'103,176,255',.54);
   arc(back,0,0,r*1.04,a+2.8,a+3.31,'#ffc37cce',1.5);
   back.beginPath();back.ellipse(0,0,rad*(1.66+.42*spread),rad*.342,0,0,tau);back.strokeStyle='#c3dffe55';back.stroke();
   for(const sign of [-1,1]){
     const end=sign*(1.47+.6*spread)*rad;
     line(back,[0,0,end,0],'#cadaef60',.8);line(back,[end,-5,end,5],'#cadcf999',1.2);
   }
 }
 back.restore();back.globalCompositeOperation='source-over';
}
function front(s,l){
 fx.clearRect(0,0,W,H);const {t}=s,{cx,cy,base,objs,ax,spread,hold,dive,rad,yaw}=l;
 const c=objs[3];
 fx.save();fx.globalCompositeOperation='lighter';
 if(hold>.02){
   const r=c.r;
   for(let i=0;i<streaks.length;i++){
     const [u,v,a,b]=streaks[i],ang=(u*2.-1.)*1.46+.32*cos(.21*t+a*6.),width=(1.3+v*2.1)*r,height=(.24+b*1.25)*r;
     let p=t*(.18+.24*a)*(i%2?1:-1)+tau*v;
     fx.beginPath();fx.ellipse(c.x,c.y,width,height,ang,p,p+.35+1.85*u);
     fx.lineWidth=.6+.85*(i%4===0);fx.strokeStyle='rgba(255,151,64,'+(.09+.26*b)*hold+')';fx.stroke();
     const x=c.x+width*cos(ang)*cos(p)-height*sin(ang)*sin(p),y=c.y+width*sin(ang)*cos(p)+height*cos(ang)*sin(p);
     halo(fx,x,y,3+v*7,'255,175,69',hold*.68);
   }
 }
 if(l.breach>.37){
   const a=smooth(.37,.5,l.breach)*(.53+.14*sin(t*1.43));
   halo(fx,c.x,c.y,c.r*1.81,'255,109,15',a*.21,.48);
   halo(fx,c.x-.11*c.r,c.y-.27*c.r,c.r*1.1,'255,201,77',a*.085);
 }
 fx.restore();
 const shown=smooth(.10,.68,spread)*(1.-smooth(0,.083,hold));
 if(shown>.005){
   fx.save();
   fx.font=(phone?'500 13px ':'500 '+clamp(round(W*.01),14,19)+'px ')+'"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
   fx.textAlign='center';fx.textBaseline='middle';
   const factors=[-.77,-.27,-.29,.12], names=['地壳','地幔','外核','内核'];
   for(let i=0;i<4;i++){
     const o=objs[i],x=o.x+o.r*factors[i],dir=i%2===0?-1:1,
       y=o.y+dir*o.r*sqrt(1-factors[i]*factors[i])*.938;
     const ty=clamp(y+dir*(phone?37:54),phone?H*.10+99:88,$('.dock').offsetTop-(phone?129:79));
     const tx=clamp(x+((i-1.5)/1.5)*(phone?7:11),25,W-26);
     const emph=s.layer===i+1,col=emph?'#ffcc8e':'#e2ebf7';
     fx.globalAlpha=shown*(emph||!s.layer?1:.78);
     line(fx,[x,y,x,y+dir*8,tx,ty-dir*13],col,1.);
     fx.beginPath();fx.arc(x,y,3.5,0,tau);fx.fillStyle=col;fx.fill();
     fx.shadowColor='#071322';fx.shadowBlur=5;
     fx.fillText(names[i],tx,ty);fx.shadowBlur=0;
   }fx.restore();
 }
}
function drawScene(s){
 const l=drawingState(s);
 bgs(s,l);
 const rot=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(.31+s.angle,-1.60+s.spin,.127,'YXZ'));
 for(let i=0;i<4;i++){
   const o=l.objs[i],m=planes[i],u=m.material.uniforms;
   m.visible=o.x+o.r>=0&&(i===0||o.slice<1.00001||i===3);
   // Until a cut reaches an inner layer no front part of that sphere is exposed.
   if(i===3&&s.dive<.002&&l.objs[0].slice>layers[3])m.visible=false;
   m.position.set(o.x,H-o.y,0);
   m.scale.set(o.r,o.r,1);
   u.uDepth.value=l.spread*offsets[i]*.81;u.uTime.value=s.t;u.uAxis.value.copy(l.ax);u.uSlice.value=o.slice;u.uSpread.value=l.spread;
   u.uRot.value.setFromMatrix4(rot);u.uWidth.value=o.r*dpr;
   u.uFocus.value=(s.layer===i+1?1:0);u.uDive.value=l.hold;
 }
 for(let p of particles){
   const u=p.material.uniforms,o=l.objs[3];
   u.uT.value=s.t+s.spin*1.35;u.uSize.value=o.r;u.uC.value.set(o.x,H-o.y);u.uOn.value=l.hold;u.uScale.value=dpr*min(1.7,max(.62,W/1400));
   p.visible=l.hold>.005;
 }
 R.render(scene,camera);front(s,l);
 if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw Error('WebGL2 frame invalid');
 return l;
}
