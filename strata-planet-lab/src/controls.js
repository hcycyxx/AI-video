const copy=[
 ['EARTH','地球','从地表到地心，','一颗星球，四层结构。','平均半径','6,371'],
 ['CRUST','地壳','你脚下的岩层薄得惊人，','大洋之下的地壳尤其薄。','洋壳典型厚度约','5'],
 ['MANTLE','地幔','地幔大部分是固态岩石，','却能在漫长岁月里缓缓流动。','厚度约','2,900'],
 ['OUTER CORE','外核','这里的液态金属不断流动，','维系着地球的磁场。','厚度约','2,300'],
 ['INNER CORE','内核','最深处的铁镍球炽热无比，','却在巨大压力下保持固态。','半径约','1,221']
];
const initial=()=>({t:0,open:.60,spin:0,angle:0,lean:0,dive:0,layer:0,zoom:1,x:0,y:0});
let state=initial(),target=initial(),moving=!motion.matches,drag=null,last=performance.now(),tick=0,dirty=true;
const range=$('#range'),dive=$('#dive'),help=$('#help');
let oldKey='',oldVal=-1;
function update(s){
 $stage.style.setProperty("--dark",String(smooth(.01,.19,s.dive)));
 const diving=s.dive>.46,key=s.layer+':'+diving+':'+moving;
 if(oldKey!==key){
   let [en,label,a,b,metric,v]=copy[s.layer];
   if(diving&&s.layer===3){a='这些光流示意液态金属运动。';b='中央亮球是固态内核。'}
   $('#en').textContent=en;$('#name').textContent=label;
   $('#metric').textContent=metric;$('#value').textContent=v;
   $('#facts p').textContent=a;$('#facts p+p').textContent=b;
   for(let el of $$('[data-layer]'))el.setAttribute('aria-pressed',String(s.layer===Number(el.dataset.layer)));
   const caption=moving?'暂停运动':'播放运动';
   $('#spin').title=caption;$('#spin').setAttribute('aria-label',caption);$('#spin').setAttribute('aria-pressed',String(moving));
   $('#dive span').textContent=diving?'返回全景':'潜入地核';
   $('#gesture').textContent=diving?'拖动环顾，点选内核或外核':'左右拖动拆合，上下拖动旋转';
   range.disabled=diving;oldKey=key;
 }
 const now=round(s.open*100);
 if(oldVal!==now){
   range.value=String(now);range.style.setProperty('--pos',now+'%');$('#percent').textContent=now+'%';oldVal=now;
 }
}
function aim(layer){
 target.layer=state.layer=layer;
 if(target.dive>.5&&layer>2){dirty=true;return}
 target.dive=0;target.open=[.60,.92,.97,1,1][layer];target.lean=[0,-.075,.155,.06,.035][layer];
 target.angle=[0,.053,-.06,-.1,-.04][layer];target.zoom=1;dirty=true;
}
function plunge(inward){
 target.dive=Number(inward);
 target.layer=state.layer=inward?3:0;target.open=inward?1:.60;
 target.lean=0;target.angle=0;target.zoom=1;dirty=true;
}
function split(v){
 target.dive=state.dive=0;target.open=state.open=clamp(v);dirty=true;
 if(target.open<.52)target.layer=state.layer=0;
}
function twist(d){
 target.spin+=d;target.lean=.215*sin(target.spin*1.58);target.angle=.20*sin(target.spin*.94);dirty=true;
}
function restore(){
 state=initial();target=initial();drag=null;moving=!motion.matches;dirty=true;
}
function toggle(){moving=!moving;dirty=true}
function loop(now){
 const dt=clamp((now-last)*.001,0,.08);last=now;
 if(!help.open&&!document.hidden){
   if(moving&&!drag){state.t+=dt;target.spin+=dt*(.061+state.dive*.15);dirty=true}
   const f=motion.matches?1:1.-exp(-dt*6.);
   for(const k of ['dive','open','lean','angle','spin','zoom']){
     if(abs(state[k]-target[k])<=.0001)continue;
     state[k]=mix(state[k],target[k],f);dirty=true;
   }
   if(dirty){update(state);drawScene(state);dirty=false}
 }
 tick=requestAnimationFrame(loop)
}
function draw(i){
 if(!(i>=0&&i<3600&&Number.isInteger(i)))throw Error('Invalid frame '+i);
 const t=i/60,s=exhibit(t);update(s);const layout=drawScene(s);pointer(t,s,layout);
}
const dbg=gl.getExtension('WEBGL_debug_renderer_info');
window.film={draw,three:THREE.REVISION,rendererName:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
 webgl:gl.getParameter(gl.VERSION),state:()=>({...state,moving,phone,width:W,height:H}),stats:()=>({...R.info.render})};
size();
if(filmMode){draw(0)}
else{
 $planet.addEventListener('pointerdown',e=>{
  if(drag||e.button!==0)return;
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,open:state.open,spin:target.spin,mode:''};
  $planet.setPointerCapture(e.pointerId);
 });
 $planet.addEventListener('pointermove',e=>{
   if(!drag||e.pointerId!==drag.id)return;
   const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
   if(abs(dx)+abs(dy)<3&&!drag.mode)return;
   if(!drag.mode)drag.mode=target.dive>.5?'dive':abs(dx)>abs(dy)?'open':'rotate';
   if(drag.mode==='open')split(drag.open+dx/min(W*.57,H*.55));
   else{
     let delta=drag.mode==='dive'?dx-dy:-dy;
     target.spin=drag.spin+delta/max(160,min(W,H)*.22);twist(0);
   }
 });
 const release=e=>{if(drag?.id===e.pointerId)drag=null};
 for(const event of ['pointerup','pointercancel','lostpointercapture'])$planet.addEventListener(event,release);
 $('#spin').addEventListener('click',toggle);
 $('#reset').addEventListener('click',restore);
 $('#about').addEventListener('click',()=>help.showModal());
 $('#close').addEventListener('click',()=>help.close());
 help.addEventListener('click',e=>{if(e.target===help){const b=help.getBoundingClientRect();if(e.clientX<b.x||e.clientX>b.right||e.clientY<b.y||e.clientY>b.bottom)help.close()}});
 for(let btn of $$('[data-layer]'))btn.addEventListener('click',()=>aim(+btn.dataset.layer));
 range.addEventListener('input',()=>split(+range.value/100));
 dive.addEventListener('click',()=>plunge(target.dive<.5));
 addEventListener('keydown',e=>{
   if(help.open||e.altKey||e.metaKey||e.ctrlKey)return;
   if(e.code==='Escape'&&target.dive>.5){plunge(false);return}
   if(e.code==='KeyR'){restore();return}
   if(e.target.tagName==='INPUT'||e.target.tagName==='BUTTON')return;
   const sign=e.code==='ArrowLeft'||e.code==='ArrowDown'?-1:1;
   if(e.code==='Space'){e.preventDefault();toggle();return}
   if(e.code.startsWith('Arrow')){
    e.preventDefault();
    if(target.dive>.5||e.code==='ArrowDown'||e.code==='ArrowUp')twist(.18*sign);
    else split(target.open+sign*.05);
   }
 });
 addEventListener('resize',()=>{size();dirty=true});
 motion.addEventListener('change',()=>{if(motion.matches){moving=false;dirty=true}});
 update(state);drawScene(state);tick=requestAnimationFrame(loop);
}
$('#loading').hidden=true;window.ready=true;
