# Сцена «клёпка v8 — тросовый привод». blender -b -P blender_klepka4.py [-- out.png] → klepka4.blend
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_k4")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_DR, Z_CORD, BLK_X = 20.2, 14.0, 5.0, 19.3, -4.5      # концы троса крестом: левая ветвь крепится в +1.5, правая в −1.5


def imp(n, name, c, parent=None):
    if name in bpy.data.objects: return None
    if not os.path.exists(os.path.join(A, n + ".stl")): return None
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def axis(o, x):
    o.data.transform(mathutils.Matrix.Translation((-x, 0, -Z_M))); o.location = (x, 0, Z_M); return o


imp("osnova", "дно (пазы под лапки уголков)", (0.6, 0.62, 0.66, 1))
imp("ugolki", "уголки-стойки под доску (лапка в пазу дна)", (0.85, 0.55, 0.25, 1))
imp("vinty_ug", "винты М2 × 4 потай снизу — уголки к дну", (0.8, 0.8, 0.82, 1))
imp("salazki", "салазки мотора (натяжка троса)", (0.55, 0.45, 0.75, 1))
imp("motor", "мотор GB1806 лёжа", (0.12, 0.12, 0.14, 1))
imp("korob", "короб 52 (одной деталью, опускается сверху; в передней стенке — дырка под штык)", (0.75, 0.76, 0.8, 1))
imp("klavisha", "клавиша над доской (давишь тележкой — прогибается на кнопку)", (0.75, 0.75, 0.78, 1))
imp("knopka_kl", "мини-кнопка SMD 5.1 × 5.1 × 1.5 в середине доски", (0.15, 0.15, 0.15, 1))
imp("rejka", "доска (тележка-рамка скользит по ней) — лежит на стойках дна", (0.25, 0.3, 0.85, 1))
imp("korob_kryshka", "крышка короба: щель 5 мм (скрыть — H)", (0.55, 0.56, 0.6, 1))
imp("shtorka", "шторка под щелью (сквозь кольцо толкателя)", (0.1, 0.55, 0.2, 1))
rl = axis(imp("rolik", "свободный ролик Ø10, полый Ø7.6 — на трубке столбика", (0.85, 0.85, 0.87, 1)), -X_R)
imp("stolbik", "столбик ролика с трубкой Ø7.3 (сквозь — дырка Ø5.7 под штык Ø5.4 соседнего мотора)", (0.85, 0.55, 0.25, 1))
imp("stolbik_p", "передний столбик — стопор ролика (сквозь — дырка под штык)", (0.85, 0.55, 0.25, 1))
imp("vinty_st", "винты М2 × 4 потай снизу — столбики к дну", (0.8, 0.8, 0.82, 1))
dr = imp("baraban", "барабан: 2 половинки + разделитель (нить у каждой своя, узелок снаружи юбки)", (0.95, 0.8, 0.2, 1))
pl_nm = "платформа со штыком" if dr else "платформа + барабан одной деталью (2 капли под нить, под 90°)"
dr = axis(dr or imp("platforma", pl_nm, (0.95, 0.8, 0.2, 1)), X_R)
for f, nm, c in (("perehodnik", "переходник Ø22", (0.3, 0.55, 0.95, 1)), ("platforma", pl_nm, (0.2, 0.75, 0.4, 1)),
                 ("vinty_m2", "винты М2 × 6", (0.8, 0.8, 0.82, 1)), ("vinty_niti", "винты М2 потай × 4 и × 6 — зажим нити (с торца барабана)", (0.8, 0.8, 0.82, 1)), ("fiksator", "фиксатор", (0.85, 0.3, 0.25, 1))):
    imp(f, nm, c, dr)
t = imp("tel", "тележка-рамка на планке + шейка", (0.1, 0.62, 0.2, 1))
for f, nm, c in (("kryshka", "толкатель-кольцо вокруг шторки + накладка с бортиками", (0.2, 0.75, 0.4, 1)), ("knopka", "кнопка SMD", (0.15, 0.15, 0.15, 1)),
                 ("tabletka", "таблетка Ø10 × 2.7", (0.8, 0.8, 0.83, 1)), ("vinty", "винты М1.4 × 2.5", (0.75, 0.75, 0.78, 1)),
                 ("provod", "провод кнопки и таблетки: снизу тележки сбоку (y = 4), свисает к дну с петлёй-запасом", (0.85, 0.15, 0.1, 1))):
    imp(f, nm, c, t)
# трос — кривая: концы привязаны к тележке (Hook), остальное лежит на ролике и барабане
pts = [(-BLK_X, Z_CORD), (-X_R, Z_M + R_DR)]
for i in range(1, 25):
    a = math.pi / 2 + math.pi * i / 24; pts.append((-X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
for i in range(0, 25):
    a = -math.pi / 2 + math.pi * i / 24; pts.append((X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
pts.append((BLK_X, Z_CORD))
cu = bpy.data.curves.new("трос", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.2; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for i, (x, z) in enumerate(pts): sp.points[i].co = (x, 0, z, 1)
tr = bpy.data.objects.new("трос PE (Dyneema) 0.4", cu); sc.collection.objects.link(tr)
m = bpy.data.materials.new("трос"); m.diffuse_color = (0.95, 0.35, 0.1, 1); cu.materials.append(m)
for idx in (0, len(pts) - 1):
    h = tr.modifiers.new("к тележке", 'HOOK'); h.object = t; h.vertex_indices_set([idx]); h.matrix_inverse = t.matrix_world.inverted()
for f in range(1, 241, 3):
    s = 21.0 * math.sin(2 * math.pi * (f - 1) / 120); sc.frame_set(f)
    t.location.x = s; t.keyframe_insert("location", index=0, frame=f)
    for o in (rl, dr):
        o.rotation_euler.y = s / R_DR; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 0, 17)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (40, 80, 62); cam.data.clip_start = 1
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka4.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    korob = next((o for o in bpy.data.objects if o.name.startswith("короб")), None)
    for i, (loc, tl, hide, fr, lens) in enumerate((((40, 80, 62), (0, -4, 15), False, 1, 45), ((-20, 75, 30), (0, 0, 15), True, 1, 40), ((-20, 75, 30), (0, 0, 15), True, 31, 40))):
        if korob: korob.hide_render = hide
        sc.frame_set(fr)
        cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
