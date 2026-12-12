// Independent media check in the installed headless browser.
import {launch} from './chrome.mjs';
import {master,out,save} from './paths.mjs';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const b=await launch();
try{
  const p=await b.newPage();
  const data=await p.evaluate(()=>document.createElement('video').canPlayType('video/mp4; codecs="avc1.64002A, mp4a.40.2"'));
  const state={version:b.version(),canPlayType:data,positions:[]};
  if(data){
    await p.goto(pathToFileURL(master).href);
    await p.waitForFunction(()=>document.querySelector('video')?.readyState>=2,null,{timeout:12000});
    state.duration=await p.evaluate(()=>document.querySelector('video').duration);
    for(const time of [0.1,12.5,29.9,36.6,42,47,59.7]){
      const r=await p.evaluate(async t=>{
        const v=document.querySelector('video'); v.muted=true; v.pause();
        const complete=new Promise((yes,no)=>{v.addEventListener('seeked',yes,{once:true});setTimeout(()=>no(Error('seek timed out')),5000)});
        v.currentTime=t;await complete;
        const start=v.currentTime; await v.play();await new Promise(r=>setTimeout(r,150));v.pause();
        return {start,end:v.currentTime,width:v.videoWidth,height:v.videoHeight,mediaError:v.error?.message||null};
      },time);
      state.positions.push(r);
    }
  }
  state.passed=state.duration===60&&state.positions.length===7&&state.positions.every(s=>s.width===1920&&s.height===1080&&s.end>s.start&&!s.mediaError);
  save(path.join(out,'playback.json'),state);
  console.log(state);
  if(!state.passed)throw Error("Playback check did not pass");
}finally{await b.close()}
