import React from 'react';
import {AbsoluteFill, Audio, Composition, Img, delayRender, continueRender, staticFile, useCurrentFrame, useVideoConfig, registerRoot} from 'remotion';

const c={ink:'#253743',paper:'#f4e8d4',cream:'#fff6db',yellow:'#ffc65a',cyan:'#8dd8bf',teal:'#326762',green:'#82b39a',peach:'#f1836c',red:'#b64b4d',plum:'#675582',navy:'#2d3f5d',wash:'#b5d8d3',light:'#fff2cb'};
const f=(u,a,b)=>Math.max(0,Math.min(1,(u-a)/(b-a)));
const ease=x=>1-(1-x)**3;
const I=(u,a,b,m,n)=>m+(n-m)*f(u,a,b);
const Font=({children,x,y,size=28,fill=c.ink,anchor='start',weight=900,...p})=><text x={x} y={y} textAnchor={anchor} dominantBaseline="central" fontSize={size} fontFamily="SockCN, sans-serif" fontWeight={weight} fill={fill} {...p}>{children}</text>;
const Tag=({x,y,w,children,color=c.teal})=><g transform={'translate('+x+' '+y+')'}><rect x="4" y="5" width={w} height="39" rx="17" fill={c.ink}/><rect width={w} height="39" rx="17" fill={color} stroke={c.ink} strokeWidth="2"/><Font x={w/2} y={19} size={19} fill={c.cream} anchor="middle">{children}</Font></g>;
const sockPath='M -39 -94 Q 0 -104 41 -92 L 39 -7 Q 102 1 109 29 Q 120 65 73 76 L -4 78 Q -43 76 -45 43 Z';
function Sock({x,y,s=1,rot=0,body=c.cyan,cuff=c.teal,design='star',mood='happy',flip=false,id='x'}){
 const stripe=design==='stripe'; const isDot=design==='dot';
 return <g transform={'translate('+x+' '+y+') rotate('+rot+') scale('+(flip?-s:s)+' '+s+')'}>
  <path d={sockPath} transform="translate(8 9)" fill="#253743" opacity=".65"/>
  <path d={sockPath} fill={body} stroke={c.ink} strokeWidth="4.5" strokeLinejoin="round"/>
  <clipPath id={'sock'+id}><path d={sockPath}/></clipPath>
  <g clipPath={'url(#sock'+id+')'}>
  <path d="M -60 -78 Q 0 -68 59 -80 L 58 -109 L -56 -109 Z" fill={cuff} stroke={c.ink} strokeWidth="3"/>
  <path d="M -25 -99 v18 m15 -20 v21 m15 -22 v21 m15 -20 v20 m15 -19 v18" fill="none" stroke="#fff7d8" strokeWidth="2.3" opacity=".5"/>
  {stripe&&<><path d="M -52 -56 Q 0 -42 57 -57 M -56 -29 Q 0 -15 61 -30 M -65 8 Q 5 26 80 8 M -52 41 Q 21 58 111 40" fill="none" stroke={c.cream} strokeWidth="13"/><path d="M -52 -51 Q 0 -38 57 -52 M -56 -25 Q 0 -11 61 -26 M -65 12 Q 5 31 80 12 M -52 45 Q 21 62 111 44" fill="none" stroke={c.peach} strokeWidth="2"/></>}
  {isDot&&Array.from({length:18},(_,i)=><circle key={i} cx={-32+(i%5)*31} cy={-59+Math.floor(i/5)*38} r={6.7} fill={c.peach} opacity=".82"/>)}
  <path d="M -56 20 Q -19 22 -7 83 L -56 88 Z M 88 5 Q 64 27 77 84 L 124 85 L 124 0 Z" fill={cuff} opacity=".49"/>
  <path d="M -41 -71 Q -25 -29 -27 30 Q -30 54 -14 63" fill="none" stroke="#fff8d6" strokeWidth="5" opacity=".51" strokeLinecap="round"/>
  {design==='star'&&<path d="M 42 20 l 5 11 12 2 -9 8 2 12 -10 -6 -11 6 2 -12 -9 -7 12 -2 Z" fill={c.yellow} stroke={c.ink} strokeWidth="2"/>}
  </g>
  <g stroke={c.ink} strokeLinecap="round" fill="none">
  {mood==='happy'?<><path d="M -25 -40 Q -20 -49 -15 -40 M 5 -39 Q 10 -48 16 -39" strokeWidth="4"/><path d="M -14 -24 Q -4 -11 5 -23" strokeWidth="3.7"/></>:<><path d="M -20 -42 v5 M 11 -42 v5" strokeWidth="5.8"/><ellipse cx="-4" cy="-22" rx="4.4" ry="5.7" strokeWidth="3"/></>}
  </g>
  <path d="M -28 -31 h-5 M 19 -29 h6" stroke={c.peach} strokeWidth="4" strokeLinecap="round"/>
 </g>;
}

