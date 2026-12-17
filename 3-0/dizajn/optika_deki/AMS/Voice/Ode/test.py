import bpy,csv
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
for row in csv.DictReader(open(Path(__file__).parent/'notes.csv')):
 f,n,i=map(int,[row['frame'],row['string'],row['left']]);s.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 def tip(name):
  o=s.objects[name].evaluated_get(dg)
  return min([o.matrix_world@v.co for v in o.data.vertices if v.co.z>20],key=lambda v:v.z)
 def ring(name):
  o=s.objects[name];k=o.data.shape_keys.key_blocks
  return o.matrix_world@(sum([k[0].data[j].co+sum(((h.data[j].co-k[0].data[j].co)*h.value for h in list(k)[1:]),Vector()) for j in range(len(o.data.vertices)-16,len(o.data.vertices))],Vector())/16)
 r=tip(('Безымянный' if n==1 else 'Средний')+'.001')
 l=ring('Указательный' if i==1 else 'Безымянный')
 print('CHECK',f,tuple(round(v,2) for v in r),tuple(round(v,2) for v in l))
