import {build} from './build.mjs';
import {launch} from './chrome.mjs';
import {pathToFileURL} from 'node:url';
import {init,out,work,assert,save} from './paths.mjs';
import fs from 'node:fs';
const built=build(), href=pathToFileURL(built.dst).href,log={hash:built.fingerprint,devices:[]};
init();fs.mkdirSync(work+'/checks',{recursive:true});
const b=await launch();
try{
 for(const [w,h,phone,reduce] of [[1440,900,false,false],[390,844,true,true],[360,670,true,false],[844,390,true,true],[1024,768,false,true]]){
   const r={w,h,phone,reduce,consoleErrors:[],screens:[],steps:[]};log.devices.push(r);
   const page=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:phone,isMobile:phone,reducedMotion:reduce?'reduce':'no-preference'});
   page.on("console",m=>{if(m.type()==='error')r.consoleErrors.push(m.text().slice(0,420))});
   page.on("pageerror",e=>r.consoleErrors.push(e.message));
   await page.goto(href);await page.waitForFunction(()=>window.ready,null,{timeout:16000});
   async function snap(name){
     await page.screenshot({path:work+'/checks/'+w+'-'+name+'.jpg',quality:94,type:'jpeg'});
     const state=await page.evaluate(()=>window.film.state());r.steps.push({name,state});
     r.screens.push(w+'-'+name+'.jpg');return state;
   }
   const touch=phone?await page.context().newCDPSession(page):null;
   async function press(selector){if(phone){await page.waitForTimeout(325);const box=await page.locator(selector).boundingBox();
     await touch.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:Math.round(box.x+box.width*.5),y:Math.round(box.y+box.height*.5)}]});
     await page.waitForTimeout(60);
     await touch.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})}else await page.click(selector)}
   const initial=await snap('open');
   const checkWidth=await page.evaluate(()=>({full:document.documentElement.scrollWidth,app:document.querySelector('#app').clientWidth}));
   assert(checkWidth.full===checkWidth.app&&initial.moving!==reduce,'Incorrect layout/motion policy');
   const a={x:Math.round(w*.34),y:Math.round(h*.42)},z={x:Math.round(w*.76),y:Math.round(h*.42)};
   async function drag(a,z){
     if(touch){
       await touch.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[a]});
       for(let k=1;k<=12;k++){
         let j=.5-.5*Math.cos(Math.PI*k/12);
         await touch.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:a.x+(z.x-a.x)*j,y:a.y+(z.y-a.y)*j}]});
         await page.waitForTimeout(30);
       }
       await page.waitForTimeout(140);
       await touch.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
     }else{await page.mouse.move(a.x,a.y);await page.mouse.down();await page.mouse.move(z.x,z.y,{steps:4});await page.mouse.up()}
   }
   await drag(a,z);
   await page.waitForFunction(()=>window.film.state().open>.975);
   const stage=await snap('apart');
   await drag(z,{x:z.x,y:z.y-80});
   await page.waitForFunction(old=>window.film.state().spin>old+.12,stage.spin);
   await press('[data-layer="2"]');await page.waitForFunction(()=>window.film.state().layer===2);
   await snap('mantle');
   await press('#dive');await page.waitForFunction(()=>window.film.state().dive>.965);
   r.inner=await snap('core');
   await press('[data-layer="4"]');await page.waitForFunction(()=>window.film.state().layer===4&&window.film.state().dive>.9);
   await press('#dive');await page.waitForFunction(()=>window.film.state().dive<.02);
   await press('#reset');await page.waitForFunction(()=>Math.abs(window.film.state().open-.60)<.01);
   await press('#about');assert(await page.locator('#help').isVisible(),'Help dialog did not open');await press('#close');
   await press('#spin');await page.waitForFunction(was=>window.film.state().moving!==was,initial.moving);
   const box=await page.locator('#range').boundingBox();
   await page.mouse.click(box.x+1,box.y+box.height*.5);
   await page.waitForFunction(()=>window.film.state().open<.04);
   await snap('closed');await press('#reset');await page.waitForFunction(()=>window.film.state().open===.6);
   assert(!r.consoleErrors.length,JSON.stringify(r.consoleErrors));r.passed=true;
   console.log(w,h,'passed'); await page.close();
 }
 log.passed=log.devices.every(d=>d.passed);
}finally{save(out+'/interaction.json',log);await b.close()}
