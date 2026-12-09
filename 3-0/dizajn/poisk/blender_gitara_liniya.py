# -*- coding: utf-8 -*-
# ДИЗАЙН «ЛИНИЯ» (09.12.2026) — корпус на «натянутых» кривых с острыми кончиками. Просьба владельца: «за основу сделать именно изгибы, как изгиб фар у Теслы».
# Приём взят общий (длинная упругая дуга, сходящаяся в острый кончик; чёткая линия-складка вдоль кромки), форма своя.
#   • силуэт «shchit» — симметричный: упругие плечи и острый хвост;   • силуэт «fara» — несимметричный: с одной стороны острый рог.
#   • на верхней плоскости два «глаза» — поля отверстий динамиков в форме вытянутого листа с острым внутренним кончиком и световой «бровью».
# Устройство по решениям владельца: верх корпуса — одна плоскость, толкатель уходит внутрь; гриф сплошной; моторы сверху, лежат вдоль грифа;
# снизу выемка под руку; электроника в толкателе; струны правой руки в корпусе; головка — наклонный дисплей.
# Запуск: blender -b --factory-startup -P blender_gitara_liniya.py -- [render] [shchit|fara] [temnyj]  →  gitara_liniya_<силуэт>[_temnyj].blend (+ img/l_*.png)
import bpy, bmesh, os, sys, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
WG, WP, T_GR, MENZURA = 24.0, 26.0, 3.0, 650.0
ZB1, ZBM, ZB0 = 31.0, 11.0, -17.0                    # корпус: верхняя плоскость, складка по кромке, низ
Y_HR, L_TOLK, Y_START, HOD = 468.0, 360.0, 15.0, 320.0
SIL = next((k for k in ("klin2", "klin", "fara", "mashina") if k in ARGS), "shchit"); TEMN = "temnyj" in ARGS
_M = {}


def mat(k, base, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    if k not in _M:
        m = bpy.data.materials.new(k)
        try: m.use_nodes = True
        except Exception: pass
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.04
        if emit: b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
        m.diffuse_color = (*base, 1); m.roughness = rough; m.metallic = metal; _M[k] = m
    return _M[k]


if TEMN:
    KORPUS = lambda: mat("корпус: тёмный металлик", (0.030, 0.032, 0.038), 0.30, 0.7, 0.6)
    DET = lambda: mat("гриф и толкатель: графит", (0.055, 0.056, 0.060), 0.42, 0.6)
    KLAV = lambda: mat("тележки: белая керамика", (0.90, 0.90, 0.88), 0.22)
    SVET = lambda: mat("свет", (0.80, 0.90, 1.0), 0.4, 0.0, 0.0, 9.0)
else:
    KORPUS = lambda: mat("корпус: белый перламутр", (0.90, 0.90, 0.89), 0.20, 0.0, 1.0)
    DET = lambda: mat("гриф и толкатель: чёрный сатин", (0.028, 0.028, 0.030), 0.40, 0.3)
    KLAV = lambda: mat("тележки: чёрное стекло", (0.010, 0.010, 0.012), 0.10, 0.0, 1.0)
    SVET = lambda: mat("свет", (0.85, 0.93, 1.0), 0.4, 0.0, 0.0, 9.0)
STEKLO = lambda: mat("чёрное стекло", (0.004, 0.005, 0.008), 0.04, 0.0, 1.0)
STAL = lambda: mat("сталь (лады, струны, регулятор)", (0.72, 0.72, 0.74), 0.24, 1.0)
SHCHEL = lambda: mat("отверстия", (0.004, 0.004, 0.004), 0.95)
POL = lambda: mat("студия", (0.20, 0.205, 0.22) if TEMN else (0.52, 0.53, 0.55), 0.6)


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent, ang=25.0):
    """сетка: гладкие поверхности, а рёбра круче ang — чёткие складки"""
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002); bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = len(f.verts) <= 8                          # большие плоские грани — без сглаживания: иначе на лаке видна ложная складка
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(ang)
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o


def vnutr(pts, d):
    """контур, сдвинутый внутрь на d (наружу — отрицательное d); острые углы остаются острыми"""
    n = len(pts); S = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1.0 if S > 0 else -1.0; out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1e-9; return (-dy / L * sg, dx / L * sg)
        n1, n2 = nrm(a, b), nrm(b, c); k = d / max(0.35, 1.0 + n1[0] * n2[0] + n1[1] * n2[1]); out.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return out


