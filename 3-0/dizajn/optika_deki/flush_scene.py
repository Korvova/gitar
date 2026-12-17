import bpy,os,json,mathutils as mu
s=bpy.context.scene
parts=json.load(open('Flush/parts.json'))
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
 s.render.filepath=os.path.abspath('Flush/'+label+'.png');bpy.ops.render.render(write_still=True)
s.view_settings.exposure=1.1
view('Front_lights',(0,533,0),(-.3,-1,1.4),305
) 
view('Rear_lights',(0,805,0),(.35,1,.44),345)
view('Deck_RGB',(0,663,0),(-.64,1.1,1.22),620)
s.render.filepath='//view.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Flush/Guitar_Flush.blend'),compress=True,copy=True)


