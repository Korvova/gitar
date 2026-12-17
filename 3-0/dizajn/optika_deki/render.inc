s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.transparent_max_bounces=12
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
 if o.name.startswith(('Signature','Projector','LENS Rear')):
  bs.inputs['Emission Color'].default_value=(1,.008,.004,1) if 'Rear' in o.name else (.58,.84,1,1)
  bs.inputs['Emission Strength'].default_value=8 if 'Signature' in o.name else 2.5
def studio(loc,power,size):
 m=bpy.data.lights.new('Softbox','AREA');m.energy=power;m.shape='DISK';m.size=size
 o=bpy.data.objects.new('Softbox',m);col.objects.link(o);o.location=loc;o.rotation_euler=(mu.Vector((0,567,0))-o.location).to_track_quat('-Z','Y').to_euler()
studio((-220,300,410),2800000,370);studio((280,260,145),1700000,260);studio((0,800,380),2300000,300)
s.view_settings.exposure=0
view('Eye',(75,522,15),(.72,-1,.65),124)
view('Face',(0,533,0),(-.27,-1,1.08),284)
s.render.filepath='//view.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Wing/Guitar_Wing.blend'),compress=True,copy=True)
