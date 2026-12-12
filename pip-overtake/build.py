"""Pack the offline-native frame player. No CDN or local server required."""
import base64,json,subprocess as sp,os
from pathlib import Path
root=Path(os.getenv('WORK','work'));src=Path('src')
def encode(f,mt):
 return 'data:'+mt+';base64,'+base64.b64encode(f.read_bytes()).decode()
music=root/'score.m4a'
sp.run(['ffmpeg','-v','error','-i',str(root/'overtake.wav'),'-c:a','aac','-ar','48000','-b:a','224k','-movflags','+faststart','-y',str(music)],check=True)
shaders={f.name:f.read_text()for f in src.iterdir()if f.suffix in ['.vert','.frag','.glsl']}
files={'waves':'ripples.png','clouds':'cloudbank.png','stars':'stardust.png','land':'terrain.jpg','mist':'clouds.jpg','moon':'regolith.png','jupiter':'bands.jpg','bending':'bending.png','dialTex':'clock.png','speedTex':'velocity.png'}
images={k:encode(Path('art')/n,'image/jpeg'if n.endswith('.jpg')else'image/png')for k,n in files.items()}
main='\n'.join((src/(i+'.js')).read_text() for i in ('base','rider','trajectory','player'))
tokens={'__SOUND__':encode(music,'audio/mp4'),'__LIB__':Path('lib/three.min.js').read_text(),'__SHADERS__':json.dumps(shaders),'__MEDIA__':json.dumps(images),'__SCENE__':main}
page=Path('editor.html').read_text()
for k,v in tokens.items():page=page.replace(k,v)
(root/'PIP-Overtake.html').write_text(page)
