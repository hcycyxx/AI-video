import {init,validateProject} from './paths.mjs';
import {build} from './build.mjs';
import {render} from './render.mjs';
import {assemble} from './encode.mjs';
import {verify} from './verify.mjs';
const [verb='all',range]=process.argv.slice(2);
if(!['render','assemble','verify','all'].includes(verb))throw Error('Select render [0:3600], assemble, verify or all.');
init();validateProject();
const built=build();
if(verb==='render'||verb==='all'){
 const r=await render(built,{range});
 if(r.interrupted)process.exit(130);
}
if(verb==='assemble'||verb==='all')assemble(built);
if(verb==='verify'||verb==='all'){verify(built);await import('./playtest.mjs')}
