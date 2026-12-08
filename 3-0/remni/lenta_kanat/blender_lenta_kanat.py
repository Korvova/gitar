# Сцена «лента-канат на стенде троса»: blender -b --factory-startup -P blender_lenta_kanat.py [-- render check] → lenta_kanat.blend (+ img/*.png)
# С ключом ruchnoj (-- ruchnoj render check) — ручной стенд без винтов и мотора из ruchnoj_stend.py → lenta_kanat_ruchnoj.blend (+ img/r_*.png)
# С ключом vint (-- vint render check) — ручной стенд с узкой рейкой и винтами М2 сверху из ruchnoj_vint.py → lenta_kanat_vint.blend (+ img/v_*.png)
# С ключом polost (-- polost render check) — ручной стенд с винтами М1.4 под доской (канавки в доске) из ruchnoj_polost.py → lenta_kanat_polost.blend (+ img/k_*.png; p_*.png заняты видами «на столе» из blender_pechat_vid.py)
# С ключом polovinki (-- polovinki render check) — лента с половинками тележки на концах, без винтов, из ruchnoj_polovinki.py → lenta_kanat_polovinki.blend (+ img/h_*.png)
# С ключом shchel (-- shchel render check) — доска со щелью, рамка на одном винте в штырь ленты, звёздочка без двух зубьев, из ruchnoj_shchel.py → lenta_kanat_shchel.blend (+ img/s_*.png)
# С ключом ushki (-- ushki render check) — флажки ленты внахлёст с одного бока, у тележки одна толстая стенка с одним винтом, из ruchnoj_ushki.py → lenta_kanat_ushki.blend (+ img/u_*.png)
# Тележку можно двигать рукой (G — едет только по X, упоры ±21): лента, звёздочка и ролик идут за ней через драйверы, без скриптов.
# Лента в сцене — та же деталь, что идёт на печать (asm/lenta_razvertka.stl), намотанная на звёздочку и ролик.
import bpy, bmesh, os, sys, math, json, mathutils
import numpy as np
from mathutils.bvhtree import BVHTree

