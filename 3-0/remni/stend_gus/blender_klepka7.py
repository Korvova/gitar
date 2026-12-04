# Сцена «4 струны = 2 блока (трос)». blender -b -P blender_klepka7.py [-- out.png] → klepka7.blend  (STL — из klepka7.py → asm_k7)
import bpy, os, math, sys, mathutils
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_k7")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
X_R, Z_M, R_DR, Z_CORD, BLK_X, LANE = 20.2, 14.0, 5.0, 20.0, -2.6, 13.0
YS = {1: 0.0, 2: LANE, 3: 2 * LANE, 4: 3 * LANE}     # струны


def imp(n, name, c, parent=None):
    if not os.path.exists(os.path.join(A, n + ".stl")): return None
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def axis(o, x, y):
    o.data.transform(mathutils.Matrix.Translation((-x, -y, -Z_M))); o.location = (x, y, Z_M); return o


GR, ME, OR, DOR, PU, BK = (0.6, 0.62, 0.66, 1), (0.8, 0.8, 0.82, 1), (0.85, 0.55, 0.25, 1), (0.8, 0.45, 0.15, 1), (0.55, 0.45, 0.75, 1), (0.12, 0.12, 0.14, 1)
imp("osnova", "дно на 4 струны", GR)
imp("stolbik_obshij", "ОБЩИЙ столбик роликов струн 2 и 3 (трубки в обе стороны)", (0.95, 0.4, 0.1, 1))
imp("vinty_sh", "винты общего столбика", ME)
rot = {}                                      # вращающиеся: (объект, знак)
for b, (la, lb) in (("1", (1, 2)), ("2", (4, 3))):       # блок 1: струны 1, 2; блок 2 (зеркало): струны 4, 3
    for f, nm, c in (("salazki_a", "салазки А", PU), ("motor_a", "мотор А", BK), ("salazki_b", "салазки Б", PU), ("motor_b", "мотор Б", BK),
                     ("vinty_dna", "винты дна", ME), ("stolbik_p_b", "передний столбик барабана Б", DOR)):
        imp(f + "_" + b, "блок %s: %s" % (b, nm), c)
    for f, nm, ln in (("ugolki1", "уголки", la), ("rejka1", "доска", la), ("klavisha1", "клавиша", la), ("knopka1", "кнопка", la), ("klavisha2", "клавиша", lb), ("knopka2", "кнопка", lb), ("stolbik1", "столбик с трубкой", la), ("stolbik_p1", "передний столбик", la),
                      ("ugolki2", "уголки", lb), ("rejka2", "доска", lb), ("stolbik_p2", "передний столбик", lb)):
        imp(f + "_" + b, "струна %d: %s" % (ln, nm), (0.25, 0.3, 0.85, 1) if "rejka" in f else ((0.75, 0.75, 0.78, 1) if "klav" in f else ((0.15, 0.15, 0.15, 1) if "knop" in f else (DOR if "_p" in f else OR))))
    dA = axis(imp("platforma_a_" + b, "струна %d: барабан А заодно с платформой" % la, (0.95, 0.8, 0.2, 1)), X_R, YS[la])
    for f, nm, c in (("perehodnik_a", "переходник А", (0.3, 0.55, 0.95, 1)), ("vinty_a", "винты А", ME)): imp(f + "_" + b, "блок %s: %s" % (b, nm), c, dA)
    dB = axis(imp("baraban_b_" + b, "струна %d: барабан Б с длинным штыком" % lb, (0.95, 0.7, 0.1, 1)), -X_R, YS[lb])
    for f, nm, c in (("platforma_b", "платформа Б", (0.2, 0.75, 0.4, 1)), ("perehodnik_b", "переходник Б", (0.3, 0.55, 0.95, 1)),
                     ("vinty_b", "винты Б", ME), ("vinty_niti_b", "винты нити Б", ME)): imp(f + "_" + b, "блок %s: %s" % (b, nm), c, dB)
    r1 = axis(imp("rolik1_" + b, "струна %d: ролик" % la, (0.85, 0.85, 0.87, 1)), -X_R, YS[la])
    r2 = axis(imp("rolik2_" + b, "струна %d: ролик" % lb, (0.85, 0.85, 0.87, 1)), X_R, YS[lb])
    rot[la] = [dA, r1]; rot[lb] = [dB, r2]
carts = {}
for ln in (1, 2, 3, 4):
    t = imp("tel%d" % ln, "тележка струны %d (с накладкой)" % ln, (0.1, 0.62, 0.2, 1)); imp("tab%d" % ln, "таблетка %d" % ln, ME, t)
    carts[ln] = t
SGN = {1: 1, 2: -1, 3: -1, 4: 1}             # струны 2 и 3 — барабан на −x, трос зеркально по x


def tros(ln):
    sg, y, cart = SGN[ln], YS[ln], carts[ln]
    pts = [(-BLK_X, Z_CORD), (-X_R, Z_M + R_DR)]
    for i in range(1, 25):
        a = math.pi / 2 + math.pi * i / 24; pts.append((-X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
    for i in range(0, 25):
        a = -math.pi / 2 + math.pi * i / 24; pts.append((X_R + R_DR * math.cos(a), Z_M + R_DR * math.sin(a)))
    pts.append((BLK_X, Z_CORD))
    cu = bpy.data.curves.new("трос %d" % ln, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.2; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): sp.points[i].co = (sg * x, y, z, 1)
    o = bpy.data.objects.new("трос струны %d" % ln, cu); sc.collection.objects.link(o)
    m = bpy.data.materials.new("трос %d" % ln); m.diffuse_color = (0.95, 0.35, 0.1, 1); cu.materials.append(m)
    for idx in (0, len(pts) - 1):
        h = o.modifiers.new("к тележке", 'HOOK'); h.object = cart; h.vertex_indices_set([idx]); h.matrix_inverse = cart.matrix_world.inverted()


for ln in (1, 2, 3, 4): tros(ln)
PH = {1: 0.0, 2: 1.0, 3: 2.2, 4: 3.4}; SP = {1: 1, 2: 2, 3: 1, 4: 3}
for f in range(1, 241, 3):
    sc.frame_set(f)
    for ln in (1, 2, 3, 4):
        s = 21.0 * math.sin(SP[ln] * 2 * math.pi * (f - 1) / 240 + PH[ln])   # каждая струна — свой ход
        carts[ln].location.x = SGN[ln] * s; carts[ln].keyframe_insert("location", index=0, frame=f)
        for o in rot[ln]:
            o.rotation_euler.y = SGN[ln] * s / R_DR; o.keyframe_insert("rotation_euler", index=1, frame=f)
sc.frame_start, sc.frame_end = 1, 240; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 1.5 * LANE, 12)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-95, 150, 110); cam.data.clip_start = 1
c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "klepka7.blend")); print("saved")
if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    for i, (loc, tl, lens, fr) in enumerate((((-110, 130, 120), (0, 19.5, 10), 35, 1), ((0, 19.5, 170), (0, 19.5, 10), 40, 1), ((95, 19.5, 45), (10, 19.5, 12), 45, 40))):
        cam.location = loc; tg.location = tl; cam.data.lens = lens; sc.frame_set(fr)
        sc.render.filepath = out.replace(".png", "_%d.png" % i); bpy.ops.render.render(write_still=True)
    print("rendered")