def vnutr_ok(pts, d):
    """сдвиг внутрь, который не «выворачивается» у острых кончиков: точки, подошедшие к контуру ближе d, стягиваются в одну — получается чистое ребро до самого кончика"""
    q = vnutr(pts, d); n = len(pts)
    def r(p, a, b):
        ax, ay = b[0] - a[0], b[1] - a[1]; L2 = ax * ax + ay * ay or 1e-12; t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L2)); return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)
    ok = [min(r(q[i], pts[j], pts[(j + 1) % n]) for j in range(n)) >= abs(d) * 0.985 for i in range(n)]
    if all(ok) or not any(ok): return q
    s0 = ok.index(True); out = list(q); k = 0
    while k < n:
        if ok[(s0 + k) % n]: k += 1; continue
        j = k
        while not ok[(s0 + j) % n]: j += 1
        a, b = q[(s0 + k - 1) % n], q[(s0 + j) % n]; c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for t in range(k, j): out[(s0 + t) % n] = c
        k = j
    return out


def gran(name, pts, zb, zm, zt, d_top, d_bot, m, parent):
    """тело со складкой: контур pts на высоте zm, кверху сужается на d_top (до zt), книзу — на d_bot (до zb)"""
    n = len(pts); top = vnutr_ok(pts, d_top) if d_top else pts; bot = vnutr_ok(pts, d_bot) if d_bot else pts; v = [(x, y, zt) for x, y in top]; f = [tuple(range(n))]
    if zb + 1e-6 < zm < zt - 1e-6:
        v += [(x, y, zm) for x, y in pts] + [(x, y, zb) for x, y in bot]
        f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(3 * n - 1, 2 * n - 1, -1))]
    else:
        v += [(x, y, zb) for x, y in bot]; f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(2 * n - 1, n - 1, -1))]
    return mesh_obj(name, v, f, m, parent)


def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, x1, y0, y1, r, n=8):
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts


def box(name, x0, x1, y0, y1, z0, z1, m, parent): return gran(name, rect(x0, x1, y0, y1), z0, z0, z1, 0.0, 0.0, m, parent)


def krug(cx, cy, r, n=48): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bez(p0, c1, c2, p3, n=36):
    """упругая дуга (кубическая кривая) без последней точки"""
    return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * p3[0],
             (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * p3[1]) for t in (i / n for i in range(n))]


def ploskie(name, polys, z, m, parent):
    v, f = [], []
    for pg in polys:
        k = len(v); v += [(x, y, z) for x, y in pg]; f.append(tuple(range(k, k + len(pg))))
    return mesh_obj(name, v, f, m, parent)


