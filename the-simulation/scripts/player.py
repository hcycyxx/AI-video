"""Player-level test. Six time-based seeks, each with video plus audio output.
SDL sends decoded frames and PCM to virtual display and speakers on the cloud host."""
from mux import *
import re, time
def run():
    os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software')
    clips=[]
    player=sp.check_output(['ffplay','-version']).decode().splitlines()[0]
    for start in (.12,136.4,230.14,328.48,460.17,476.13):
        cmd=['ffplay','-hide_banner','-loglevel','info','-autoexit','-x','480','-y','270','-threads','2','-noframedrop','-sync','video','-ss',str(start),'-t','1.25','-vf','scale=480:270,showinfo','-af','ashowinfo','-stats',str(master)]
        t=time.monotonic()
        r=sp.run(cmd,stderr=sp.PIPE,timeout=35)
        txt=r.stderr.decode('utf8',errors='replace')
        print('return',r.returncode,'at',start,flush=True)
        def points(typ):
            return [(float(ts),h) for ts,h in re.findall(r'\[Parsed_'+typ+r'_\d+[^\]]*\][^\r\n]*?pts_time:\s*([\d.]+)[^\r\n]*?checksum:\s*([\dA-Fa-f]+)',txt)]
        video=points('showinfo');audio=points('ashowinfo')
        if not video or not audio:
            print(txt[-1570:]);raise RuntimeError('player gave no AV')
        results=dict(seek_s=start,video_frame_count=len(video),audio_frame_count=len(audio),first_video_pts=video[0][0],last_video_pts=video[-1][0],first_audio_pts=audio[0][0],last_audio_pts=audio[-1][0],unique_video_checksums=len(set(hash for _,hash in video)),wall_seconds=round(time.monotonic()-t,3))
        print(results,flush=True)
        assert r.returncode==0 and len(video)>26 and video[-1][0]-video[0][0]>.7 and audio[-1][0]-audio[0][0]>.7 and results['unique_video_checksums']>18
        clips.append(results)
    Path('review/playback.json').write_text(json.dumps(dict(player=player,output='SDL virtual video and audio',checks=clips),indent=2))
if __name__=='__main__':run()
