import bpy
from mathutils import Matrix,Vector
from pathlib import Path
s=bpy.context.scene
cam=s.camera
cam.animation_data_clear()
s.frame_end=384;s.frame_start=342
s.render.filepath='//Hood/sitting/'
s.eevee.taa_render_samples=8
for f in range(342,385):
 s.frame_set(f);u=(f-342)/42
 z=Vector((-.55,-.51+.91*u,1)).normalized()
 x=Vector((1,-.19,0)).cross(z).normalized()
 cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
 cam.location=Vector((44,696,80))+z*(465-69*u)*51/36
 for prop in ['location','rotation_quaternion']:cam.keyframe_insert(prop,frame=f)
s.frame_set(342)
bpy.ops.render.render(animation=True)