def vnutri(p, pg):
    x, y = p; c = False; n = len(pg)
    for i in range(n):
        (x1, y1), (x2, y2) = pg[i], pg[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


zer = lambda pts: [(-x, y) for x, y in pts][::-1]
root = emp("ГИТАРА «Линия», силуэт %s" % SIL, None, (0, 0, 0), 30.0)
# ---- силуэт корпуса: длинные упругие дуги, сходящиеся в острые кончики
D_TOP, D_BOT = 17.0, 11.0
if SIL == "klin2":                                   # «Клин» — по характеру линий с картинки владельца («именно кривые корпуса»), форма своя: узко у грифа, упругие бока расходятся к хвосту,
    D_TOP, D_BOT = 13.0, 9.0                         # углы хвоста срезаны, хвост тупой; с одной стороны рог
    lin = lambda a, b, n: [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    pr = (bez((32, Y_HR + 2), (60, 486), (96, 528), (124, 548), 14) + bez((124, 548), (96, 620), (118, 740), (160, 846), 30) + lin((160, 846), (118, 904), 8)
          + bez((118, 904), (60, 910), (-60, 910), (-118, 904), 16) + lin((-118, 904), (-160, 846), 8))
    lv = bez((-160, 846), (-120, 740), (-92, 620), (-78, 540), 30) + bez((-78, 540), (-72, 500), (-56, 476), (-32, Y_HR + 2), 12)
    KONT = pr + lv + [(-32, Y_HR + 2)]
elif SIL == "klin":                                  # «Фара» + низ от «Машины» (обводка владельца): рог с одной стороны, упругие бока, тупой закруглённый низ без острого хвоста
    pr = (bez((32, Y_HR + 2), (72, 498), (128, 556), (180, 574)) + bez((180, 574), (196, 680), (176, 800), (128, 872), 30) + bez((128, 872), (112, 896), (80, 908), (40, 910), 14)
          + bez((40, 910), (14, 911), (-14, 911), (-40, 910), 8) + bez((-40, 910), (-80, 908), (-112, 896), (-128, 872), 14))
    lv = bez((-128, 872), (-170, 806), (-190, 730), (-190, 650), 28) + bez((-190, 650), (-190, 544), (-124, 468), (-32, Y_HR + 2), 30)
    KONT = pr + lv + [(-32, Y_HR + 2)]
elif SIL == "mashina":                               # «машина сверху» (картинка владельца): вытянутый клин, гриф выходит из заднего торца, нос — на хвосте гитары
    D_TOP, D_BOT = 12.0, 8.0
    pr = (bez((30, Y_HR + 2), (50, 470), (72, 472), (86, 479), 10) + bez((86, 479), (100, 502), (112, 546), (112, 592), 24) + bez((112, 592), (112, 662), (110, 742), (103, 802), 30)
          + bez((103, 802), (99, 846), (91, 876), (76, 893), 18) + bez((76, 893), (52, 908), (24, 916), (0, 917), 16))
    KONT = pr + [(0.0, 917.0)] + [(-x, y) for x, y in pr[::-1]]
elif SIL == "fara":                                  # несимметричный: справа острый рог, слева длинное плечо; хвост острый, чуть в стороне от оси
    HV = (12.0, 916.0)
    pr = bez((32, Y_HR + 2), (72, 498), (128, 556), (180, 574)) + bez((180, 574), (206, 690), (92, 880), HV)
    lv = bez(HV, (-62, 876), (-190, 770), (-190, 650)) + bez((-190, 650), (-190, 544), (-124, 468), (-32, Y_HR + 2))
    KONT = pr + lv + [(-32, Y_HR + 2)]
else:                                                # симметричный «щит»: упругие плечи, острый хвост на оси
    HV = (0.0, 916.0)
    pr = bez((32, Y_HR + 2), (122, 468), (188, 544), (188, 648)) + bez((188, 648), (188, 768), (66, 874), HV)
    KONT = pr + [HV] + zer(pr)[:-0 or None]
    KONT = pr + [HV] + [(-x, y) for x, y in pr[::-1]]
gran("корпус: одна верхняя плоскость, по кромке — чёткая складка", KONT, ZB0, ZBM, ZB1, D_TOP, D_BOT, KORPUS(), root)
Z = ZB1 + 0.03
# ---- струны правой руки по центру (вики «Т. Струны»)
if SIL == "mashina":                                 # тёмное «стекло кабины»: в нём стоят струны
    kb = bez((38, 545), (60, 582), (62, 664), (48, 734), 24) + bez((48, 734), (42, 772), (20, 790), (0, 791), 14)
    ploskie("«стекло кабины»: чёрное стекло, в нём струны", [kb + [(0.0, 791.0)] + [(-x, y) for x, y in kb[::-1]]], Z, STEKLO(), root)
else:
    ploskie("окно под струнами: чёрное стекло", [rrect(-35, 35, 547, 673, 6)], Z, STEKLO(), root)
for y0, y1 in ((536.0, 551.0), (669.0, 684.0)): gran("опора струн: внутри пружины и датчики", rrect(-35.0, 35.0, y0, y1, 4), ZB1 - 0.5, ZB1 - 0.5, ZB1 + 12.5, 3.0, 0.0, DET(), root)
for i in range(6): box("струна %d правой руки: щипать" % (6 - i), -30.0 + 12.0 * i - 1.0, -30.0 + 12.0 * i + 1.0, 550, 670, ZB1 + 3.0, ZB1 + 11.5, STAL(), root)
if SIL == "mashina":
    # фары на носу: тёмное стекло в форме листа с острым кончиком к оси и линия света по верхней кромке; сзади — две красные полоски; на «капоте» складки и регулятор
    fv = bez((16, 897), (34, 886), (52, 876), (66, 868), 16); fn = bez((66, 868), (62, 888), (40, 902), (16, 897), 16); FARA = fv + fn
    for sgn in (1, -1):
        g = FARA if sgn > 0 else [(-x, y) for x, y in FARA]
        ploskie("фара: тёмное стекло", [g], Z, STEKLO(), root); a, b = vnutr(g, -1.0), vnutr(g, -2.3)
        ploskie("фара: линия света", [[a[i], a[i + 1], b[i + 1], b[i]] for i in range(0, 16)], Z, SVET(), root)
        ploskie("задний фонарь", [rect(*sorted((sgn * 42.0, sgn * 76.0)), 490.5, 493.0)], Z, mat("свет красный", (1.0, 0.06, 0.03), 0.4, 0.0, 0.0, 9.0), root)
        ploskie("складка капота", [[(sgn * 47.0, 736.0), (sgn * 48.2, 736.0), (sgn * 66.0, 866.0), (sgn * 64.8, 866.0)]], Z, SHCHEL(), root)
        ploskie("динамик: косые прорези", [[(sgn * (46.0 + 8.0 * i), 502.0), (sgn * (49.0 + 8.0 * i), 502.0), (sgn * (55.0 + 8.0 * i), 532.0), (sgn * (52.0 + 8.0 * i), 532.0)] for i in range(5)], Z, SHCHEL(), root)
    LIST = None
elif SIL == "klin2":
    # вставка по оси другого тона — продолжение грифа до хвоста, заподлицо с корпусом; в ней струны. На крыльях по одной тонкой линии-складке вдоль бока. Рисунков-фар нет.
    vs = bez((37, 486), (39, 600), (45, 780), (52, 890), 20) + [(52.0, 890.0)]
    VST = mat("вставка по оси: бронза", (0.55, 0.36, 0.20), 0.32, 1.0) if TEMN else mat("вставка по оси: тёмный титан", (0.10, 0.10, 0.115), 0.34, 1.0)
    ploskie("вставка по оси: продолжение грифа до хвоста, заподлицо", [vs + [(-x, y) for x, y in vs[::-1]]], ZB1 + 0.015, VST, root)
    kk = vnutr_ok(KONT, 34.0); kk2 = vnutr_ok(KONT, 35.0)
    for i0, i1 in ((18, 36), (len(KONT) - 40, len(KONT) - 16)):
        ploskie("линия-складка вдоль бока", [[kk[i], kk[i + 1], kk2[i + 1], kk2[i]] for i in range(i0, i1)], Z, SHCHEL(), root)
    ploskie("динамик: полоска отверстий у хвоста", [krug(-128.0 + 5.5 * i + 2.75 * (j % 2), 852.0 + 4.6 * j, 1.05, 10) for i in range(11) for j in range(3)], Z, SHCHEL(), root)
    LIST = None
elif SIL == "klin":
    # владелец: «я про геометрию деки, не надо фары рисовать на ней» — на корпусе только струны, регулятор и узкая полоска отверстий динамика вдоль нижней кромки
    ploskie("динамик: полоска отверстий вдоль нижней кромки", [krug(-66.0 + 5.5 * i + 2.75 * (j % 2), 872.0 + 4.6 * j, 1.05, 10) for i in range(25) for j in range(3)], Z, SHCHEL(), root)
    LIST = None
else:
    # ---- два «лезвия» вдоль струн: поля отверстий динамиков в форме вытянутого листа с острым кончиком к грифу + линия света по наружной кромке
    T_, O_ = (58.0, 546.0), (112.0, 770.0)
    nar = bez(T_, (118, 596), (150, 700), O_, 34); vn = bez(O_, (92, 742), (66, 660), T_, 34); LIST = nar + vn
for sgn, storona in (((1, "правое"), (-1, "левое")) if LIST else ()):
    g = LIST if sgn > 0 else [(-x, y) for x, y in LIST]; gi = vnutr(g, 3.4); cen = []
    for i in range(0, 30):
        for j in range(0, 60):
            p = ((45.0 + (i + 0.5 * (j % 2)) * 5.0) * sgn, 540.0 + j * 4.33)
            if vnutri(p, gi): cen.append(p)
    ploskie("«лезвие» %s: отверстия динамика" % storona, [krug(x, y, 1.05, 10) for x, y in cen], Z, SHCHEL(), root)
    a, b = vnutr(g, -2.6), vnutr(g, -4.2); ia = list(range(0, 35))                       # первые 35 точек контура — наружная кромка (у зеркального листа тоже)
    ploskie("линия света вдоль %s «лезвия»" % ("правого" if sgn > 0 else "левого"), [[a[i % len(g)], a[(i + 1) % len(g)], b[(i + 1) % len(g)], b[i % len(g)]] for i in ia[:-1]], Z, SVET(), root)
RX, RY = {"mashina": (0.0, 838.0), "klin": (104.0, 792.0), "klin2": (108.0, 826.0)}.get(SIL, (84.0, 818.0))   # у «машины» регулятор по оси, на «капоте»; у остальных — сбоку (по оси он с двумя «лезвиями» складывался в рожицу)
gran("регулятор: один на всё", krug(RX, RY, 14.5, 64), ZB1 - 0.5, ZB1 + 7.0, ZB1 + 10.0, 2.2, 0.0, STAL(), root)
kr = krug(RX, RY, 17.0, 64); kr2 = krug(RX, RY, 18.2, 64)
ploskie("кольцо света у регулятора", [[kr[i], kr[(i + 1) % 64], kr2[(i + 1) % 64], kr2[i]] for i in range(64)], Z, SVET(), root)
# ---- гриф: сплошная плита, лады и струны нарисованы
box("гриф: сплошная плита 48 × 3", -WG, WG, 0, Y_HR + 14, -T_GR, 0.0, DET(), root)
for i in range(1, 19):
    y = MENZURA * (1 - 2 ** (-i / 12.0)); box("лад %d" % i, -WG, WG, y - 0.4, y + 0.4, 0.0, 0.2, STAL(), root)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на грифе)" % (6 - i), x - 0.18, x + 0.18, 2, Y_HR, 0.0, 0.1, STAL(), root)
for lad in (3, 5, 7, 9, 12, 15, 17):
    y = MENZURA * (1 - 2 ** (-(lad - 0.5) / 12.0)); ploskie("метка лада %d" % lad, [krug(dx, y, 2.2, 20) for dx in ((-3.4, 3.4) if lad == 12 else (0.0,))], 0.12, SVET(), root)
box("порожек", -WG, WG, -1.5, 1.5, 0.0, 2.0, STAL(), root)
# ---- головка — наклонный дисплей
gol = emp("ГОЛОВКА-ДИСПЛЕЙ — наклоняется (вращать по оси X)", root, (0, 0, 0), 25.0); gol.rotation_euler = (math.radians(-26), 0, 0)
GOL = rrect(-34, 34, -140, -5, 15)
gran("головка: корпус дисплея", GOL, -8.0, -4.0, 0.0, 2.5, 3.0, KORPUS(), gol)
ploskie("дисплей: чёрное стекло", [vnutr(GOL, 5.0)], 0.03, STEKLO(), gol)
ploskie("дисплей: струны", [rect(-17.5 + 7.0 * i - 0.25, -17.5 + 7.0 * i + 0.25, -124, -52) for i in range(6)], 0.08, SVET(), gol)
ploskie("дисплей: ноты", [krug(-17.5 + 7.0 * i, y, 2.3, 20) for i, y in ((0, -114.0), (2, -100.0), (1, -88.0), (4, -76.0), (3, -64.0))], 0.1, SVET(), gol)
ploskie("дисплей: заголовок", [rect(-22, 4, -40, -37)], 0.08, SVET(), gol)
box("шарнир головки", -20, 20, -3.0, 3.0, -7.5, -0.6, STAL(), root)
# ---- поезд: моторы сверху, лежат вдоль грифа; электроника в толкателе; снизу — выемка под руку
pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
for name, y0, y1 in (("крышка моторов у порожка: два мотора лежат вдоль грифа", -1.0, 38.0), ("крышка моторов у деки", 89.0, 128.0)):
    gran(name, rrect(-33.0, 33.0, y0, y1, 9), 0.0, 17.0, 27.0, 5.5, 2.0, KORPUS(), pl)
box("площадка под пальцы: на 3 мм ниже крышек", -WP, WP, 34.0, 93.0, 0.0, 24.0, KORPUS(), pl)
for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), 3, 124, -T_GR - 1.2, 0.5, KORPUS(), pl)
for i, (x, y) in enumerate(((-15.0, 44.0), (8.0, 57.0), (-4.0, 70.0), (18.0, 83.0))):
    box("щель под тележку %d" % (i + 1), -21.5, 21.5, y - 1.3, y + 1.3, 23.7, 24.05, SHCHEL(), pl)
    gran("ТЕЛЕЖКА %d под палец" % (i + 1), rrect(x - 4.25, x + 4.25, y - 6.0, y + 6.0, 2.2, 4), 24.25, 24.25, 26.4, 0.9, 0.0, KLAV(), pl)
