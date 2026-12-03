# Барабан из двух половинок + разделитель (идея владельца 03.12): blender -b -P blender_baraban_2pol.py → baraban_2pol.blend
import bpy, os, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
D = r"C:\App\gitar\3-0\remni\stend_gus\baraban_2pol"
C = {"polovina_motor": (0.95, 0.8, 0.2, 1), "polovina_fiks": (0.85, 0.6, 0.15, 1), "razdelitel": (0.3, 0.45, 0.9, 1),
     "nit_motor": (0.95, 0.45, 0.1, 1), "nit_fiks": (0.95, 0.45, 0.1, 1), "shtyk": (0.2, 0.75, 0.4, 1)}
N = {"polovina_motor": "половинка у мотора", "polovina_fiks": "половинка у фиксатора", "razdelitel": "разделитель",
     "nit_motor": "нить (к тележке)", "nit_fiks": "нить (к ролику)", "shtyk": "штык 4.6"}
VIEWS = ((-12.0, "собран", {k: 0 for k in C}),
         (12.0, "раздвинуто", {"polovina_motor": -4.0, "nit_motor": -4.0, "razdelitel": 0, "polovina_fiks": 4.0, "nit_fiks": 4.0, "shtyk": 0}))
for dx, label, items in VIEWS:
    for f, dy in items.items():
        bpy.ops.wm.stl_import(filepath=os.path.join(D, f + ".stl")); o = bpy.context.selected_objects[0]
        o.name = "%s: %s" % (label, N[f]); o.location = (dx, dy, 0)
        m = bpy.data.materials.new(f); m.diffuse_color = C[f]; o.data.materials.append(m)
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.1; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (0, 0, 13); r3.view_distance = 50
                r3.view_rotation = (mathutils.Vector((0, 0, 13)) - mathutils.Vector((35, -30, 30))).to_track_quat('-Z', 'Y')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(D), "baraban_2pol.blend")); print("saved")
