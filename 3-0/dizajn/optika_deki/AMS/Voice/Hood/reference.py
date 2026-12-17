import bpy
from mathutils import Vector,Matrix
from pathlib import Path
s=bpy.context.scene
s.frame_set(238)
vs=[o.matrix_world@v.co for o in s.objects if o.type=='MESH' and not o.hide_render and not any('VOICE' in c.name for c in o.users_collection) and not o.parent for v in o.data.vertices]
print('LIMITS',[(min(v[i] for v in vs),max(v[i] for v in vs)) for i in [0,1]])
cam=s.camera;cam.animation_data_clear()
z=Vector((.08,-.065,1)).normalized();x=Vector((1,-.14,0)).cross(z).normalized()
cam.rotation_quaternion=Matrix([x,z.cross(x),z]).transposed().to_quaternion()
cam.location=Vector((2,463,0))+z*1010*51/36
s.render.filepath=str(Path(__file__).parent/'Reference.png')
s.eevee.taa_render_samples=24
bpy.ops.render.render(write_still=True)

