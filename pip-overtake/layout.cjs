'use strict';
const fs=require('fs'),T=require('./lib/three.min.js'),dir=process.env.WORK||'work';fs.mkdirSync(dir,{recursive:true});
const body=['base','rider','trajectory'].map(a=>fs.readFileSync('src/'+a+'.js','utf8')).join('\n');
const {batches,objects,motion,cuts}=new Function('T',body+'\nreturn {batches,objects,motion,cuts}')(T);
let bin=fs.openSync(dir+'/mesh.bin','w'),meta=[];
for(let {a,i,lo,hi,mode,id} of batches){
 fs.writeSync(bin,Buffer.from(a.buffer));fs.writeSync(bin,Buffer.from(i.buffer));meta.push({nv:a.length/12,ni:i.length,id,mode,lo,hi})
}
fs.closeSync(bin);console.log('Mesh chunks: '+meta.length,'Triangles',meta.reduce((m,b)=>m+b.ni/3,0),'Transforms',objects.length);
let script=[],mats=new Float32Array(3600*objects.length*16);
for(let i=0;i<3600;i++){
 let f=motion(i/60);mats.set(f.mat,i*16*objects.length);delete f.mat;script.push(f)
}
let q=JSON.stringify({meta,script,cuts});if(q.includes('null'))throw Error('Invalid data');
fs.writeFileSync(dir+'/frames.json',q);fs.writeFileSync(dir+'/motion.bin',Buffer.from(mats.buffer));
console.log('Cuts',cuts)