function Heart({x,y,s=1,fill=c.peach,op=1}){return <path transform={'translate('+x+' '+y+') scale('+s+')'} opacity={op} d="M 0 8 C -33 -14 -9 -32 0 -15 C 11 -34 34 -15 0 8 Z" fill={fill} stroke={c.ink} strokeWidth="2"/>;}
const Spark=({x,y,s=1,col=c.yellow})=><path d="M 0 -18 Q 2 -2 15 0 Q 2 2 0 17 Q -2 2 -16 0 Q -2 -2 0 -18 Z" fill={col} transform={'translate('+x+' '+y+') scale('+s+')'}/>;

function Drum({t,edge=1,scale=1}){
 const spin=t*197, cx=640,cy=374;
 return <g transform={'translate('+cx+' '+cy+') scale('+scale+')'} opacity={edge}>
 <circle r="251" fill={c.ink} opacity=".55" transform="translate(8 15)"/>
 <circle r="250" fill={c.teal} stroke={c.ink} strokeWidth="5"/>
 <circle r="231" fill={c.wash} stroke={c.ink} strokeWidth="4"/>
 <circle r="213" fill={c.teal} stroke={c.ink} strokeWidth="4"/>
 <circle r="201" fill={c.ink}/><circle r="187" fill="#3b576a"/>
 <g transform={'rotate('+spin+')'}>
 {Array.from({length:28},(_,i)=><circle key={i} cx={173*Math.sin(i*Math.PI/14)} cy={173*Math.cos(i*Math.PI/14)} r={4+i%3} fill="#a4caba" opacity=".77"/>)}
 {Array.from({length:12},(_,i)=><path key={i} transform={'rotate('+(i*30)+')'} d="M -32 -181 Q -39 -149 -52 -138 Q -15 -159 0 -150 Q 21 -146 39 -168 Q 16 -160 -32 -181 Z" fill={i%2?'#607e83':'#4b6b79'}/>)}
 {[0,1,2,3,4].map((i)=><circle key={i} r={41+i*27} fill="none" stroke={i%2?'#466d79':'#608485'} strokeWidth="2"/>)}
 <path d="M -131 -98 Q -57 -189 16 -155 M -147 -54 Q -122 -91 -104 -113" stroke="#f5ffeb" strokeLinecap="round" opacity=".32" strokeWidth="8" fill="none"/>
 </g>
 <path d="M -174 -100 Q -150 -149 -112 -169" stroke="#fffce9" strokeWidth="10" strokeLinecap="round" fill="none" opacity=".79"/>
 </g>;
}

