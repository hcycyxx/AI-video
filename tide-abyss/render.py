"""Offline lossless renderer for the film. Python 3.12 + Chrome/Playwright."""
from pathlib import Path
import os,sys,time,hashlib,base64,shutil,io,json
from PIL import Image
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
p=d/'index.html'
if hashlib.sha256(p.read_bytes()).hexdigest()!='cd30b8cea928c33337ab85cacef834c280ac444ed974616fb1eb3050dd485d79': raise RuntimeError('Source checksum mismatch')
frames=d/'frames';frames.mkdir(exist_ok=True)
if os.name=='nt':
    import ctypes
    k=ctypes.windll.kernel32
    k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
w,h=1920,1080
def valid(path):
    if not path.exists():return False
    with path.open('rb') as f:
        if path.stat().st_size<10000:return False
        f.seek(-8,2);return f.read()==b'IEND\xaeB`\x82'
def main():
  sample=('--sample' in sys.argv)
  ix=[0,94,252,265,640,659,678,704,1047,1662,2340,2999] if sample else range(3000)
  count=0; t0=time.perf_counter()
  with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-extensions','--disable-background-networking','--disable-component-update','--mute-audio','--force-color-profile=srgb','--renderer-process-limit=2'])
    try:
      page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,offline=True)
      faults=[];remote=[]
      page.on('pageerror',lambda err:faults.append(str(err)[:260]))
      page.on('console',lambda m:faults.append(m.text[:260]) if m.type=='error' else None)
      page.on('request',lambda r:remote.append(r.url[:22]) if r.url.startswith('http') else None)
      page.goto(p.as_uri()+'?qa',wait_until='domcontentloaded',timeout=65000)
      print('chrome',b.version,'WebGL2',page.evaluate("""()=>{let g=document.querySelector("canvas").getContext("webgl2");return [g.drawingBufferWidth,g.drawingBufferHeight,g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)]}"""),flush=True)
      js="""i=>{tide.renderAtFrame(i,0);let s=tide.inspect();if(s.gl||s.width!==1920||s.height!==1080||Math.abs(s.time-i/60)>1e-6||s.playing)throw Error('invalid dt '+JSON.stringify(s));return document.querySelector('canvas').toDataURL('image/png').split(',')[1]}"""
      for i in ix:
        out=frames/f'f{i:04d}.png'
        if valid(out):continue
        t1=time.perf_counter()
        if i%100==0 and shutil.disk_usage(frames).free<9*1024**3: raise OSError('disk headroom')
        data=base64.b64decode(page.evaluate(js,i),validate=True)
        if faults or remote: raise RuntimeError([faults,remote])
        if len(data)<10000 or Image.open(io.BytesIO(data)).size!=(w,h): raise RuntimeError('bad frame '+str(i))
        t=out.with_suffix('.part')
        t.write_bytes(data)
        os.replace(t,out);count+=1
        if sample or not i%100 or i==2999 or count==1:
            print(i,len(data),round(time.perf_counter()-t0,2),round(time.perf_counter()-t1,3),flush=True)
        if not sample:time.sleep(max(.011,.087-(time.perf_counter()-t1)))
      print('count',count,'remote',remote,'errors',faults,'elapsed',time.perf_counter()-t0,flush=True)
    finally:b.close()
if __name__=='__main__':main()
