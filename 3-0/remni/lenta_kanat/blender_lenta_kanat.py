# Сцена «лента-канат на стенде троса»: blender -b --factory-startup -P blender_lenta_kanat.py [-- render check] → lenta_kanat.blend (+ img/*.png)
# С ключом ruchnoj (-- ruchnoj render check) — ручной стенд без винтов и мотора из ruchnoj_stend.py → lenta_kanat_ruchnoj.blend (+ img/r_*.png)
# С ключом vint (-- vint render check) — ручной стенд с узкой рейкой и винтами М2 сверху из ruchnoj_vint.py → lenta_kanat_vint.blend (+ img/v_*.png)
# Тележку можно двигать рукой (G — едет только по X, упоры ±21): лента, звёздочка и ролик идут за ней через драйверы, без скриптов.
# Лента в сцене — та же деталь, что идёт на печать (asm/lenta_razvertka.stl), намотанная на звёздочку и ролик.
import bpy, bmesh, os, sys, math, json, mathutils
import numpy as np
from mathutils.bvhtree import BVHTree

H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VINT = "vint" in ARGS; RUCH = "ruchnoj" in ARGS or VINT
prm = json.load(open(os.path.join(H, "params_v.json" if "vint" in ARGS else "params.json")))
X_R, Z_M, T, P, RN, N_LOOP, TRAVEL, A_X = prm["X_R"], prm["Z_M"], prm["T"], prm["P"], prm["RN"], prm["N_LOOP"], prm["TRAVEL"], prm["A_X"]
L0 = N_LOOP * P                                  # длина петли (между серединами стыка)
STEP = 0.5                                       # шаг положений тележки для ключей формы ленты

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'


def mat(name, c):
    m = bpy.data.materials.new(name); m.diffuse_color = c; return m


def imp(n, name, c, parent=None):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name; o.data.name = n
    o.data.materials.append(mat(name, c))
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def axis(o, x):                                   # начало координат детали — на ось вращения
    o.data.transform(mathutils.Matrix.Translation((-x, 0, -Z_M))); o.location = (x, 0, Z_M); return o


if RUCH:                                          # ручной стенд: всё на одной плите, без винтов и мотора
    dno = imp("v_osnova" if VINT else "r_osnova", "ОСНОВА ручного стенда: плита, оси, блок ролика, вилки под доску с упорами", (0.85, 0.55, 0.25, 1))
    doska = imp("v_doska" if VINT else "r_doska", "РЕЙКА 4 × 2.7 — вместо доски, вдавливается в вилки" if VINT else "доска 57.8 × 10 × 2 — вдавливается в вилки (тележка надета заранее)", (0.25, 0.3, 0.85, 1))
    rl = axis(imp("rolik", "ролик гладкий Ø9.9 × 5 — тот же, что в настоящем стенде", (0.85, 0.85, 0.87, 1)), -X_R)
    zv = axis(imp("r_zvezdochka", "ЗВЁЗДОЧКА С РУЧКОЙ: те же 8 зубьев, крутить пальцами", (0.55, 0.8, 0.25, 1)), X_R)
    tel = imp("v_tel" if VINT else "tel", "ТЕЛЕЖКА — двигать по X" + (": брусок с тоннелем под рейку, винты сверху" if VINT else " (та же, что в настоящем стенде)"), (0.1, 0.62, 0.2, 1))
    if VINT: vin = imp("v_vinty", "винты М2 × 6 потай: сверху сквозь тележку, вкручены в ушки ленты", (0.8, 0.8, 0.82, 1), tel)
dno = dno if RUCH else imp("osnova", "дно", (0.6, 0.62, 0.66, 1))
if RUCH: imp = lambda *a, **kw: None; axis = lambda o, x: o          # остальные детали настоящего стенда в ручной не грузим
ug = imp("ugolki", "уголки-стойки под доску", (0.85, 0.55, 0.25, 1))
imp("vinty_ug", "винты уголков", (0.8, 0.8, 0.82, 1))
imp("salazki", "салазки мотора", (0.55, 0.45, 0.75, 1))
imp("motor", "мотор GB1806", (0.12, 0.12, 0.14, 1))
doska = doska if RUCH else imp("rejka", "доска 52 × 10 × 2 (по ней ездит тележка)", (0.25, 0.3, 0.85, 1))
st_z = imp("stolbik", "столбик ролика с трубкой — верхний дальний угол срезан под косынку ленты (НОВЫЙ)", (0.85, 0.55, 0.25, 1))
st_p = imp("stolbik_p", "передний столбик ролика", (0.85, 0.55, 0.25, 1))
imp("vinty_st", "винты столбиков", (0.8, 0.8, 0.82, 1))
rl = rl if RUCH else axis(imp("rolik", "ролик гладкий Ø9.9 × 5, без юбок (НОВЫЙ)", (0.85, 0.85, 0.87, 1)), -X_R)
zv = zv if RUCH else axis(imp("platforma", "платформа со штыком 4.6 и плечом под венец (НОВАЯ)", (0.95, 0.8, 0.2, 1)), X_R)
imp("venec", "ЗУБЧАТЫЙ ВЕНЕЦ: 8 зубьев, надет на квадратный штык (НОВЫЙ)", (0.55, 0.8, 0.25, 1), zv)
imp("vint_venca", "потайной М2 × 6 в торец штыка — держит венец", (0.8, 0.8, 0.82, 1), zv)
imp("perehodnik", "переходник Ø22", (0.3, 0.55, 0.95, 1), zv)
imp("vinty_m2", "винты М2", (0.8, 0.8, 0.82, 1), zv)
tel = tel if RUCH else imp("tel", "ТЕЛЕЖКА — двигать по X (два зуба держат концы ленты, НОВАЯ)", (0.1, 0.62, 0.2, 1))

