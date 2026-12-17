import bpy
from mathutils import Vector
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
for y in [392,390,350,312,215,214]:
 for z in [-1,10]:
  r=s.ray_cast(dg,Vector((100,y,z)),Vector((-1,0,0)),distance=130)
  print('RAY',y,z,round(r[1].x,2),getattr(r[4],'name',''))
