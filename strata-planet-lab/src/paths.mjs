import fs from 'node:fs';
import path from 'node:path';
import {ROOT,P,N,hash} from './build.mjs';
export const work=path.resolve(process.env.FILM_WORK||path.join(ROOT,'work'));
export const out=path.resolve(process.env.FILM_OUT||path.join(work,'dist'));
export const master=path.join(out,'STRATA_PLANET_LAB_1080p60.mp4');
export const keyFile=path.join(work,'manifest.json');
export const frames=path.join(work,'frames'),parts=path.join(work,'parts'),runs=path.join(work,'runs');
export const stem=i=>path.join(frames,String(i).padStart(6,'0'));
export const record=i=>stem(i)+'.json';
export const file=i=>stem(i)+'.jpg';
export function save(file,data) {
  const temp=file+'.partial-'+process.pid;
  fs.writeFileSync(temp,typeof data==='string'||Buffer.isBuffer(data)?data:JSON.stringify(data,null,2)+'\n');
  fs.renameSync(temp,file);
}
export const readJSON=f=>JSON.parse(fs.readFileSync(f,'utf8'));
export const init=()=>[work,frames,parts,runs,out].forEach(d=>fs.mkdirSync(d,{recursive:true}));
export function freeMiB(dir){
  const s=fs.statfsSync(dir);return Math.floor(s.bavail*s.bsize/1048576);
}
export function assert(ok,msg){if(!ok)throw Error(msg)}
export function validateProject(){
  assert(P.width===1920&&P.height===1080&&P.fps===60&&P.duration===60&&N===3600&&P.sampleRate===48000,'Wrong master spec');
  assert(3600%P.segments===0,"Segmentation must divide 3600 frames");
}
export function check(i,fingerprint){
  try{
    const m=readJSON(record(i));
    if(m.i!==i||m.fingerprint!==fingerprint||m.time!==i/P.fps||m.consoleErrors!==0)return;
    const data=fs.readFileSync(file(i));
    if(data.length===m.bytes && hash(data)===m.sha256)return m;
  }catch{} // Absent/incomplete/corrupt pair is deliberately treated as a cache miss.
}
export function ordered(fingerprint) {
  const records=[];
  for(let i=0;i<N;i++){
    const m=readJSON(record(i)); assert(m.i===i&&m.fingerprint===fingerprint&&m.time===i/P.fps&&m.consoleErrors===0,"Bad source record "+i);
    assert(m,'Frame '+i+' is missing or invalid. Run npm run render to safely fill gaps.');
    records.push(m);
  }
  return records;
}
