const {chromium}=require('playwright'),{pathToFileURL}=require('url'),fs=require('fs');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true});
 try{
 const p=await b.newPage();await p.goto(pathToFileURL('work/dist/GPT-6.3_Astra_Beyond_Imagination_1080p60.mp4').href);
 await p.waitForFunction(()=>document.querySelector('video')?.readyState>=2,null,{timeout:9500});
 const tests=[];for(let m of [.08,4.91,8.27,11.52,16.17,22.3,25.1,29.97,33.5,37.87,43.25,47.79,49.9,52.53,55.77,59.56]){
 const v=await p.evaluate(async x=>{let v=document.querySelector('video');v.muted=true;v.pause();let ok=new Promise((r,j)=>{v.addEventListener('seeked',r,{once:true});setTimeout(()=>j('seek timeout'),5000)});v.currentTime=x;await ok;const start=v.currentTime;await v.play();await new Promise(r=>setTimeout(r,167));v.pause();return {start,end:v.currentTime,width:v.videoWidth,height:v.videoHeight,duration:v.duration,error:v.error?.message||null}},m);tests.push(v)}
 const r={browser:b.version(),tests,passed:tests.every(v=>v.duration===60&&v.width===1920&&v.height===1080&&v.end>v.start&&!v.error)};
 fs.writeFileSync('work/play.json',JSON.stringify(r,null,2));console.log(r);if(!r.passed)throw Error("video check failed")
 }finally{await b.close()}
})();