function Laundry({t}){
 const bounce=11*Math.sin(t*5); const k=f(t,3.65,5.06); const scale=1+ease(k)*7.5; const enter=ease(f(t,0,.75)); const missing=f(t,1.2,2.4);
 return <>
 <rect width="1280" height="720" fill={c.wash}/>
 <g opacity={1-f(t,4.1,4.4)}>
 <path d="M 0 528 H 1280 V 720 H0Z" fill="#dac998"/>
 {Array.from({length:12},(_,i)=><path key={i} d={'M '+(i*123-84)+' 0 v 529 M 0 '+(i*73)+' h1280'} stroke="#82afa8" opacity=".45" strokeWidth="2" fill="none"/>)}
 {Array.from({length:10},(_,i)=><path key={i} d={'M '+(i*120)+' 530 L '+(640+(i-5)*255)+' 720'} stroke="#b6aa83" opacity=".69" strokeWidth="3"/>)}
 <path d="M0 553 h1280 M0 601 h1280 M0 674 h1280" stroke="#b6aa83" strokeWidth="3"/>
 <path d="M72 449 h144 l-12 123 H84 Z" fill="#ddb15f" stroke={c.ink} strokeWidth="4"/>
 <path d="M72 459 q78 -24 143 0 M91 473 v89 M115 471 v96 M140 468 v103 M166 469 v100 M193 469 v98" fill="none" stroke="#9d7047" strokeWidth="3"/>
 <path d="M82 445 q6 -33 28 -24 q17 -26 37 -5 q18 -26 54 25" fill={c.peach} stroke={c.ink} strokeWidth="4"/>
 <path d="M1034 512 h174 m-146 0 v77 m114 -77 v77" fill="none" stroke={c.ink} strokeWidth="7" strokeLinecap="round"/>
 <path d="M1080 480 h65 l-10 32 h-46 Z" fill={c.peach} stroke={c.ink} strokeWidth="3"/>
 <path d="M1113 482 q-14 -40 -29 -38 q-22 -40 -2 -31 q26 14 31 69 q6 -65 34 -79 q14 -5 12 8 q-9 28 -46 71" fill={c.green} stroke={c.ink} strokeWidth="2.5"/>
 <path d="M399 101 h490 q49 0 49 46 v427 q0 37 -49 37 H399 q-52 0 -52 -40 V151 q0 -50 52 -50Z" transform="translate(14 13)" fill="#355a5c" opacity=".26"/>
 <path d="M399 101 h490 q49 0 49 46 v427 q0 37 -49 37 H399 q-52 0 -52 -40 V151 q0 -50 52 -50Z" fill={c.cream} stroke={c.ink} strokeWidth="5"/>
 <path d="M349 167 h587" stroke={c.ink} strokeWidth="4"/>
 <rect x="397" y="120" width="117" height="29" rx="9" fill={c.wash} stroke={c.ink} strokeWidth="3"/>
 <circle cx="796" cy="134" r="16" fill={c.yellow} stroke={c.ink} strokeWidth="3"/><path d="M796 124 v7" stroke={c.ink} strokeWidth="3" strokeLinecap="round"/>
 <rect x="830" y="119" width="65" height="30" rx="6" fill={c.teal}/><Font x={862} y={134} size={15} fill={c.cream} anchor="middle">少一只</Font>
 </g>
 <Drum t={Math.max(0,t-3.6)} scale={.83*scale}/>
 {t<3.93&&<g opacity={enter}><Sock x={356} y={494+bounce} s={1.10} rot={-13+3*Math.sin(t*7)} mood="gasp" id="laundry"/><Spark x={277} y={394+bounce} s={.83} col={c.peach}/>
 <g opacity={missing}><path d="M828 452 Q893 423 916 455" stroke={c.cream} strokeWidth="4" strokeDasharray="8 9" fill="none"/>
 <g transform="translate(939 468) rotate(16) scale(.85)"><path d={sockPath} fill="none" stroke={c.teal} strokeDasharray="10 11" strokeWidth="5"/><Font x={21} y={-14} anchor="middle" size={65} fill={c.teal}>？</Font></g></g>
 <g transform={'translate(0 '+(-20*(1-enter))+')'}><rect x="54" y="30" width="572" height="122" rx="20" fill={c.ink} opacity=".9"/><rect x="48" y="23" width="572" height="122" rx="20" fill={c.cream} stroke={c.ink} strokeWidth="4"/><Font x={75} y={61} size={37}>洗了两只袜子，</Font><Font x={75} y={108} size={38} fill={c.red}>怎么只剩一只？</Font></g></g>}
 <rect width="1280" height="720" opacity={.56*f(t,4.3,5.06)} fill={c.ink}/>
 </>;
}