gran("накладка снизу под грифом: выемка под руку между двумя выступами", rrect(-WP, WP, 0.0, 127.0, 6), -T_GR - 3.2, -T_GR - 0.3, -T_GR - 0.3, 0.0, 1.0, KORPUS(), pl)
for name, y0, y1 in (("выступ снизу у порожка: край выемки под руку", 0.0, 24.0), ("выступ снизу у деки: край выемки под руку", 103.0, 127.0)):
    gran(name, rrect(-WP, WP, y0, y1, 8), -T_GR - 14.0, -T_GR - 3.0, -T_GR - 3.0, 0.0, 6.0, KORPUS(), pl)
gran("ТОЛКАТЕЛЬ: уходит в корпус, его двигает мотор в корпусе; внутри — платы", rect(-WP, WP, 124.0, 128.0 + L_TOLK), 1.0, 22.0, 27.0, 2.6, 0.0, DET(), pl)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на толкателе)" % (6 - i), x - 0.18, x + 0.18, 132, 128.0 + L_TOLK - 4, 26.95, 27.1, STAL(), pl)
for fr in range(1, FR + 2, 6):
    pl.location.y = Y_START + HOD * 0.5 * (1 - math.cos(2 * math.pi * (fr - 1) / FR)); pl.keyframe_insert("location", index=1, frame=fr)
