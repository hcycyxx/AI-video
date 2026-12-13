"""White Whale — offline render, frame-n deterministic playback. No camera capture."""
import sys,os,hashlib,time,base64,json,struct
from pathlib import Path
from playwright.sync_api import sync_playwright
directory=Path(__file__).resolve().parent
os.chdir(directory)
source=directory/'index.html'
if '--edited' not in sys.argv:
 assert hashlib.sha256(source.read_bytes()).hexdigest()=='5581cc9c419644fcd2b60a50edaeecaca515da5bb7a768fc9768f30d4603ffd4'
frames=directory/'frames'
frames.mkdir(exist_ok=True)
plan=[(0,0),(360,1),(480,3),(540,4),(600,0),(1320,5),(1440,6),(1560,0)]
def mode(index):return [m for f,m in plan if f<=index][-1]
smoke='--smoke' in sys.argv
with sync_playwright() as p:
 chrome=p.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--no-first-run','--no-default-browser-check'])
 try:
  q=chrome.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1,offline=True)
  problems=[]
  q.on('pageerror',lambda e:problems.append(str(e)[:1200]))
  q.on('console',lambda m:problems.append(m.text[:1200]) if m.type in ('error','warning') else None)
  q.on('request',lambda s:problems.append('remote') if not s.url.startswith(('file:','data:','blob:')) else None)
  q.goto(source.as_uri());q.wait_for_function('!!window.rail3',timeout=35000)
  print(chrome.version,q.evaluate('() => {rail3.preview(0,0); const c=document.querySelector("canvas");return [c.width,c.height,rail3.geometry]}'))
  count=0; started=time.perf_counter()
  ids=[0,1,360,480,540,986,1320,1440,2159] if smoke else range(2160)
  for n in ids:
   file=frames/('%05d.png'%n)
   if file.exists() and file.stat().st_size>150000 and not smoke:continue
   state=q.evaluate("""([frame,mode])=>{
    rail3.preview(frame/60,mode);
    const c=document.querySelector('canvas'), gl=c.getContext('webgl2'), shot=c.toDataURL('image/png');
    const {travel,markers,gates}=rail3.telemetry;
    return [shot.split(',')[1],gl.getError(),rail3.time,rail3.mode,rail3.folding,travel,markers,gates]
    }""",[n,mode(n)])
   assert not problems and not state[1] and abs(state[2]*60-n)<1e-6 and state[3]==mode(n),(problems,state[1:5])
   data=base64.b64decode(state[0]);assert len(data)>150000 and struct.unpack('>II',data[16:24])==(1920,1080)
   tmp=file.with_suffix('.part')
   tmp.write_bytes(data);tmp.replace(file)
   file.with_suffix('.json').write_text(json.dumps(state[1:]),encoding='utf8')
   count+=1
   if smoke or count%90==0 or n==2159:
    print('frame',n+1,'mode',state[3],'B',len(data),'fps',round(count/(time.perf_counter()-started),2),'elapsed',round(time.perf_counter()-started,2),flush=True)
  assert not problems,problems
 finally:chrome.close()
