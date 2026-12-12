import React from 'react';
import {AbsoluteFill, Audio, Composition, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import T from './public/timeline.json';
const C={b:'#070a13',v:'#b898ff',d:'#6c4afb',teal:'#6fe3d3',white:'#f5efff',mut:'#99a7c1',pale:'#d7c9ea',edge:'#29314a',warm:'#fed29b'};
const chapters=['离奇的光片','真空里的胶带','为什么会发射','现实中的边界'];
const E=x=>1-(1-x)**3, f=(a,b,x)=>Math.max(0,Math.min(1,(x-a)/(b-a)));
const lerp=(a,b,t)=>a+(b-a)*t;
const PI=Math.PI;
const F=({x,y,children,size=24,color=C.white,anchor='start',...p})=><text x={x} y={y} textAnchor={anchor} dominantBaseline="central" fontSize={size} fontFamily="TapeCN, sans-serif" fontWeight="900" fill={color} {...p}>{children}</text>;
const Path=({d,color=C.v,w=3,...p})=><path d={d} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" {...p}/>;
const label=(x,y,text,col=C.teal,size=18)=><F x={x} y={y} size={size} color={col}>{text}</F>;
const Box=({x,y,w,h,children})=><g><rect x={x} y={y} width={w} height={h} rx="16" fill="url(#panel)" stroke={C.edge} strokeWidth="1.5"/>{children}</g>;
const Spark=({x,y,s=1,phase=0,col=C.v})=><g transform={'translate('+x+' '+y+') scale('+s+')'} stroke={col} strokeWidth="2.4" fill="none" opacity={Math.max(0,1-phase)}>
 <circle r={12+phase*62} strokeDasharray="4 10"/><circle r={3+phase*42} strokeWidth="1.2"/><path d="M-25 0 H-9 M25 0 H9 M0 -25 V-9 M0 25 V9 M-16 -16 L-6 -6 M16 -16 L6 -6 M-16 16 L-6 6 M16 16 L6 6"/><circle r="5" fill="#fff0fe" filter="url(#glow)"/></g>;

function Grid({t}){
 return <><rect width="1280" height="720" fill="url(#space)"/>
 <g opacity=".35" transform={'translate('+Math.sin(t*.45)*7+' 0)'}>
 {Array.from({length:94},(_,i)=><circle key={i} cx={(i*342.83+15)%1280} cy={(i*141.84+56)%720} r={i%7===0?1.4:.72} fill={i%13===0?C.v:C.pale} opacity={.25+.6*((1+Math.sin(t*1.4+i*4))/2)}/>)}</g>
 <rect x="0" y="101" width="1280" height="464" fill="url(#grid)" opacity=".52"/>
 <path d="M62 105 h1156 M62 585 h1156" stroke="#2b3249" strokeWidth="1"/>
 </>;
}
function Tape({x,y,s=1,rot=0}){
 return <g transform={'translate('+x+' '+y+') rotate('+rot+') scale('+s+')'}>
 <ellipse cx="-15" cy="3" rx="102" ry="76" fill="#392e60" opacity=".63" stroke="#68628a" strokeWidth="3"/>
 <path d="M-16 -74 Q-42 -74 -56 -57 Q-93 -27 -81 26 Q-69 64 -35 73 L-7 77 Q-52 40 -49 -7 Q-47 -55 -16 -74" fill="#7464a3" fillOpacity=".63"/>
 <ellipse cx="16" cy="0" rx="101" ry="77" fill="url(#tape)" stroke="#ded3f8" strokeWidth="3.5"/>
 <ellipse cx="16" cy="0" rx="61" ry="48" fill="#181a33" stroke="#d1bfef" strokeWidth="2.45"/>
 <ellipse cx="16" cy="0" rx="52" ry="38" fill="#0f152a" stroke="#7d749f" strokeWidth="1.55"/>
 <path d="M50 -63 Q81 -55 98 -26 M-74 17 Q-56 63 -5 68" stroke="#fef2ff" strokeWidth="4.2" strokeLinecap="round" opacity=".74" fill="none"/>
 <path d="M-85 2 Q-69 -43 -29 -51" stroke="#f8eac6" strokeWidth="6" strokeLinecap="round" opacity=".4" fill="none"/>
 </g>;
}
function XFilm({t,x=731,y=159,s=1,mini=false}){
 const scanner=48+((t*.3)%1)*221;
 return <g transform={'translate('+x+' '+y+') scale('+s+')'}>
 <rect width="474" height="369" rx="18" fill="#050914" stroke="#5d517f" strokeWidth="2.7"/>
 <rect x="14" y="14" width="446" height="340" rx="9" fill="#0a121f" stroke="#323b59"/>
 <rect x="14" y="14" width="446" height="340" rx="9" fill="url(#scan)"/>
 <g transform="translate(90 204) rotate(-13)" opacity=".96">
 <path d="M-24 -39 Q9 -51 46 -43 L95 -35 Q148 -41 194 -36 Q236 -45 276 -26 Q303 -12 300 11 Q297 35 267 42 Q230 48 187 40 Q142 43 98 37 Q53 44 10 41 Q-23 40 -28 26 Z" fill="#3e6998" fillOpacity=".28" stroke="#7c9bb4" strokeOpacity=".49" strokeWidth="3"/>
 <path d="M-20 -20 Q24 -32 42 -25 L111 -26 Q122 -29 130 -18 Q137 -7 126 2 Q136 12 127 23 Q116 31 97 23 L29 27 Q-1 32 -26 21 Z" fill="#d9eafb" opacity=".30" stroke="#aed8f6" strokeWidth="3"/>
 <path d="M141 -21 Q154 -26 163 -20 L194 -18 Q208 -21 219 -16 Q228 -3 219 5 Q226 18 213 24 Q205 27 195 21 L159 25 Q143 27 140 16 Q151 6 142 0 Q136 -8 141 -21Z" fill="#dbedf6" opacity=".50" stroke="#c5eaff" strokeWidth="2.2"/>
 <path d="M233 -16 Q257 -22 272 -14 Q289 -5 287 11 Q284 23 269 27 Q251 24 234 23 L226 14 Q237 4 229 -4 Z" fill="#fffbff" opacity=".54" stroke="#badef6" strokeWidth="2"/>
 <path d="M-19 -9 L102 -14 M151 -10 L210 -10 M238 -7 L267 -8" stroke="#f2feff" opacity=".69" strokeWidth="3" strokeLinecap="round"/>
 </g>
 <Path d={'M30 '+scanner+' h414'} color="#b9caff" w="1.4" opacity=".5"/>
 <path d="M33 84 v-40 h41 M399 44 h41 v40 M33 285 v37 h41 M399 322 h41 v-37" stroke="#a9b9db" strokeWidth="2" fill="none" opacity=".66"/>
 {!mini&&<><F x={38} y={67} size={19} color="#cdd4e9">手指射线影像</F><F x={39} y={318} size={18} color={C.v}>示意 · 非原实验照片</F></>}
 </g>;
}
function Start({t,idx}){
 const e=E(f(0,.6,t));
 return <g opacity={.22+e*.78}><g transform={'translate(0 '+(1-e)*12+')'}>
 {label(79,160,'一项真实实验',C.teal,21)}
 <F x={79} y={235} size={61}>一张手指</F><F x={79} y={315} size={82}>X 光片。</F>
 <Path d="M81 379 h512" color="#464b67" w="1.5"/>
 <F x={80} y={423} size={26} color={idx>=2?C.mut:C.v}>{idx>=2?'原来光源是——':'你以为是医院机器拍的？'}</F>
 {idx>=2&&<><Tape x={154} y={511} s={.55} rot={-8+Math.sin(t*2)*4}/><F x={228} y={508} size={41} color={C.v}>一卷透明胶带。</F></>}
 </g><XFilm t={t} s={.99+e*.019}/></g>;
}
function Peel({t,idx}){
 const u=(t*.88)%1, jump=f(.69,.77,u), phi=(u-.76+.999)%1;
 const px=577+jump*40;
 const rs=idx>=4, motion=idx>=5;
 return <>
 <Box x={80} y={141} w={748} h={386}>
 <path d="M109 200 Q109 173 134 173 H776 Q801 173 801 199 V476 Q801 500 776 500 H135 Q109 500 109 476Z" fill="none" stroke="#5b6484" strokeWidth="1.5" strokeDasharray="8 11"/>
 {label(130,202,'真空环境 · 原理示意')}
 <Tape x={332} y={335} s={1.18} rot={-8-8*jump}/>
 <Path d={'M410 301 Q465 284 '+px+' 299 Q'+(px+52)+' 205 774 220'} color="#8e79d5" w="22" opacity=".45"/>
 <Path d={'M410 301 Q465 284 '+px+' 299 Q'+(px+52)+' 205 774 220'} color="#d8c0fb" w="3.2"/>
 <Path d="M560 345 h190 m-15 -12 l15 12 -15 13" color="#8b9cbc" w="2"/>
 <F x={644} y={373} anchor="middle" size={17} color={C.mut}>剥离方向</F>
 {rs&&<Spark x={px} y={299} s={1.23} phase={phi}/>}
 {motion&&<F x={608} y={449} anchor="middle" size={36} color={jump>.35?C.teal:C.warm}>{jump>.35?'跳开':'暂时黏住'}</F>}
 </Box>
 <Box x={854} y={142} w={344} h={183}>
 {label(878,169,'辐射信号',C.mut)}
 <Path d="M882 270 h291" color="#556180" w="2"/>
 <Path d={rs?'M882 270 H916 l6 -46 6 46 H987 l5 -69 6 69 h54 l6 -51 5 51 H1119 l6 -37 5 37 H1174':'M882 270 h292'} color={rs?C.v:C.edge} w="2.8"/>
 {rs&&<Path d={'M'+(885+282*u)+' 202 V285'} color={C.teal} w="1.25" opacity=".65"/>}
 <F x={877} y={294} size={17} color={C.teal}>{rs?'测到短促的脉冲':'还未剥离'}</F>
 </Box>
 {label(868,390,'不是一直在发光。',C.white,31)}
 {motion&&label(868,436,'而是一跳、一闪。',C.v,33)}
 </>;
}
function Mechanism({t,idx}){
 const u=(t*.61)%1, phase=(u-.74+1)%1;
 const e=E(f(0,.32,u)), gap=lerp(27,132,e), yt=337-gap/2, yb=337+gap/2;
 return <>
 <Box x={78} y={140} w={1123} h={390}>
 <F x={112} y={173} size={21} color={C.teal}>研究者提出的解释 · 简化示意</F>
 <Path d={'M228 '+yt+' L681 '+yt+' Q785 '+yt+' 946 209'} color="#8369c5" w="22"/>
 <Path d={'M228 '+yt+' L681 '+yt+' Q785 '+yt+' 946 209'} color="#d7c2ff" w="2.8"/>
 <Path d={'M228 '+yb+' H954'} color="#4b7d89" w="22"/>
 <Path d={'M228 '+yb+' H954'} color="#99e6e0" w="2.8"/>
 {Array.from({length:10},(_,i)=><g key={i} opacity={.24+e*.75}>
 <F x={257+i*67} y={yt+31-((i-6)>0?(i-6)*9:0)} anchor="middle" size={26} color={C.v}>+</F>
 <F x={257+i*67} y={yb-24} anchor="middle" size={26} color={C.teal}>−</F>
 </g>)}
 {idx>=8&&<g opacity={.95-f(.82,1,u)*.55}>
 <Path d={'M631 '+(yb-9)+' Q653 337 758 '+(yt-16)} color="#a682ff" w="2.2" strokeDasharray="6 8"/>
 {idx>=9&&[0,1,2].map(i=>{const d=Math.max(0,Math.min(1,(u-.28-i*.15)*2));return <circle key={i} cx={631+127*d**1.45} cy={lerp(yb-9,yt-16,d**1.35)} r={i===0?7:4.7} fill={C.teal} filter="url(#glow)"/>;})}
 {idx>=10&&<><Spark x={757} y={yt-16} s={1.2} phase={phase}/><Path d={'M765 '+(yt-16)+' L780 '+(yt-38)+' 792 '+(yt-23)+' 816 '+(yt-50)+' 835 '+(yt-41)+' 880 '+(yt-67)} color={C.v} w="3" opacity={(1-phase)**2}/></>}
 </g>}
 <g opacity=".91"><F x={197} y={476} size={26} color={idx===7?C.white:C.mut}>电荷分离</F><F x={392} y={476} size={25} color={C.mut}>→</F><F x={485} y={476} size={26} color={idx>=8&&idx<=9?C.white:C.mut}>短暂放电</F><F x={680} y={476} size={25} color={C.mut}>→</F><F x={809} y={476} size={26} color={idx>=10?C.v:C.mut}>X 射线脉冲</F></g>
 </Box>
 </>;
}
function Coda({t,idx}){
 const last=idx===13;
 return <>
 <Box x={80} y={145} w={550} h={256}>
 <F x={111} y={175} size={25} color={C.v}>真空实验</F><Tape x={225} y={284} s={.72} rot={-4+Math.sin(t*3)*5}/>
 <Spark x={356} y={290} phase={(t*.7)%1} s={1.5}/>
 <Path d="M386 312 H414 l6 -36 6 36 h27 l5 -63 6 63 h23 l6 -28 6 28 h84" w="2.8"/>
 <F x={349} y={350} size={23}>测到 X 射线</F>
 </Box>
 <Box x={650} y={145} w={550} h={256}>
 <F x={680} y={175} size={25} color={C.teal}>正常气压</F><Tape x={785} y={284} s={.72} rot={-9}/>
 <Path d="M907 311 h251" color={C.teal} w="2.8"/>
 <F x={905} y={350} size={23}>该实验未测到</F>
 </Box>
 {last&&<><F x={80} y={454} size={44} color={C.white}>撕胶带的机械能</F><F x={490} y={454} size={33} color={C.teal}>→</F><F x={579} y={454} size={47} color={C.v}>X 射线</F></>}
 <Path d="M80 505 h1120" color={C.edge} w="1.3"/>
 <F x={80} y={538} size={21} color={C.mut}>Camara 等，Nature 455，2008　doi:10.1038/nature07378</F>
 </>;
}
const getFont=()=>new FontFace('TapeCN','url('+staticFile('type.otf')+')',{weight:'900'}).load().then(font=>document.fonts.add(font));
let loaded;
function Film(){
 const frame=useCurrentFrame(), {fps}=useVideoConfig(), t=frame/fps;
 const [hold]=React.useState(()=>delayRender('Loading Chinese titles'));
 React.useEffect(()=>{(loaded??=getFont()).then(()=>continueRender(hold),()=>continueRender(hold));},[hold]);
 let idx=T.items.findLastIndex(item=>t>=item.start); if(idx<0)idx=0;
 const item=T.items[idx], sec=item.chapter, chapterStart=T.items.find(it=>it.chapter===sec).start;
 const chapterEnd=T.items.find(it=>it.chapter===sec+1)?.start??T.duration;
 const p=f(chapterStart,chapterEnd,t);
 return <AbsoluteFill style={{backgroundColor:C.b}}>
 <svg width="100%" height="100%" viewBox="0 0 1280 720">
 <defs>
 <radialGradient id="space"><stop stopColor="#151329"/><stop offset="1" stopColor="#060914"/></radialGradient>
 <linearGradient id="panel" x1="0" x2="1" y1="0" y2="1"><stop stopColor="#181c34" stopOpacity=".93"/><stop offset="1" stopColor="#0b1021" stopOpacity=".71"/></linearGradient>
 <radialGradient id="tape" cx=".3" cy=".23"><stop stopColor="#f8edf1" stopOpacity=".85"/><stop offset=".53" stopColor="#9d8bc0" stopOpacity=".65"/><stop offset="1" stopColor="#4b416e" stopOpacity=".8"/></radialGradient>
 <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M0 0 H32 M0 0 V32" stroke="#333859" strokeWidth=".48"/></pattern>
 <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0 H4" stroke="#8190c8" strokeWidth=".5" opacity=".28"/></pattern>
 <filter id="glow" x="-75%" y="-75%" width="250%" height="250%"><feGaussianBlur stdDeviation="4" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 </defs>
 <Grid t={t}/>
 <rect x="63" y="35" width="205" height="39" rx="19.5" fill="#1c1b33" stroke="#3f3e62"/>
 <circle cx="84" cy="54.5" r="4" fill={C.teal}/><F x={100} y={54.5} size={18} color={C.pale}>奇怪但真实的实验</F>
 <F x={1217} y={55} size={20} anchor="end" color={C.v}>{'0'+(sec+1)+'  /  '+chapters[sec]}</F>
 <g opacity={.75+.25*f(0,.24,t-chapterStart)}>
 {sec===0?<Start t={t} idx={idx}/>:sec===1?<Peel t={t-chapterStart} idx={idx}/>:sec===2?<Mechanism t={t-chapterStart} idx={idx}/>:<Coda t={t} idx={idx}/>}
 </g>
 {Array.from({length:4},(_,i)=><g key={i}>
  <rect x={63+i*292} y="683" width="278" height="4" rx="2" fill={i<sec?C.teal:'#333657'}/>
  {i===sec&&<rect x={63+i*292} y="683" width={278*p} height="4" rx="2" fill={C.v}/>}
  <F x={63+i*292} y={701} color={i<=sec?C.pale:C.mut} size={15}>{'0'+(i+1)+'  '+chapters[i]}</F>
 </g>)}
 {t<=item.end+.1&&<><rect x="135" y="611" width="1010" height="58" rx="19" fill="#080b17" stroke="#2e2c48" strokeOpacity=".64" opacity=".93"/>
 <F x={640} y={638} size={31} anchor="middle" stroke="#0b0918" strokeWidth="4.5" paintOrder="stroke">{item.text}</F></>}
 </svg>
 <Audio src={staticFile('narration.wav')}/>
 </AbsoluteFill>;
}
registerRoot(()=> <Composition id="TapeXray" component={Film} fps={24} durationInFrames={Math.ceil(T.duration*24)} width={1920} height={1080}/>);


registerRoot(() => <Composition id="TapeXray" component={Film} width={1920} height={1080} fps={24} durationInFrames={Math.round(T.duration*24)}/>);
