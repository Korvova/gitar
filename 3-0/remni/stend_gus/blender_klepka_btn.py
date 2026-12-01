# Сцена «клёпка + кнопка и таблетка в тележке»: берёт klepka.blend, меняет тележку/свободный ролик/ремень, добавляет крышку, кнопку,
# таблетку, винты М1.4 и провод. blender -b klepka.blend -P blender_klepka_btn.py [-- out.png] → klepka_btn.blend
import bpy, os, sys, math, mathutils
H = os.path.dirname(os.path.abspath(bpy.data.filepath)); A = os.path.join(H, "asm_btn")
X_R, Z_M = 19.27, 14.0
sc = bpy.context.scene; sc.frame_set(1)


def load(f):
    for s in bpy.context.selected_objects: s.select_set(False)
    bpy.ops.wm.stl_import(filepath=os.path.join(A, f + ".stl")); return bpy.context.selected_objects[0]


def swap(name, f, new_name, axis_x=None):
    o = bpy.data.objects[name]; mat = o.data.materials[0]; n = load(f)
    old = o.data; o.data = n.data; o.data.materials.append(mat); bpy.data.objects.remove(n); bpy.data.meshes.remove(old)
    if axis_x is not None:
        o.data.transform(mathutils.Matrix.Translation((-axis_x, 0, -Z_M)))
    o.name = new_name; return o


t = swap("тележка с Т-лапкой (защёлкивается)", "tel_btn", "тележка: гнездо кнопки, бобышки под М1.4, канал провода в носике")
swap("свободный ролик Ø10", "rol_svob_kan", "свободный ролик Ø10 с канавкой под провод", -X_R)
swap("ремень TPU 5 мм", "remen_dyrka", "ремень TPU 5 мм (дырка под провод в 1.5 шага от гнезда)")
for f, nm, c in (("kryshka", "крышка Ø12.4 под палец (середина жмёт кнопку, ложе таблетки)", (0.2, 0.75, 0.4, 1)),
                 ("knopka", "кнопка SMD 5.1 × 5.1 × 1.5", (0.15, 0.15, 0.15, 1)),
                 ("tabletka", "вибромотор-таблетка Ø10 × 2.7", (0.8, 0.8, 0.83, 1)),
                 ("vinty", "винты М1.4 × 2.5 + шайбы (держат крышку)", (0.75, 0.75, 0.78, 1)),
                 ("provod", "3 провода (общий плюс, мотор, кнопка)", (0.85, 0.15, 0.1, 1))):
    o = load(f); o.name = nm
    m = bpy.data.materials.new(nm); m.diffuse_color = c; o.data.materials.append(m)
    o.parent = t; o.matrix_parent_inverse = t.matrix_world.inverted()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka_btn.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    cam = sc.camera; tg = bpy.data.objects["ц"]
    for i, (loc, tl, hide, lens) in enumerate((((-35, 60, 55), (-4, 0, 22), False, 45), ((-45, 35, 32), (-8, 0, 20), True, 55))):
        for o in bpy.data.objects:
            if o.name.startswith("короб"): o.hide_render = hide
        cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
