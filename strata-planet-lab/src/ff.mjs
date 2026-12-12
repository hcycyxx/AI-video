import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
export function run(bin,args,opts={}){
  const r=spawnSync(bin,args,{encoding:'utf8',maxBuffer:48*1024*1024,windowsHide:true,...opts});
  if(r.status!==0)throw Error(bin+' failed '+(r.error||r.signal||r.status)+': '+String(r.stderr).slice(-2500));
  return r;
}
export function ff(args,opts={}){return run(process.env.FFMPEG||'ffmpeg',['-hide_banner','-nostdin','-loglevel','error','-xerror',...args],opts)}
export function probe(filename,extra=[]){return JSON.parse(run(process.env.FFPROBE||'ffprobe',
  ['-v','error','-of','json',...extra,filename]).stdout);}
export function digest(filename){
  const fd=fs.openSync(filename,'r'), h=createHash('sha256'), buf=Buffer.allocUnsafe(1024*1024);
  try{let n;while((n=fs.readSync(fd,buf,0,buf.length,null)))h.update(buf.subarray(0,n));}
  finally{fs.closeSync(fd)}
  return h.digest('hex');
}
