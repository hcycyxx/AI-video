import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const read = file => fs.readFileSync(path.join(ROOT,file),'utf8');
export const hash = data => createHash('sha256').update(data).digest('hex');
export const P = JSON.parse(read('project.json'));
export const N = P.duration * P.fps;
export function build(){
 const shaders=Object.fromEntries(fs.readdirSync(path.join(ROOT,'src/glsl')).filter(x=>x.endsWith('.glsl')).sort().map(x=>[x.split('.')[0],read('src/glsl/'+x)]));
 const maps=Object.fromEntries(['earth','cloud','night'].map(x=>[x,'data:image/jpeg;base64,'+fs.readFileSync(path.join(ROOT,'assets/'+x+'.jpg')).toString('base64')]));
 const entry=['(async function(){\n"use strict";','const project='+JSON.stringify(P)+';', 'const shaders='+JSON.stringify(shaders)+';', 'const imgs='+JSON.stringify(maps)+';',
 ...['world','director','controls'].map(n=>read('src/'+n+'.js')),
 '})().catch(err=>{console.error(String(err)); document.getElementById("error").hidden=false;});'].join('\n');
 const dst=path.join(ROOT,'STRATA_PLANET_LAB.html');
 const html=read('src/page.html').replace('/*STYLE*/',()=>read('src/style.css')).replace('/*JS*/',()=>entry.replace(/<\/script/gi,'<\\/script')).replace('/*THREE*/',()=>read('node_modules/three/build/three.min.js').replace(/<\/script/gi,'<\\/script')).replace('@@LICENSE@@',()=>read('THREE-LICENSE.txt'));
 fs.writeFileSync(dst,html); return {dst,fingerprint:hash(html)};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) console.log(build());
