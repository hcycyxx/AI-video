# Two original Blender sets: LUMEN 07 and its single-pilot flight deck
from pathlib import Path
import math,random,struct
from math import sin,cos,pi,sqrt,tau
from collections import defaultdict
from mathutils import Vector, Matrix, Euler
import bpy
root=Path(__file__).resolve().parents[1]
random.seed(74123)
rr=random.uniform
pick=random.choice
V=Vector
materials=[
('Porcelain',(182,185,179),0),('Iron',(62,72,82),0),('Carbon',(26,31,39),0),('Titanium',(116,127,132),0),('Ceramic',(220,215,200),0),('Brass',(177,105,43),0),('Heatshield',(100,61,40),0),('Graphene',(12,17,24),0),('Glass',(24,45,57),0),('Copper',(218,107,33),0),('Quartz',(148,224,255),1),('Tungsten',(255,168,68),1),('Plasma',(144,201,255),2),('Red',(244,39,10),1),('Fabric',(156,156,143),0),('Rubber',(44,44,45),0),('Visor',(37,40,43),0),('Cerulean',(45,106,127),0),('Bakelite',(90,34,24),0),('LCD',(15,45,56),1),('Handrail',(240,154,39),0),('Gold visor trim',(221,152,87),0)]
bpy.ops.wm.read_factory_settings(use_empty=True)
mats=[]
for name,c,e in materials:
 m=bpy.data.materials.new(name);m.diffuse_color=tuple((i/255)**2.1 for i in c)+(1,);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Metallic'].default_value=.13 if name=='Fabric' else .63;p.inputs['Roughness'].default_value=.47 if name!='Visor' else .14
 if e:p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=float(e)*1.6
 mats.append(m)
geo=defaultdict(list)
def tri(a,b,c,m,*ns):geo[(group,m)].append((a,b,c,*ns) if ns else (a,b,c))
def quad(a,b,c,d,m):tri(a,b,c,m);tri(a,c,d,m)
def box(p,d,m,rot=None):
 v=V(p);x,y,z=d
 if rot is None:rot=Matrix.Identity(3)
 elif isinstance(rot,(list,tuple)):rot=Euler(rot).to_matrix()
 X,Y,Z=[rot.col[i]*(d[i]*.5) for i in range(3)]
 a,b,c,d,e,f,g,h=v-X-Y-Z,v+X-Y-Z,v+X+Y-Z,v-X+Y-Z,v-X-Y+Z,v+X-Y+Z,v+X+Y+Z,v-X+Y+Z
 quad(a,d,c,b,m);quad(e,f,g,h,m);quad(a,b,f,e,m);quad(d,h,g,c,m);quad(a,e,h,d,m);quad(b,c,g,f,m)
def rod(a,b,r,m,n=8,end=None,cap=True):
 a,b=V(a),V(b);w=(b-a).normalized();u=w.orthogonal().normalized();v=w.cross(u);R=r if end is None else end
 for k in range(n):
  q=tau*k/n;d=u*cos(q)+v*sin(q);qt=tau*(k+1)/n;j=u*cos(qt)+v*sin(qt)
  p=a+d*r;o=a+j*r;ii=b+d*R;h=b+j*R
  quad(p,o,h,ii,m)
  if cap:tri(a,o,p,m);tri(b,ii,h,m)
def tube(p,q,r,m,n=10):
 for a,b in zip(p,q):rod(a,b,r,m,n,cap=False)
def cyl(x,y,z,r,l,m,n=24,er=None):rod((x,y-l/2,z),(x,y+l/2,z),r,m,n,er)
def rz(x,y,z,r,l,m,n=24,er=None):rod((x,y,z-l/2),(x,y,z+l/2),r,m,n,er)
def sph(p,d,m,n=32,h=18,rot=(0,0,0),h0=-pi/2,h1=pi/2,wrinkle=0):
 R=Euler(rot).to_matrix()
 rows=[]
 for j in range(h+1):
  b=h0+(h1-h0)*j/h; row=[]
  for i in range(n):
   a=tau*i/n;x=cos(b)*cos(a);y=cos(b)*sin(a);z=sin(b)
   wr=1+wrinkle*(.6*sin(37*b+3*cos(4*a)+2*sin(3*a-b))+.25*cos(22*b+4*sin(a+b)))
   vec=R@V((d[0]*x*wr,d[1]*y*wr,d[2]*z))
   nor=(R@V((x/d[0],y/d[1],z/d[2]))).normalized();row.append((V(p)+vec,nor))
  rows.append(row)
 for j in range(h):
  for i in range(n):
   a,b,c,k=rows[j][i-1],rows[j][i],rows[j+1][i],rows[j+1][i-1]
   if wrinkle:quad(a[0],b[0],c[0],k[0],m)
   else:
    tri(a[0],b[0],c[0],m,a[1],b[1],c[1]);tri(a[0],c[0],k[0],m,a[1],c[1],k[1])