H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VINT = "vint" in ARGS; POL = "polost" in ARGS; POLV = "polovinki" in ARGS; SHCH = "shchel" in ARGS; USH = "ushki" in ARGS; RUCH = "ruchnoj" in ARGS or VINT or POL or POLV or SHCH or USH
MF = "mflazhki" in ARGS                           # стенд с мотором под ленту с флажками (motor_flazhki.py): asm/m_*.stl
PRE = "m_" if MF else "u_" if USH else "s_" if SHCH else "h_" if POLV else "p_" if POL else "v_" if VINT else ""    # детали и лента варианта: asm/s_*.stl, asm/h_*.stl, asm/p_*.stl, asm/v_*.stl
prm = json.load(open(os.path.join(H, "params_m.json" if MF else "params_u.json" if USH else "params_s.json" if SHCH else "params_h.json" if POLV else "params_p.json" if POL else "params_v.json" if VINT else "params.json")))
X_R, Z_M, T, P, RN, N_LOOP, TRAVEL, A_X = prm["X_R"], prm["Z_M"], prm["T"], prm["P"], prm["RN"], prm["N_LOOP"], prm["TRAVEL"], prm["A_X"]
A_XA, A_XB = prm.get("A_XA", A_X), prm.get("A_XB", A_X)   # где кончается жёсткая зона конца А (x = xc − A_XA) и конца Б (x = xc + A_XB); обычно симметрично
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
    dno = imp("u_osnova" if USH else "v_osnova" if VINT else "r_osnova", "ОСНОВА ручного стенда: плита, оси, блок ролика, вилки под доску с упорами", (0.85, 0.55, 0.25, 1))
    doska = imp(PRE + "doska" if PRE in ("p_", "v_", "s_", "u_") else "r_doska", "ДОСКА 57.8 × 7.3 × 2.5 — сплошная, узкая, зато толще прежней (жёсткость 143 %); сдвинута к задней стороне: спереди место под толстую стенку тележки" if USH else "ДОСКА 57.8 × 10 × 2 со сквозной щелью 3.4 мм по центру — сквозь неё проходит штырь ленты" if SHCH else "ДОСКА 57.8 × 10 × 2: сверху сплошная, снизу две канавки под головки винтов, в середине два отверстия под отвёртку" if POL else
                "ПЕРЕДНЯЯ РЕЙКА — планка в пазах торцевых блоков (задняя рейка — ребро на плите)" if VINT else "доска 57.8 × 10 × 2 — вдавливается в вилки (тележка надета заранее)", (0.25, 0.3, 0.85, 1))
    rl = axis(imp("rolik", "ролик гладкий Ø9.9 × 5 — тот же, что в настоящем стенде", (0.85, 0.85, 0.87, 1)), -X_R)
    zv = axis(imp("s_zvezdochka" if SHCH else "r_zvezdochka", "ЗВЁЗДОЧКА С РУЧКОЙ БЕЗ ДВУХ ЗУБЬЕВ (под узел ленты); риска на торце ручки — вверх, когда тележка у упора со стороны звёздочки" if SHCH else
                  "ЗВЁЗДОЧКА С РУЧКОЙ: те же 8 зубьев, крутить пальцами", (0.55, 0.8, 0.25, 1)), X_R)
    tel = imp("s_ramka" if SHCH else "h_polA" if POLV else PRE + "tel", "ТЕЛЕЖКА — двигать по X" + (": РАМКА на доске — верх с бортиками под палец, стенки, пол с окном под штырь ленты" if SHCH else
                            ": ПОЛОВИНКА А, одной деталью с концом ленты А (лента уходит к звёздочке)" if POLV else
                            ": рамка на доске, дно плоское, в нём два винта" if POL else ": середина в щели между рейками, винты сверху" if VINT else
                            ": скоба на доске (верх и две стенки, пола под доской нет); в ТОЛСТОЙ стенке один винт сверху и гнездо под колышек флажка" if USH else " (та же, что в настоящем стенде)"), (1.0, 0.62, 0.1, 1) if POLV else (0.1, 0.62, 0.2, 1))
    if USH:
        ua = imp("u_ushkoA", "ФЛАЖОК конца А (нижний, тонкий как лента): сидит вплотную на кромке ленты, на самом её конце; на печати — одной деталью с лентой", (0.95, 0.35, 0.1, 1), tel)
        ub = imp("u_ushkoB", "ФЛАЖОК конца Б (верхний, лежит на конце А) с КОЛЫШКОМ: колышек входит в гнездо тележки, в нём резьба под винт; на печати — одной деталью с лентой", (0.75, 0.22, 0.3, 1), tel)
        vin = imp("u_vinty", "винт М2 × 6 потай: один, сверху сквозь толстую стенку тележки в колышек и оба флажка", (0.8, 0.8, 0.82, 1), tel)
    if SHCH:
        bob = imp("s_shtyr", "ШТЫРЬ конца А ленты (на печати — одной деталью с лентой): сквозь пол рамки и щель доски до верха рамки; в него вкручен винт, на него надета петля конца Б", (0.95, 0.35, 0.1, 1), tel)
        vin = imp("s_vint", "винт М2 × 6 потай: сверху сквозь верх рамки в штырь ленты", (0.8, 0.8, 0.82, 1), tel)
    polb = imp("h_polB", "ПОЛОВИНКА Б, одной деталью с концом ленты Б (лента уходит к ролику); лента прижимает половинки друг к другу", (0.7, 0.2, 0.16, 1), tel) if POLV else None
    nak = imp("h_nakladka", "НАКЛАДКА-ЗАКРЕПИТЕЛЬ: надевается сверху на бортики обеих половинок и держит их вместе; по торцам — бортики под палец", (0.2, 0.5, 0.75, 1), tel) if POLV else None
    if VINT: vin = imp("v_vinty", "винты М2 × 6 потай: сверху сквозь тележку, вкручены в ушки ленты", (0.8, 0.8, 0.82, 1), tel)
    if POL: vin = imp("p_vinty", "винты М1.4 × 2.5: сквозь дно рамки в бобышки ленты, головки — в канавках доски", (0.8, 0.8, 0.82, 1), tel)
