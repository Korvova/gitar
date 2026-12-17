import os,bpy,json
from mathutils import Vector,Matrix
v,f=json.load(open('Thin/thin.json'))['Shell']
s=bpy.context.scene
for side in (1,-1):
 o=s.objects['LENS FrontLight_'+('R' if side==1 else 'L')]
 mat=o.data.materials[0]
 mesh=bpy.data.meshes.new('Hollow_'+o.name)
 mesh.from_pydata([(side*x,y,z) for x,y,z in v],[],f if side==1 else [p[::-1] for p in f]);mesh.update()
 o.data=mesh;mesh.materials.append(mat)
 c=Vector([(max(p[i] for p in v)+min(p[i] for p in v))/2 for i in range(3)]);c.x*=side
 mesh.transform(Matrix.Translation(-c));o.location=c
for o in bpy.context.selected_objects:o.select_set(False)
o=s.objects['LENS FrontLight_L'];o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.context.view_layer.update()
print(tuple(o.location));assert abs(o.location.x)>40 and o.location.y>490; bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Thin/Guitar_Thin.blend'),compress=True,copy=True)

