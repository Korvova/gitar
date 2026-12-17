from pathlib import Path
import bpy,csv
from mathutils import Vector
p=Path(__file__).parent
s=bpy.context.scene
rows=list(csv.DictReader(open(p/'notes.csv')))
names=['','Указательный','Средний','Безымянный','Мизинец']
def ring(name):
 o=s.objects[name];k=o.data.shape_keys.key_blocks
 return o.matrix_world@(sum([k[0].data[j].co+sum(((h.data[j].co-k[0].data[j].co)*h.value for h in list(k)[1:]),Vector()) for j in range(len(o.data.vertices)-16,len(o.data.vertices))],Vector())/16)
base=next(o for o in s.objects if o.name.startswith('ПЛАТФОРМА'))
errors=[]
for row in rows:
 f,n,i=map(int,[row['frame'],row['string'],row['left']]);s.frame_set(f)
 assert (f-1)/16==float(row['sec'])
 r=ring(['','Безымянный','Средний','Указательный','Большой'][min(n,4)]+'.001')
 err=max(abs(r.z-44),abs(r.x-(-42+12*n)))
 if i:
  l=ring(names[i])
  car=s.objects['telezhka'+['','1','2','2_zerk','1_zerk'][i]]
  c=sum((car.matrix_world@Vector(v) for v in car.bound_box),Vector())/8
  err=max(err,abs(l.x-(n-3.5)*8.4),abs(l.z-24),abs(l.y-c.y),abs(l.x-c.x),abs(base.location.y-{1:-166,5:-72,8:0}[int(row['position'])]))
 else:
  assert all(ring(name).z>29 for name in names[1:])
 if err>.25:print('CHECK',f,n,i,r,err)
 errors.append(err)
print('AUDIT',len(rows),max(errors),flush=True)
