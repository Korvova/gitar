import bpy,os,mathutils as mu
s=bpy.context.scene
for c in bpy.data.collections:
 if c.name.startswith(('LIGHT   ','TAIL   ')):
  print(c.name)
  if c.name.split()[-1] in ('A','B','C','D','1','2','3','4'): c.hide_render=c.hide_viewport=c.name.split()[-1] not in ('A','3')
o=s.camera
def render(name,target,d,w,h):
 o.location=mu.Vector(target)+mu.Vector(d)*600;o.rotation_euler=(-mu.Vector(d)).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=w
 s.render.resolution_y=h;s.render.filepath=os.path.abspath('Boomerang/'+name+'.png');bpy.ops.render.render(write_still=True)
render('detail',(89,867,0),(.86,1,.38),103,405)
render('body',(0,678,0),(.63,1.3,1.04),500,860)
s.render.filepath='//view.png'
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  x=a.spaces.active;x.region_3d.view_perspective='CAMERA';x.region_3d.view_camera_zoom=4
bpy.context.preferences.filepaths.save_version=0
p=os.path.abspath('Boomerang/Guitar_A3.blend');bpy.ops.wm.save_as_mainfile(filepath=p,compress=True,copy=True)
bpy.ops.wm.open_mainfile(filepath=p)
print([(c.name,c.hide_render,c.hide_viewport) for c in bpy.data.collections if c.name.startswith(('LIGHT','TAIL'))])
