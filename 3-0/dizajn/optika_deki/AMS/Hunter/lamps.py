import bpy,math,os
from mathutils import Vector,Matrix
from pathlib import Path
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.frame_set(1)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.054,.078,.12,1)
s.cycles.samples=int(os.getenv('SPP','10'));s.cycles.max_bounces=4
s.render.resolution_x=int(os.getenv('SIZE','1440'));s.render.resolution_y=s.render.resolution_x//2
s.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
def group(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
mock=group('Макет накладки и струн • только визуализация')
lamp=group('Фары • прототип')
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=.42
 return m
black=mat('Базальт',(.026,.035,.052),.28);silver=mat('Сплав',(.45,.51,.61),.65);wood=mat('Накладка',(.09,.063,.05));dot=mat('Метки',(.68,.64,.49));dark=mat('Фон',(.012,.019,.032))
def obj(n,c,m):
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for a in list(o.users_collection):a.objects.unlink(o)
 c.objects.link(o);return o
def box(n,xyz,dim,m,r=0,c=mock):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=obj(n,c,m);o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if r:
  b=o.modifiers.new('Радиус','BEVEL');b.width=r;b.segments=4
 return o
def rod(n,a,b,r,m,c=mock):
 a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=(b-a).length,location=(a+b)/2)
 o=obj(n,c,m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
box('Студия',(0,470,-49),(5000,5000,6),dark,0,lamp)
box('Накладка',(0,300,28.5),(62,350,3),wood,1)
box('Порожек',(0,130,31),(61,4,2),dot,.6)
prev=130
for j in range(1,15):
 y=130+602*(1-2**(-j/12))
 rod('Лад',(-30,y,30),(30,y,30),.68,silver)
 if j in [3,5,7,9,12]:
  for x in ([-10,10] if j==12 else [0]):rod('Инкрустация',(x,(prev+y)/2,29.8),(x,(prev+y)/2,30.04),2.3,dot)
 prev=y
box('Бридж',(0,731,27),(63,14,12),black,2)
for j in range(6):
 x=-22.5+9*j;rod('Струна',(x,130,33),(x,732,33),.18+.055*j,silver)
for i in [600,639]:box('Датчик',(0,i,26),(65,17,10),black,1.8)
def aim(o,target,up):
 z=(o.location-Vector(target)).normalized();x=Vector(up).cross(z).normalized();o.rotation_euler=Matrix([x,z.cross(x),z]).transposed().to_euler()
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.075,.1,.14,1)
for sign in [-1,1]:
 box('Боковая поверхность грифа',(sign*36,300,13.5),(1,350,29),wood,.35)
 for j in [3,5,7,9,12]:
  y=130+602*(1-2**(-(j-.5)/12))
  for z in ([9,18] if j==12 else [13.5]):rod('Боковая метка',(sign*36.5,y,z),(sign*36.64,y,z),1.65,dot)
 for i,(n,x,y,z,ang,power) in enumerate([('Near',68,392,12,16,2550000),('Far',81,214,10,6.8,22500000)]):
  pos=Vector((sign*x,x+444.35,z))
  target=Vector((sign*36.5,y,14));d=(target-pos).normalized()
  s.objects['Beam'+str(i)+('_R' if sign>0 else '_L')].data.materials[0]=m=mat(n+' lens',(.055,.1,.16))
  bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(.64,.82,1,1)
  l=bpy.data.lights.new(n,'SPOT');o=bpy.data.objects.new(n,l);lamp.objects.link(o);o.location=pos+3*d;aim(o,target,(0,0,1))
  l.spot_size=math.radians(ang);l.spot_blend=.8;l.shadow_soft_size=.6;l.color=(.72,.86,1)
  for f,v in [(1,1-i),(31,i),(61,0)]:
   l.energy=power*v;l.keyframe_insert('energy',frame=f);bs.inputs['Emission Strength'].default_value=v*3;bs.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
for label in ['Contour LEDs','Lower LEDs','Projectors']:
 bpy.data.materials[label].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
for k in ['Upper_R','Upper_L','Lower_R','Lower_L']:
 m=mat('DRL '+k,(.5,.6,.7));s.objects[k].data.materials[0]=m
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.62,.85,1,1);b.inputs['Emission Strength'].default_value=4
s.frame_end=61
for f,n in [(1,'Ближний'),(31,'Дальний'),(61,'Габариты')]:s.timeline_markers.new(n,frame=f)
cams={}
for n,pos,target,up,span in [('Flat',(0,488,1500),(0,488,0),(1,0,0),850),('Side',(1500,488,15),(0,488,15),(0,0,1),855),('Angle',(610,196,780),(0,490,0),(1,0,0),900),('Detail',(154,140,140),(0,491,29),(0,0,1),334),('Low',(830,675,368),(0,495,8),(0,0,1),880)]:
 c=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,c);lamp.objects.link(o);o.location=pos;aim(o,target,up);c.clip_end=5000;c.type='ORTHO';c.ortho_scale=span;cams[n]=o
s.camera=cams['Angle'];s.frame_set(31)
def render(n,f):
 s.objects["Студия"].hide_render=n=="Side";s.render.resolution_y=s.render.resolution_x//(5 if n=="Side" else 2);s.camera=cams[n];s.frame_set(f);s.render.filepath=str(p/(n+str(f)+'.png'));bpy.ops.render.render(write_still=True)
s.view_settings.exposure=.6
s.camera=cams['Detail'];s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
for o in lamp.objects:
 if o.type=='LIGHT':
  hit=s.ray_cast(dg,o.location,o.rotation_euler.to_matrix()@Vector((0,0,-1)),distance=600)
  print('BEAM',o.name,hit[4].name if hit[0] else '-',hit[1])
s.render.filepath='//preview/'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Hunter.blend'),compress=True)
for n,f in [('Detail',1),('Side',1),('Side',31),('Flat',1),('Low',31),('Angle',1),('Detail',31),('Side',61)]:render(n,f)
