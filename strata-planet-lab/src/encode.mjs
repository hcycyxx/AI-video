import fs from 'node:fs';
import path from 'node:path';
import {ROOT,P,N,hash} from './build.mjs';
import {check,init,out,work,frames,parts,master,keyFile,assert,readJSON,save,freeMiB} from './paths.mjs';
import {ff,probe,digest} from './ff.mjs';

import {score,wav} from './score.mjs';

const fps=String(P.fps), span=P.segments;
const opts=['-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','3',
  '-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1',
  '-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
  '-g','120','-keyint_min','60','-pix_fmt','yuv420p','-fps_mode','passthrough','-video_track_timescale','60000'];

export function done({fingerprint},k){
  const target=path.join(parts,'clip-'+k+'.mp4'), meta=target+'.json';
  if(!fs.existsSync(target)||!fs.existsSync(meta))return;
  try{
    const m=readJSON(meta),start=k*span,end=start+span;
    const records=[];
    for(let i=start;i<end;i++){
      const rec=readJSON(path.join(frames,String(i).padStart(6,'0')+'.json'));
      if(rec.i!==i||rec.fingerprint!==fingerprint||rec.consoleErrors!==0)return;
      records.push(rec.sha256);
    }
    const sig=hash(JSON.stringify({start,end,fingerprint,records,opts}));
    if(sig===m.signature&&digest(target)===m.sha256)return m;
  }catch{}
}
export function encodePart({fingerprint},k){
  const ready=done({fingerprint},k);if(ready)return ready;
  const start=k*span,end=Math.min(start+span,N);
  assert(Number.isInteger(k)&&start>=0&&start<N,'Bad segment id');
  const records=[];
  for(let i=start;i<end;i++){
    const m=check(i,fingerprint);
    assert(m,'Missing/corrupt frame '+i+': run npm run render (will recover holes)');
    records.push(m.sha256);
  }
  const part='clip-'+k+'.mp4', target=path.join(parts,part), temp=target+'.partial.mp4', meta=target+'.json';
  const signature=hash(JSON.stringify({start,end,fingerprint,records,opts}));
  if(fs.existsSync(target)&&fs.existsSync(meta)){
    try{
      const m=readJSON(meta);
      if(m.signature===signature&&digest(target)===m.sha256){
        console.log('reuse',part);return m;
      }
    }catch{} // Bad cache metadata: re-encode just this segment.
  }
  assert(freeMiB(work)>98,'Work volume nearly full');
  const started=Date.now();
  ff(['-y','-filter_threads','2','-framerate',fps,'-start_number',String(start),
      '-i',path.join(frames,'%06d.jpg'),'-frames:v',String(end-start),...opts,temp]);
  const s=probe(temp,['-select_streams','v:0','-show_streams']).streams[0];
  assert(+s.nb_frames===end-start&&+s.duration===(end-start)/P.fps&&s.avg_frame_rate===fps+'/1','Invalid encoded part '+k);
  fs.renameSync(temp,target);
  const m={part,start,end,signature,sha256:digest(target),bytes:fs.statSync(target).size,seconds:+s.duration,encodingTime:(Date.now()-started)/1000};
  save(meta,m);
  assert(done({fingerprint},k),'Invalid chunk checksum');
  if(!process.env.KEEP_FRAMES){
    for(let i=start;i<end;i++)
      fs.unlinkSync(path.join(frames,String(i).padStart(6,'0')+'.jpg'));
  }
  console.log('encoded',m.part,m.bytes,'bytes in',m.encodingTime,'s');return m;
}
export function assemble(built){
  init();
  assert(readJSON(keyFile).fingerprint===built.fingerprint,'Frames belong to a different build');
  const segments=Array.from({length:Math.ceil(N/span)},(_,k)=>encodePart(built,k));
  const audio=score(), list=path.join(parts,'join.ffconcat');
  save(list,'ffconcat version 1.0\n'+segments.map(m=>"file '"+m.part+"'\nduration "+m.seconds+'\n').join(''));
  const budget=segments.reduce((a,m)=>a+m.bytes,0);
  assert(freeMiB(out)>budget/1048576+64,'Not enough disk for safe atomic MP4 assembly');
  const tmp=master+'.partial.mp4';
  ff(['-y','-threads','2','-filter_threads','2','-f','concat','-safe','1','-i',list,'-i',wav,'-map','0:v:0','-map','1:a:0',
      '-c:v','copy',
      '-fps_mode','passthrough','-video_track_timescale','60000','-c:a','aac','-ar','48000','-ac','2','-b:a','256k',
      '-metadata','title=星球解剖台 · STRATA','-metadata','comment=Original procedural WebGL2 render; 3600 independent frames',
      '-movflags','+faststart',tmp],{cwd:ROOT});
  fs.renameSync(tmp,master);
  const m={build:built.fingerprint,audio,segments,movie: path.basename(master),bytes:fs.statSync(master).size,sha256:digest(master)};
  save(path.join(out,'assembly.json'),m);
  console.log('assembled',m.movie,m.bytes,'bytes. Run verification before delivery.');
  return m;
}
