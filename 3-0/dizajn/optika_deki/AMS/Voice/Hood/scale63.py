import bpy
from mathutils import Vector,Matrix
from pathlib import Path
s=bpy.context.scene
s.frame_set(238)
p=Path(__file__).resolve().parent
bpy.context.preferences.filepaths.save_version=0
def shrink(o,c):
 o.location=.63*o.location+.37*Vector(c)
 o.scale*=.63
def smooth(u):
 u=min(1,max(0,u))
 return u*u*(3-2*u)
trunk=Vector((4,528,-54))
wrist=Vector((18,665,47))
for ob in bpy.data.collections['VOICE • Музыкант'].objects:
 if ob.parent or ob.type=='LIGHT':continue
 n=ob.name
 if n in ('Ось правого запястья','Правая манжета'):
  shrink(ob,wrist)
 elif n=='Правый рукав':
  for v in ob.data.vertices:
   u=v.index//16/16
   v.co=.63*v.co+.37*trunk.lerp(wrist,smooth(u*1.18))+Vector((45,22,28))*__import__('math').sin(u*3.14159)
 elif n=='Левый рукав':
  for k in ob.data.shape_keys.key_blocks:
   for i,v in enumerate(k.data):
    u=(i//16)/17
    t=smooth((u-.32)/.67)
    y=394.55 if k.name=='Начало' else 228.55
    v.co=.63*v.co+.37*trunk.lerp(Vector((-76,y+13,-35)),t)
 elif n=='Скамья':shrink(ob,(-114,610,0))
 elif any(a in n for a in ('бедро','голень','Кроссовок')):shrink(ob,(-114,610,0))
 else:shrink(ob,trunk)
# Keep the left contact points and grip span fixed on the 4 slides.
for ob in s.objects['Хват'].children:
 if ob.name.startswith('Левая манжета'):shrink(ob,(-76,13,-35))
 elif ob.name.startswith('Ладонь'):shrink(ob,(-49,0,-15))
 elif ob.name.startswith('Ноготь'):
  ob.scale*=.8
  for pt in ob.data.vertices:pt.co.x-=1.35
 elif ob.data and getattr(ob.data,'shape_keys',None):
  for k in ob.data.shape_keys.key_blocks:
   for j in range(0,len(k.data),16):
    ring=[k.data[j+i] for i in range(16)]
    center=sum((v.co for v in ring),Vector())/16
    for v in ring:v.co=center+(v.co-center)*(.82 if j<160 else .92)
# Position the knee under the waist. Solve the vertical gap in world millimetres.
from mathutils.bvhtree import BVHTree
thigh=s.objects['Правое бедро']
shin=s.objects['Правая голень']
for ob in (thigh,shin):
 for v in ob.data.vertices:
  w=smooth((v.co.z+175)/235) if ob==thigh else smooth((v.co.y-225)/310)
  v.co.y+=116*w
  v.co.z-=34*w
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def tree(ob):
 m=ob.evaluated_get(dg)
 return BVHTree.FromPolygons([m.matrix_world@v.co for v in m.data.vertices],[list(f.vertices) for f in m.data.polygons])
bottom=[tree(ob) for ob in s.objects if ob.name.startswith('Wing') and not ob.hide_render]
def gap():
 leg=tree(thigh)
 hits=[]
 for y in range(515,770):
  for z in range(-50,55):
   q=leg.ray_cast(Vector((50,y,z)),Vector((-1,0,0)))[0]
   if q is None:continue
   for t in bottom:
    r=t.ray_cast(Vector((-280,y,z)),Vector((1,0,0)))[0]
    if r is not None:hits.append((r.x-q.x,y,z))
 return min(hits)
dx,y0,z0=gap()
print('INITIAL',dx,y0,z0,flush=True)
for ob in (thigh,shin):
 ob.location.x+=dx+.05
bpy.context.view_layer.update()
print('REST',gap(),flush=True)
# Join the trousers at the pelvis and show mild compression of the cloth.
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(-198,552,-96))
hip=bpy.context.object;hip.name='Джинсы • пояс';hip.scale=(79,143,64)
hip.data.materials.append(thigh.data.materials[0])
for poly in hip.data.polygons:poly.use_smooth=True
for ob in (thigh,shin):ob.location.x+=4
bpy.context.view_layer.update()
for ob in (thigh,):
 bpy.ops.object.select_all(action='DESELECT')
 ob.select_set(True);bpy.context.view_layer.objects.active=ob
 for mod in list(ob.modifiers):
  if mod.type=='SUBSURF':
   mod.levels=3;mod.render_levels=3
   bpy.ops.object.modifier_apply(modifier=mod.name)
 for v in ob.data.vertices:
  pt=ob.matrix_world@v.co
  if pt.x<-170:continue
  for t in bottom:
   hit=t.ray_cast(Vector((-280,pt.y,pt.z)),Vector((1,0,0)))[0]
   if hit is not None and pt.x>hit.x:
    pt.x=hit.x+.04
  v.co=ob.matrix_world.inverted()@pt
 ob.data.update()
bpy.context.view_layer.update()
print('CLOTH',gap(),flush=True)
cam=s.camera;cam.animation_data_clear()
z=Vector((.08,-.065,1)).normalized();x=Vector((1,-.14,0)).cross(z).normalized()
cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
cam.location=Vector((2,463,0))+z*1010*51/36
s.render.filepath='//Hood/Scale63.png'
s.eevee.taa_render_samples=16
bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'Player63.blend'),compress=True)
bpy.ops.render.render(write_still=True)




z=Vector((-.17,.8,1)).normalized()
x=Vector((1,-.10,0)).cross(z).normalized()
cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
cam.location=Vector((-68,636,0))+z*715*51/36
s.render.filepath='//Hood/Side63.png'
bpy.ops.render.render(write_still=True)
