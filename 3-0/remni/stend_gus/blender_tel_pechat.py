# Тележка-рамка в положении печати (на торце): blender -b -P blender_tel_pechat.py → tel_pechat.blend
import bpy, os, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
H = r"C:\App\gitar\3-0\remni\stend_gus"
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m
for dx, f, n in ((0, "k4_telezhka", "тележка на торце (как на столе принтера)"), (16, "k4_nakladka", "накладка (как стоит)")):
    bpy.ops.wm.stl_import(filepath=os.path.join(H, "stl_k4", f + ".stl")); o = bpy.context.selected_objects[0]
    o.name = n; o.location.x = dx; o.data.materials.append(mat(n, (0.2, 0.7, 0.35, 1)))
bpy.ops.mesh.primitive_plane_add(size=40, location=(8, 0, 0)); p = bpy.context.object; p.name = "стол принтера"; p.data.materials.append(mat("стол", (0.25, 0.25, 0.28, 1)))
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.1; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (4, 0, 4); r3.view_distance = 40
                r3.view_rotation = (mathutils.Vector((4, 0, 4)) - mathutils.Vector((22, -28, 22))).to_track_quat('-Z', 'Y')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "tel_pechat.blend")); print("saved")