# ---------- лента: печатная развёртка (x = s вдоль, y поперёк, z = 0…T) → режем поперёк через DS и наматываем ----------
DS = P / 16
bpy.ops.wm.stl_import(filepath=os.path.join(A, ("v_" if VINT else "") + "lenta_razvertka.stl")); src = bpy.context.selected_objects[0]
bm = bmesh.new(); bm.from_mesh(src.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])           # плоские треугольники STL — обратно в грани
s_lo = min(v.co.x for v in bm.verts); s_hi = max(v.co.x for v in bm.verts)
for i in range(int(math.ceil(s_lo / DS)) + 1, int(math.floor(s_hi / DS))):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(i * DS, 0, 0), plane_no=(1, 0, 0))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.verts.ensure_lookup_table(); bm.verts.index_update()
S = np.array([v.co.x for v in bm.verts]); Y = np.array([v.co.y for v in bm.verts]); ZL = np.array([v.co.z - T / 2 for v in bm.verts])
faces = [[v.index for v in f.verts] for f in bm.faces]
bm.free(); bpy.data.objects.remove(src)
SA, SB = -A_X, L0 + A_X                          # линии зубьев тележки на ленте: конец А на зубе x − A_X, конец Б на зубе x + A_X


def tape_xyz(xc, zl=None):
    """положения вершин ленты при тележке в xc: конец А — ушком на зубе +y (x = xc − A_X), вокруг звёздочки (+X_R), низом, вокруг ролика (−X_R), конец Б — ушком на зубе −y (x = xc + A_X)"""
    zl = ZL if zl is None else zl
    zi = Z_M + RN
    PA, PB = np.array([xc - A_X, zi]), np.array([xc + A_X, zi]); D, I = np.array([X_R, Z_M]), np.array([-X_R, Z_M])
    d = math.hypot(*(PA - D)); th1 = math.atan2(PA[1] - D[1], PA[0] - D[0]) - math.acos(min(1.0, RN / d))
    T1 = D + RN * np.array([math.cos(th1), math.sin(th1)]); L1 = math.sqrt(max(d * d - RN * RN, 0.0))
    tA = (T1 - PA) / L1 if L1 > 1e-6 else np.array([math.sin(th1), -math.cos(th1)])
    a1 = RN * (th1 + math.pi / 2)
    d2 = math.hypot(*(PB - I)); th2 = math.atan2(PB[1] - I[1], PB[0] - I[0]) + math.acos(min(1.0, RN / d2))
    T2 = I + RN * np.array([math.cos(th2), math.sin(th2)]); L5 = math.sqrt(max(d2 * d2 - RN * RN, 0.0))
    tB = (PB - T2) / L5 if L5 > 1e-6 else np.array([math.sin(th2), -math.cos(th2)])
    a2 = RN * (1.5 * math.pi - th2)
    Lp = L1 + a1 + 2 * X_R + a2 + L5
    u = (S - SA) * (Lp / (SB - SA))
    pos = np.zeros((len(S), 2)); tan = np.zeros((len(S), 2))
    b1, b2, b3, b4 = L1, L1 + a1, L1 + a1 + 2 * X_R, L1 + a1 + 2 * X_R + a2
    m = S < SA;                        pos[m] = PA + (S[m, None] - SA) * tA;          tan[m] = tA                 # хвостик А за зубом
    m = (S >= SA) & (u <= b1);         pos[m] = PA + u[m, None] * tA;                 tan[m] = tA
    m = (u > b1) & (u <= b2);          th = th1 - (u[m] - b1) / RN
    pos[m] = D + RN * np.stack([np.cos(th), np.sin(th)], 1);                          tan[m] = np.stack([np.sin(th), -np.cos(th)], 1)
    m = (u > b2) & (u <= b3);          pos[m] = np.stack([X_R - (u[m] - b2), np.full(m.sum(), Z_M - RN)], 1); tan[m] = (-1.0, 0.0)
    m = (u > b3) & (u <= b4);          th = 1.5 * math.pi - (u[m] - b3) / RN
    pos[m] = I + RN * np.stack([np.cos(th), np.sin(th)], 1);                          tan[m] = np.stack([np.sin(th), -np.cos(th)], 1)
    m = (u > b4) & (S <= SB);          pos[m] = T2 + (u[m, None] - b4) * tB;          tan[m] = tB
    m = S > SB;                        pos[m] = PB + (S[m, None] - SB) * tB;          tan[m] = tB                 # хвостик Б за зубом
    nx, nz = -tan[:, 1], tan[:, 0]
    return np.stack([pos[:, 0] + nx * zl, Y, pos[:, 1] + nz * zl], 1), Lp - (SB - SA)


