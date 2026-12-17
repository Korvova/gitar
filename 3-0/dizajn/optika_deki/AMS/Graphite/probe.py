import bpy
from mathutils import Vector
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
print([(m.name,m.users) for m in bpy.data.materials if m.users][:65])
for y in [576,583,613,717,748,754]:
 for x in [31,38]:
  r=s.ray_cast(dg,Vector((x,y,29)),Vector((0,0,-1)))
  print('HIT',x,y,round(r[1].z,3),getattr(r[4],'name',''))
