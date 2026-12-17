import bpy
s=bpy.context.scene
names=['Указательный','Средний','Безымянный','Мизинец']
carts=['telezhka'+i for i in ('1','2','2_zerk','1_zerk')]
from mathutils import Vector
gaps=[];offset=[];ys=[];motion=[[] for _ in names]
for f in [*range(172,257),*range(385,427)]:
 s.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 for i,(finger,cart) in enumerate(zip(names,carts)):
  o=s.objects[finger].evaluated_get(dg)
  c=s.objects[cart].evaluated_get(dg)
  vs=[c.matrix_world@Vector(q) for q in c.bound_box]
  goal=sum(vs,Vector())/8;goal.z=max(v.z for v in vs)
  v=min((o.matrix_world@v.co for v in o.data.vertices if v.co.z>20),key=lambda v:(v-goal).length)
  gaps.append(v.z-goal.z);offset.append((v-goal).length)
  motion[i].append(goal.x)
  if not i:ys.append(goal.y)
print('AUDIT',len(gaps),min(gaps),max(gaps),max(offset),max(ys)-min(ys),[round(max(m)-min(m),2) for m in motion])
