import bpy,os,math
s=bpy.context.scene;s.camera.rotation_euler=(0,0,-math.pi/2)
s.camera.data.ortho_scale=482
s.render.filepath=os.path.abspath('Flow/Top.png')
bpy.ops.render.render(write_still=True)
s.render.filepath='//view.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Flow/A3_Flow.blend'),copy=True,compress=True)
