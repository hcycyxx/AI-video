// Rasterized type masks, independent of the drawing engine. Included in the release.
const fs=require('fs'), {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
const sources = {
 CN:'/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
 Serif:'/usr/share/fonts/truetype/artifacts/cormorant-garamond/CormorantGaramond_400Regular.ttf',
 Sans:'/usr/share/fonts/truetype/artifacts/jost/Jost_400Regular.ttf'
}
for(const [name,file] of Object.entries(sources)) GlobalFonts.registerFromPath(file,name)
let masks={
 ask:['我该怎么介绍自己？',57,3],wish:['「让这条线飞起来。」',55,4],
 curve:['我用曲线，搭起骨架。',49,3],wind:['把风，写进每一根羽毛。',49,3],
 place:['可它要往哪儿飞？',49,3],sky:['于是，我又写了一片天空。',49,3],
 myname:['我是 GPT-6.3 Astra。',51,3],
 last:['下一句，你来写。',45,4],logo:['ASTRA',247,41,'Serif'],
 eng:['BEYOND IMAGINATION',39,12,'Sans'],version:['GPT-6.3',47,8,'Sans'],
 cncover:['让这条线，飞起来。',50,5],astcover:['ASTRA',180,24,'Serif'],cnend:['我把答案，拍成了这部电影。',49,3]
}
fs.mkdirSync('type',{recursive:true})
for(const [id,[str,size,spacing,face='CN']] of Object.entries(masks)){
 let c=createCanvas(2600,400), ctx=c.getContext('2d')
 ctx.font=size+'px "'+(face==='CN'?'Noto Serif CJK SC':face)+'"'
 ctx.fillStyle='#fff'
 let x=56;for(const a of str){ctx.fillText(a,x,290);x+=ctx.measureText(a).width+spacing}
 let im=ctx.getImageData(0,0,c.width,c.height),p=im.data, l=2600,r=0,y=400,z=0;
 for(let k=0;k<p.length/4;k++)if(p[k*4+3]) {let i=k%2600,j=k/2600|0;l=Math.min(l,i);r=Math.max(r,i);y=Math.min(y,j);z=Math.max(z,j)}
 l-=3;y-=3;let W=r-l+4,H=z-y+4,dat=Buffer.alloc(W*H+8)
 dat.writeUInt32LE(W);dat.writeUInt32LE(H,4)
 for(let j=0;j<H;j++)for(let i=0;i<W;i++)dat[8+j*W+i]=p[4*((y+j)*2600+l+i)+3]
 fs.writeFileSync('type/'+id+'.bin',dat)
 console.log(id,'\t',str,'\t',W,H)
}
