from mux import *
from playwright.sync_api import sync_playwright
def run():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium'),args=['--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--disable-background-networking'])
        page=browser.new_page(viewport={'width':960,'height':540})
        page.goto(master.resolve().as_uri(),wait_until="domcontentloaded",timeout=20000)
        page.wait_for_selector('video',state='attached')
        page.wait_for_function('document.querySelector("video").readyState>=2 || document.querySelector("video").error !== null',timeout=25000)
        out=[]
        print(page.evaluate('''()=>{let v=document.querySelector('video');return [v.error?.message,v.readyState,v.duration,v.videoWidth,v.videoHeight]}'''),flush=True)
        for t in [.15,136.43,230.14,328.48,460.17,476.13]:
            data=page.evaluate('''async (t)=>{
              let v=document.querySelector("video");
              v.pause();v.currentTime=t;
              await new Promise((ok,no)=>{v.addEventListener('seeked',ok,{once:true});setTimeout(no,10000)});
              let start=v.currentTime,n=v.getVideoPlaybackQuality().totalVideoFrames;
              await v.play();await new Promise(done=>setTimeout(done,900));
              let end=v.currentTime;v.pause();
              return {start,end,frames:v.getVideoPlaybackQuality().totalVideoFrames-n,err:v.error?.message||null,width:v.videoWidth,height:v.videoHeight,duration:v.duration,ready:v.readyState}
            }''',t)
            print(data,flush=True)
            assert data['end']>data['start']+.3 and data['frames']>6 and data['err'] is None
            assert data['width']==1920 and data['height']==1080 and abs(data['duration']-480)<.02
            out.append(data)
        Path('review/playback.json').write_text(json.dumps({'player':'Chromium '+browser.version,'points':out},indent=2,ensure_ascii=False))
        browser.close()
if __name__=='__main__':run()
