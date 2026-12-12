const path=require('path'),fs=require('fs'),http=require('http'),{once}=require('events'),{spawn}=require('child_process'),{launch}=require('./probe.cjs');
const gl=process.env.GL!=='0', width=Number(process.env.W||1920),height=Math.round(width*9/16),aa=process.env.AA==='0'?0:4;
const args=process.argv.slice(2);
const src=process.env.SRC||'../bottle-ocean.html';
const html=fs.readFileSync(src);
const cam=require('./cam.cjs');
const test=(process.env.TIMES!==undefined);
const start=Number(process.env.FROM||0),end=Number(process.env.TO||60),frameCount=end-start;
const times=test?process.env.TIMES.split(',').map(Number):Array.from({length:frameCount},(_,i)=>(i+start)/60);
const frames=times.map(t=>[t,cam(t)]);
const dir=process.env.DIR||'out';fs.mkdirSync(dir,{recursive:true});
const isMP4=process.env.MP4;
const masterPath=path.resolve(dir,(process.env.PREFIX||'film')+'_'+start+'_'+end+'.mp4');
const opt=process.env;
const ffBase=['-loglevel','error','-hide_banner','-y','-threads','1','-filter_threads','2','-f','rawvideo','-video_size',width+'x'+height,'-framerate','60','-pixel_format','rgba','-i','pipe:0','-vf','vflip'];
let enc,engine,browser,server,n=0,received=0;
async function capture(){
 const active=performance.now();
 const write=p=>new Promise((rs,rj)=>{p.on('error',rj);p.on('close',(c,s)=>c||s?rj(Error('terminated '+c+','+s)):rs());});
 if(gl){
   engine=spawn('./mesa',[width,height,aa],{env:{...process.env,LP_NUM_THREADS:process.env.LP||'7',MESA_SHADER_CACHE_DIR:path.resolve('./mesa-cache')},stdio:['pipe','pipe','inherit']});
 }
 let writer;
 if(test||isMP4){
  const ffargs=test?[...ffBase,'-start_number','0','-fps_mode','passthrough','-threads','2','-compression_level','2',dir+'/%03d.png']:[...ffBase.slice(0,-1),'vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset',opt.PRESET||'veryfast','-crf',opt.CRF||'15','-threads',opt.TR||'4','-g','120','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:aq-mode=3:aq-strength=0.79','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',masterPath];
  enc=spawn('ffmpeg',ffargs,{stdio:['pipe','ignore','inherit']});writer=enc.stdin;
 }
 const terminal=()=>{process.exitCode=1;browser?.close();server?.close();process.exit(1)};
 const done=[engine,enc].filter(Boolean).map(p=>write(p).catch(e=>{console.error(e);terminal()}));
 let baseline;
 const update=b=>{received+=b.length;const f=Math.floor(received/(4*width*height));if(f>n){n=f;if(n===1){baseline=performance.now();console.log('frame 1 by '+(baseline-active).toFixed(0)+' ms');}if(n%60===0||n===frames.length||n===10||n===30){let t=(performance.now()-baseline)*.001;console.log(n+' / '+frames.length,'fps',((n-1)/t).toFixed(3),'ETA',((frames.length-n)*t/(n-1)).toFixed(1),'seconds');}}};
 if(gl){engine.stdout.on('data',update); if(writer) engine.stdout.pipe(writer); writer=engine.stdin;}
 let recv=0, pending=Promise.resolve();
 const nonce='/scene-'+require('crypto').randomBytes(16).toString('hex');
 server=http.createServer((req,res)=>{
   const url=req.url.split('?')[0];
   if(url===nonce&&req.method==='GET'){res.writeHead(200,{'Content-Type':'text/html;charset=utf-8'});return res.end(html);}
   if(url===nonce+'/frame'&&req.method==='POST'){
     const id=Number(req.url.split('?')[1]); const chunks=[];
     req.on('data',d=>chunks.push(d)); const closed=once(req,'end');
     pending=pending.then(async()=>{await closed;
       if(id!==recv++)throw Error('out of order '+id+' recv '+recv);
       let data=Buffer.concat(chunks);if(!gl)update(data);
       if(writer&&!writer.write(data))await once(writer,'drain');res.writeHead(204);res.end();
      }).catch(e=>{console.error(e);terminal()});return;
   }
   res.writeHead(404);res.end();
 });
 server.listen(0,'127.0.0.1');await once(server,'listening');
 browser=await launch();const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
 if(gl)await page.addInitScript({content:fs.readFileSync('bridge.js','utf-8').replace('__GL_OPS__',fs.readFileSync('ops.json','utf-8'))});
 page.on('console',m=>{if(m.type()==='error'||opt.LOG)console.log(m.type(),m.text().slice(0,1600))});
 page.on('pageerror',e=>console.error(e));
 await page.goto('http://127.0.0.1:'+server.address().port+nonce+'?capture=1&aa='+(aa?1:0));
 await page.waitForFunction(()=>window.BOTTLE_CAPTURE?.renderFrame,undefined,{timeout:19000});
 await page.evaluate(async({frames,gl,nonce,width,height})=>{
   const c=document.querySelector('canvas');const ctx=c.getContext('webgl2');
   if(c.width!==width||c.height!==height)throw Error('canvas '+c.width+'x'+c.height+' expected '+width+'x'+height);
   let bytes=gl?null:new Uint8Array(width*height*4),i=0,transfer=0;
   for(const [t,opts] of frames){
    BOTTLE_CAPTURE.renderFrame(t,opts);
    if(ctx.isContextLost())throw Error('context lost '+i);
    if(!gl)ctx.readPixels(0,0,c.width,c.height,ctx.RGBA,ctx.UNSIGNED_BYTE,bytes);else bytes=window.getReplayBuffer();
    if(i<2)console.log(i+' at '+t+': '+bytes.byteLength+' bytes');
    if(transfer)await transfer;transfer=fetch(nonce+'/frame?'+i++,{method:'POST',body:bytes}).then(r=>{if(!r.ok)throw Error('post failed')});
   }
   await transfer;
 },{frames,gl,nonce,width,height});
 await pending;writer?.end();await Promise.all(done);await browser.close();server.close();
 if(n!==frames.length)throw Error('Incomplete '+n);
 console.log('Complete',n,width,height,'AA'+aa,(performance.now()-active)/1000,'s');
}
capture().catch(e=>{console.error(e);browser?.close();enc?.kill();engine?.kill();server?.close();process.exit(1)});