def radial(ang,r,y=0):return V((sin(ang)*r,y,cos(ang)*r))
def ring(y,r,dx,dy,m,n=64):
 for i in range(n):
  a=(i+.5)*tau/n;box(radial(a,r,y),(tau*r/n*1.01,dy,dx),m,(0,a,0))
def hardware():
 # Central pressure vessel
 cyl(0,.05,0,.76,12,3,32);cyl(0,6.35,0,1.08,2.36,0,24,.83);cyl(0,7.7,0,.86,.52,3,24,.61)
 for y in [-5.6,-4.8,-2.5,-.62,.61,2.3,3.5,5.12,5.33,6.9,7.36,7.51]:
  rad=.97 if y<5 else (1.12 if y<5.5 else .95)
  cyl(0,y,0,rad,.22,2,32);cyl(0,y+.16,0,rad-.07,.07,5,32)
 for i in range(8):
  a=tau*i/8
  for y,L,r in [(-3.45,2.9,1),(1.7,1.4,.94),(3.8,2.13,1),(6.1,1,1.1)]:
   c=radial(a,r,y);R=(0,a,0)
   box(c,(.67,L,.52),pick([3,1,0,0]),R)
   for j in range(4):
    box(c+radial(a,.285,L*(j-1.5)*.245),(.59,L*.218,.09),pick([0,3,1,4]),R)
   for t in [-.17,.16]:box(c+radial(a,.337,t*L),(.37,.084,.015),pick([7,2,5,10]),R)
  for z in [-1,1]:
   rod(radial(a+.325,1.16,.55*z),radial(a+.325,1.16,5.3*z),.072,pick([0,5,2]))
 # bow cockpit: dark armored viewport and antenna
 for i in range(-2,3):
  a=.39*i
  box(radial(a,.84,7.38),(.29,.55,.17),8,(0,a,0))
  box(radial(a,.932,7.48),(.25,.06,.035),10,(0,a,0))
 for z in [-1,1]:
  rod((z*.45,7.6,.08),(z*.57,9.6,.1),.034,3)
  cyl(z*.57,9.6,.1,.044,.13,11)
  rod((z*.59,5.32,.96),(z*.89,6.72,1.94),.052,4)
  cyl(z*.88,6.69,1.95,.065,.41,5)
 cyl(0,7.997,0,.52,.18,2);cyl(0,8.10,0,.41,.095,8)
 # four variable radiator spars
 for v in (-1,1):
  for s in (-1,1):
   rod((v*.5,-3.1,s*.45),(v*5.5,-3.85,s*1.92),.075,3)
   rod((v*.5,-4.64,s*.43),(v*4.55,-4.55,s*1.65),.043,5)
   a=-s*v*.245
   for j in range(6):
    c=V((v*(1.68+j*.69),-4.1,s*(.916+j*.17)))
    box(c,(.674,1.7,.08),1,(0,a,0));box(c,(.648,1.63,.105),8,(0,a,0))
    for k in range(5):box(c+V((0,k*.33-.66,0)),(.67,.018,.124),3,(0,a,0))
    box(c,(.017,1.67,.126),0,(0,a,0))
   box((v*1.29,-5.25,s*.91),(.94,2,.87),1)
   for j in range(6):
    box((v*1.8,-5.89+j*.28,s*.91),(.13,.24,.68),pick([2,3,0,0]))
 # Drive exhaust & concentric ceramic nozzles
 cyl(0,-5.84,0,1.65,1.04,1,16,1.22)
 for j in range(5):
  a=tau*j/4+pi/4; x,z=(1.31*cos(a),1.31*sin(a)) if j<4 else (0,0)
  for y,R,L,m,E in [(-6.12,.78,.92,3,.65),(-6.63,.65,.9,2,.54),(-6.82,.56,.57,6,.59),(-7.19,.73,.62,3,.47),(-7.47,.77,.15,5,None),(-7.57,.71,.065,2,None),(-7.61,.55,.07,8,None),(-7.65,.48,.045,12,None),(-7.687,.355,.04,10,None)]:
   cyl(x,y,z,R,L,m,20,E)
  for v in range(12):
   q=v*tau/12;box(V((x,-6.39,z))+radial(q,.67),(.17,1.06,.12),pick([1,3,0]),(0,q,0))
 # radiation shields and booms
 for s in [-1,1]:
  rod((1.1*s,3.25,0),(3.1*s,3.25,0),.09,1)
  box((2.45*s,3.25,.03),(1.05,.78,.29),0)
  for k in range(2):box((2.46*s,3.25,.2+k*.055),(.76,.67,.045),[7,5][k])
  box((3.12*s,3.25,.0),(.065,.76,.15),10)
 group_hab()
