# Три варианта крепления середины троса на барабане: blender -b -P blender_baraban_3var.py → baraban_3var.blend
# Сзади — целиком, спереди — разрез по плоскости дырок (верх срезан). Нить — оранжевая, винт — серый.
import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
D = r"C:\App\gitar\3-0\remni\stend_gus\baraban_var"
C = {"baraban": (0.95, 0.8, 0.2, 1), "nit": (0.95, 0.45, 0.1, 1), "vint": (0.6, 0.6, 0.65, 1), "shtyk": (0.2, 0.75, 0.4, 1)}
NAMES = {1: "1 — тоннель под перегородкой, без винта", 2: "2 — тоннель + винт М2 сверху в тоннель", 3: "3 — как сейчас: винт прижимает нить к штыку"}


def imp(f, name, kind, dx, dy):
    p = os.path.join(D, f + ".stl")
    if not os.path.exists(p): return
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = C[kind]; o.data.materials.append(m)
    o.location = (dx, dy, 0)


for v in (1, 2, 3):
    dx = (v - 2) * 18.0
    for row, dy, suf in (("целиком", 9.0, ""), ("разрез", -9.0, "_razrez")):
        imp("v%d_baraban%s" % (v, suf), "%d %s: барабан" % (v, row), "baraban", dx, dy)
        imp("v%d_vint%s" % (v, suf), "%d %s: винт М2 × 2" % (v, row), "vint", dx, dy)
        imp("shtyk" + suf, "%d %s: штык 4.6" % (v, row), "shtyk", dx, dy)
        imp("v%d_nit%s" % (v, suf), "%d %s: нить" % (v, row), "nit", dx, dy)
    bpy.ops.object.text_add(location=(dx - 7.5, -20.0, 0)); t = bpy.context.object
    t.data.body = NAMES[v].replace(" — ", "\n"); t.data.size = 1.6; t.name = "подпись %d" % v
    m = bpy.data.materials.new("подпись"); m.diffuse_color = (0.9, 0.9, 0.9, 1); t.data.materials.append(m)
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.clip_start = 0.1; sp.clip_end = 2000
                r3 = sp.region_3d; r3.view_location = (0, -3, 10); r3.view_distance = 75; r3.view_rotation = (0.82, 0.42, 0.18, 0.34)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(D), "baraban_3var.blend")); print("saved")
