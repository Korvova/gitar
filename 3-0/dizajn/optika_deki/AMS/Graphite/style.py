import bpy,os,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
def finish(m,c,r=.4,metal=.15):
 m.diffuse_color=(*c,1);b=m.node_tree.nodes.get('Principled BSDF')
 if b:
  b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 return m
def make(n,c,r=.4,metal=.15):
 m=bpy.data.materials.new(n);m.use_nodes=True;return finish(m,c,r,metal)
for m in list(bpy.data.materials):
 n=m.name
 if n=='body':finish(m,(.132,.14,.152),.32,.42)
 elif n=='bronze':finish(m,(.048,.051,.057),.36,.28)
 elif n in ('dark','frame','Базальт','Пластик','схема 2 — гриф'):finish(m,(.018,.019,.021),.48)
 elif n in ('copper','teal','green','gold') or 'бронза' in n or 'графит' in n or n.startswith('итог:'):finish(m,(.12,.125,.13) if 'кнопка' not in n else (.4,.41,.43),.38,.28)
 elif n=='Разметка':finish(m,(.53,.55,.57))
 elif n=='Фон':finish(m,(.039,.041,.046))
white=make('Белый сатин',(.94,.94,.94),.32,0)
for o in s.objects:
 if o.name.startswith('Пластина '):o.data.materials[0]=white
capmat=make('Матовый чёрный',(.009,.0095,.011),.34,.08)
v,f=json.load(open(p/'cap.json'))
caps=bpy.data.collections.new('Защита пружин');s.collection.children.link(caps)
for i in range(2):
 me=bpy.data.meshes.new('Крышка');me.from_pydata(v,[],f);me.update();me.materials.append(capmat)
 o=bpy.data.objects.new(['Крышка со стороны хвоста','Крышка со стороны грифа'][i],me);caps.objects.link(o);o.location.y=665;o.rotation_euler.z=i*3.141592653589793
 b=o.modifiers.new('Скругление кромок','BEVEL');b.width=1.05;b.segments=5;b.harden_normals=True
 o.modifiers.new('Нормали','WEIGHTED_NORMAL')
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.102,.107,.119,1)
def area(n,pos,energy,w,h,target):
 l=bpy.data.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=energy
 o=bpy.data.objects.new(n,l);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Softbox',(190,675,495),530000,540,230,(0,645,0))
area('Strip',(-320,523,245),245000,780,85,(0,540,10))
area('Fill',(90,165,390),285000,510,350,(0,250,0))
s.view_settings.exposure=.9
s.frame_set(1);s.camera=s.objects['Flat'];s.render.resolution_x=int(os.getenv('SIZE','1600'));s.render.resolution_y=s.render.resolution_x//2;s.cycles.samples=int(os.getenv('SPP','10'))
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
 a=o.evaluated_get(dg);return BVHTree.FromPolygons([a.matrix_world@x.co for x in a.data.vertices],[f.vertices[:] for f in a.data.polygons])
for c in caps.objects:
 t=tree(c)
 print('CROSS',c.name,[o.name for o in s.objects if o.type=='MESH' and o!=c and not o.hide_render and not o.name.startswith('Основание модуля') and t.overlap(tree(o))])
bpy.ops.object.select_all(action='DESELECT')
o=caps.objects[0];o.select_set(True);bpy.context.view_layer.objects.active=o
pos=o.location.copy();o.location=(0,-68.8,-24.3);bpy.context.view_layer.update()
bpy.ops.wm.stl_export(filepath=str(p/'Cover.stl'),export_selected_objects=True,apply_modifiers=True)
o.location=pos;bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Graphite.blend'),compress=True)
for cam in ['Angle','Modules','Flat','Low','Side','Detail']:
 s.camera=s.objects[cam];s.render.resolution_y=s.render.resolution_x//(5 if cam=='Side' else 2);s.objects['Студия'].hide_render=cam=='Side'
 s.render.filepath=str(p/(cam+'.png'));bpy.ops.render.render(write_still=True)