pl.lock_location = (True, False, True); pl.lock_rotation = (True, True, True); sc.frame_set(1)
# ---- студия, свет
podium = box("студия: пол", -4000, 4000, -3000, 4000, ZB0 - 2.6, ZB0 - 0.6, POL(), None)
w = bpy.data.worlds.new("мир"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; bg = nt.nodes.get("Background"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx_.inputs[0]); nt.links.new(sx_.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[0].color = (0.06, 0.062, 0.07, 1) if TEMN else (0.16, 0.165, 0.18, 1)
cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.85, 0.87, 0.92, 1) if TEMN else (0.95, 0.96, 1.0, 1)
bg.inputs["Strength"].default_value = 1.0
for name, rot, st, ang, col in (("ключевой свет", (50, 0, -38), 3.4 if TEMN else 2.6, 14, (1.0, 0.97, 0.93)), ("заполняющий", (64, 0, 125), 0.8, 35, (0.9, 0.94, 1.0)), ("контровой", (74, 0, 205), 1.8, 8, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 380, 0); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-700, -520, 640); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 55
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
try: sc.eevee.taa_render_samples = 96; sc.eevee.use_raytracing = True
except Exception as e: print("eevee:", e)
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'MATERIAL'; sp.clip_start, sp.clip_end = 5.0, 30000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 380, 0); r3.view_distance = 1300; r3.view_rotation = mathutils.Euler((math.radians(55), 0, math.radians(-30))).to_quaternion()
suf = "_%s%s" % (SIL, "_temnyj" if TEMN else "")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "gitara_liniya%s.blend" % suf), compress=True); print("saved; движок:", sc.render.engine, suf)

if "render" in ARGS:
    K = 61; only = [a for a in ARGS if a.startswith("l_")]
    shots = (("l_1_obshij", (-700, -520, 640), (40, 360, 0), 55, (1600, 1000), None, None),
             ("l_2_plakat", (0, 380, 900), None, 50, (760, 1600), 1140.0, 180.0),
             ("l_3_korpus", (330, 1270, 340), (-10, 590, 0), 60, (1600, 1000), None, None),
             ("l_4_sverhu_korpus", (0, 690, 900), None, 50, (1200, 1200), 520.0, 180.0))
    for name, loc, tl, lens, res, orto, povorot in shots:
        if only and name not in only: continue
        sc.frame_set(K); sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO' if orto else 'PERSP'
        if orto: cam.data.ortho_scale = orto
        cc.mute = tl is None
        if tl is None: cam.rotation_euler = (0, 0, math.radians(povorot))                # сверху: головка вверху, как гитара на стойке
        else: tg.location = tl
        cam.location = loc; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + suf + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
