/* Three.js r160 • OVERTAKE / Ocean Circuit 07
   Compact, indexed draw lists: XYZ, normal, sRGB tint, UV, surface index.
   SI metres; X is down-course, Y up, Z track right. */
'use strict';
const TAU=2*Math.PI,pi=Math.PI,{sin,cos,sqrt,atan,atan2,hypot,exp,pow,abs,floor,min,max}=Math,V=(...a)=>new T.Vector3(...a),A=(x,y,z)=>[x,y,z];
function clamp(x,a=0,b=1){return min(max(x,a),b)}
function ss(a,b,t){let f=clamp((t-a)/(b-a));return f*f*(3-2*f)}
function mix(a,b,t){return a+(b-a)*t}
function tween(t,...p){let i=0;for(;i+4<p.length&&p[i+2]<t;i+=2);return mix(p[i+1],p[i+3],ss(p[i],p[i+2],t))}
let seed=904135;
function rng(a=0,b=1){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return a+(b-a)*(seed/4294967296)}
function chance(w){return rng()<w}
const rgb=(x,v=1)=>typeof x=='number'?[(x>>16)/255*v,(x>>8&255)/255*v,(x&255)/255*v]:x.map(c=>c*v);
const scene=new T.Group(),objects=[],batches=[];
function rig(parent=scene,x=0,y=0,z=0){let g=new T.Group();g.position.set(x,y,z);parent.add(g);return g}
class Geo{
 constructor(obj,lo=-1000,hi=1000,mode='rig'){
  this.obj=obj;this.lo=lo;this.hi=hi;this.mode=mode;this.n=0;this.i=0;this.arr=new Float32Array(12288);this.idx=new Uint32Array(4096);
 }
 v(p,n,c,u=0,v=0,k=0){
  if(Array.isArray(u)){k=v;v=u[1];u=u[0]}
  if(this.n*12>=this.arr.length){let q=this.arr;this.arr=new Float32Array(q.length*2);this.arr.set(q)}
  let a=this.arr,o=this.n*12;
  a[o]=p[0];a[o+1]=p[1];a[o+2]=p[2];a[o+3]=n[0];a[o+4]=n[1];a[o+5]=n[2];a[o+6]=c[0];a[o+7]=c[1];a[o+8]=c[2];a[o+9]=u;a[o+10]=v;a[o+11]=k;return this.n++;
 }
 tri(i,j,k){if(this.i+3>this.idx.length){let q=this.idx;this.idx=new Uint32Array(q.length*2);this.idx.set(q)}this.idx[this.i++]=i;this.idx[this.i++]=j;this.idx[this.i++]=k}
 q(a,b,c,d){this.tri(a,b,c);this.tri(c,d,a)}
 add(g,m,c,k=0){
  c=rgb(c);let ns=new T.Matrix3().getNormalMatrix(m),off=this.n,pos=g.attributes.position,nor=g.attributes.normal,uv=g.attributes.uv,P=V(),N=V();
  for(let i=0;i<pos.count;i++){
   P.fromBufferAttribute(pos,i).applyMatrix4(m);N.fromBufferAttribute(nor,i).applyNormalMatrix(ns);
   this.v(P.toArray(),N.toArray(),c,uv?uv.getX(i):0,uv?uv.getY(i):0,k);
  }
  if(g.index){let a=g.index.array;for(let i=0;i<a.length;i+=3)this.tri(off+a[i],off+a[i+1],off+a[i+2])}
  else for(let i=0;i<pos.count;i+=3)this.tri(off+i,off+i+1,off+i+2)
 }
 done(){
  if(!this.n)return;
  let id=objects.indexOf(this.obj);if(id<0){id=objects.length;objects.push(this.obj)}
  batches.push({a:this.arr.slice(0,this.n*12),i:this.idx.slice(0,this.i),lo:this.lo,hi:this.hi,mode:this.mode,id});
  this.idx=this.arr=null;
 }
}
const ID=new T.Matrix4(),UP=V(0,1,0),cube=new T.BoxGeometry(),spheres=[new T.SphereGeometry(1,9,6),new T.SphereGeometry(1,16,10),new T.SphereGeometry(1,26,18),new T.SphereGeometry(1,36,22)];
function m4(p,scale,rot){return new T.Matrix4().compose(V(...p),rot instanceof T.Quaternion?rot:new T.Quaternion().setFromEuler(new T.Euler(...(rot||[0,0,0]))),V(...scale))}
function ell(b,p,s,c,k=0,r=null,l=1){b.add(spheres[l],m4(p,s,r),c,k)}
function box(b,p,s,c,k=0,r=null){b.add(cube,m4(p,s,r),c,k)}
function rod(b,p,q,r,c,k=0,n=10,r2=r){
 const a=V(...p),z=V(...q),src=z.clone().sub(a),L=src.length();if(L<.00001)return;
 let m=m4(a.add(z).multiplyScalar(.5).toArray(),[1,L,1],new T.Quaternion().setFromUnitVectors(UP,src.normalize()));
 b.add(new T.CylinderGeometry(r2,r,1,n,1,false),m,c,k);
}
function tube(b,ps,r,c,k=0,steps=14,n=8){
 let curve=new T.CatmullRomCurve3(ps.map(p=>V(...p)));
 b.add(new T.TubeGeometry(curve,steps,r,n,false),ID,c,k)
}
function ring(b,p,r,w,c,k=0,n=48,radii=8,rot=null){b.add(new T.TorusGeometry(r,w,radii,n),m4(p,[1,1,1],rot),c,k)}
function custom(b,nu,nv,fn,color,k=0,flip=1){
 let v=[];for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++)v.push(fn(i/nu,j/nv));
 let o=b.n;
 for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){
  let z=i*(nv+1)+j,g=v[z],a=v[z+(i===nu?0:nv+1)].p,u=v[z-(i===0?0:nv+1)].p,d=v[z+(j===nv?0:1)].p,h=v[z-(j===0?0:1)].p;
  let N=g.n||V(...a).sub(V(...u)).cross(V(...d).sub(V(...h))).normalize().multiplyScalar(flip).toArray();
  b.v(g.p,N,rgb(g.c||color,g.v===undefined?1:g.v),...(g.uv||[i/nu,j/nv]),g.k||k);
  if(i&&j)b.q(o+z-nv-2,o+z-1,o+z,o+z-nv-1)
 }
}
function form(b,profiles,c,k=0,n=24){
 let L=profiles.length-1;
 custom(b,L,n,(u,v)=>{
  let [x,y,z,a,b,shade=1]=profiles[Math.round(u*L)],t=v*TAU;
  return {p:[x,y+a*cos(t),z+b*sin(t)],v:shade}
 },c,k,-1)
}
function along(g,p,q,dist=1){
 let a=V(...p),d=V(...q).sub(a);g.position.copy(a);g.scale.set(1,d.length()/dist,1);g.quaternion.setFromUnitVectors(UP,d.normalize());
}