me = bpy.data.meshes.new("lenta"); me.from_pydata(tape_xyz(0.0)[0].tolist(), [], faces); me.update()
lenta = bpy.data.objects.new("ЛЕНТА PETG 0.4 × 5: дырки по центру, концы — хвостики с ушком (как на печать)", me); sc.collection.objects.link(lenta)
me.materials.append(mat("лента", (0.95, 0.35, 0.1, 1)))
lenta.shape_key_add(name="Basis")
xs = [round(-TRAVEL + STEP * i, 3) for i in range(int(round(2 * TRAVEL / STEP)) + 1)]
dl = []
for xk in xs:
    co, d_ = tape_xyz(xk); dl.append(d_)
    kb = lenta.shape_key_add(name="x %+.1f" % xk); kb.data.foreach_set("co", co.ravel())
    fc = kb.driver_add("value"); dr = fc.driver; dr.type = 'SCRIPTED'
    var = dr.variables.new(); var.name = "x"; var.type = 'TRANSFORMS'
    var.targets[0].id = tel; var.targets[0].transform_type = 'LOC_X'; var.targets[0].transform_space = 'WORLD_SPACE'
    dr.expression = "max(0, 1 - abs(x - (%s)) / %s)" % (xk, STEP)
print("лента: %d вершин, %d граней; путь ленты минус её длина по всему ходу: от %+.4f до %+.4f мм" % (len(S), len(faces), min(dl), max(dl)))

for o in (zv, rl):                               # звёздочка и ролик крутятся вслед за тележкой
    fc = o.driver_add("rotation_euler", 1); dr = fc.driver; dr.type = 'SCRIPTED'
    var = dr.variables.new(); var.name = "x"; var.type = 'TRANSFORMS'
    var.targets[0].id = tel; var.targets[0].transform_type = 'LOC_X'; var.targets[0].transform_space = 'WORLD_SPACE'
    dr.expression = "x / %.6f" % RN

tel.lock_location = (False, True, True); tel.lock_rotation = (True, True, True); tel.lock_scale = (True, True, True)
c = tel.constraints.new('LIMIT_LOCATION'); c.use_min_x = c.use_max_x = True; c.min_x, c.max_x = -TRAVEL, TRAVEL; c.use_transform_limit = True

if "check" in ARGS:                              # лента против всех деталей: точки внутри ленты (±0.1 от середины) не должны попадать в чужой объём
    dg = bpy.context.evaluated_depsgraph_get(); dirs = [mathutils.Vector(d).normalized() for d in ((0.3713, 0.5477, 0.7497), (-0.6131, 0.2903, -0.7347), (0.1909, -0.8811, 0.4327))]; tot = 0
    others = [o for o in bpy.data.objects if o.type == 'MESH' and o is not lenta and not o.name.startswith("винты М2 × 6")]   # винты вкручены в ушки — не считаем
    for x in (-21.0, -19.0, -14.3, -7.1, 0.0, 7.1, 14.3, 19.0, 21.0):
        tel.location.x = x; dg.update()
        pts = np.concatenate([tape_xyz(x, ZL * 0.5)[0][::2], tape_xyz(x, ZL * 0.0)[0][1::2]])
        lo, hi = pts.min(0) - 0.01, pts.max(0) + 0.01
        for o in others:
            ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); mw = ev.matrix_world
            vs = [mw @ v.co for v in m.vertices]; tris = [tuple(t.vertices) for t in m.loop_triangles]; ev.to_mesh_clear()
            bl = np.array([min(v[i] for v in vs) for i in range(3)]); bh = np.array([max(v[i] for v in vs) for i in range(3)])
            if (bl > hi).any() or (bh < lo).any(): continue
            bvh = BVHTree.FromPolygons(vs, tris); n_in = 0; deep = 0.0
            for p in pts[((pts > bl - 0.01) & (pts < bh + 0.01)).all(1)]:
                q = mathutils.Vector(p); odd = 0
                for dv in dirs:                                  # три луча в разные стороны: «внутри», если так считают хотя бы два
                    hits = 0; org = q.copy()
                    while True:
                        loc, nor, idx, dist = bvh.ray_cast(org, dv)
                        if loc is None: break
                        hits += 1; org = loc + dv * 1e-4
                    odd += hits % 2
                if odd >= 2:
                    dd = bvh.find_nearest(q)[3]
                    if dd > 0.05: n_in += 1; deep = max(deep, dd)
            if n_in: tot += n_in; print("  x=%+5.1f лента × %s: %d точек внутри, до %.2f мм" % (x, o.name[:40], n_in, deep))
    print("ПРОВЕРКА ЛЕНТЫ (9 положений тележки, %d точек): %s" % (len(pts), "ЧИСТО" if not tot else "%d точек в чужом объёме" % tot))

