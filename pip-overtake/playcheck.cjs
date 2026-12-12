const fs=require('fs'), path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright');
const root=path.resolve(process.env.WORK||'work'), video=path.join(root,'PIP_OVERTAKE_60s_1080p60.mp4');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,headless:true,args:['--autoplay-policy=no-user-gesture-required','--mute-audio']});
 try{
  const p=await b.newPage({viewport:{width:1200,height:675}}),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  const browser=b.version();
  fs.writeFileSync(path.join(root,'play.html'),'<body style="margin:0;background:#000"><video muted preload="metadata" style="width:100%"></video></body>');
  await p.goto(pathToFileURL(path.join(root,'play.html')).href);
  let res=await p.evaluate(async uri=>{
   const v=document.querySelector('video');
   const wait=ev=>new Promise((yes,no)=>{v.addEventListener(ev,yes,{once:true});v.addEventListener('error',()=>no(Error(v.error?.message)),{once:true});setTimeout(()=>no(Error(ev+' timed out')),16000)});
   v.src=uri; await wait('loadedmetadata');
   const c=document.createElement('canvas'); c.width=320;c.height=180; const ctx=c.getContext('2d',{willReadFrequently:true});
   let r={duration:v.duration,w:v.videoWidth,h:v.videoHeight,positions:[]};
   for(let s of [.06,3.14,6.89,7.52,11.53,14.46,17.94,19.56,20.92,21.79,24.39,27.14,29.74,33.81,37.18,41.36,43.98,46.52,48.91,50.3,52.86,54.42,55.62,56.83,58.72,59.58]){
    v.currentTime=s;await wait('seeked'); await v.play(); await new Promise(ok=>setTimeout(ok,400));v.pause();
    ctx.drawImage(v,0,0,320,180);let dat=ctx.getImageData(0,0,320,180).data,m=0;
    for(let i=0;i<dat.length;i+=4)m+=dat[i]+dat[i+1]+dat[i+2];
    if(v.currentTime<s+.03||m<600000)throw Error('Playback failed at '+s);
    r.positions.push([s,v.currentTime,Math.round(m/(320*180*3))]);
   }
   return r
  },pathToFileURL(video).href);
  let info={browser,errors,...res};console.log(info);
  if(errors.length||info.w!=1920||info.h!=1080||info.duration!=60)throw Error('Metadata mismatch');
  fs.writeFileSync(path.join(root,'browser-QA.json'),JSON.stringify(info,null,2));
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
