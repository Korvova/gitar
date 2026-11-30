# Сцена «клёпки» (гусеница v6). Запуск: blender -b -P blender_klepka.py [-- render.png]  → klepka.blend
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_klepka")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_D = 19.27, 14.0, 6.0             # ремень 41 зуб


def imp(n, name, c):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m); return o


imp("osnova", "дно", (0.6, 0.62, 0.66, 1))
imp("motor", "мотор GB1806 лёжа", (0.12, 0.12, 0.14, 1))
imp("salazki", "салазки мотора: кронштейн + подкладка под стакан, ездят по пазу дна ±3 (2 × М2 × 6 в прорезях)", (0.55, 0.45, 0.75, 1))
rs = imp("rol_svob", "свободный ролик Ø10", (0.85, 0.85, 0.87, 1)); rv = imp("rol_ved", "ведущая шестерня Ø10: квадратный паз 4.9 (на штыке)", (0.95, 0.8, 0.2, 1))
imp("remen", "ремень TPU 5 мм", (0.12, 0.12, 0.3, 1))
imp("napravl", "короб 52: планки с кромками + стенки до дна (торцы — упоры)", (0.75, 0.76, 0.8, 1))
g = imp("gnezdo", "выступ-гнездо на ремне (TPU)", (0.12, 0.12, 0.3, 1))
t = imp("tel", "тележка с Т-лапкой (защёлкивается)", (0.1, 0.62, 0.2, 1))
for o, x in ((rs, -X_R), (rv, X_R)):
    o.data.transform(mathutils.Matrix.Translation((-x, 0, -Z_M))); o.location = (x, 0, Z_M)
for f, nm, c in (("perehodnik", "переходник Ø22 × 5 (4 × М2 × 6 в ротор)", (0.3, 0.55, 0.95, 1)),
                 ("platforma", "платформа Ø22 со штыком 4.6 × 4.6 (сквозь заднюю стенку)", (0.2, 0.75, 0.4, 1)),
                 ("vinty", "винты М2 × 6 (8 шт.)", (0.8, 0.8, 0.82, 1)),
                 ("fiksator", "фиксатор шестерни: шайба Ø8 + потайной М2 × 6 в торец штыка", (0.85, 0.3, 0.25, 1))):     # крутятся вместе с шестернёй
    o = imp(f, nm, c); o.parent = rv; o.matrix_parent_inverse = rv.matrix_world.inverted()
for f in range(1, 241, 3):
    s = 21.0 * math.sin(2 * math.pi * (f - 1) / 120); sc.frame_set(f)
    for o in (t, g):
        o.location.x = s; o.keyframe_insert("location", index=0, frame=f)
    for o in (rs, rv):
        o.rotation_euler.y = s / R_D; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 0, 17)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (40, 80, 62); cam.data.clip_start = 1
k = cam.constraints.new('TRACK_TO'); k.target = tg; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    for i, (loc, tl) in enumerate((((40, 80, 62), (0, -4, 15)), ((75, -70, 45), (12, -8, 14)))):
        cam.location = loc; tg.location = tl; cam.data.lens = 45 if i == 0 else 50
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
