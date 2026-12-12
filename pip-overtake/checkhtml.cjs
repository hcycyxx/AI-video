const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||undefined,args:['--autoplay-policy=no-user-gesture-required','--mute-audio']});
 try{
  const p=await browser.newPage({viewport:{width:1280,height:800}});let errors=[];
  p.on('pageerror',error=>errors.push(error.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
  await p.goto(pathToFileURL(path.resolve(process.env.WORK||'work','PIP-Overtake.html')).href,{timeout:95000});
  await p.waitForFunction(()=>window.ready||window.fail,null,{timeout:90000});
  let meta=await p.evaluate(async()=>{
   if(window.fail)throw Error(window.fail);
   let c=document.querySelector('canvas'),a=document.querySelector('audio'),g=c.getContext('webgl2'),samples=[];
   for(let i of [0,442,845,1083,1173,1313,1559,1828,2201,2474,2808,3089,3210,3370,3599]){
    window.drawFrame(i);
    let colors=new Uint8Array(256*4);
    g.readPixels(864,540,256,1,g.RGBA,g.UNSIGNED_BYTE,colors);
    let range=new Set(colors);
    if(range.size<16)throw Error('Blank frame: '+i);
    samples.push({frame:i,range:range.size})
   }
   await a.play();await new Promise(done=>setTimeout(done,380));a.pause();
   return {samples,duration:a.duration,audio_time:a.currentTime,width:c.width,height:c.height};
  });
  if(errors.length||meta.audio_time<.1||meta.duration<59.98)throw Error(JSON.stringify(errors));
  let result={browser:browser.version(),...meta,errors};console.log(result);
  fs.writeFileSync(path.join(process.env.WORK||'work','editor-QA.json'),JSON.stringify(result,null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
