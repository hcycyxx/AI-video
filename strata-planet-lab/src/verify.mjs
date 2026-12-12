import fs from 'node:fs';
import path from 'node:path';
import {ROOT,P,N,hash} from './build.mjs';
import {work,out,master,runs,readJSON,save,assert,ordered} from './paths.mjs';
import {ff,probe,digest} from './ff.mjs';
import {wav} from './score.mjs';

const rounded=x=>+x.toFixed(6);
const median=a=>a.slice().sort((a,b)=>a-b)[Math.floor(a.length/2)];
function findDuplicates(digests){
  const seen=new Map(),repeats=[];
  digests.forEach((h,i)=>seen.has(h)?repeats.push([seen.get(h),i]):seen.set(h,i));
  return repeats;
}
function inspectVideo(movie,meta){
  const timestamps=probe(movie,['-threads','4','-select_streams','v:0','-show_entries','frame=best_effort_timestamp']).frames;
  const [num,den]=meta.time_base.split('/').map(Number);
  const ptsProblems=timestamps.flatMap((x,i)=>+x.best_effort_timestamp*num*P.fps===i*den?[]:[i]);
  const small=path.join(work,'decoded-small.y');
  // Full-resolution hashes and a second, reduced luminance stream for temporal QA.
  const {stdout,stderr}=ff(['-y','-v','info','-nostats','-threads','4','-filter_complex_threads','2','-i',movie,
    '-filter_complex','[0:v]split[full][mini];[full]blackframe=amount=98:threshold=26[measure];[mini]scale=64:36:flags=area,format=gray[thumb]',
    '-map','[measure]','-threads','1','-fps_mode','passthrough','-f','framemd5','-',
    '-map','[thumb]','-threads','1','-fps_mode','passthrough','-f','rawvideo',small]);
  const black=[...stderr.matchAll(/frame:(\d+) pblack:/g)].map(m=>Number(m[1]));
  const decoded=stdout.split('\n').filter(x=>/^\d+,/.test(x)).map(row=>row.split(',').at(-1).trim());
  save(path.join(out,'decoded.framemd5'),stdout);
  const thumb=fs.readFileSync(small),pix=64*36;
  assert(thumb.length===pix*decoded.length,'Corrupt visual QA stream');
  const mad=[],means=[],nearFreeze=[];
  for(let i=0;i<decoded.length;i++){
    let y=0,d=0;
    for(let j=i*pix;j<(i+1)*pix;j++){
      y+=thumb[j];if(i)d+=Math.abs(thumb[j]-thumb[j-pix]);
    }
    means.push(y/pix);mad.push(d/pix);
    if(i&&mad[i]<.08)nearFreeze.push(i);
  }
  const seams=[];
  for(let i=P.segments;i<decoded.length;i+=P.segments){
    const around=median(mad.slice(i-15,i+16));
    seams.push({i,seconds:i/P.fps,lumaMAD:rounded(mad[i]),medianNearby:rounded(around),
      relative:rounded(mad[i]/Math.max(.00001,around))});
  }
  return {
    decoded:decoded.length,timestamps:timestamps.length,ptsProblems,
    duplicateFrames:findDuplicates(decoded),blackFrames:black,nearFreeze,
    thresholds:{black:'>=98% of full Y plane under 26',nearFreeze:'mean abs change < 0.08 / 255 at 64x36'},
    lumaMin:rounded(Math.min(...means)),lumaMax:rounded(Math.max(...means)),
    motionMin:rounded(Math.min(...mad.slice(1))),motionMax:rounded(Math.max(...mad)),seams
  };
}
function inspectAudio(movie,aud,expectedHash){
  const reference=fs.readFileSync(wav);
  assert(hash(reference)===expectedHash,'Synthesized WAV changed since assembly');
  const pcm=ff(['-threads','2','-i',movie,'-map','0:a:0','-acodec','pcm_s16le','-f','s16le','-'],{encoding:null}).stdout;
  const samples=P.duration*P.sampleRate, actual=pcm.length/4;
  const source=reference.subarray(44);
  // Compare against the original stereo samples at each shared light/sound cue.
  function comparison(sec){
    let dot=0,x2=0,y2=0;
    const start=Math.round(sec*P.sampleRate)*4, end=Math.min((samples-1)*4,start+P.sampleRate*4);
    for(let i=start;i<end;i+=2){
      const x=source.readInt16LE(i),y=pcm.readInt16LE(i);
      dot+=x*y; x2+=x*x; y2+=y*y;
    }
    return {seconds:sec,videoFrame:Math.round(sec*P.fps),audioSample:start/4,zeroLagCorrelation:rounded(dot/Math.max(1,Math.sqrt(x2*y2)))};
  }
  let left=0,right=0,delta=0,peak=0;
  assert(aud.channels===2&&actual>=samples,'Short audio');
  for(let i=0;i<samples;i++){
    const l=pcm.readInt16LE(i*4)/32768,r=pcm.readInt16LE(i*4+2)/32768;
    left+=l*l; right+=r*r;delta+=(l-r)**2;peak=Math.max(peak,Math.abs(l),Math.abs(r));
  }
  const rms=sum=>rounded(Math.sqrt(sum/samples));
  return {rawDecodedSamplesPerChannel:actual,expectedPresentationSamples:samples,codecTailPadding:actual-samples,
    sampleRate:+aud.sample_rate,channels:aud.channels,layout:aud.channel_layout,presentationDurationTicks:+aud.duration_ts,
    presentationTimeBase:aud.time_base,peak:rounded(peak),leftRMS:rms(left),rightRMS:rms(right),stereoDifferenceRMS:rms(delta),
    cueChecks:[0,.65,3.25,5.8,12.5,17,22,28,34,39,40,45,51.4,55.7,58.07].map(comparison)};
}
export function verify(built){
  const report={checked:new Date().toISOString(),ok:false,spec:{size:[1920,1080],fps:60,frames:3600,seconds:60,rate:48000,channels:2},
    build:built.fingerprint,checks:{}};
  const result=path.join(out,'qa.json');
  try{
    const assembly=readJSON(path.join(out,'assembly.json'));
    const records=ordered(built.fingerprint);
    const device=readJSON(path.join(work,'device.json'));
    const summaries=[...new Set(records.map(m=>m.run))].map(id=>{
      const frames=records.filter(m=>m.run===id);
      const r=readJSON(path.join(runs,id+'.json'));
      return {run:id,usedFrames:frames.length,errors:r.errors,warnings:r.warnings,
        interrupted:r.state==='interrupted'||r.state==='running',browser:r.browser};
    });
    const hashes=records.map(m=>m.sha256);
    report.source={frameFiles:records.length,bytes:records.reduce((s,m)=>s+m.bytes,0),duplicateFrames:findDuplicates(hashes),
      device,consoleErrors:summaries.reduce((n,r)=>n+r.errors.length,0),runs:summaries};
    save(path.join(out,'frames.sha256'),hashes.map((h,i)=>h+'  '+String(i).padStart(6,'0')+'.jpg\n').join(''));
    const info=probe(master,['-show_streams','-show_format']);
    const video=info.streams.find(s=>s.codec_type==='video'),audio=info.streams.find(s=>s.codec_type==='audio');
    report.mp4={sha256:digest(master),bytes:fs.statSync(master).size,duration:+info.format.duration,format:info.format.format_name,
      video:{codec:video.codec_name,pixFmt:video.pix_fmt,width:video.width,height:video.height,
        rate:video.r_frame_rate,average:video.avg_frame_rate,start:+video.start_time,duration:+video.duration,frames:+video.nb_frames},
      audio:{codec:audio.codec_name,start:+audio.start_time,duration:+audio.duration}};
    const v=report.video=inspectVideo(master,video),a=report.audio=inspectAudio(master,audio,assembly.audio.sha256);
    const m=report.mp4;
    // Label and button-state changes are native parts of the scripted interactions.
    const actions=[.65,3.25,5.8,12.5,17,22,28,34,36.37,39,40,45,47,51.4,55.7];
    const plannedHit=i=>actions.some(t=>Math.abs(P.fps*t-i)<3);
    const runLengths=[];
    for(const f of v.nearFreeze){
      const last=runLengths.at(-1);
      if(last&&last.end===f-1){last.end=f;last.frames++}
      else runLengths.push({start:f,end:f,frames:1});
    }
    report.editDecisionList={
      shots:1,actions,method:'Continuous timeline with pointer motion, layer selection and dive. Labels switch on selection.',
      lowMotionThreshold:'Report low motion (64x36 derivative < 0.08/255); fail at half a second of sustained low motion.',
      longestLowMotionRun:Math.max(0,...runLengths.map(e=>e.frames)),
      largestRuns:runLengths.sort((x,y)=>y.frames-x.frames).slice(0,6)
    };
    report.checks={
      checksum:m.sha256===assembly.sha256&&assembly.build===built.fingerprint,
      sourceIntegrity:records.every(x=>x.deviceKey===device.deviceKey)&&!report.source.duplicateFrames.length,
      browser:report.source.consoleErrors===0, mp4:m.format.includes('mp4')&&info.streams.length===2,
      format:video.codec_name==='h264'&&video.pix_fmt==='yuv420p'&&video.width===P.width&&video.height===P.height,
      frameRate:video.r_frame_rate==='60/1'&&video.avg_frame_rate==='60/1'&&v.ptsProblems.length===0,
      frameCount:v.decoded===N&&v.timestamps===N&&+video.nb_frames===N,
      duration:m.duration===60&&+video.duration===60&&+audio.duration===60,
      noBlackFrames:v.blackFrames.length===0,noDuplicates:v.duplicateFrames.length===0,
      motion:report.editDecisionList.longestLowMotionRun<30,seams:v.seams.length===(N/P.segments)-1&&v.seams.every(s=>s.relative>.025&&(s.relative<11||plannedHit(s.i))),
      audio:audio.codec_name==='aac'&&a.sampleRate===48000&&a.channels===2&&a.layout==='stereo'&&a.stereoDifferenceRMS>.001&&a.peak<1,
      sync:+video.start_time===0&&+audio.start_time===0&&audio.time_base==='1/48000'&&+audio.duration_ts===2880000
        &&a.codecTailPadding>=0&&a.codecTailPadding<1024&&a.cueChecks.every(c=>c.zeroLagCorrelation>.96)
    };
    const failures=Object.entries(report.checks).filter(([,ok])=>!ok).map(([name])=>name);
    assert(!failures.length,'QA failure: '+failures.join(', '));
    report.ok=true;console.log('PASS',JSON.stringify(m),report.checks);
  }catch(e){report.error=String(e).slice(0,520);throw e}
  finally{save(result,report)}
  return report;
}