function Vortex({t}){
 const u=f(t,4.34,6.28), sw=1+3.2*u*u, turn=u*510;
 return <>
 <rect width="1280" height="720" fill={c.ink}/>
 <g transform={'translate(640 365) rotate('+turn+') scale('+sw+')'}>
 {Array.from({length:17},(_,i)=><ellipse key={i} rx={12+i*38+18*u} ry={12+i*38+18*u} fill="none" stroke={[c.teal,c.wash,c.yellow,c.peach][i%4]} strokeWidth={3+i*1.2} strokeDasharray={(90+i*11)+' '+(42+i*7)} opacity={.44+.24*Math.cos(i)}/>)}
 {[0,1,2].map((i)=><Sock key={i} x={Math.cos(i*2.1)*163} y={Math.sin(i*2.1)*163} s={.31} rot={i*113} body={[c.peach,c.yellow,c.cyan][i]} id={'spin'+i}/>)}
 </g><rect width="1280" height="720" fill={c.yellow} opacity={.94*f(t,5.94,6.18)}/>
 </>;
}

function Cafe({t}){
 const v=t-6.0, enter=ease(f(v,0,.65)); const v1=f(v,2.1,2.3),v2=f(v,4.3,4.52),v3=f(v,5.66,6.36);
 const stage=v<2.25?0:v<4.47?1:2, date=['过膝袜','五指袜','条纹袜'][stage];
 const line=['我要找长一点的。','你介意我有五个脚趾吗？','我们花色不一样，但挺合拍。'][stage];
 const sockt=v%2.22;
 const wipe=Math.max(0,1-Math.abs(v-2.25)/.14,1-Math.abs(v-4.47)/.14);
 const msg=ease(f(v,7.5,8.35));
 return <>
 <rect width="1280" height="720" fill={c.plum}/>
 <rect x="0" y="0" width="1280" height="538" fill="#4e496a"/>
 <path d="M0 0 H1280 V99 Q1181 180 1098 93 Q1000 161 904 87 Q812 154 705 84 Q598 147 506 83 Q407 155 321 87 Q218 162 109 84 Q53 138 0 83 Z" fill={c.red} stroke={c.ink} strokeWidth="4"/>
 <path d="M0 33 Q322 112 639 79 Q976 108 1280 29" fill="none" stroke="#f6b49b" strokeWidth="3"/>
 {Array.from({length:15},(_,i)=><g key={i}><path d={'M '+(36+i*86)+' '+(54+33*Math.sin(i/15*Math.PI))+' v '+(22+i%2*17)} stroke={c.ink} strokeWidth="2"/><circle cx={36+i*86} cy={82+33*Math.sin(i/15*Math.PI)+i%2*17} r={5+i%3} fill={i%2?c.yellow:c.cream} opacity={.8+.16*Math.sin(v*6+i)}/></g>)}
 {Array.from({length:8},(_,i)=><path key={i} d={'M '+(43+i*161)+' 128 v416'} stroke="#776687" strokeWidth="3" opacity=".54"/>)}
 <path d="M0 540 h1280 v180 H0Z" fill="#754965"/>
 {Array.from({length:10},(_,i)=><path key={i} d={'M '+(i*143)+' 540 L '+(641+(i-4.5)*297)+' 720'} stroke="#a96177" strokeWidth="2"/>)}
 <path d="M0 584 H1280 M0 637 H1280 M0 696 H1280" stroke="#a96177" strokeWidth="2"/>
 <ellipse cx="641" cy="634" rx="402" ry="51" fill="#4b3b58" opacity=".8"/>
 <path d="M315 548 h649 l44 85 q-358 79 -728 0Z" fill="#ae5b66" stroke={c.ink} strokeWidth="3.5"/>
 <path d="M330 563 h620 l24 51 q-331 51 -671 0 Z" fill="none" stroke="#f4ad94" strokeDasharray="9 9" strokeWidth="3"/>
 <g opacity=".89">
 <Sock x={161} y={435} s={.55} body={c.peach} cuff={c.red} design="dot" rot={-12+2*Math.sin(v*3)} id="bg1"/>
 <Sock x={261} y={433} s={.59} body={c.yellow} cuff={c.plum} design="stripe" rot={13} flip id="bg2"/>
 <ellipse cx="215" cy="477" rx="128" ry="22" fill="#744f64" stroke={c.ink} strokeWidth="3"/>
 <Sock x={1011} y={422} s={.5} body={c.green} cuff={c.teal} design="stripe" rot={-10} id="bg3"/>
 <Sock x={1119} y={420} s={.63} body={c.peach} cuff={c.red} design="dot" rot={10+3*Math.sin(v*4)} flip id="bg4"/>
 <ellipse cx="1064" cy="469" rx="148" ry="24" fill="#744f64" stroke={c.ink} strokeWidth="3"/>
 </g>
 <g transform={'translate(0 '+(-27*(1-enter))+')'}>
 <rect x="453" y="146" width="389" height="93" rx="26" fill={c.ink} transform="translate(9 8)"/>
 <rect x="453" y="146" width="389" height="93" rx="26" fill="#f9d48b" stroke={c.ink} strokeWidth="4"/>
 <Font x={648} y={183} size={44} fill={c.red} anchor="middle">单袜相亲会</Font>
 <Font x={648} y={219} size={15} fill={c.ink} anchor="middle">不成双，不散场</Font>
 <Spark x={416} y={178} s={.85}/><Spark x={881} y={186} s={.93}/>
 </g>
 <path d="M471 510 h356 l22 65 h-396Z" fill="#de7c76" stroke={c.ink} strokeWidth="4"/>
 <path d="M484 560 h330" stroke="#ffbca2" strokeWidth="3" opacity=".8" strokeDasharray="7 8"/>
 <g opacity={enter}>
 <Sock x={488+7*v3} y={440+6*Math.sin(v*4)} s={1.26} body={c.cyan} cuff={c.teal} rot={-10+12*v3+3*Math.sin(v*4)} mood={stage===2?'happy':'gasp'} id="lead"/>
 <Sock x={813-10*v3} y={433+8*Math.sin(v*4+1.3)-16*(1-ease(f(sockt,0,.25)))} s={stage===0?1.34:1.18} body={[c.yellow,c.green,'#ed927b'][stage]} cuff={[c.red,c.teal,c.red][stage]} design={stage===0?'dot':'stripe'} rot={11-12*v3+6*Math.sin(v*3)} mood="happy" flip id="date"/>
 {stage===0&&<path d="M774 320 q38 -13 70 0 v-26 q-37 -13 -70 0 Z" fill={c.yellow} stroke={c.ink} strokeWidth="4"/>}
 {stage===1&&[0,1,2,3,4].map(i=><ellipse key={i} cx={682+i*12} cy={467-2*i} rx="9" ry="15" fill={c.green} stroke={c.ink} strokeWidth="3"/>)}
 </g>
 <g opacity={v3}>
 <circle cx="648" cy="478" r={37+3*Math.sin(v*13)} fill="#ffcc5f" opacity=".23"/>
 <path d="M633 532 v-43 h26 v43Z" fill={c.yellow} stroke={c.ink} strokeWidth="3"/>
 <path d="M645 488 q-13 -12 2 -28 q11 19 -2 28" fill={c.light} stroke={c.peach} strokeWidth="3"/>
 {[0,1,2].map(i=>{const p=(v*.39+i*.33)%1;return <Heart key={i} x={615+i*32+7*Math.sin(v*2+i)} y={431-p*128} s={.38+p*.38} op={Math.sin(p*Math.PI)} fill={i%2?c.yellow:c.peach}/>})}
 </g>
 <g opacity={enter*(1-msg)}>
 <Tag x={515} y={583} w={250} color={stage===2?c.red:c.teal}>{'第 '+(stage+1)+' 位：'+date}</Tag>
 <Font x={650} y={660} size={31} fill={c.cream} anchor="middle">{line}</Font>
 </g>
 <g opacity={msg} transform={'translate(0 '+(55*(1-msg))+')'}>
 <rect x="215" y="553" width="847" height="110" rx="23" fill={c.ink} transform="translate(9 9)"/>
 <rect x="215" y="553" width="847" height="110" rx="23" fill={c.cream} stroke={c.ink} strokeWidth="4"/>
 <Font x={259} y={583} size={18} fill={c.teal}>你的袜子发来一条消息</Font>
 <Font x={259} y={626} size={38} fill={c.red}>别等我了，我跟条纹袜挺好的。</Font>
 <Heart x={1003} y={607} s={.78}/>
 </g>
 <rect width="1280" height="720" fill={c.yellow} opacity={.78*wipe+.96*(1-f(v,0,.27))}/>
 </>;
}

