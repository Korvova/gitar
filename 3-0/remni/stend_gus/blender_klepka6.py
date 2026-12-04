# Сцена «блок на 2 струны — тросовый привод». blender -b -P blender_klepka6.py [-- out.png] → klepka6.blend  (STL — из klepka6.py → asm_k6)
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_k6")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_DR, Z_CORD, BLK_X, LANE = 20.2, 14.0, 5.0, 20.0, -2.6, 13.0


def imp(n, name, c, parent=None):
    if not os.path.exists(os.path.join(A, n + ".stl")): return None
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def axis(o, x, y=0.0):
    o.data.transform(mathutils.Matrix.Translation((-x, -y, -Z_M))); o.location = (x, y, Z_M); return o


GR, ME, OR, DOR = (0.6, 0.62, 0.66, 1), (0.8, 0.8, 0.82, 1), (0.85, 0.55, 0.25, 1), (0.8, 0.45, 0.15, 1)
imp("osnova", "дно блока (пазы под уголки и столбики)", GR)
imp("vinty_dna", "винты М2 × 4 потай снизу — уголки и столбики", ME)
for s in ("a", "b"):
    imp("salazki_" + s, "салазки мотора " + s.upper(), (0.55, 0.45, 0.75, 1))
    imp("motor_" + s, "мотор GB1806 " + s.upper(), (0.12, 0.12, 0.14, 1))
for i in ("1", "2"):
    imp("ugolki" + i, "уголки-стойки струны " + i, OR)
    imp("rejka" + i, "доска струны " + i, (0.25, 0.3, 0.85, 1))
    imp("klavisha" + i, "клавиша струны " + i, (0.75, 0.75, 0.78, 1)); imp("knopka" + i, "кнопка струны " + i, (0.15, 0.15, 0.15, 1))
    imp("stolbik" + i, "столбик с трубкой — ролик струны " + i, OR)
    imp("stolbik_p" + i, "передний столбик — ролик струны " + i, DOR)
imp("stolbik_p_b", "передний столбик — барабан Б", DOR)
# вращающиеся узлы: барабан А (струна 1, x = +X_R), ролик 1 (−X_R), барабан Б со штыком (струна 2, −X_R), ролик 2 (+X_R)
drA = axis(imp("platforma_a", "барабан А заодно с платформой", (0.95, 0.8, 0.2, 1)), X_R)
for f, nm, c in (("perehodnik_a", "переходник А", (0.3, 0.55, 0.95, 1)), ("vinty_a", "винты А", ME)): imp(f, nm, c, drA)
drB = axis(imp("baraban_b", "барабан Б заодно с длинным штыком Ø5.4 (сквозь трубку ролика струны 1)", (0.95, 0.7, 0.1, 1)), -X_R, LANE)
for f, nm, c in (("platforma_b", "платформа Б с гнездом под квадрат штыка", (0.2, 0.75, 0.4, 1)), ("perehodnik_b", "переходник Б", (0.3, 0.55, 0.95, 1)),
                 ("vinty_b", "винты Б", ME), ("vinty_niti_b", "винты нити Б", ME)): imp(f, nm, c, drB)
rl1 = axis(imp("rolik1", "ролик струны 1 (полый, на трубке)", (0.85, 0.85, 0.87, 1)), -X_R)
rl2 = axis(imp("rolik2", "ролик струны 2 (полый, на трубке)", (0.85, 0.85, 0.87, 1)), X_R, LANE)
carts = []
for i in ("1", "2"):
    t = imp("tel" + i, "тележка струны " + i, (0.1, 0.62, 0.2, 1))
    imp("nakl" + i, "накладка под палец " + i, (0.2, 0.75, 0.4, 1), t); imp("tab" + i, "таблетка " + i, ME, t)
    carts.append(t)


def tros(name, sgn, y, cart):                # sgn = +1 — струна 1; −1 — струна 2 (зеркально по x)
    pts = [(-BLK_X, Z_CORD), (-X_R, Z_M + R_DR)]
    for i in range(1, 25):
        a = math.pi / 2 + math.pi * i / 24; pts.append((-X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
    for i in range(0, 25):
        a = -math.pi / 2 + math.pi * i / 24; pts.append((X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
    pts.append((BLK_X, Z_CORD))
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.2; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): sp.points[i].co = (sgn * x, y, z, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.diffuse_color = (0.95, 0.35, 0.1, 1); cu.materials.append(m)
    for idx in (0, len(pts) - 1):
        h = o.modifiers.new("к тележке", 'HOOK'); h.object = cart; h.vertex_indices_set([idx]); h.matrix_inverse = cart.matrix_world.inverted()


tros("трос струны 1", 1, 0.0, carts[0]); tros("трос струны 2", -1, LANE, carts[1])
for f in range(1, 241, 3):
    sc.frame_set(f); ph = 2 * math.pi * (f - 1) / 120
    s1, s2 = 21.0 * math.sin(ph), 21.0 * math.sin(2 * ph + 1.0)      # струны ходят независимо
    carts[0].location.x = s1; carts[0].keyframe_insert("location", index=0, frame=f)
    carts[1].location.x = -s2; carts[1].keyframe_insert("location", index=0, frame=f)
    for o, a in ((drA, s1 / R_DR), (rl1, s1 / R_DR), (drB, -s2 / R_DR), (rl2, -s2 / R_DR)):
        o.rotation_euler.y = a; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, LANE / 2, 14)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-55, 110, 75); cam.data.clip_start = 1
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka6.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    for i, (loc, tl, lens) in enumerate((((-55, 110, 75), (0, 3, 12), 40), ((60, -90, 70), (0, 3, 12), 40), ((-75, 25, 30), (-20, 5, 12), 50))):
        cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
