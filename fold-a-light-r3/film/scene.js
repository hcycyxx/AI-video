// Fold a Light — original deterministic studio renderer. No third-party graphics assets.
(function(root){
const sm=(a,b,x)=>{let t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)},mix=(a,b,x)=>a+(b-a)*x;
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0),unit=a=>mul(a,1/(Math.hypot(...a)||1)),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],vlerp=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t));
function cam(t,route,w,h){
 // Each tuple: camera eye, center of physical interest, lens angle, rack focus, iris, composition shift.
 const shot=(s,p,q,fov,focus,dof,u=0,r=0)=>({s,p,q,fov,focus,dof,u,r});
 let keys=route==='A'?[
 shot(0,[.26,-.98,1.62],[.09,-.115,.914],14.5,-.015,1.6,-.04,-.11),shot(2.4,[.46,-1.16,1.49],[.16,-.13,.88],16,0,1.4,-.035,-.055),
 shot(5.9,[.87,-1.58,1.28],[.21,-.1,.72],21,0,1.3,0,-.008),shot(10.2,[1.60,-2.42,1.57],[.035,-.02,.54],25.6,.01,1.2,.045,0),
 shot(14.5,[2.25,-4,1.55],[.0,0,.49],23.4,0,.65,.185,0),shot(18,[2.28,-4.015,1.548],[.0,0,.49],23.4,0,.62,.185,0)
 ]: t<2.4?[shot(0,[.2,-.97,1.59],[.185,-.145,.905],12.6,-.045,2,-.06,-.10),shot(2.4,[.30,-1.02,1.48],[.235,-.1,.883],14,.015,1.45,-.055,-.08)]:
 t<6?[shot(2.4,[.82,-1.55,1.27],[.21,-.08,.775],20.5,-.050,1.6,-.02,-.035),shot(6,[1.01,-1.50,1.21],[.19,-.07,.740],23,.010,1.30,.008,0)]:
 t<10.2?[shot(6,[.96,-1.84,.94],[.155,0,.50],21.7,-.045,1.55,.02,0),shot(10.2,[1.11,-2.01,1.20],[.12,0,.55],23.8,.005,1.10,.05,0)]:
 t<396/30?[
 shot(10.2,[.90,-3.91,1.79],[-.464,-.14,.395],23.8,0,.47,.04,0),
 shot(389/30,[.756,-3.845,1.695],[-.430,-.131,.378],23.3,-.05,.41,.049,0),
 shot(413/30,[1.38,-2.71,1.44],[-.14,-.077,.466],30.4,-.08,.43,.100,-.022)
 ]:t<421/30?[
 shot(396/30,[.855,-.946,1.098],[.283,-.173,.665],29.9,.002,1.44,.089,-.081),
 shot(421/30,[.877,-.899,1.075],[.272,-.161,.658],30.85,.009,1.48,.101,-.083)
 ]:
 [shot(10.2,[1.78,-3.36,1.45],[0,0,.52],22.2,0,.80,.125,0),shot(14.5,[2.25,-4,1.55],[0,0,.49],23.4,0,.65,.185,0),shot(18,[2.30,-4.018,1.548],[0,0,.49],23.4,0,.62,.185,0)];
 let z=0;while(z+1<keys.length-1&&t>keys[z+1].s)z++;let a=keys[z],b=keys[z+1],u=Math.max(0,Math.min(1,(t-a.s)/(b.s-a.s)));
 // Gentle camera inertia; the continuous path has a small nonzero derivative through guide poses.
 let e=.52*u+.48*u*u*(3-2*u);if(t>=14.5)e=sm(0,1,u);
 let p=vlerp(a.p,b.p,e),q=vlerp(a.q,b.q,e);
 if(route==='B'){
    const lock=sm(5.40,5.80,t)*(1.-sm(6.65,8.2666,t));
    q=add(q,mul(t<6?[-.16,-.01,-.274]:[-.11,-.01,-.195],lock));
    p=add(p,mul(t<6?[-.21,-.015,-.073]:[-.23,-.018,-.008],lock));
 }
 let f=unit(sub(q,p)),r=unit(cross(f,[0,0,1])),v=cross(r,f);
 const rot=mix(a.r,b.r,e),r0=add(mul(r,Math.cos(rot)),mul(v,Math.sin(rot))),v0=add(mul(v,Math.cos(rot)),mul(r,-Math.sin(rot)));
 return {p,q,f,r:r0,v:v0,focus:Math.hypot(...sub(p,q))+mix(a.focus,b.focus,e),dof:mix(a.dof,b.dof,e),scale:1/Math.tan(mix(a.fov,b.fov,e)*Math.PI/360),shift:mix(a.u,b.u,e)*2};
}
function geo(){
 let a=[];const vtx=(p,n,uv,m)=>a.push(...p,...n,...uv,m);const tri=(p,q,r,uv,m,ns)=>{let n=unit(cross(sub(q,p),sub(r,p)));[p,q,r].forEach((v,i)=>vtx(v,ns?ns[i]:n,uv[i],m))};
 if(root.FOLD_ART_ARRAY){a.push(...[]);for(let z of root.FOLD_ART_ARRAY)a.push(z)}
 else{
 // Provisional identical-dimensions stand-in used solely for validating camera and shader, superseded by Art's asset.
 const zz=(i,j)=>{let th=(-88.5+177*i/36)*Math.PI/180,b=-Math.PI*.50+j/32*Math.PI,k=.86+.101*(i%2),d=.36+.64*Math.pow(Math.max(0,Math.cos(b)),.72);return [k*Math.sin(th)*d,.32*Math.sin(b),.125+.87*k*d*Math.cos(th)]};
 for(let i=0;i<36;i++)for(let j=0;j<32;j++){let p=zz(i,j),q=zz(i+1,j),r=zz(i+1,j+1),s=zz(i,j+1),u=i/36,v=j/32,U=(i+1)/36,V=(j+1)/32;tri(p,q,r,[[u,v],[U,v],[U,V]],1);tri(p,r,s,[[u,v],[U,V],[u,V]],1)}
 }
 // Charcoal timber foot, two continuous beveled loops, all faces physically joined.
 const ring=(hx,hy,z,rad)=>{let o=[];for(let c=0;c<4;c++){let cx=(c===0||c===3?1:-1)*(hx-rad),cy=(c<2?1:-1)*(hy-rad);for(let j=0;j<=8;j++){let ang=(Math.PI/2)*(c+j/8);o.push([cx+rad*Math.cos(ang),cy+rad*Math.sin(ang),z])}}return o};
 const loops=[[.955,.313,.005,.059],[.973,.329,.010,.073],[.978,.334,.015,.075],[.978,.334,.095,.075],[.974,.330,.105,.074],[.962,.318,.113,.065]].map(p=>ring(...p));
 for(let k=0;k<loops.length;k++){let p=loops[k];for(let i=0;i<p.length;i++){let j=(i+1)%p.length;if(k+1<loops.length){let q=loops[k+1];tri(p[i],p[j],q[j],[[0,0],[0,0],[0,0]],2);tri(p[i],q[j],q[i],[[0,0],[0,0],[0,0]],2)}else tri([0,0,.113],p[i],p[j],[[0,0],[0,0],[0,0]],2)}}
 tri([-150,-150,0],[150,-150,0],[150,150,0],[[0,0],[0,0],[0,0]],0);tri([-150,-150,0],[150,150,0],[-150,150,0],[[0,0],[0,0],[0,0]],0);
 if(root.FOLD_BOOK_ARRAY){for(const z of root.FOLD_BOOK_ARRAY)a.push(z);}
 const S=[-100,1.60,0],Q=[100,1.60,0],R=[100,1.60,8],U=[-100,1.60,8];
 tri(S,Q,R,[[0,0],[1,0],[1,1]],3);tri(S,R,U,[[0,0],[1,1],[0,1]],3);
 return new Float32Array(a);
}
const vs=`#version 300 es
precision highp float;in vec3 P,N;in vec2 UV;in float M;uniform vec3 eye,cf,cr,cu;uniform float scale,aspect,shift,inRoom;out vec3 W,NN;out vec2 T;flat out int mat;void main(){W=P;NN=N;T=UV;mat=int(M+0.1);vec3 D=P-eye;float d=dot(D,cf);gl_Position=vec4(dot(D,cr)*scale/aspect+shift*d,dot(D,cu)*scale,d-.05,d);if(M>2.5&&inRoom<.5)gl_Position=vec4(3.,3.,3.,1.);}`;
const vsShadow=`#version 300 es
precision highp float;in vec3 P;in float M;uniform vec3 Le,Lf,Lr,Lu;out float dep;void main(){vec3 D=P-Le;float z=dot(D,Lf);dep=z;gl_Position=vec4(dot(D,Lr)*.64,dot(D,Lu)*.64,z/10.-.5,1.);if(M<.5||M>2.5)gl_Position=vec4(3,3,3,1);}`;
const fsShadow=`#version 300 es
precision highp float;in float dep;out vec4 color;void main(){float v=dep/12.;color=vec4(floor(v*255.)/255.,fract(v*255.),0.,1.);}`;
const fs=`#version 300 es
precision highp float;in vec3 W,NN;in vec2 T;flat in int mat;out vec4 col;uniform vec3 eye,Le,Lf,Lr,Lu;uniform float time,focus,iris,H,inRoom;uniform sampler2D tex,shadowTex,paperTex;
float sat(float a){return clamp(a,0.,1.);}vec3 film(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}float samp(vec2 s){return texture(tex,s).r;}
float occ(vec3 p){vec3 D=p-Le;vec2 uv=vec2(dot(D,Lr),dot(D,Lu))*.32+.5;float d=dot(D,Lf);if(any(greaterThan(abs(uv-.5),vec2(.495))))return 1.;float c=0.;float r=.004+.011*clamp(length(p.xy)*.64,0.,1.);for(int j=0;j<8;j++){float a=float(j)*2.399963;vec2 st=uv+vec2(cos(a),sin(a))*r*sqrt((float(j)+.5)/8.);vec2 s=texture(shadowTex,st).rg;float sd=(s.r+s.g/255.)*12.;c+=smoothstep(-.025,.04,sd-d+.008);}return c*.125;}
void main(){
vec3 N=normalize(NN),V=normalize(eye-W);if(dot(N,V)<0.)N=-N;
float activation=smoothstep(6.,9.75,time);float flooron=smoothstep(6.69,8.05,time)*.20+smoothstep(7.05,9.82,time)*.80;float F=time*30.;float travelling=1.;float low=exp(-2.3*W.z);vec3 outC;
if(mat==0){
 float d=length(W.xy*vec2(1.,1.28)),grain=samp(W.xy*vec2(.28,.35))-.50;
 float soft=occ(W);float v=.033+.040*exp(-.40*dot(W.xy-vec2(-.75,.24),W.xy-vec2(-.75,.24)));v*=.48+.52*soft;
 float contact=1.-.70*exp(-1.55*(pow(abs(W.x)/.93,4.)+pow(abs(W.y)/.38,4.)));
 float spill=exp(-2.6*length(vec2(max(0.,abs(W.x)-.65),W.y*1.55)))*(.10+.44*(1.-exp(-d*2.8)));
 float bounced=exp(-1.9*length((W.xy-vec2(-.45,.30))*vec2(.90,1.25)))*.28;
 float nearFoot=exp(-2.6*max(0.,abs(W.x)-.73))*exp(-3.0*max(0.,abs(W.y+.045)-.18));
 vec2 ray=W.xy-vec2(-.18,-.10);float aperture=pow(max(0.,dot(normalize(ray+vec2(.0001)),normalize(vec2(-.65,-.80)))),3.0);
 float fanray=.52+.48*smoothstep(-.82,.94,cos(atan(ray.y,ray.x)*25.+.5));
 float lightPool=aperture*exp(-1.45*length(ray))*smoothstep(.25,.52,length(ray))*(.6+.4*fanray);
 if(inRoom>.5){
  vec2 beam=W.xy-vec2(-.62,-.18);
  float path=dot(beam,normalize(vec2(-.91,-.42)));
  float beside=abs(dot(beam,normalize(vec2(.42,-.91))));
  float arrival=308.+max(0.,path)*19.+beside*7.;
  float moving=smoothstep(arrival,arrival+13.+max(0.,path)*3.,F);
  float fan=exp(-2.2*beside*beside)*(1.-smoothstep(1.28,2.16,path));
  lightPool*=.44+.49*moving+.23*moving*fan;
  bounced*=.49+.51*smoothstep(arrival-2.,arrival+19.,F);
 }
 vec2 rectd=abs(W.xy)-vec2(.903,.260);float edgeD=length(max(rectd,0.))+.0+min(max(rectd.x,rectd.y),0.)-.073;float groundShadow=smoothstep(-.006,.055,edgeD);float penumbra=smoothstep(.015,.19,edgeD);float closeShade=.50+.32*groundShadow+.18*penumbra;float spillShade=.02+.98*smoothstep(.018,.19,edgeD);if(inRoom>.5){
  vec2 U=(W.xy-vec2(-1.52,-.70));vec2 V=vec2(U.x*.985-U.y*.174,U.x*.174+U.y*.985);
  vec2 R=abs(V)-vec2(.54,.352);float box=length(max(R,0.))+min(max(R.x,R.y),0.)-.016;
  closeShade*=.49+.51*smoothstep(-.012,.076,box);
  spillShade*=.27+.73*smoothstep(.019,.143,box);
 }
 float farfade=exp(-.056*max(0.,d-3.));vec3 base=vec3(.51,.50,.44)*v*contact*closeShade*(.97+.32*grain);
 outC=mix(vec3(.010,.0105,.0098),base,farfade)+flooron*vec3(.42,.167,.044)*(.45*spill+.15*bounced+.23*nearFoot+.93*lightPool)*(.74+soft*.26)*spillShade;
}else if(mat==3){
 vec3 P=W-vec3(.30,1.6,.38);float incoming=exp(-3.2*dot(P*vec3(.79,1.,.75),P*vec3(.79,1.,.75)));
 float dist=exp(-.095*abs(W.x));float bounce=.78+.22*smoothstep(-.30,.80,W.x);
 float wallD=abs(P.x)*15.+max(0.,P.z-.05)*27.;
 float wallRamp=smoothstep(336.+wallD,364.+wallD,F);
 float dust=samp(W.xz*vec2(.47,.38)+vec2(.21,.18))-.50;
 float shade=.79+.21*smoothstep(-.1,.25,W.z);float brush=.75+.25*smoothstep(0.,.45,W.z);
 outC=vec3(.031,.029,.026)*(.68+.32*dist)*shade*(1.+.20*dust)+vec3(.092,.042,.016)*incoming*bounce*brush*flooron*wallRamp;
}else if(mat>=4){
 vec3 lpos=vec3(-.68,-.18,.29),l=normalize(lpos-W);
 float d=length(lpos-W),u=(.052+.21*max(0.,dot(N,l)))*exp(-d*1.40)*flooron;
 float across=1.-smoothstep(-1.80,-1.09,W.x);
 float pageDelay=323.+17.*across+max(0.,W.y+.62)*8.;
 float pageRamp=smoothstep(pageDelay-3.,pageDelay+12.,F);
 u*=.10+.90*pageRamp;
 if(mat==4)u*=1.09+1.17*smoothstep(-1.49,-1.109,W.x);float ambient=.035+.095*max(0.,dot(N,normalize(vec3(-.8,-1.0,1.9))));
 float grain=texture(paperTex,T*vec2(3.1,1.8)).r-.5;
 float spine=mat==4?smoothstep(.013,.235,abs(W.x+1.525)):.82;
 float shade=.61+.39*spine;
 float pageLines=mat==5?.85+.15*cos((W.z-.025)*1750.):1.;
 vec3 value=mat==4?vec3(.575,.542,.476):mat==5?vec3(.376,.330,.247):vec3(.12,.102,.075);
 vec3 lit=mat==6?vec3(.26,.17,.08):vec3(.82,.425,.175);
 outC=(value*ambient*shade+lit*u)*(1.+grain*.24)*pageLines;
 }else if(mat==2){
 float gr=samp(vec2(W.x*.65+W.y*.04,W.y*4.+W.z*4.))-.5,bl=samp(vec2(W.x*3.4,W.z*48.+W.y*14.))-.5;
 float l=max(0.,dot(N,normalize(vec3(-2.1,-.9,2.8))));float wood=.014+(.041+.074*gr+.036*bl)*l;
 float spec=pow(max(dot(N,normalize(V+normalize(vec3(-.7,-.2,1.)))),0.),15.);
 outC=vec3(.44,.405,.366)*wood+spec*vec3(.021,.020,.019)+activation*vec3(.023,.014,.006)*max(0.,N.z)*(.68+.58*gr);
}else{
 vec2 uv=T;float cell=fract(uv.x*36.);float ridge=smoothstep(.91,.997,cell)+1.-smoothstep(0.,.090,cell);
 float paper=texture(paperTex,uv*vec2(1.75,1.15)).r-.5;
 float fine=texture(paperTex,uv*vec2(1.75,1.15)+vec2(.002,0.)).r-texture(paperTex,uv*vec2(1.75,1.15)-vec2(.002,0.)).r;float natural=samp(uv*vec2(.36,.7)+.28)-.5;
 float normLight=.64*max(0.,dot(N,normalize(vec3(-2.8,-.72,1.6))))+.18*max(0.,dot(N,normalize(vec3(1.,-1.,1.7))))+.08;
 float seam=(mod(floor(uv.x*36.+.01),2.)<.5?cell:1.-cell);
 float ao=.64+.36*smoothstep(.02,.64,seam);
 float flash=smoothstep((uv.x*.46+(1.-uv.y)*.13+W.z*.19)*2.+6.,(uv.x*.46+(1.-uv.y)*.13+W.z*.19)*2.+8.15,time);
 float radial=length(vec2(W.x*.89,(W.z-.135)*1.35));float hot=.105+2.2*exp(-3.1*radial)+.22*exp(-3.6*abs(W.x)-.60*W.z);
 float foldSide=(mod(floor(uv.x*36.),2.)<.5)?1.0:.23;
 float variations=.83+.17*sin(uv.x*16.+uv.y*1.3);
 float absorption=(.12+.88*foldSide)*(.59+.34*clamp(.50+.48*N.x-.21*N.y+.13*N.z,0.,1.));
 float trans=flash*hot*absorption*(.80+.20*ao)*variations;
 trans*=1.-.17*smoothstep(.65,.96,uv.x);float fire=smoothstep(6.0000,6.075,time)*(1.-smoothstep(6.49,8.25,time));
 float hinge=exp(-9.9*length(vec2(W.x*.74,(W.z-.114)*1.35)));
 float pleat1=smoothstep(6.155+W.z*.57,6.48+W.z*.75,time)*(1.-smoothstep(7.16,8.27,time));
 float pleat2=smoothstep(6.29+W.z*.42,6.65+W.z*.72,time)*(1.-smoothstep(7.19,8.27,time));
 float crown1=exp(-pow((W.x+.134+W.z*.17)*8.75,2.))*exp(-W.z*3.85);
 float crown2=exp(-pow((W.x-.227-W.z*.28)*8.55,2.))*exp(-W.z*3.05);
 float faceBrightness=.46+.54*pow(clamp(foldSide,0.,1.),.6);
 trans+=2.06*fire*hinge*faceBrightness+1.63*pleat1*crown1*faceBrightness+1.15*pleat2*crown2*faceBrightness;vec3 cpaper=vec3(.73,.692,.595)*(normLight*mix(.57,.28,activation)*ao+.019);
 float swept=0.;
 if(inRoom>.5){swept=.10*(smoothstep(307.,315.,F)-smoothstep(335.,367.,F))*exp(-13.*length(vec2(W.x+.37,(W.z-.17)*1.20)));trans+=swept;}
 vec3 steady=mix(vec3(1.,.58,.245),vec3(1.,.42,.135),smoothstep(.08,.84,radial))*trans*1.45;
 float rim=pow(1.-abs(dot(V,N)),3.)*max(.10,N.z)*.035;
 outC=(cpaper+steady+rim)*(1.+paper*.37+natural*.10+fine*.18)+vec3(.94,.88,.74)*ridge*(.015+.035*flash);
}
vec2 screen=gl_FragCoord.xy/vec2(H*16./9.,H)-.5;outC*=1.-.16*dot(screen,screen);vec3 x=pow(film(outC),vec3(1./2.2));
float dst=length(eye-W);float coc=clamp(abs(dst-focus)/max(dst,.24)*iris,0.,1.);col=vec4(x,coc);
}`;
const postVS=`#version 300 es
in vec2 P2;out vec2 uv;void main(){uv=(P2+1.)*.5;gl_Position=vec4(P2,0.,1.);}`;
const postFS=`#version 300 es
precision highp float;in vec2 uv;out vec4 color;uniform sampler2D fb,nt;uniform vec2 res;void main(){vec4 s=texture(fb,uv);float a=s.a,rad=a*res.y/100.;vec3 v=s.rgb*2.;float total=2.;for(int k=0;k<12;k++){float i=float(k)+.5;vec2 delta=vec2(cos(i*2.399963),sin(i*2.399963))*sqrt(i/12.)*rad/res;vec4 h=texture(fb,uv+delta);float wt=mix(.30,1.,smoothstep(-.040,.075,h.a-a));v+=h.rgb*wt;total+=wt;}vec3 c=v/total;
 vec2 px=1./res;vec3 rgbNW=texture(fb,uv+px*vec2(-1.,1.)).rgb,rgbNE=texture(fb,uv+px*.99).rgb,rgbSW=texture(fb,uv-px).rgb,rgbSE=texture(fb,uv+px*vec2(1.,-1.)).rgb;
 vec3 l=vec3(.299,.587,.114);float nw=dot(rgbNW,l),ne=dot(rgbNE,l),sw=dot(rgbSW,l),se=dot(rgbSE,l),ctr=dot(c,l),lmin=min(ctr,min(min(nw,ne),min(sw,se))),lmax=max(ctr,max(max(nw,ne),max(sw,se)));
 if(lmax-lmin>max(.038,lmax*.086)&&rad<2.6){vec2 dir=vec2(-((nw+ne)-(sw+se)),((nw+sw)-(ne+se)));float reduce=max((nw+ne+sw+se)*.03125,.0078);dir=clamp(dir/(min(abs(dir.x),abs(dir.y))+reduce),vec2(-6.),vec2(6.))*px;vec3 rA=.5*(texture(fb,uv+dir*(-.167)).rgb+texture(fb,uv+dir*.167).rgb);vec3 rB=.5*rA+.25*(texture(fb,uv+dir*(-.5)).rgb+texture(fb,uv+dir*.5).rgb);float q=dot(rB,l);c=mix(c,q<lmin||q>lmax?rA:rB,.82);}
 float g=texture(nt,uv*res/1024.+vec2(.17,.45)).r-.49;c+=g*.012*(.5+.5*(1.-c.g));color=vec4(c,1.);}`;