def group_hab():
 global group
 group=1
 # rotating habitat / two bridges to each radial module, 21 spokes
 for y,r,w,l,m in [(-.855,3.43,.13,.15,3),(-.93,3.6,.12,.08,5),(.855,3.43,.13,.15,3),(.93,3.6,.12,.08,5),(0,3.29,.38,1.48,2),(0,2.96,.105,.29,0)]:ring(y,r,w,l,m,84)
 for i in range(21):
  a=tau*i/21;R=(0,a,0)
  if i%3==0:
   for k in [-1,1]:
    rod(radial(a,.78,k*.58),radial(a+.16*k,3.22,k*.58),.087,3)
    rod(radial(a,.96,k*.49),radial(a-.16*k,3.24,k*.5),.043,5)
   box(radial(a,1.88),(.225,.215,2.35),0,R)
   box(radial(a,2.58),(.39,.7,.41),5,R)
  box(radial(a,3.67),(1.041,1.45,.81),pick([0,0,3,4]),R)
  for side in [-1,1]:
   c=radial(a,3.73,side*.758)
   box(c,(.92,.1,.64),pick([1,1,3]),R)
   box(c+V((0,.066*side,0)),(.8,.053,.48),pick([2,3,2,7]),R)
   for k in range(4):
    box(c+V((0,.098*side,0))+radial(a,k*.1-.14),(.66,.025,.047),pick([2,0,3,10 if k==2 else 3]),R)
   box(radial(a,4.08,.65*side),(.96,.1,.16),5 if i%3==0 else 3,R)
  for k in [-1,0,1]:
   box(radial(a,4.1,.388*k),(.94,.33,.128),pick([3,0,4,1]),R)
   box(radial(a,4.172,.386*k),(.64,.22,.038),pick([2,3,0,1]),R)
  if i%3==0:
   box(radial(a,4.25),(.19,1.16,.15),5,R);box(radial(a,4.38),(.16,.24,.16),11,R)
   for k in [-1,1]:box(radial(a+.07*k,3.99,-.78),(.12,.13,.1),10,R)