dno = dno if RUCH else imp("osnova", "дно", (0.6, 0.62, 0.66, 1))
if RUCH: imp = lambda *a, **kw: None; axis = lambda o, x: o          # остальные детали настоящего стенда в ручной не грузим
ug = imp("m_ugolki", "УГОЛКИ-СТОЙКИ под узкую доску (НОВЫЕ): перемычка над окном звёздочки держит доску, передняя колонка низкая — упор хода тележки", (0.85, 0.55, 0.25, 1)) if MF else imp("ugolki", "уголки-стойки под доску", (0.85, 0.55, 0.25, 1))
imp("vinty_ug", "винты уголков", (0.8, 0.8, 0.82, 1))
imp("salazki", "салазки мотора", (0.55, 0.45, 0.75, 1))
imp("motor", "мотор GB1806", (0.12, 0.12, 0.14, 1))
doska = doska if RUCH else imp("m_rejka", "ДОСКА 52 × 7.3 × 2.5 (НОВАЯ): узкая, зато толще — жёсткость 143 %; сдвинута назад, спереди место под толстую стенку тележки", (0.25, 0.3, 0.85, 1)) if MF else imp("rejka", "доска 52 × 10 × 2 (по ней ездит тележка)", (0.25, 0.3, 0.85, 1))
st_z = imp("stolbik", "столбик ролика с трубкой — верхний дальний угол срезан под косынку ленты (НОВЫЙ)", (0.85, 0.55, 0.25, 1))
st_p = imp("m_stolbik_p", "передний столбик ролика — верхний дальний угол срезан под косынку ленты (НОВЫЙ)", (0.85, 0.55, 0.25, 1)) if MF else imp("stolbik_p", "передний столбик ролика", (0.85, 0.55, 0.25, 1))
imp("vinty_st", "винты столбиков", (0.8, 0.8, 0.82, 1))
rl = rl if RUCH else axis(imp("rolik", "ролик гладкий Ø9.9 × 5, без юбок (НОВЫЙ)", (0.85, 0.85, 0.87, 1)), -X_R)
zv = zv if RUCH else axis(imp("platforma", "платформа со штыком 4.6 и плечом под венец (НОВАЯ)", (0.95, 0.8, 0.2, 1)), X_R)
imp("venec", "ЗУБЧАТЫЙ ВЕНЕЦ: 8 зубьев, надет на квадратный штык (НОВЫЙ)", (0.55, 0.8, 0.25, 1), zv)
imp("vint_venca", "потайной М2 × 6 в торец штыка — держит венец", (0.8, 0.8, 0.82, 1), zv)
imp("perehodnik", "переходник Ø22", (0.3, 0.55, 0.95, 1), zv)
imp("vinty_m2", "винты М2", (0.8, 0.8, 0.82, 1), zv)
tel = tel if RUCH else imp("m_tel", "ТЕЛЕЖКА — двигать по X: скоба на доске, в ТОЛСТОЙ стенке один винт сверху и гнездо под колышек флажка; низ стенок короче — упоры хода", (0.1, 0.62, 0.2, 1)) if MF else imp("tel", "ТЕЛЕЖКА — двигать по X (два зуба держат концы ленты, НОВАЯ)", (0.1, 0.62, 0.2, 1))
if MF:
    ua = imp("m_ushkoA", "ФЛАЖОК конца А (нижний, тонкий как лента): сидит вплотную на кромке ленты, на самом её конце; на печати — одной деталью с лентой", (0.95, 0.35, 0.1, 1), tel)
    ub = imp("m_ushkoB", "ФЛАЖОК конца Б (верхний, лежит на конце А) с КОЛЫШКОМ: колышек входит в гнездо тележки, в нём резьба под винт; на печати — одной деталью с лентой", (0.75, 0.22, 0.3, 1), tel)
    vin = imp("m_vint", "винт М2 × 6 потай: один, сверху сквозь толстую стенку тележки в колышек и оба флажка", (0.8, 0.8, 0.82, 1), tel)

# ---------- лента: печатная развёртка (x = s вдоль, y поперёк, z = 0…T) → режем поперёк через DS и наматываем ----------
DS = P / 16
bpy.ops.wm.stl_import(filepath=os.path.join(A, PRE + "lenta_razvertka.stl")); src = bpy.context.selected_objects[0]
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
SA, SB = -A_XA, L0 + A_XB                        # линии зубьев тележки на ленте: конец А на зубе x − A_XA, конец Б на зубе x + A_XB


