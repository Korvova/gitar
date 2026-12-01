# Сцена «клёпка v7 — тележка на ремне, винт М2 снизу». blender -b -P blender_klepka3.py [-- out.png] → klepka3.blend
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_k3")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_D = 19.27, 14.0, 6.0


def imp(n, name, c, parent=None):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def axis(o, x):
    o.data.transform(mathutils.Matrix.Translation((-x, 0, -Z_M))); o.location = (x, 0, Z_M); return o


imp("osnova", "дно", (0.6, 0.62, 0.66, 1))
imp("salazki", "салазки мотора", (0.55, 0.45, 0.75, 1))
imp("motor", "мотор GB1806 лёжа", (0.12, 0.12, 0.14, 1))
imp("korob", "короб 52 (две половинки)", (0.75, 0.76, 0.8, 1))
rs = axis(imp("svob", "свободный ролик с канавкой", (0.85, 0.85, 0.87, 1)), -X_R)
rv = axis(imp("ved", "ведущая шестерня с канавкой (на штыке)", (0.95, 0.8, 0.2, 1)), X_R)
for f, nm, c in (("perehodnik", "переходник Ø22", (0.3, 0.55, 0.95, 1)), ("platforma", "платформа со штыком", (0.2, 0.75, 0.4, 1)),
                 ("vinty_m2", "винты М2 × 6", (0.8, 0.8, 0.82, 1)), ("fiksator", "фиксатор шестерни", (0.85, 0.3, 0.25, 1))):
    imp(f, nm, c, rv)
imp("remen", "ремень TPU 8 мм: дырки под М2 и провод, под шайбой без зубьев", (0.12, 0.12, 0.3, 1))
t = imp("tel", "тележка на ремне: бобышка под М2 снизу, гнездо кнопки", (0.1, 0.62, 0.2, 1))
for f, nm, c in (("kryshka", "крышка Ø12.4 (2 × М1.4)", (0.2, 0.75, 0.4, 1)), ("knopka", "кнопка SMD 5.1 × 5.1 × 1.5", (0.15, 0.15, 0.15, 1)),
                 ("tabletka", "таблетка Ø10 × 2.7", (0.8, 0.8, 0.83, 1)), ("vinty", "винты М1.4 × 2.5 + шайбы", (0.75, 0.75, 0.78, 1)),
                 ("vint_m2", "винт М2 × 3 + шайба Ø4 снизу (держит тележку на ремне)", (0.6, 0.6, 0.65, 1)),
                 ("provod", "провод сквозь дно гнезда и ремень", (0.85, 0.15, 0.1, 1))):
    imp(f, nm, c, t)
for f in range(1, 241, 3):
    s = 21.0 * math.sin(2 * math.pi * (f - 1) / 120); sc.frame_set(f)
    t.location.x = s; t.keyframe_insert("location", index=0, frame=f)
    for o in (rs, rv):
        o.rotation_euler.y = s / R_D; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 0, 17)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (40, 80, 62); cam.data.clip_start = 1
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka3.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    korob = bpy.data.objects["короб 52 (две половинки)"]
    shots = (((40, 80, 62), (0, -4, 15), False, 1, 45), ((-30, 55, 22), (-2, 0, 19), True, 1, 55), ((60, 45, 25), (17, 0, 17), True, 205, 60))
    for i, (loc, tl, hide, fr, lens) in enumerate(shots):
        korob.hide_render = hide; sc.frame_set(fr)
        cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
