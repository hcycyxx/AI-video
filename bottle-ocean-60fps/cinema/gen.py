import json
ops={
'activeTexture':'i','attachShader':'oo','bindAttribLocation':'oiq','bindBuffer':'io','bindFramebuffer':'io','bindRenderbuffer':'io','bindTexture':'io','bindVertexArray':'o',
'blendColor':'ffff','blendEquation':'i','blendEquationSeparate':'ii','blendFunc':'ii','blendFuncSeparate':'iiii','bufferData':'izvi','bufferSubData':'izzv',
'clear':'i','clearColor':'ffff','clearDepth':'f','clearStencil':'i','colorMask':'iiii','compileShader':'o','copyTexSubImage2D':'iiiiiiii','cullFace':'i',
'deleteProgram':'o','deleteShader':'o','depthFunc':'i','depthMask':'i','depthRange':'ff','detachShader':'oo','disable':'i','disableVertexAttribArray':'i',
'drawArrays':'iii','drawArraysInstanced':'iiii','drawElements':'iiij','drawElementsInstanced':'iiiji',
'enable':'i','enableVertexAttribArray':'i','framebufferRenderbuffer':'iiio','framebufferTexture2D':'iiioi','frontFace':'i','generateMipmap':'i','hint':'ii',
'lineWidth':'f','linkProgram':'o','pixelStorei':'ii','polygonOffset':'ff','renderbufferStorage':'iiii','renderbufferStorageMultisample':'iiiii','readBuffer':'i',
'sampleCoverage':'fi','scissor':'iiii','stencilFunc':'iii','stencilFuncSeparate':'iiii','stencilMask':'i','stencilOp':'iii','texImage2D':'iiiiiiiiv',
'texParameterf':'iif','texParameteri':'iii','texStorage2D':'iiiii','texStorage3D':'iiiiii','texSubImage2D':'iiiiiiiiv','texImage3D':'iiiiiiiiiv',
'texSubImage3D':'iiiiiiiiiiv','useProgram':'o','vertexAttribDivisor':'ii','vertexAttribPointer':'iiiiij','vertexAttribIPointer':'iiiij','viewport':'iiii',
'blitFramebuffer':'iiiiiiiiii','bindBufferBase':'iio','uniformBlockBinding':'oii','drawBuffers':'iv','clearBufferfv':'iiv','clearBufferiv':'iiv',
'createShader':'i','createProgram':'','getUniformLocation':'oq','shaderSource':'oq'}
for n in ('Buffer','Texture','Framebuffer','Renderbuffer','VertexArray'):
 ops['create'+n]='';ops['delete'+n]='o'
for t in ('f','i','ui'):
 for k in range(1,5):
  ops['uniform'+str(k)+t]='o'+t[-1]*k;ops['uniform'+str(k)+t+'v']='oiv'
for k in range(1,5):ops['vertexAttrib'+str(k)+'fv']='iv';ops['vertexAttrib'+str(k)+'f']='i'+'f'*k
for k in range(2,5):ops['uniformMatrix'+str(k)+'fv']='oiiv'
cn={'i':'U','o':'U','v':'const void*','q':'const char*','f':'float','j':'const void*','z':'long'}
call={'i':'r()','o':'o()','v':'v()','q':'(const char*)v()','f':'f()','j':'(const void*)z()','z':'z()'}
lines=[]; index={}
for i,(n,s) in enumerate(ops.items(),start=1):
 gen=n.startswith('create');de=n.startswith('delete');sh=n.endswith('Program') or n.endswith('Shader')
 ret=gen or n=='getUniformLocation'
 name='gl'+n[0].upper()+n[1:]
 if n in ('clearDepth','depthRange'):name+='f'
 index[n]=[i,s,int(ret)]
 lines += ['case '+str(i)+': { // '+n]
 if ret:lines+=['U dest=r();']
 for j,x in enumerate(s):lines += [cn[x]+' a'+str(j)+'='+call[x]+';']
 if n=='bindFramebuffer': lines+=['if(a1==0)a1=srcaa;']
 if n=='shaderSource':
  lines+=['static auto fn=gl<void(*)(U,S,const char**,S*)>("glShaderSource");fn(a0,1,&a1,0);']
 elif (gen or de) and not sh:
  lines+=['static auto fn=gl<void(*)(S,U*)>("gl'+('Gen'+n[6:] if gen else 'Delete'+n[6:])+'s");fn(1,'+('&obj[dest]' if gen else '&a0')+');']
 else:
  lines+=['static auto fn=gl<'+('U' if ret else 'void')+'(*)('+','.join(cn[x] for x in s)+')>("'+name+'");'+('obj[dest]=' if ret else '')+'fn('+','.join('a'+str(x) for x in range(len(s)))+');']
 if n in ('compileShader','linkProgram'):lines+=['checkShader(a0,'+str(n=='linkProgram').lower()+');']
 lines+=['break;}']
open('ops.inc','w').write('\n'.join(lines))
open('ops.json','w').write(json.dumps(index))
