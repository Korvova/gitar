import bpy,os,json,mathutils as mu
s=bpy.context.scene
parts=json.load(open('Facet/parts.json'))
col=bpy.data.collections.new('RGB | 4 modules + 8 panels')
s.collection.children.link(col)
old=[o for o in s.objects if o.type=='MESH']
for i in (0,1,2,3,9,10):
 o=old[i];o.hide_render=True;o.hide_set(True);o.hide_viewport=True
for name,(v,f) in parts.items():
 core=name.startswith('Core')
 for side in ([1] if core else [1,-1]):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata([(side*x,y,z) for x,y,z in v],[],f if side==1 else [p[::-1] for p in f]);mesh.update()
  o=bpy.data.objects.new(name+('_R' if side==1 else '_L'),mesh);col.objects.link(o)
  material=bpy.data.materials.new(o.name);mesh.materials.append(material)
  c=(.085,.125,.19) if name[-1].isdigit() else (.016,.024,.035)
  if name.endswith('Light'):c=(1,1,1) if name.startswith('Front') else (1,.008,.002)
  if name.endswith('Lens') or name.endswith(('Tray','Spacer')):c=(.7,.72,.75)
  if name.endswith('M2'):c=(.08,.08,.08)
  material.diffuse_color=(*c,1)
  if name.endswith('Light'):o.name='LENS '+o.name
s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.color_type='MATERIAL';sh.light='STUDIO';sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.2
s.render.resolution_x=1100;s.render.resolution_y=760;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
def view(label,center,vec,scale):
 cam=bpy.data.cameras.new(label);cam.type='ORTHO';cam.ortho_scale=scale;cam.clip_end=5000
 o=bpy.data.objects.new(label,cam);col.objects.link(o);o.location=mu.Vector(center)+mu.Vector(vec)*600;o.rotation_euler=(-mu.Vector(vec)).to_track_quat('-Z','Y').to_euler();s.camera=o
 s.render.filepath=os.path.abspath('Facet/'+label+'.png');bpy.ops.render.render(write_still=True)
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.cycles.transparent_max_bounces=12
s.render.resolution_x=1050;s.render.resolution_y=640
s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.22,.26,.34,1)
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=True
for o in col.objects:
 if o.type!='MESH':continue
 mat=o.data.materials[0];mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links
 bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color
 bs.inputs['Roughness'].default_value=.35
 if 'FrontLight' in o.name:
  bs.inputs['Base Color'].default_value=(.018,.036,.057,1);bs.inputs['Roughness'].default_value=.16
  mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62
  tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.78,.91,1,1)
  l.new(bs.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 if 'Silver' in o.name:
  bs.inputs['Base Color'].default_value=(.7,.79,.88,1);bs.inputs['Metallic'].default_value=.6
 if o.name.startswith(('Signature','Blade','Projector','LENS Rear')):
  bs.inputs['Emission Color'].default_value=(1,.008,.004,1) if 'Rear' in o.name else (1,.96,.79,1)
  bs.inputs['Emission Strength'].default_value=8 if 'Signature' in o.name else (1.25 if o.name.startswith("Blade") else .065)
def studio(loc,power,size):
 m=bpy.data.lights.new('Softbox','AREA');m.energy=power;m.shape='DISK';m.size=size
 o=bpy.data.objects.new('Softbox',m);col.objects.link(o);o.location=loc;o.rotation_euler=(mu.Vector((0,567,0))-o.location).to_track_quat('-Z','Y').to_euler()
studio((-220,300,410),2800000,370);studio((280,260,145),1700000,260);studio((0,800,380),2300000,300)
s.view_settings.exposure=0
view('Axial',(0,523,10),(0,-1,.82),280)
view('Eye',(75,522,15),(.72,-1,.85),116)
view('Face',(0,533,0),(-.27,-1,1.08),284)
s.render.filepath='//view.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Facet/Guitar_Facet.blend'),compress=True,copy=True)