def compartment():
 # Forward observation bay. World Z=1.25 eye height.
 for s in [-1,1]:
  for y in [1.08,1.22,1.54,1.68,1.93]:
   e=.035 if y!=1.54 else .095;m=3 if y==1.22 else 2
   box((s*1.69,y,1.38),(.13,e,2.28),m)
   box((s*1.435,y,2.30),(.71,e,.13),m,(0,s*.86,0))
   box((s*1.31,y,.59),(1.01,e,.21),m,(0,-s*.58,0))
   box((0,y,2.55),(2.5,e,.21),m)
   box((0,y,.31),(2,e,.2),m)
  box((s*1.705,1.48,1.37),(.103,.86,2.25),1)
  box((s*1.437,1.48,2.32),(.752,.86,.115),1,(0,s*.84,0))
  box((s*1.31,1.48,.545),(1.061,.86,.184),2,(0,-s*.58,0))
  for v in range(19):
   box((s*1.645,1.01,.63+v*.09),(.028,.04,.024),3)
  # illuminated window support
  for v in [-1,1]:
   rod((s*(1.09+v*.035),1.35,.47),(s*(.869+v*.035),1.35,2.52),.025,2)
  box((1.73*s,-.63,1.5),(.14,3.45,3.7),2)
  for j in range(9):
   y=1.08-.42*j
   box((1.64*s,y,1.49),(.16,.12,2.84),1)
   box((1.60*s,y,1.53),(.18,.19,1.25),2)
   rod((1.61*s,y,1.85),(.91*s,y,2.55),.115,1)
   box((1.36*s,y,2.17),(.38,.22,.082),10 if j%3==1 else 3,(0,s*.8,0))
   box((1.48*s,y,1.7),(.036,.116,.03),11 if j%3==2 else 3)
  for k in range(5):
   rod((s*1.56,-2.5,1.77+k*.05),(s*1.56,1.12,1.77+k*.05),.022,5 if k==2 else 2)
  # bridged command console
  for j in range(3):
   x=s*(.32+j*.45);z=.75+.033*j
   R=Euler((.61,0.,0.)).to_matrix()
   a=V((x,.71,z));box(a,(.447,.46,.11),2,R)
   box(a+R@V((0,.024,.061)),(.355,.24,.021),19,R)
   for k in range(7):
    box(a+R@V((rr(-.063,.01),.111-k*.03,.074)),(rr(.032,.18),.004,.003),10 if k%4 else 5,R)
    box(a+R@V((.132,.104-k*.028,.074)),(rr(.015,.057),.008,.003),11 if k==6 else 17,R)
   for k in range(12):
    box(a+R@V((-.186+k*.034,-.159,.061)),(.026,.031,.028),pick([0,2,3,10,17,11]),R)
   for k in range(3):
    box(a+R@V((-.144+k*.143,.185,.064)),(.111,.031,.025),pick([3,1,2,2,17]),R)
  box((s*1,.57,.46),(1.4,.74,.41),2)
  for i in range(7):
   box((s*.86,0.02-.147*i,.65),(.49,.134,.17),pick([1,2,3]))
   for j in range(5):box((s*(.7+j*.069),0.02-.147*i,.748),(.054,.075,.029),pick([0,2,3,10,17,11]))
  box((s*1.17,-.23,2.48),(.5,2.63,.51),1)
  for k in range(6):
   box((s*1.137,-.23-.095*k,2.2),(.448,.044,.12),2)
  box((s*.83,.67,2.338),(.6,.74,.245),1)
  for k in range(12):box((s*.83,.967-.058*k,2.208),(.42,.032,.02),2 if k%4 else 10)
  for k in range(13):box((s*(.069+.075*k),.902,2.454),(.058,.065,.058),pick([3,11,10,2]))
 box((0,-.2,2.68),(3.8,3.3,.37),2)
 box((0,-.3,.13),(4,4,.2),2);box((0,-2.3,1.45),(3.55,.18,2.9),1)
 for i in range(11):
  box((0,-2.17,.52+i*.166),(3.25,.06,.105),2)
  box((0,-2.119,.54+i*.166),(.87,.038,.028),17 if i%2 else 2)
 # chair
 box((0,-.274,.759),(.64,.236,.901),2,(.11,0,0))
 box((0,-.383,.798),(.493,.19,.69),1,(.11,0,0))
 for s in [-1,1]:
  box((.252*s,-.444,.774),(.07,.071,.795),3,(.11,0,0))
  box((.203*s,-.491,.891),(.034,.055,.31),5,(.11,0,0))
 for k in range(8):box((0,-.484,.691+.035*k),(.29,.067,.021),2)
 box((.024,-.527,.971),(.108,.017,.012),10)