function init(c){const gl=c.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!gl)throw Error('WebGL2 not available');
 function prog(v,f){let p=gl.createProgram();for(let [type,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(p,s);}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
 let pr=prog(vs,fs),ps=prog(vsShadow,fsShadow),pp=prog(postVS,postFS);
 function attr(p,name,n,stride,off){let a=gl.getAttribLocation(p,name);if(a<0)return;gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,n,gl.FLOAT,false,stride*4,off*4)}
 function Uni(p,k,v){let a=gl.getUniformLocation(p,k);if(a===null)return;if(typeof v==='number')gl.uniform1f(a,v);else if(v.length===3)gl.uniform3fv(a,v);else gl.uniform2fv(a,v)}
 const all=geo(),b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,all,gl.STATIC_DRAW);let va=gl.createVertexArray();gl.bindVertexArray(va);for(let [name,n,o]of[['P',3,0],['N',3,3],['UV',2,6],['M',1,8]])attr(pr,name,n,9,o);let vas=gl.createVertexArray();gl.bindVertexArray(vas);attr(ps,'P',3,9,0);attr(ps,'M',1,9,8);
 const qa=gl.createVertexArray();gl.bindVertexArray(qa);let qb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,qb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);attr(pp,'P2',2,2,0);
 const tx=(w,h,data,rep=false)=>{let a=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,a);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,rep?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,rep?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,rep?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,data);if(rep)gl.generateMipmap(gl.TEXTURE_2D);return a};
 const fbo=(w,h)=>{let frame=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,frame);let t=tx(w,h,null);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);let d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('bad target');return {frame,t}};
 let seed=1294785;const rn=()=>((seed=Math.imul(1664525,seed)+1013904223|0)>>>0)/4294967296;
 let noise=new Uint8Array(1024*1024*4);const grad=[];for(let i=0;i<128*128;i++)grad.push(rn());function n2(x,y){let X=Math.floor(x),Y=Math.floor(y),a=x-X,b=y-Y;const n=(i,j)=>grad[(i&127)+128*(j&127)];return mix(mix(n(X,Y),n(X+1,Y),a),mix(n(X,Y+1),n(X+1,Y+1),a),b)}
 for(let y=0;y<1024;y++)for(let x=0;x<1024;x++){let s=rn(),k=(y*1024+x)*4;let g=(.38*s+.15*n2(x/4.,y/3.)+.18*n2(x/20.,y/12.)+.11*n2(x/51.,y/57.)+.18*n2((x+y*.60)/8,(y-x*.22)*1.4));noise[k]=noise[k+1]=noise[k+2]=Math.max(0,Math.min(255,(g-.5)*366+128));noise[k+3]=255}let ntex=tx(1024,1024,noise,true);let nt=new Uint8Array(512*512*4);for(let i=0;i<512*512;i++){nt.fill((root.FOLD_TEXTURE||noise)[i],4*i,4*i+3);nt[i*4+3]=255}let paperTex=tx(512,512,nt,true);
 const le=[-2.1,-1.5,3.4],lf=unit(sub([0,0,.34],le)),lr=unit(cross(lf,[0,0,1])),lu=cross(lr,lf);
 let S=fbo(768,768);gl.useProgram(ps);gl.bindVertexArray(vas);gl.viewport(0,0,768,768);gl.enable(gl.DEPTH_TEST);gl.clearColor(1,1,1,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);for(let [k,v] of Object.entries({Le:le,Lf:lf,Lr:lr,Lu:lu}))Uni(ps,k,v);gl.drawArrays(gl.TRIANGLES,0,all.length/9);
 let temp,oldW=0;function bindTex(p,k,t,i){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(gl.getUniformLocation(p,k),i)}
 return function(t,route){let w=c.width,h=c.height;if(!temp||oldW!==w){temp=fbo(w,h);oldW=w;}let a=cam(t,route,w,h);gl.bindFramebuffer(gl.FRAMEBUFFER,temp.frame);gl.viewport(0,0,w,h);gl.clearColor(.11,.112,.11,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.useProgram(pr);gl.bindVertexArray(va);
 for(let [k,v]of Object.entries({eye:a.p,cr:a.r,cu:a.v,cf:a.f,scale:a.scale,aspect:w/h,shift:a.shift,inRoom:route==='B'&&t>=10.1999999&&t<421/30?1:0,time:t,focus:a.focus,iris:a.dof,H:h,Le:le,Lf:lf,Lr:lr,Lu:lu}))Uni(pr,k,v);
 bindTex(pr,'tex',ntex,0);bindTex(pr,'shadowTex',S.t,1);bindTex(pr,'paperTex',paperTex,2);gl.drawArrays(gl.TRIANGLES,0,all.length/9);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.DEPTH_TEST);gl.useProgram(pp);gl.bindVertexArray(qa);bindTex(pp,'fb',temp.t,0);bindTex(pp,'nt',ntex,1);Uni(pp,'res',[w,h]);gl.drawArrays(gl.TRIANGLES,0,3);
 }
}
root.foldLight={init,cam,geo};
})(typeof window==='undefined'?globalThis:window);