def tape_xyz(xc, zl=None):
    """положения вершин ленты при тележке в xc: конец А — ушком на зубе +y (x = xc − A_X), вокруг звёздочки (+X_R), низом, вокруг ролика (−X_R), конец Б — ушком на зубе −y (x = xc + A_X)"""
    zl = ZL if zl is None else zl
    zi = Z_M + RN
    PA, PB = np.array([xc - A_XA, zi]), np.array([xc + A_XB, zi]); D, I = np.array([X_R, Z_M]), np.array([-X_R, Z_M])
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
lenta = bpy.data.objects.new("ЛЕНТА PETG 0.4 × 5: сплошная, дырки под зубья по всей длине; концы внахлёст на 3 мм, флажки на концах сбоку, один на другом, у каждого косынка" if USH or MF else
                             "ЛЕНТА PETG 0.4 × 5: дырки по центру; конец А — хвостик со штырём под винт, конец Б — петля, надетая на штырь" if SHCH else
                             "ЛЕНТА PETG 0.4 × 5: дырки по центру; каждый конец напечатан одной деталью со своей половинкой тележки" if POLV else
                             "ЛЕНТА PETG 0.4 × 5: дырки по центру, концы — хвостики с ушком (как на печать)", me); sc.collection.objects.link(lenta)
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
    others = [o for o in bpy.data.objects if o.type == 'MESH' and o is not lenta and not o.name.startswith(("винты М2 × 6", "винт М2 × 6", "винты М1.4"))]   # винты вкручены в ушки — не считаем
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_kanat_motor_flazhki.blend" if MF else "lenta_kanat_ushki.blend" if USH else "lenta_kanat_shchel.blend" if SHCH else "lenta_kanat_polovinki.blend" if POLV else "lenta_kanat_polost.blend" if POL else "lenta_kanat_vint.blend" if VINT else "lenta_kanat_ruchnoj.blend" if RUCH else "lenta_kanat.blend")); print("saved")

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
    if MF:
        shots = tuple(("m_" + s[0],) + tuple(s[1:]) for s in shots) + (
                 ("m_11_styk_snizu", (3, 16, 2), (0, 2, 19.5), 50, 0, (dno, st_p, st_z)),
                 ("m_12_flazhki_bez_telezhki", (14, 50, 46), (0, 2.5, 20), 105, 0, (tel, doska)),
                 ("m_13_rolik_m21_flazhki", (-40, 44, 30), (-21.5, 3, 18), 110, -21, (tel, doska)),
                 ("m_14_zvezd_p21_flazhki", (40, 44, 30), (21.5, 3, 18), 110, 21, (tel, doska)),
                 ("m_15_ugolok_zvezd_p21", (60, 26, 34), (24.5, 0, 20), 120, 21, ()))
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
    if POL:
        shots = tuple(("k" + s[0][1:],) + tuple(s[1:]) for s in shots) + (
                 ("k_6_styk_snizu", (3, 16, 2), (0, 0, 19.5), 60, 0, (dno,)),
                 ("k_7_vinty_bez_telezhki", (16, 58, 48), (0, 0, 20.5), 120, 0, (tel, doska)),
                 ("k_8_kanavki_snizu", (10, 34, -22), (0, 0, 22), 62, 0, (dno, tel, lenta, zv, rl)),
                 ("k_9_sverhu_p21", (0, 0.1, 140), (0, 0, 20), 62, 21, ()),
                 ("k_10_tele_bez_doski", (20, 46, 44), (0, 0, 21.5), 120, 0, (doska,)))
    if USH:
        shots = tuple(("u" + s[0][1:],) + tuple(s[1:]) for s in shots) + (
                 ("u_6_styk_snizu", (3, 16, 2), (0, 2, 19.5), 50, 0, (dno,)),
                 ("u_7_ushki_bez_telezhki", (14, 50, 46), (0, 2.5, 20), 105, 0, (tel, doska)),
                 ("u_8_sverhu_p21", (0, 0.1, 140), (0, 0, 20), 62, 21, ()),
                 ("u_9_rolik_m21_ushki", (-34, 34, 30), (-20, 2, 18.5), 100, -21, (tel, doska)),
                 ("u_10_tele_bez_doski", (16, 46, 30), (0, 1, 22), 90, 0, (doska,)))
    if SHCH:
        shots = tuple(("s" + s[0][1:],) + tuple(s[1:]) for s in shots) + (
                 ("s_6_styk_snizu", (3, 16, 2), (0, 0, 19.5), 60, 0, (dno,)),
                 ("s_7_bez_ramki", (18, 50, 56), (0, 0, 22), 105, 0, (tel,)),
                 ("s_8_uzel_bez_doski", (17, 42, 40), (0, 0, 21.5), 100, 0, (doska, tel)),
                 ("s_9_sverhu_p21", (0, 0.1, 140), (0, 0, 20), 62, 21, ()),
                 ("s_10_zvezd_p21_uzel", (34, 30, 30), (20, 0, 19.5), 100, 21, (doska, tel)),
                 ("s_12_ramka_bez_doski", (16, 44, 30), (0, 0, 22), 95, 0, (doska,)))
    if POLV:
        shots = tuple(("h" + s[0][1:],) + tuple(s[1:]) for s in shots) + (
                 ("h_6_styk_snizu", (3, 16, 2), (0, 0, 19.5), 60, 0, (dno,)),
                 ("h_7_bez_doski", (20, 46, 44), (0, 0, 21.5), 110, 0, (doska,)),
                 ("h_8_polovinka_A", (17, 42, 40), (0, 0, 21), 110, 0, (doska, polb, nak)),
                 ("h_10_bortiki", (18, 52, 62), (0, 0, 24.5), 105, 0, (nak,)),
                 ("h_9_sverhu_p21", (0, 0.1, 140), (0, 0, 20), 62, 21, ()))
    for name, loc, tl, lens, x, hide in shots:
        for o in bpy.data.objects: o.hide_render = o in hide
        sc.frame_set(fx[x]); cam.location = loc; tg.location = tl; cam.data.lens = lens
        sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
    if SHCH:                                     # тележка в разборе: площадка и башмак приподняты (в сцену не сохраняется)
        for o in bpy.data.objects: o.hide_render = False
        sc.frame_set(fx[0]); vin.location.z += 7                                   # винт поднят над рамкой (рамка и штырь — на месте)
        cam.location = (22, 60, 66); tg.location = (0, 0, 26); cam.data.lens = 80
        sc.render.filepath = os.path.join(IMG, "s_11_razbor.png"); bpy.ops.render.render(write_still=True)
        vin.location.z -= 7
    if POLV:                                     # накладка, приподнятая над половинками (в сцену не сохраняется)
        for o in bpy.data.objects: o.hide_render = False
        sc.frame_set(fx[0]); nak.location.z += 3.5; cam.location = (18, 52, 64); tg.location = (0, 0, 26); cam.data.lens = 95
        sc.render.filepath = os.path.join(IMG, "h_13_nakladka_nad.png"); bpy.ops.render.render(write_still=True); nak.location.z -= 3.5
    if POLV:                                     # как это лежит на столе принтера: деталь на печать целиком и её конец (в сцену не сохраняется)
        bpy.ops.wm.stl_import(filepath=os.path.join(H, "stl", "hl_lenta_0.stl")); pr = bpy.context.selected_objects[0]; pr.location = (0, 0, 100)
        pr.data.materials.append(mat("на печать", (0.95, 0.45, 0.1, 1)))
        bpy.ops.wm.stl_import(filepath=os.path.join(H, "stl", "hl_nakladka.stl")); pn = bpy.context.selected_objects[0]; pn.location = (-40, 18, 100)
        pn.data.materials.append(mat("на печать: накладка", (0.2, 0.5, 0.75, 1)))
        for o in bpy.data.objects: o.hide_render = o not in (pr, pn)
        for name, loc, tl, lens in (("h_11_pechat", (20, 105, 190), (0, 0, 100), 30), ("h_12_pechat_konec", (-36, 26, 121), (-57, 0, 103), 85)):
            cam.location = loc; tg.location = tl; cam.data.lens = lens
            sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
