import {encodePart,done} from './encode.mjs';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {randomUUID} from 'node:crypto';
import {launch,mode} from './chrome.mjs';
import {P,N,hash} from './build.mjs';
import {check,work,file,record,runs,keyFile,freeMiB,assert,readJSON,save} from './paths.mjs';

function range(s='0:3600') {
  const [first,end]=s.split(':').map(Number);
  assert(/^\d+:\d+$/.test(s)&&first>=0&&end<=N&&first<end,'Range should be half-open, e.g. 0:600');
  return [first,end];
}
const info=p=>p.evaluate(()=>({renderer:window.film.rendererName,webgl:window.film.webgl,three:window.film.three,
                               width:document.querySelector('canvas').width,height:document.querySelector('canvas').height}));
export async function render(built,params){
  const [first,end]=range(params.range);
  assert(first%P.segments===0&&end%P.segments===0,'Enter a segment-aligned frame range');
  const t0=Date.now(), {fingerprint}=built;
  const manifest={fingerprint,seed:P.seed,width:P.width,height:P.height,fps:P.fps,frames:N,timeline:'seconds = i / fps, zero-based',quality:P.jpegQuality};
  const run={started:new Date(t0).toISOString(),id:randomUUID(),first,end,fingerprint,rendered:0,reused:0,
    warnings:[],errors:[],state:'starting',failedFrame:null};
  const runFile=path.join(runs,run.id+'.json');
  function checkpoint(){
    run.wallSeconds=(Date.now()-t0)/1000;
    run.freeMiB=freeMiB(work);
    save(runFile,run);
  }
  const stop=()=>{run.interrupted=true; console.log('Stopping after the current frame.');};
  process.on('SIGINT',stop);process.on('SIGTERM',stop);
  let browser;
  try{
    const html=fs.readFileSync(built.dst);
    assert(hash(html)===fingerprint,'Build changed during startup');
    if(fs.existsSync(keyFile)){
      assert(readJSON(keyFile).fingerprint===fingerprint,'Project changed: choose a fresh FILM_WORK to avoid mixing frame versions');
    }else save(keyFile,manifest);
    browser=await launch(); run.browser=browser.version();run.mode=mode;
    const page=await browser.newPage({viewport:{width:P.width,height:P.height},deviceScaleFactor:1});
    page.on('console',msg=>{if(msg.type()==='error')run.errors.push(msg.text().slice(0,360));
      if(msg.type()==='warning'&&run.warnings.length<8)run.warnings.push(msg.text().slice(0,240));});
    page.on('pageerror',e=>run.errors.push(e.message.slice(0,320)));
    page.on('crash',()=>run.errors.push('Browser page crashed'));
    await page.goto(pathToFileURL(built.dst).href+'?render');
    await page.waitForFunction(()=>window.ready,null,{timeout:25000});
    const session=await page.context().newCDPSession(page);
    assert(run.errors.length===0,run.errors.join(';'));
    run.device=await info(page);
    assert(run.device.width===P.width&&run.device.height===P.height&&run.device.webgl.includes('WebGL 2'),'Invalid WebGL surface');
    const deviceKey=hash(JSON.stringify([run.browser,run.device]));
    const deviceFile=path.join(work,'device.json');
    if(fs.existsSync(deviceFile))assert(readJSON(deviceFile).deviceKey===deviceKey,'Device or browser version changed; start a fresh work directory');
    else save(deviceFile,{deviceKey,browser:run.browser,device:run.device,mode});
    // An automatic ANGLE launch and an explicit SwiftShader launch may report
    // identical GL device strings but yield different raster values. Never mix them.
    const previous=readJSON(deviceFile);
    const recordedMode=previous.mode??fs.readdirSync(runs)
      .filter(n=>n.endsWith('.json')).map(n=>readJSON(path.join(runs,n))).find(x=>x.rendered>0)?.mode;
    if(recordedMode)assert(recordedMode===mode,'Renderer startup mode changed; choose a fresh FILM_WORK');
    if(!previous.mode)save(deviceFile,{...previous,mode});
    run.state='running';checkpoint();
    console.log('render',first,end,run.browser,run.device.renderer,run.id);
    for(let i=first;i<end;i++){
      if(run.interrupted)break;
      run.currentFrame=i;
      if(i%P.segments===0&&done(built,i/P.segments)){run.reused+=P.segments;i+=P.segments-1;continue;}
      if(check(i,fingerprint)){run.reused++; if((i+1)%P.segments===0)encodePart(built,Math.floor(i/P.segments));continue;}
      assert(freeMiB(work)>98,'Low disk space: checkpoint preserved');
      await page.evaluate(frame=>window.film.draw(frame),i);
      const capture=await session.send('Page.captureScreenshot',{format:'jpeg',quality:P.jpegQuality,fromSurface:true,optimizeForSpeed:true,captureBeyondViewport:false});
      const jpg=Buffer.from(capture.data,'base64');
      assert(jpg.length>200&&jpg.readUInt16BE(0)===0xffd8&&jpg.readUInt16BE(jpg.length-2)===0xffd9,'Broken JPEG');
      assert(!run.errors.length,'Console or GL error: '+run.errors.join(' '));
      save(file(i),jpg);
      const committed={sha256:hash(jpg),bytes:jpg.length};
      save(record(i),{i,time:i/P.fps,run:run.id,...committed,consoleErrors:0,fingerprint,deviceKey});
      run.rendered++;
      if((i+1)%P.segments===0)encodePart(built,Math.floor(i/P.segments));
      if(run.rendered===1||run.rendered%120===0){
        checkpoint();console.log('frame',i,'new',run.rendered,'reused',run.reused,'seconds',run.wallSeconds,'freeMiB',run.freeMiB);
      }
    }
    assert(!run.errors.length,run.errors.join(' '));
    run.state=run.interrupted?'interrupted':'complete';
  }catch(e){
    run.state='failed';run.failedFrame=run.currentFrame??null;run.reason=String(e).slice(0,360);
    throw e;
  }finally{
    process.off('SIGINT',stop);process.off('SIGTERM',stop);
    if(browser)await browser.close().catch(()=>{});

    checkpoint();console.log(run.state,'new',run.rendered,'reused',run.reused,'seconds',run.wallSeconds);
  }
  if(run.interrupted)process.exitCode=130;
  return run;
}
