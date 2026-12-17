import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.cycles.samples=10;s.render.resolution_x=1152;s.render.resolution_y=672
s.render.image_settings.file_format='PNG'
for o in list(s.objects):
 if o.name.startswith(('Outer_','Upper_','Lower_','Flex_','Black_','Film_','Pixel_','Chips_','Board_','Holder_','Seat','Beam','Pin_')):bpy.data.objects.remove(o,do_unlink=True)
body=s.objects['Wing0_R'].data.materials[0]
m=bpy.data.materials.new('Opal concept');m.use_nodes=True
b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(.62,.85,1,1);b.inputs['Emission Strength'].default_value=5
items=[]
for k,(v,f) in json.load(open(p/'shapes.json')).items():
 me=bpy.data.meshes.new(k);me.from_pydata(v,[],f);me.update();me.materials.append(m if 'Light' in k else body)
 ob=bpy.data.objects.new(k,me);s.collection.objects.link(ob);items.append(ob)
bpy.context.preferences.filepaths.save_version=0
for mode in ['Line','Full']:
 for ob in items:ob.hide_render=ob.hide_viewport=not ob.name.startswith(mode)
 for cam in ['Audience','Macro']:
  s.camera=s.objects[cam]
  if cam=='Audience':
   o=s.camera;o.location=(255,364,1010);z=(o.location-Vector((0,645,0))).normalized();x=Vector((1,0,0)).cross(z).normalized();o.rotation_euler=Matrix([x,z.cross(x),z]).transposed().to_euler();o.data.lens=69
   bpy.ops.wm.save_as_mainfile(filepath=str(p/(mode+'.blend')),compress=True)
  s.render.filepath=str(p/(mode+cam+'.png'));bpy.ops.render.render(write_still=True)
  if cam=='Audience':
   o.location=(210,923,1100);z=(o.location-Vector((0,625,0))).normalized();x=Vector((1,.19,0)).cross(z).normalized();o.rotation_euler=Matrix([x,z.cross(x),z]).transposed().to_euler();o.data.lens=62
   s.render.filepath=str(p/(mode+'Stage.png'));bpy.ops.render.render(write_still=True)
