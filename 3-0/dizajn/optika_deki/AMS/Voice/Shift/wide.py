import bpy
from mathutils import Vector,Matrix
from pathlib import Path
s=bpy.context.scene
cam=s.camera;cam.animation_data_clear()
z=Vector((.23,-.075,1)).normalized()
x=Vector((1,-.095,0)).cross(z).normalized()
cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
cam.location=Vector((0,453,12))+z*1014*51/36
s.render.filepath='//Shift/general/'
s.render.resolution_x=1600;s.render.resolution_y=900
s.eevee.taa_render_samples=6
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parent.parent/'Shift-Wide.blend'),compress=True)
bpy.ops.render.render(animation=True)