const fontLoaded = new FontFace('SockCN', 'url('+staticFile('sock-cn.otf')+')', {weight:'900'}).load().then(font=>document.fonts.add(font));
function Film(){
 const [fontHandle]=React.useState(()=>delayRender('Loading title typeface'));
 React.useEffect(()=>{fontLoaded.then(()=>continueRender(fontHandle)).catch(()=>continueRender(fontHandle));},[fontHandle]);
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),t=frame/fps;
 return <AbsoluteFill style={{backgroundColor:c.ink}}>
 <style>{'@font-face{font-family:SockCN;src:url("'+staticFile('sock-cn.otf')+'") format("opentype");font-weight:900;font-display:block}'}</style>
 <svg width="1280" height="720" viewBox="0 0 1280 720" style={{display:'block'}}>
 <defs><pattern id="paper-speckles" width="79" height="71" patternUnits="userSpaceOnUse">{Array.from({length:39},(_,i)=><circle key={i} cx={(i*29+17)%79} cy={(i*31+9)%71} r={i%5?'.52':'1.1'} opacity={i%2?'.1':'.14'} fill={i%3?c.cream:c.ink}/>)}</pattern></defs>
 {t<4.48?<Laundry t={t}/>:t<6.00?<Vortex t={t}/>:t<17.1?<Cafe t={t}/>:<>
 <rect width="1280" height="720" fill={c.wash}/><circle cx="620" cy="338" r="223" fill={c.cream} stroke={c.ink} strokeWidth="3"/>
 <g transform="translate(11 11)" opacity=".25"><circle cx="620" cy="338" r="223" fill={c.teal}/></g>
 <Sock x={385} y={425+7*Math.sin(t*4)} s={1.64} rot={-12} mood="gasp" id="end"/>
 <path d="M569 218 h517 v236 H569Z" fill={c.ink} transform="translate(10 10)"/>
 <rect x="569" y="218" width="517" height="236" rx="28" fill={c.cream} stroke={c.ink} strokeWidth="4"/>
 <Font x={617} y={284} size={25} fill={c.teal}>原地单身的另一只：</Font>
 <Font x={617} y={348} size={51} fill={c.red}>那我穿谁？</Font>
 <Spark x={321} y={253+3*Math.sin(t*5)} s={1.4} col={c.red}/>
 <Tag x={531} y={566} w={344}>洗衣机失踪案　结案</Tag>
 </>}
 <rect width="1280" height="720" fill="url(#paper-speckles)" pointerEvents="none" />
 </svg>
 <Audio src={staticFile('original-score.wav')} />
 </AbsoluteFill>;
}
registerRoot(()=> <Composition id="LostSock" component={Film} width={1280} height={720} fps={24} durationInFrames={456}/>);

