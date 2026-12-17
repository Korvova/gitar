import bpy,math,sys,os
from mathutils import Matrix,Vector
from pathlib import Path
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=6
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.use_motion_blur=False
s.render.image_settings.compression=10
s.render.filepath='//Orbit/frames/';s.render.fps=24;s.render.use_sequencer=False
s.view_settings.exposure=.15
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.026,.033,.052,1)
s.timeline_markers.clear()
for name in ['Softbox','Fill','Strip','Key','Rim']:
 d=s.objects[name].data;d.use_custom_distance=True;d.cutoff_distance=4000;d.energy*=.55;d.use_shadow=name=='Softbox'
for name,rot,color,energy in [('Lunar',(.55,-.48,1.2),(.66,.82,1),1.15),('Rake',(-1.26,.6,-1),(.64,.79,1),2.15)]:
 d=bpy.data.lights.new(name,'SUN');l=bpy.data.objects.new(name,d);s.collection.objects.link(l);l.rotation_euler=rot;d.energy=energy*.085;d.color=color;d.angle=.18;d.use_shadow=False
for side in 'LR':
 o=s.objects['Edge_'+side];o.data=o.data.copy();m=s.objects['RGB_'+side].data.materials[0].copy();o.data.materials[0]=m
 b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.085,.00015,.0001,1)
 m=bpy.data.materials.new('Smoked cover');m.use_nodes=True;m.surface_render_method='BLENDED';bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.012,.023,.04,1);bs.inputs['Alpha'].default_value=.16;bs.inputs['Roughness'].default_value=.18
 s.objects['Outer_'+side].data.materials[0]=m
for m in bpy.data.materials:
 if m.name.startswith(('Near lens','Far lens')):
  bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.045,.067,.086,1);bs.inputs['Metallic'].default_value=.72;bs.inputs['Roughness'].default_value=.24
base=next(o for o in s.objects if o.name.startswith('ПЛАТФОРМА'))
# Frame, azimuth around Z from X, elevation, span, target, camera up, focal length
shots=[
(1,119,66,19,33,415,325,(0,828,0),'z',63),
(38,-74,-27,16,32,164,135,(74,520,11),'z',78),
(85,27,-29,51,77,720,615,(0,656,5),'x',55),
(130,-22,20,36,62,320,238,(0,665,31),'x',64),
(172,-20,21,52,74,436,387,(0,390,9),'x',59),
(257,43,97,29,16,438,372,(0,809,0),'z',55),
(299,-82,-55,16,30,338,381,(0,493,7),'z',56),
(342,31,-22,59,34,278,235,(0,665,28),'x',63),
(385,24,-16,46,58,596,510,(0,365,7),'x',64),
(427,-27,26,40,64,1110,990,(0,436,0),'x',63),
(482,12,0,80,89.95,1080,1100,(0,438,0),'x',96)]
cam=s.camera;cam.animation_data_clear();d=cam.data;d.animation_data_clear();d.type='PERSP';d.dof.use_dof=False;d.clip_start=2;d.clip_end=6800;cam.rotation_mode='QUATERNION'
for i,(start,a,b,h,j,w,v,target,up,lens) in enumerate(shots):
 end=shots[i+1][0]-1 if i+1<len(shots) else 543
 s.timeline_markers.new('ORBIT %02d'%(i+1),frame=start)
 for f in range(start,end+1):
  t=(f-start)/(end-start);t=.54*t+.46*t*t*(3-2*t)
  az=math.radians(a+(b-a)*t);el=math.radians(h+(j-h)*t)
  z=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))
  center=Vector(target)
  if i in [4,8]:
   s.frame_set(f);center.y+=base.location.y*(.94 if i==4 else .55)
  cam.location=center+z*((w+(v-w)*t)*lens/36)
  x=Vector((1,0,0) if up=='x' else (0,0,1)).cross(z).normalized()
  cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
  d.lens=lens
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);d.keyframe_insert('lens',frame=f)
s.frame_set(1)
s.objects["Студия"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.011,.013,.017,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'VOICE-Orbit.blend'),compress=True)

bpy.ops.render.render(animation=True)
