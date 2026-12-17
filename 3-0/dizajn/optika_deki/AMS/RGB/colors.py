import bpy
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(__file__).resolve().parent
s=bpy.context.scene
o=s.camera;o.location=(180,840,1080);z=(o.location-Vector((0,628,0))).normalized();x=Vector((1,-.16,0)).cross(z).normalized();o.rotation_euler=Matrix([x,z.cross(x),z]).transposed().to_euler();o.data.lens=63
s.cycles.samples=12
b=s.objects['LineLightR'].data.materials[0].node_tree.nodes.get('Principled BSDF')
for i,(name,c) in enumerate([('Ice',(.006,.48,1)),('Violet',(.46,.018,1)),('Amber',(1,.22,.005)),('Mint',(.005,1,.32))]):
 s.frame_set(1+30*i)
 s.timeline_markers.new(name,frame=s.frame_current)
 for key,val in [('Emission Color',(*c,1)),('Emission Strength',3.6)]:
  b.inputs[key].default_value=val;b.inputs[key].keyframe_insert('default_value')
 s.render.filepath=str(p/(name+'.png'));bpy.ops.render.render(write_still=True)
s.frame_start=1;s.frame_end=91;s.frame_set(1);s.render.filepath='//preview/'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Palette.blend'),compress=True)