def pilot():
 global group
 group=3
 # seated pressure suit, pleated sleeves, gauntlets
 sph((0,0,.91),(.325,.202,.414),14,44,36,wrinkle=.028)
 for s in [-1,1]:
  sph((.271*s,.02,1.052),(.134,.148,.174),4,26,16,(0,s*.333,0),wrinkle=.017)
  sph((.348*s,.051,.943),(.125,.12,.243),14,32,32,(.22,-s*.32,0),wrinkle=.046)
  rod((.348*s,.04,.991),(.36*s,.061,.928),.129,9,24)
  rod((.343*s,.01,1.045),(.36*s,.022,1.02),.128,2,22)
  sph((.387*s,.238,.795),(.109,.224,.105),14,30,28,(.022,0,-s*.07),wrinkle=.046)
  cyl(.39*s,.396,.81,.089,.082,2,22);cyl(.39*s,.408,.81,.093,.022,5,22)
  sph((s*.398,.493,.823),(.075,.109,.074),15,18,12)
  for k in range(4):cyl(.346*s+k*.024*s,.553,.876,.014,.107,14,10)
  # chest harness 
  box((s*.172,.161,.982),(.053,.065,.464),2,(.11,s*.12,0))
  box((s*.181,.193,1.06),(.063,.02,.09),5)
 rz(0,0,1.215,.215,.061,2,44);rz(0,0,1.241,.224,.034,3,44);rz(0,0,1.273,.201,.044,7,40);rz(0,0,1.262,.219,.012,5,44)
 group=4
 # ceramic helmet, recessed panel, smoked visor
 sph((0,.007,1.438),(.218,.238,.238),0,70,38)
 sph((0,.065,1.449),(.213,.219,.201),2,68,36)
 sph((0,.091,1.453),(.205,.208,.177),21,58,36)
 sph((0,.105,1.456),(.202,.204,.168),16,76,48)
 for s in [-1,1]:
  for i,(x,r,m) in enumerate([(.184,.122,7),(.197,.108,3),(.216,.099,0),(.222,.077,2),(.232,.07,1),(.239,.049,0),(.241,.041,3)]):
   rod((s*x,0,1.446),(s*(x+.022),0,1.446),r,m,36)
  for i in range(14):
   a=tau*i/14;box((s*.253,.061*cos(a),1.446+.061*sin(a)),(.017,.012,.012),3 if i else 10)
  box((s*.15,-.153,1.452),(.046,.075,.113),1,(.08,0,.36*s))
  box((s*.151,-.192,1.453),(.034,.015,.068),2,(.08,0,.36*s))
  for k in range(5):box((s*.151,-.201,1.429+k*.011),(.026,.006,.004),10 if k==1 else 3)
  # wrap around gilded visor rim
  for j in range(15):
   def cap(a):return (.202*s*cos(a),.082+.229*sin(a),1.574+.003*cos(a))
   rod(cap(.84*j/14),cap(.84*(j+1)/14),.005,5,5)
 box((0,-.201,1.445),(.222,.083,.119),2)
 box((0,-.245,1.444),(.19,.016,.098),3)
 box((0,-.255,1.452),(.165,.01,.055),1)
 for k in range(7):box((k*.021-.062,-.262,1.45),(.012,.01,.034),7 if k else 11)
 box((-.063,-.231,1.532),(.055,.009,.012),10)
 for k in range(2):
  for j in range(27):
   a=(-.39+j*.075);b=a+.077
   rod((.077*(k*2-1),-.228*cos(a),1.439+.226*sin(a)),(.077*(k*2-1),-.228*cos(b),1.439+.226*sin(b)),.0041,3,6)
group=0;hardware();group=2;compartment();pilot()
fl=open(root/'work/geometry.bin','wb')
fl.write(struct.pack('i',len(materials)))
for name,c,e in materials:fl.write(struct.pack('3fi',*c,e))
for (grp,m),faces in geo.items():
 flats=[];indices=[]
 for row in faces:
  a,b,c=row[:3];normal=(b-a).cross(c-a).normalized()
  if normal.length<.01:continue
  normals=(normal,)*3 if len(row)==3 else row[3:]
  fl.write(struct.pack('ii18f',grp,m,*a,*b,*c,*normals[0],*normals[1],*normals[2]))
  s=len(flats);indices.append((s,s+1,s+2));flats.extend((a,b,c))
 mesh=bpy.data.meshes.new(materials[m][0]);mesh.from_pydata(flats,[],indices);mesh.update();mesh.materials.append(mats[m])
 obj=bpy.data.objects.new(['LUMEN / Hull','LUMEN / Halo','Cabin / Deck','Cabin / Suit','Cabin / Helmet'][grp]+' · '+materials[m][0],mesh)
 bpy.context.scene.collection.objects.link(obj)
 if grp>=2:obj.location.x=22
fl.close()
bpy.ops.object.camera_add(location=(7,-17,7));cam=bpy.context.object;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=44;bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(4,5,12));bpy.context.object.rotation_euler=(.42,.81,1.29);bpy.context.object.data.energy=5
bpy.context.scene.world=bpy.data.worlds.new('Space');bpy.context.scene.world.color=(.015,.025,.04)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'assets/Lumen07.blend'),compress=True)
print('model done',sum(map(len,geo.values())))
