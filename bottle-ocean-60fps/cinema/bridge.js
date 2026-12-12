(function (ops){
'use strict';
let map=new WeakMap(),next=1,buf=new ArrayBuffer(64<<20),U=new Uint32Array(buf),F=new Float32Array(buf),B=new Uint8Array(buf),k=1,te=new TextEncoder(),flip=false,multiply=false, gl;
function resize(n) {if((k<<2)+n+4096<buf.byteLength)return;
 let b=new ArrayBuffer(Math.max(buf.byteLength*2,(k<<2)+n+4096)); new Uint8Array(b).set(B);buf=b;U=new Uint32Array(buf);F=new Float32Array(buf);B=new Uint8Array(buf)}
function emit(n,a,ret){
 const [id,s,c]=ops[n]; U[k++]=id;
 if(c){U[k++]=next;map.set(ret,next++);}
 for(let j=0,len=s.length;j<len;j++){
   let v=a[j];
   switch(s.charCodeAt(j)){
    case 105:case 122:case 106:U[k++]=v;break;
    case 111:if(v&&!map.has(v))throw Error("missing "+v+" at "+n);U[k++]=v?map.get(v):0;break;
    case 102:F[k++]=v;break;
    case 113:v=te.encode(v+'\0');
    case 118:if(!v){U[k++]=0xffffffff;break;}
     if(!ArrayBuffer.isView(v))throw Error('expect typed data '+n);
     resize(v.byteLength); U[k++]=v.byteLength; B.set(new Uint8Array(v.buffer,v.byteOffset,v.byteLength),k<<2);k+=(v.byteLength+3)>>>2;break;
   }
 }
 if(k>U.length-1024)resize(10240);
}
const proto=WebGL2RenderingContext.prototype,raw={};
for(const n of Object.keys(ops)){
 raw[n]=proto[n];
 if(!raw[n])throw Error('missing function '+n);
 proto[n]=function(...a){
  if(!gl)gl=this;
  if(gl!==this)return raw[n].apply(this,a);
  if(n.startsWith('draw')&&n!=='drawBuffers'||n==='clear'){
    if(!window.REPLAY_NATIVE_ONLY)raw[n].apply(this,a);
    emit(n,a);return;
  }
  const r=raw[n].apply(this,a);
  switch(n){
   case 'linkProgram':
    for(let i=0;i<this.getProgramParameter(a[0],this.ACTIVE_ATTRIBUTES);i++){
     const attr=this.getActiveAttrib(a[0],i);const loc=this.getAttribLocation(a[0],attr.name);
     if(loc>=0)emit('bindAttribLocation',[a[0],loc,attr.name]);
    }break;
   case 'getUniformLocation':if(!r)return r;break;
   case 'bufferData':{let [t,v,usage,o=0,l]=a;
    if(typeof v==='number')a=[t,v,null,usage];
    else {if(v instanceof ArrayBuffer)v=new Uint8Array(v); if(o||l)v=v.subarray(o,l?o+l:undefined);a=[t,v.byteLength,v,usage]}break;}
   case 'bufferSubData':{let [t,off,v,o=0,l]=a;
    if(v instanceof ArrayBuffer)v=new Uint8Array(v);if(o||l)v=v.subarray(o,l?o+l:undefined);a=[t,off,v.byteLength,v];break;}
   case 'pixelStorei':
    if(a[0]===this.UNPACK_FLIP_Y_WEBGL){flip=!!a[1];return r}
    if(a[0]===this.UNPACK_PREMULTIPLY_ALPHA_WEBGL){multiply=!!a[1];return r}
    if(a[0]===this.UNPACK_COLORSPACE_CONVERSION_WEBGL)return r;break;
   case 'texSubImage2D':case 'texImage2D':{
    const src=a[a.length-1]; if(!src||ArrayBuffer.isView(src))break;
    if(!(src instanceof HTMLCanvasElement))throw Error(n+' texture unsupported '+src);
    const {width:w,height:h}=src; const data=src.getContext('2d').getImageData(0,0,w,h).data;
    let v=data;
    if(flip){v=new Uint8Array(w*h*4);for(let i=0;i<h;i++)v.set(data.subarray(i*w*4,(i+1)*w*4),(h-i-1)*w*4);}
    if(multiply)for(let i=0;i<v.length;i+=4){let q=v[i+3]/255;v[i]*=q;v[i+1]*=q;v[i+2]*=q;}
    if(a.length===6)a=[a[0],a[1],a[2],w,h,0,a[3],a[4],v];
    else if(a.length===7)a=[a[0],a[1],a[2],a[3],w,h,a[4],a[5],v];
    else a[a.length-1]=v;break;
    }
   case 'drawBuffers':a=[a[0].length,new Uint32Array(a[0])];break;
   case 'texSubImage3D':case 'texImage3D':break;
   default:
    if(n.startsWith('uniform')&&n.endsWith('v')){
     let mat=n[7]==='M',pos=mat?2:1,v=a[pos];
     if(!ArrayBuffer.isView(v))v=n.endsWith('fv')?new Float32Array(v):new Int32Array(v);
     let off=a[pos+1]||0,length=a[pos+2];if(off||length)v=v.subarray(off,length?off+length:undefined);
     const len=mat?Number(n[13])**2:Number(n[7]); a=mat?[a[0],v.length/len,a[1],v]:[a[0],v.length/len,v];
    } else if(n.startsWith('vertexAttrib')&&n.endsWith('fv')&&!ArrayBuffer.isView(a[1]))a[1]=new Float32Array(a[1]);
  }
  emit(n,a,r);return r;
 };
}
window.getReplayBuffer=()=>{U[k++]=0;U[0]=(k-1)*4;const result=B.slice(0,k*4);k=1;return result};
window.REPLAY_NATIVE_ONLY=true;
})(__GL_OPS__);
