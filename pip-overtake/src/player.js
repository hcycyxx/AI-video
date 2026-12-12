// Offline WebGL 2 replay of the indexed Three.js scene: no movie, no server.
async function boot(){
 const C=document.getElementById('frame'),g=C.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true,depth:true});
 const slider=document.getElementById('seek'),label=document.getElementById('tc'),toggle=document.getElementById('run'),music=document.getElementById('sound');
 if(!g)throw Error('WebGL 2 unavailable');
 const attributes={pos:[3,0],nor:[3,3],col:[3,6],texcoord:[2,9],kind:[1,11]};
 const glsl=s=>s.replace('#version 330','#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;');
 function compile(type,source){
  let shader=g.createShader(type);g.shaderSource(shader,glsl(source));g.compileShader(shader);
  if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));
  return shader;
 }
 function make(v,f){
  let p=g.createProgram();g.attachShader(p,compile(g.VERTEX_SHADER,v));g.attachShader(p,compile(g.FRAGMENT_SHADER,f));
  Object.keys(attributes).forEach((name,i)=>g.bindAttribLocation(p,i,name));
  g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
  let cache=new Map();function get(k){if(!cache.has(k))cache.set(k,g.getUniformLocation(p,k));return cache.get(k)}
  return {p,i:(k,v)=>g.uniform1i(get(k),v),f:(k,v)=>g.uniform1f(get(k),v),v3:(k,v)=>g.uniform3fv(get(k),v),m:(k,v)=>g.uniformMatrix4fv(get(k),false,v),v4:(k,v)=>g.uniform4fv(get(k),v)}
 }
 const prog=k=>make(shaders[k+'.vert'],shaders[k+'.frag']);
 const hero=prog('hero'),spray=prog('spray'),stream=prog('stream'),grade=make(shaders['image.vert'],shaders['grade.frag']);
 const rock=make(shaders['shard.vert'].replace('#version 330','#version 330\n'+shaders['crater.glsl']),shaders['shard.frag']);
 const bg={};
 for(let k of ['sea','orbit','lunar','planets','hole','tunnel'])bg[k]=make(shaders['image.vert'],'#version 330\n'+shaders['common.glsl']+shaders['crater.glsl']+shaders[k+'.glsl']);
 const bindArr=(a)=>{const v=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,v);g.bufferData(g.ARRAY_BUFFER,a,g.STATIC_DRAW)};
 for(let b of batches){
  b.vao=g.createVertexArray();g.bindVertexArray(b.vao);bindArr(b.a);
  const j=g.createBuffer();g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,j);g.bufferData(g.ELEMENT_ARRAY_BUFFER,b.i,g.STATIC_DRAW);
  Object.values(attributes).forEach(([n,off],i)=>{g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,48,4*off)});
 }
 const geo=g.createVertexArray();g.bindVertexArray(geo);
 let vs=[],phi=(1+sqrt(5))/2;
 for(let i=0;i<3;i++)for(let a of [-1,1])for(let b of [-1,1])vs.push(i===0?V(0,a,b*phi):i===1?V(a,b*phi,0):V(a*phi,0,b));
 let tri=[];
 for(let i=0;i<12;i++)for(let j=0;j<i;j++)for(let k=0;k<j;k++)if(max(vs[i].distanceTo(vs[j]),vs[j].distanceTo(vs[k]),vs[k].distanceTo(vs[i]))<2.02)for(let p of [i,j,k])tri.push(...vs[p].toArray().map(x=>.53*x));
 bindArr(new Float32Array(tri));g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.FLOAT,false,12,0);g.bindVertexArray(null);
 const T2=g.TEXTURE_2D,W=C.width,H=C.height;
 const use=(unit,texture)=>{g.activeTexture(g.TEXTURE0+unit);g.bindTexture(T2,texture)};
 const tex=(n)=>{let a=g.createTexture();use(n,a);return a};
 const names=Object.keys(media);
 const pictures=await Promise.all(Object.values(media).map(async u=>{
  let s=await fetch(u);let p=await s.blob();return createImageBitmap(p,{premultiplyAlpha:'none',colorSpaceConversion:'none'});
 }));
 for(let i=0;i<pictures.length;i++){
  tex(i+1);g.texImage2D(T2,0,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,pictures[i]);g.generateMipmap(T2);
  g.texParameteri(T2,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(T2,g.TEXTURE_MAG_FILTER,g.LINEAR);
  pictures[i].close()
 }
 function surface(n,w,h){
  let a=tex(n);g.texImage2D(T2,0,g.RGBA8,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);
  g.texParameteri(T2,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(T2,g.TEXTURE_MAG_FILTER,g.LINEAR);
  g.texParameteri(T2,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(T2,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  let fbo=g.createFramebuffer(),depth=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,depth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,w,h);
  g.bindFramebuffer(g.FRAMEBUFFER,fbo);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,T2,a,0);g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,depth);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Incomplete surface');
  return {a,bind(){g.bindFramebuffer(g.FRAMEBUFFER,fbo);g.viewport(0,0,w,h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT)}};
 }
 const mirror=surface(0,W/2,H/2),beauty=surface(11,W,H);
 g.texParameteri(T2,g.TEXTURE_MAX_LEVEL,5);
 const keys=['sea','sea','sea','orbit','lunar','lunar','lunar','planets','planets','hole','hole','tunnel','tunnel','lunar','sea'];
 let current=0;
 function seek(i){
  current=i=clamp(i|0,0,3599);
  let s=motion(i/60),key=keys[s.j],shader=bg[key];
  function uniforms(z){
   g.useProgram(z.p);z.i('seq',s.j);z.f('t',s.t);z.f('u',s.u);z.v3('cam',s.cam);z.v4('p',s.p);z.v4('lens',s.lens);z.m('iv',s.iv);z.m('vp',s.vp);z.f('width',W)
  }
  function actor(y){
   uniforms(hero);hero.f('reflectY',y);
   for(let b of batches){g.bindVertexArray(b.vao);hero.m('model',s.mat.slice(b.id*16,b.id*16+16));hero.i('rim',+(b.id<2));g.drawElements(g.TRIANGLES,b.i.length,g.UNSIGNED_INT,0)}
   g.bindVertexArray(null)
  }
  if(key==='sea'&&s.p[0]>-8){mirror.bind();g.enable(g.DEPTH_TEST);actor(s.p[0])}
  beauty.bind();g.disable(g.DEPTH_TEST);uniforms(shader);
  shader.i('colormap',0);names.forEach((k,j)=>shader.i(k,j+1));
  g.drawArrays(g.TRIANGLES,0,3);g.enable(g.DEPTH_TEST);
  if(key==='lunar'&&s.t>17.85){
   uniforms(rock);g.bindVertexArray(geo);g.drawArraysInstanced(g.TRIANGLES,0,tri.length/3,495);g.bindVertexArray(null)
  }
  if(s.j>1){
   uniforms(stream);g.enable(g.BLEND);g.depthMask(false);g.blendFuncSeparate(g.SRC_ALPHA,g.ONE,g.ZERO,g.ONE);
   stream.i('mode',0);g.drawArrays(g.TRIANGLES,0,8*42*6);
   stream.i('mode',1);g.drawArrays(g.TRIANGLES,0,(s.j<10?900:1920)*6);
   g.disable(g.BLEND);g.depthMask(true)
  }
  actor(0);
  if(key==='sea'&&s.p[0]>-25){
   uniforms(spray);g.enable(g.BLEND);g.depthMask(false);g.blendFuncSeparate(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA,g.ZERO,g.ONE);
   g.drawArrays(g.POINTS,0,3120);g.depthMask(true);g.disable(g.BLEND)
  }
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.disable(g.DEPTH_TEST);use(11,beauty.a);g.generateMipmap(T2);g.texParameteri(T2,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_NEAREST);
  uniforms(grade);grade.i('beauty',11);g.drawArrays(g.TRIANGLES,0,3);
  let err=g.getError();if(err)throw Error('WebGL '+err);
  slider.value=i;label.textContent=String(i+1).padStart(4,'0')+' / 3600';return i
 }
 function loop(){
  if(music.paused)return;
  const f=min(floor(music.currentTime*60),3599);if(current!==f)seek(f);requestAnimationFrame(loop)
 }
 function pause(){music.pause();toggle.textContent='播放'}
 async function play(){if(!music.paused)return pause();if(current>=3599)seek(0);music.currentTime=current/60;await music.play();toggle.textContent='暂停';requestAnimationFrame(loop)}
 toggle.addEventListener('click',play);C.addEventListener('click',play);music.onended=()=>{seek(3599);pause()};
 slider.oninput=()=>{pause();seek(+slider.value)};
 document.addEventListener('keydown',e=>{
  if(e.code==='Space'){e.preventDefault();play()}
  else if(['ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();pause();seek(current+(e.code==='ArrowLeft'?-1:1))}
 });
 for(let b of document.querySelectorAll('[data-frame]'))b.addEventListener('click',()=>{pause();seek(+b.dataset.frame)});
 window.drawFrame=seek;seek(0);toggle.disabled=slider.disabled=false;window.ready=true
}
boot().catch(e=>{document.getElementById('tc').textContent=e.message;console.error(e);window.fail=e.message});
