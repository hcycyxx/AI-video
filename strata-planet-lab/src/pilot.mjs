import {build} from './build.mjs';
import {launch} from './chrome.mjs';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
let file=build().dst;
const br=await launch();
try{
const p=await br.newPage({viewport:{width:1920,height:1080}});
p.on("console",m=>console.log(m.type(),m.text().slice(0,1800)));p.on("pageerror",e=>console.log(e));
const suffix='?render';
await p.goto(pathToFileURL(file).href+suffix);
await p.waitForFunction(()=>window.ready,null,{timeout:12000});
const t0=Date.now();const dir='work/pilot';fs.mkdirSync(dir,{recursive:true});
const secs=process.argv.slice(2).map(Number);
for(const v of secs.length?secs:[0,3,7,9,13,18,23.7,29,35,36.5,39,43,46.6,49,53,59.9]){
 await p.evaluate(f=>window.film.draw(f),Math.round(v*60));
 await p.screenshot({type:'jpeg',path:dir+'/pilot-'+v+'.jpg',quality:94});
 console.log(v,Date.now()-t0);
}
}finally{await br.close()}
