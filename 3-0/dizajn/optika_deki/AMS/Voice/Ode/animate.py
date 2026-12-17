import bpy,math,csv,sys
from mathutils import Vector,Matrix
from pathlib import Path
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.frame_set(238)
bpy.context.preferences.filepaths.save_version=0
events=[(int(r['frame']),int(r['string']),int(r['left']),round(float(r['duration'])*16)) for r in csv.DictReader(open(p/'notes.csv'))]
for o in list(s.objects):
 o.animation_data_clear()
 if o.type in ('CURVE','MESH') and o.data.shape_keys:
  o.data.shape_keys.animation_data_clear()
  if o.parent and o.parent.name in ['Хват','Ось правого запястья']:o.shape_key_clear()
for m in bpy.data.materials:
 if m.node_tree:m.node_tree.animation_data_clear()
s.frame_start=1;s.frame_end=144;s.render.fps=16;s.render.fps_base=1
s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720
s.render.filepath='//Ode/frames/';s.eevee.taa_render_samples=8
def key(o,prop,val,f):
 setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def sat(x):return min(1,max(0,x))
def at(f,i):
 return max([0]+[min(sat((f-a+3)/2),sat((a+d-f)/2)) for a,n,j,d in events if j==i])
def line(f):
 return 1+sat((f-59)/4)
def glow(o,n):
 m=bpy.data.materials.new(n);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(.48,.58,.65,1)
 b.inputs['Emission Color'].default_value=(.03,.74,1,1)
 o.data.materials.clear();o.data.materials.append(m)
 for poly in o.data.polygons:poly.material_index=0
 return b.inputs['Emission Strength']
base=next(o for o in s.objects if o.name.startswith('ПЛАТФОРМА'))
root=s.objects['Хват']
for i,(name,suf) in enumerate(zip(['Указательный','Средний','Безымянный','Мизинец'],['1','2','2_zerk','1_zerk']),1):
 cart=s.objects['telezhka'+suf];finger=s.objects[name];nail=s.objects['Ноготь '+name]
 c=Vector((cart.location.x,sum(v[1] for v in cart.bound_box)/8+base.location.y-root.location.y,24))
 tip=sum((v.co for v in finger.data.vertices[-16:]),Vector())/16
 finger.shape_key_add(name='Basis')
 a=finger.shape_key_add(name='Перенос');a.slider_min=-10
 b=finger.shape_key_add(name='Отпускание')
 for idx,(v,h) in enumerate(zip(a.data,b.data)):
  w=sat((idx//16-2)/6)
  v.co.x+=w*10;h.co.z+=w*10
 if i in (1,3):lamp=glow(cart,'Лад '+str(i))
 for f in range(1,145):
  x=-21+(line(f)-1)*8.4 if i in (1,3) else (-4.2 if i==2 else 4.2)
  press=at(f,i);lift=8*(1-press)
  key(cart,'location',(x,0,0),f)
  key(a,'value',(x-tip.x)/10,f);key(b,'value',lift/10,f)
  key(nail,'location',(x+5.2,tip.y,34+lift),f);nail.rotation_euler.y=-.16
  if i in (1,3):key(lamp,'default_value',press*2.7,f)
pivot=s.objects['Ось правого запястья']
pivot.location.x-=29
s.objects['Правая манжета'].location.x-=29
for v in s.objects['Правый рукав'].data.vertices:v.co.x-=29*sat((v.index//16-8)/7)
bpy.context.view_layer.update()
for i,name in enumerate(['Безымянный','Средний'],1):
 group=next(g for g in bpy.data.collections if any(o.name==name+'.001' for o in g.objects))
 finger=s.objects[name+'.001']
 tip=sum((finger.matrix_world@v.co for v in finger.data.vertices[-16:]),Vector())/16
 target=Vector((-30+(i-1)*12,tip.y,44))
 print('pluck',i,tip,target,flush=True)
 lamp=glow(s.objects['Пластина '+str(i)],'Струна '+str(i))
 led=glow(s.objects['Метка '+name],'Импульс '+str(i))
 for f in range(1,145):
  val=max(sat(1-abs(f-a)/4) for a,k,j,d in events if i==k)
  key(lamp,'default_value',val*4,f);key(led,'default_value',val*8,f)
 for o in group.objects:
  inv=o.matrix_world.to_3x3().inverted()
  o.shape_key_add(name='Basis');k=o.shape_key_add(name='Касание');k.slider_min=-1
  for v in k.data:
   w=sat((100-v.co.z)/38)
   vec=inv@(target-tip)*w
   if o.type=='CURVE':v.handle_left+=vec;v.handle_right+=vec
   v.co+=vec
  for f in range(1,145):
   val=1.65*max(sat(1-abs(f-a)/3) for a,j,_,d in events if j==i)-.65
   key(k,'value',val,f)
cam=s.camera
for f in range(1,145):
 u=f/144
 z=Vector((.08,-.14+.3*u,1)).normalized()
 if 65<=f<105:z=Vector((.94,-.52+(f-65)*.021,1)).normalized()
 x=Vector((1,-.14,0)).cross(z).normalized()
 center=Vector((10,465,0));width=1040-120*u
 if 41<=f<65:center=Vector((0,664,45));width=430-2*(f-41)
 if 65<=f<105:center=Vector((-2,227,20));width=316+1.2*(f-65)
 key(cam,'rotation_quaternion',Matrix([x,z.cross(x),z]).transposed().to_quaternion(),f)
 key(cam,'location',center+z*width*51/36,f)
 key(s.objects['Кивок'],'rotation_euler',(.12,.22+.06*math.sin(math.pi*(f-9)/8),-.1),f)
s.frame_set(9)
if 'full' in sys.argv:
 bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'Ode.blend'),compress=True)
 bpy.ops.render.render(animation=True)
else:
 s.render.resolution_percentage=50
 for f in (9,49,73,91):
  s.frame_set(f);s.render.filepath=str(p/f't{f}.png');bpy.ops.render.render(write_still=True)

