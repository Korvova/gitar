"""Blender Cycles render. Scale in mm. Only LED dies, not windows, emit light."""
import bpy,json,sys,math,os
from mathutils import Vector,Matrix
from pathlib import Path
D=Path(__file__).resolve().parent
s=bpy.context.scene
s.frame_set(1559)
for o in list(s.objects):
 if o.type!='MESH' or o.name.startswith(('Glass','DRL')):bpy.data.objects.remove(o,do_unlink=True)
 else:o.animation_data_clear();o.hide_viewport=o.hide_render=False
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
s.frame_start=1;s.frame_end=1;s.frame_set(1)
s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SAMPLES','16'));s.cycles.use_denoising=True
s.cycles.max_bounces=9;s.cycles.transmission_bounces=7;s.cycles.transparent_max_bounces=10;s.cycles.diffuse_bounces=4
s.cycles.sample_clamp_indirect=14;s.cycles.use_adaptive_sampling=True
s.render.resolution_x=int(os.environ.get('SIZE','1024'));s.render.resolution_y=int(s.render.resolution_x*.625);s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.09,.118,.165,1)
s.view_settings.view_transform='AgX'
def mat(name,col):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1)
 return m,bs
def emit(name,col,power):
 m,b=mat(name,col);b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=power
 return m
def film(name,t,h,tint):
 # Effective thin-sheet BSDF, applied twice. Diffuse share is a proxy for haze.
 m,b=mat(name,tint);m.diffuse_color=(*tint,.55)
 n=m.node_tree.nodes;link=m.node_tree.links.new
 a=n.new('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(*(math.sqrt(t*v) for v in tint),1)
 d=n.new('ShaderNodeBsdfTranslucent');d.inputs[0].default_value=a.inputs[0].default_value
 mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=1-math.sqrt(1-h)
 link(a.outputs[0],mix.inputs[1]);link(d.outputs[0],mix.inputs[2])
 gloss=n.new('ShaderNodeMixShader');gloss.inputs[0].default_value=.075
 link(mix.outputs[0],gloss.inputs[1]);link(b.outputs[0],gloss.inputs[2]);link(gloss.outputs[0],n.get('Material Output').inputs[0])
 m['T_model']=t;m['H_model']=h
 return m
smoke=film('Smoke',.43,.62,(.84,.93,1));milk=film('Opal',.70,.96,(.97,1,1))
clear=film('Clear',.82,.58,(1,1,1));opt=film('Optic proxy',.9,.24,(1,1,1))
white=emit('Contour LEDs',(.73,.89,1),58)
low=emit('Lower LEDs',(.73,.89,1),72)
red=emit('Red LEDs',(1,.008,.004),27)
project=emit('Projectors',(.75,.87,1),12)
pcb=mat('FPC',(.75,.75,.73))[0]
for o in s.objects:
 if o.name.startswith('Chips'):o.data.materials[0]=white
 if o.name.startswith('Beam'):o.data.materials[0]=opt
 if o.name.startswith('RGB'):o.data.materials[0]=red
 if o.name.startswith('Edge'):o.data.materials[0]=film('Ruby',.65,.94,(1,.1,.08))
 if o.name.startswith('Holder'):
  metal,b=mat('Reflector',(.75,.76,.8));b.inputs['Metallic'].default_value=.88;b.inputs['Roughness'].default_value=.24;o.data.materials[0]=metal
 if o.name.startswith('Board'):o.data.materials[0]=pcb
def obj(k,v,f,m):
 mesh=bpy.data.meshes.new(k);mesh.from_pydata(v,[],f);mesh.update();mesh.materials.append(m)
 o=bpy.data.objects.new(k,mesh);s.collection.objects.link(o)
 c=sum([Vector(a) for a in o.bound_box],Vector())/8;mesh.transform(Matrix.Translation(-c));o.location=c
 return o
black=mat("Opaque",(.012,.015,.02))[0]
for k,(v,f) in json.load(open(D/'world.json')).items():
 if k.startswith("Smoke"):continue
 obj(k,v,f,dict(Black=black,Outer=smoke,Smoke=smoke,Upper=milk,Lower=milk,Flex=pcb,Pixel=low,Film=pcb)[k[:-2]])
# Independent drivers for the four central chips
for hand in [-1,1]:
 o=s.objects['Chips_'+('R' if hand>0 else 'L')];o.data.materials.append(project)
 for face in o.data.polygons:
  p=o.matrix_world@face.center
  if -.5*(hand*p.x-75)+.5*(p.y-519.4)+.707107*(p.z-18.8)<3:face.material_index=1
def aim(o,target,up):
 z=(o.location-Vector(target)).normalized();x=Vector(up).cross(z).normalized();y=z.cross(x);o.rotation_euler=Matrix([x,y,z]).transposed().to_euler()
for key,pos,energy,size in [('Key',(360,440,610),47000,430),('Rim',(-380,990,240),28000,340)]:
 d=bpy.data.lights.new(key,'AREA');d.energy=energy;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(key,d);s.collection.objects.link(o);o.location=pos;aim(o,(0,670,0),(0,1,0))
views={
 'Macro':((216,312,142),(75,519,9),(0,0,1),118),
 'Audience':((160,557,1170),(0,624,0),(1,0,0),62),
 'Player':((530,585,192),(0,601,0),(0,0,1),30),
 'EdgeView':((470,380,83),(56,601,0),(0,0,1),50)}
cams={}
for name,(pos,target,up,lens) in views.items():
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=5000
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;aim(o,target,up);cams[name]=o
# Put back the neck and carriage as orientation cues, preserving their evaluated pose.
with bpy.data.libraries.load(str(D.parent/'Clean/Guitar_Edge.blend')) as (src,dst):
 dst.collections=[k for k in src.collections if k.startswith(('Гриф и привод','Платформа (условно)'))]
for group in dst.collections:
 s.collection.children.link(group)
s.frame_set(1);bpy.context.view_layer.update()
for group in dst.collections:
 for ob in list(group.all_objects):
  if ob.type!='MESH' or ob.name.startswith(('Место под','Салазки','Мотор NEMA','Шестерня','Толкатель','Крышка канала')):
   ob.hide_render=True
s.camera=cams['Audience']
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'P2S_Optics.blend'),compress=True)
for name in sys.argv[sys.argv.index('--')+1:]:
 s.camera=cams['Macro' if name in ('Clear','Contour','Bare') else name]
 for o in s.objects:
  if o.name.startswith('Outer_'):o.data.materials[0]=clear if name=='Clear' else smoke
  if o.name in ['Black_L','Black_R']:o.data.materials[0]=clear if name=='Clear' else smoke if name=='Bare' else black
 project.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=0 if name=='Contour' else 12
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
