import bpy,os
from mathutils import Matrix,Vector
s=bpy.context.scene
col=bpy.data.collections['RGB | 4 modules + 8 panels']
old={}
for o in col.objects:
 if o.type!='MESH':continue
 assert not o.parent and not o.children and o.data.users==1
 old[o.name]=[o.matrix_world@v.co for v in o.data.vertices]
 c=sum((Vector(v) for v in o.bound_box),Vector())/8
 o.data.transform(Matrix.Translation(-c))
 o.matrix_world=o.matrix_world@Matrix.Translation(c)
bpy.context.view_layer.update()
for o in bpy.context.selected_objects:o.select_set(False)
obj=s.objects['LENS RearLight_L'];obj.select_set(True);bpy.context.view_layer.objects.active=obj
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  x=a.spaces.active
  x.show_gizmo=x.show_gizmo_context=x.show_gizmo_tool=x.show_gizmo_object_translate=True
  x.overlay.show_extras=False
  x.overlay.show_relationship_lines=False
  x.region_3d.view_location=(0,680,0)
  x.region_3d.view_distance=480
p=os.path.abspath('Facet/Guitar_Facet_Move.blend')
bpy.ops.wm.save_as_mainfile(filepath=p,compress=True,copy=True)
bpy.ops.wm.open_mainfile(filepath=p,load_ui=True)
s=bpy.context.scene
print(len(old),max((v-s.objects[k].matrix_world@w.co).length for k,vs in old.items() for v,w in zip(vs,s.objects[k].data.vertices)),bpy.context.view_layer.objects.active.name,tuple(s.objects['LENS RearLight_L'].location),[a.spaces.active.show_gizmo_object_translate for a in bpy.context.screen.areas if a.type=='VIEW_3D'])
