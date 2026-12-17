import bpy,math
from mathutils import Matrix,Vector
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene
def mat(name,col,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
 b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 return m
dark=mat('Graphite socket',(.012,.016,.022),.46,.34);rim=mat('Titanium',(.21,.26,.31),.8,.25)
def ring(name,origin,dir,profile,m):
 q=dir.to_track_quat('Z','Y')
 v=[];f=[];N=64
 for z,r in profile:
  for i in range(N):
   a=2*math.pi*i/N;v.append((r*math.cos(a),r*math.sin(a),z))
 for j in range(len(profile)-1):
  for i in range(N):
   a=N*j+i;b=N*j+(i+1)%N;f.append((a,b,b+N,a+N))
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.materials.append(m)
 for pol in me.polygons:pol.use_smooth=True
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.location=origin;o.rotation_mode='QUATERNION';o.rotation_quaternion=q
for sign,side in [(1,'R'),(-1,'L')]:
 s.objects['Black_'+side].hide_render=True
 s.objects['Black_'+side].hide_viewport=True
 for pref in ['Board','Flex','Pixel','Film','Pin']:
  old=s.objects.get(pref+'_'+side)
  if old:old.hide_render=old.hide_viewport=True
 old=s.objects['Black_'+side];back=old.copy();back.data=old.data.copy();s.collection.objects.link(back);back.hide_viewport=False;back.hide_render=False;back.location.y+=13;back.data.materials[0]=dark
 for n in ['Holder','Chips','Seat0','Seat1','Beam0','Beam1']:
  o=s.objects[n+'_'+side];o.hide_render=True;o.hide_viewport=True
 for i,n in enumerate(['Near','Far']):
  light=s.objects[n+('.001' if sign==1 else '')]
  d=(light.rotation_euler.to_matrix()@Vector((0,0,-1))).normalized()
  c=light.location-d*(11.8 if i==0 else 10.25)
  m=s.objects['Beam'+str(i)+'_'+side].data.materials[0]
  tag=side+' '+n;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Metallic'].default_value=.22;bs.inputs['Base Color'].default_value=(.115,.17,.235,1)
  ring(tag+' socket',c,d,[(-7,3.65),(-5.8,4.34),(-.32,4.34),(0,4.1),(0,3.2),(-1,3.15)],dark)
  ring(tag+' rim',c,d,[(-.32,4.37),(-.12,4.37),(.04,4.1),(.04,3.75),(-.14,3.59)],rim)
  ring(tag+' optic',c,d,[(-.78,3.68),(-.22,3.42),(-.05,3.13),(.16,2.5),(.33,1.7),(.44,.85),(.47,.001)],m)
  print(tag,'angle',math.degrees(math.asin(d.z)),tuple(c))
cam=s.camera
for f in range(38,85):
 t=(f-38)/46;ang=math.radians(-102+47*t);el=math.radians(12+6*t)
 z=Vector((math.cos(ang)*math.cos(el),math.sin(ang)*math.cos(el),math.sin(el)))
 x=Vector((0,0,1)).cross(z).normalized()
 cam.location=Vector((75,520,11))+z*((180-43*t)*78/36)
 cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
s.render.filepath='//Orbit/aim/'
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/'VOICE-Focus.blend'),compress=True)
for i in [60,321,41,83]:
 s.frame_set(i);s.render.filepath=str(p/('lens%d.png'%i));bpy.ops.render.render(write_still=True)

for a,b in [(38,256),(299,543)]:
 s.render.filepath='//Orbit/aim/';s.frame_start=a;s.frame_end=b
 bpy.ops.render.render(animation=True)
