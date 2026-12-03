# Барабан из двух половин (разъём по перегородке, нить зажата между ними): blender -b -P blender_baraban_razjem.py → baraban_razjem.blend
import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
D = r"C:\App\gitar\3-0\remni\stend_gus\baraban_razjem"
C = {"polovina_motor": (0.95, 0.8, 0.2, 1), "polovina_fiks": (0.85, 0.6, 0.15, 1), "nit": (0.95, 0.45, 0.1, 1), "shtyk": (0.2, 0.75, 0.4, 1)}
N = {"polovina_motor": "половинка у мотора (к уступу)", "polovina_fiks": "половинка у фиксатора", "nit": "нить", "shtyk": "штык 4.6"}
VIEWS = ((-16.0, "1 собран: фиксатор сжимает половинки", {"polovina_motor": 0, "polovina_fiks": 0, "nit": 0, "shtyk": 0}),
         (0.0, "2 сборка: нить в канавке, вторую половинку — сверху", {"polovina_motor": 0, "nit": 0, "shtyk": 0}),
         (16.0, "3 раздвинуто", {"polovina_motor": -3.0, "polovina_fiks": 3.0, "nit": 0, "shtyk": 0}))
for dx, label, items in VIEWS:
    for f, dy in items.items():
        bpy.ops.wm.stl_import(filepath=os.path.join(D, f + ".stl")); o = bpy.context.selected_objects[0]
        o.name = "%s: %s" % (label[0], N[f]); o.location = (dx, dy, 0)
        m = bpy.data.materials.new(f); m.diffuse_color = C[f]; o.data.materials.append(m)
    bpy.ops.object.text_add(location=(dx + 6.5, 9.0, 0), rotation=(0, 0, 3.14159)); t = bpy.context.object
    t.data.body = label.replace(": ", ":\n"); t.data.size = 1.3; t.name = "подпись " + label[0]
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.1; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (0, 0, 10); r3.view_distance = 60; import mathutils; r3.view_rotation = (mathutils.Vector((0, 0, 12)) - mathutils.Vector((25, 40, 32))).to_track_quat('-Z', 'Y')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(D), "baraban_razjem.blend")); print("saved")
