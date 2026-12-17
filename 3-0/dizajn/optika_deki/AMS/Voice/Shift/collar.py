import bpy,sys
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
for o in s.objects:
 if o.name.startswith('Ворот'):
  for v in o.data.vertices:
   i=v.index//16
   v.co.x-=[9,18,35,28,46][i]
   v.co.z-=[0,0,6,4,18][i]
 if o.name.startswith(('Ремень','Отстрочка')):
  for v in (o.data.vertices if o.type=='MESH' else o.data.splines[0].bezier_points):
   v.co.x-=max(0,v.co.x-270)*.28
from mathutils.bvhtree import BVHTree
def tree(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([m.matrix_world@v.co for v in m.data.vertices],[list(f.vertices) for f in m.data.polygons])
s.objects['Кивок'].location.z+=30
bpy.context.view_layer.update()
collars=[tree(o) for o in s.objects if o.name.startswith('Ворот')]
for step in range(8):
 hits=0
 for f in range(1,21):
  s.frame_set(f)
  lining=tree(s.objects['Подкладка'])
  hits+=sum(len(t.overlap(lining)) for t in collars)
 print('TEST',step,hits,flush=True)
 if hits==0:break
 s.objects['Кивок'].location.z+=3
s.frame_set(1)
if 'save' in sys.argv:
 assert hits==0
 wide='Wide' in bpy.data.filepath
 s.render.filepath='//Shift/fixed/' if wide else '//Shift/frames/'
 bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
 if wide:bpy.ops.render.render(animation=True)
 else:
  for a,b in [(1,33),(184,208)]:
   s.frame_start=a;s.frame_end=b;bpy.ops.render.render(animation=True)
else:
 cam=s.camera;cam.animation_data_clear()
 s.render.resolution_x=600;s.render.resolution_y=420
 for f in (4,14):
  s.frame_set(f)
  cam.location=Vector((193,511,-65))+cam.rotation_quaternion@Vector((0,0,489))
  s.render.filepath=str(p/f'hood{f}.png');bpy.ops.render.render(write_still=True)