FR = 200
for f in range(1, FR + 2, 5):
    tel.location.x = TRAVEL * math.sin(2 * math.pi * (f - 1) / FR); tel.keyframe_insert("location", index=0, frame=f)
sc.frame_start, sc.frame_end = 1, FR; sc.frame_set(1)

tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, -2, 15); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (48, 78, 52); cam.data.clip_start = 1; cam.data.clip_end = 3000
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1600, 1000

for scr in bpy.data.screens:                     # вид в окне: сплошной, цвета материалов, взгляд спереди-сверху на механизм
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.show_cavity = True
        sp.clip_start, sp.clip_end = 1.0, 3000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, -2, 15); r3.view_distance = 105
        r3.view_rotation = mathutils.Euler((math.radians(72), 0, math.radians(148))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_kanat_vint.blend" if VINT else "lenta_kanat_ruchnoj.blend" if RUCH else "lenta_kanat.blend")); print("saved")

if "render" in ARGS:
    fx = {0: 1, 21: 1 + FR // 4, -21: 1 + 3 * FR // 4}                      # кадры, где тележка в 0 / +21 / −21
    shots = (("0_obshij", (48, 78, 52), (0, -2, 15), 50, 0, ()),
             ("1_sboku_0", (0, 120, 17), (0, 0, 14), 62, 0, (st_p,)),
             ("2_sboku_p21", (14, 120, 18), (14, 0, 15.5), 120, 21, (st_p,)),
             ("3_sboku_m21", (-14, 120, 18), (-14, 0, 15.5), 120, -21, (st_p,)),
             ("4_sverhu_bez_doski", (0, 0.1, 140), (0, 0, 15), 110, 0, (doska, tel)),
             ("5_styk_snizu", (3, 16, 2), (0, 0, 19.5), 60, 0, (dno, st_p, st_z)),
             ("6_zvezd_p21", (44, 40, 30), (20, 0, 17), 110, 21, (doska,)),
             ("7_rolik_m21", (-44, 40, 30), (-20, 0, 17), 110, -21, (doska, st_p)),
             ("8_sverhu_p21", (14, 0.1, 140), (14, 0, 15), 150, 21, (doska, tel)),
             ("9_sverhu_m21", (-14, 0.1, 140), (-14, 0, 15), 150, -21, (doska, tel)),
             ("10_rolik_m21_szadi", (-41, -27, 29), (-22.4, -4.3, 17.5), 120, -21, (doska, ug)))
    if RUCH:
        shots = (("r_0_obshij", (42, 92, 62), (0, -1, 16), 50, 0, ()),
                 ("r_1_sverhu", (0, 150, 45), (0, 0, 16), 85, 0, ()),
                 ("r_2_zvezd_p21", (50, 62, 46), (21, 0, 17), 100, 21, ()),
                 ("r_3_rolik_m21", (-50, 62, 46), (-21, 0, 17), 100, -21, ()),
                 ("r_4_bez_doski", (20, 95, 75), (0, 0, 17), 70, 0, (doska,)),
                 ("r_5_szadi_m21", (-44, -40, 34), (-21, -3, 17.5), 110, -21, (doska,)))
    if VINT:
        shots = tuple(("v" + s[0][1:],) + tuple(s[1:]) for s in shots) + (
                 ("v_6_styk_snizu", (3, 16, 2), (0, 0, 19.5), 60, 0, (dno,)),
                 ("v_7_vinty_bez_telezhki", (16, 58, 48), (0, 0, 20.5), 120, 0, (tel, doska)),
                 ("v_8_tele_sboku", (0.1, 80, 22.5), (0, 0, 22), 150, 0, ()))
    for name, loc, tl, lens, x, hide in shots:
        for o in bpy.data.objects: o.hide_render = o in hide
        sc.frame_set(fx[x]); cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
