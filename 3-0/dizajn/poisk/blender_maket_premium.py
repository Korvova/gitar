# -*- coding: utf-8 -*-
# МАКЕТ «ИТОГОВЫЙ ВИД» (09.12.2026): чёрная гитара, поезд полностью под крышками, без пальцев и без механики внутри.
#   вариант 1 — моторы вдоль грифа: ровная площадка 27 мм, у моторов шире грифа (66 мм);
#   вариант 2 — плашмя (моторы стоя): низкая площадка под пальцами 22 мм и две «гири» по 48.5 мм.
# Крышки сделаны по настоящим габаритам механизмов (klepka7 и lenta_blok2), сама крышка со щелями под тележки — как в концепте 19.70.
# Снизу, под грифом, два упора: рука ими сдвигает поезд вдоль грифа (идея владельца, 09.12). Пробел — поезд ездит по ладам.
# Запуск: blender -b --factory-startup -P blender_maket_premium.py [-- render]  →  maket_gitara_premium.blend (+ img/p_*.png)
import bpy, bmesh, os, sys, math, mathutils
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
NECK_L, WG, WP, T_GR, Z_TOP, DEPTH, MENZURA = 480.0, 24.0, 26.0, 3.0, 26.0, 95.0, 650.0   # гриф-плита 48 × 3, поезд 52 охватывает её кромки
L_TOLK, Y_START = 300.0, 15.0
X0 = {"A": -460.0, "B": 0.0, "C": 460.0}
_M = {}


def mat(k, base, rough=0.5, metal=0.0, coat=0.0):
    if k not in _M:
        m = bpy.data.materials.new(k)
        try: m.use_nodes = True
        except Exception: pass
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.04
        m.diffuse_color = (*base, 1); m.roughness = rough; m.metallic = metal; _M[k] = m
    return _M[k]


LAK = lambda: mat("чёрный лак", (0.012, 0.012, 0.014), 0.22, 0.0, 1.0)
SATIN = lambda: mat("чёрный сатин", (0.030, 0.030, 0.034), 0.48)
GRAFIT = lambda: mat("графит (крышки поезда)", (0.055, 0.057, 0.062), 0.38)
SHCHEL = lambda: mat("щель", (0.004, 0.004, 0.004), 0.9)
KOST = lambda: mat("слоновая кость (тележки)", (0.86, 0.82, 0.70), 0.32)
ZOLOTO = lambda: mat("латунь (линии)", (0.78, 0.57, 0.26), 0.28, 1.0)
METALL = lambda: mat("тёмный металл (толкатель)", (0.17, 0.17, 0.19), 0.30, 1.0)
SEREBRO = lambda: mat("лады", (0.62, 0.62, 0.64), 0.30, 1.0)
POL = lambda: mat("подиум", (0.060, 0.062, 0.068), 0.45)
NADPIS = lambda: mat("надпись", (0.50, 0.50, 0.52), 0.6)


def svet(k, col, sila):
    """светящийся материал (картинка на дисплее)"""
    if k not in _M:
        m = bpy.data.materials.new(k)
        try: m.use_nodes = True
        except Exception: pass
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = sila; m.diffuse_color = (*col, 1); _M[k] = m
    return _M[k]


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def okrugl(o, r, seg=5, ang=40.0):
    """скруглить рёбра: модификатор фаски + гладкие нормали"""
    for p in o.data.polygons: p.use_smooth = True
    md = o.modifiers.new("скругление", 'BEVEL'); md.width = r; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(ang)
    wn = o.modifiers.new("нормали", 'WEIGHTED_NORMAL'); wn.keep_sharp = False; return o


def box(name, x0, x1, y0, y1, z0, z1, m, parent, r=0.0):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    o = mesh_obj(name, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent)
    return okrugl(o, r) if r else o


def prizma(name, pts, z0, z1, m, parent, r=0.0, ang=40.0):
    n = len(pts); v = [(x, y, z1) for x, y in pts] + [(x, y, z0) for x, y in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, v, f, m, parent); return okrugl(o, r, 5, ang) if r else o


def kolco(name, r0, r1, z, x, y, m, parent, n=128):
    v = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for r in (r0, r1) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] if r0 > 0 else [tuple(range(n, 2 * n))]
    return mesh_obj(name, v if r0 > 0 else v, f, m, parent)


def tekst(body, parent, loc, size, m, rot=(0, 0, 0)):
    cu = bpy.data.curves.new("надпись", 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = 0.2
    for fp in (r"C:\Windows\Fonts\segoeuil.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp); break
    o = bpy.data.objects.new("надпись: " + body, cu); sc.collection.objects.link(o); cu.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o


# ---- контур корпуса: «восьмёрка» 480 × 370 из 2-0/gitara_korpus.py
PROF = [(480, 60), (492, 100), (510, 124), (535, 138), (560, 140), (590, 134), (620, 124), (650, 118), (668, 117), (690, 121), (720, 136), (750, 158), (775, 174), (800, 183), (830, 185),
        (860, 181), (890, 168), (915, 147), (935, 118), (950, 82), (958, 44), (960, 0)]


def catmull(pts, per_seg=10):
    p = np.array(pts, float); p = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, per_seg, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p[i]) + (-p[i - 1] + p[i + 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t2 + (-p[i - 1] + 3 * p[i] - 3 * p[i + 1] + p[i + 2]) * t3))
    out.append(p[-2]); return np.array(out)


half = catmull(PROF); east = np.c_[half[:, 1], half[:, 0]][::-1]; west = np.c_[-half[:, 1], half[:, 0]]
KONTUR = np.vstack([east, np.array([[x, 480.0] for x in np.linspace(55, -55, 12)]), west[:-1]])     # по часовой, если смотреть сверху


def vnutr(pts, d):
    """сдвиг замкнутого контура (по часовой) внутрь на d"""
    n = len(pts); out = []
    for i in range(n):
        t = pts[(i + 1) % n] - pts[i - 1]; t = t / np.hypot(*t); out.append(pts[i] + d * np.array([t[1], -t[0]]))
    return np.array(out)


def gitara(var, zagolovok, prorezi=False):
    root = emp("ГИТАРА, вариант %s" % zagolovok, None, (X0[var], 0, 0), 30.0)
    okrugl(prizma("дека: чёрный лак, 480 × 370 × 95; в ней мотор толкателя", [tuple(p) for p in KONTUR], Z_TOP - DEPTH, Z_TOP, LAK(), root), 6.0, 6, 55.0)
    a, b = vnutr(KONTUR, 11.0), vnutr(KONTUR, 12.6); n = len(a)
    mesh_obj("латунная линия по краю деки", [(x, y, Z_TOP + 0.06) for x, y in a] + [(x, y, Z_TOP + 0.06) for x, y in b], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ZOLOTO(), root)
    kolco("розетка", 0, 43.5, Z_TOP + 0.05, 0, 570, SHCHEL(), root); kolco("кольцо розетки", 46.5, 48.3, Z_TOP + 0.06, 0, 570, ZOLOTO(), root); kolco("кольцо розетки тонкое", 51.5, 52.2, Z_TOP + 0.06, 0, 570, ZOLOTO(), root)
    polosy = ((-WG, -16.25), (-7.25, 7.25), (16.25, WG)) if prorezi else ((-WG, WG),)      # вариант 3: в грифе две прорези 9 мм — сквозь них проходят валы моторов, висящих снизу
    for xa, xb in polosy: box("гриф: плита 48 × 3 мм" + (" с двумя прорезями под валы моторов" if prorezi else ", по ней едет поезд"), xa, xb, 0, NECK_L + 20, -T_GR, 0.0, SATIN(), root, 0.6)
    # головка грифа — дисплей с кнопками, наклоняется к игроку (идея владельца: «цифровой продукт… дисплей, кнопки либо подставку для телефона… поворачивать на угол»)
    gol = emp("ГОЛОВКА С ДИСПЛЕЕМ — наклоняется (вращать по оси X)", root, (0, 0, 0), 25.0); gol.rotation_euler = (math.radians(-24), 0, 0)
    prizma("головка грифа: корпус дисплея", [(-WG, 2), (-34, -22), (-37, -138), (-20, -160), (0, -166), (20, -160), (37, -138), (34, -22), (WG, 2)], -9.0, 0.0, LAK(), gol, 2.5, 50.0)
    box("дисплей", -27.0, 27.0, -140.0, -36.0, 0.0, 0.5, mat("стекло дисплея", (0.004, 0.006, 0.010), 0.05, 0.0, 1.0), gol, 0.2)
    ui = svet("картинка на дисплее", (1.0, 0.60, 0.18), 5.0)
    for i in range(6): box("дисплей: струна", -15.0 + 6.0 * i - 0.2, -15.0 + 6.0 * i + 0.2, -128.0, -62.0, 0.5, 0.56, ui, gol)
    for (i, y) in ((0, -118.0), (2, -104.0), (1, -92.0), (4, -80.0), (3, -70.0)): box("дисплей: нота", -15.0 + 6.0 * i - 1.8, -15.0 + 6.0 * i + 1.8, y - 1.8, y + 1.8, 0.5, 0.6, ui, gol)
    box("дисплей: строка заголовка", -20.0, 6.0, -52.0, -48.0, 0.5, 0.56, ui, gol)
    for x in (-16.0, 0.0, 16.0): box("кнопка", x - 4.0, x + 4.0, -24.0, -16.0, 0.0, 1.6, ZOLOTO(), gol, 1.4)
    box("шарнир головки", -22.0, 22.0, -3.5, 3.5, -8.0, -0.5, ZOLOTO(), root, 3.0)
    box("верхний порожек", -WG, WG, -1.5, 1.5, 0.0, 2.2, KOST(), root, 0.5)
    for i in range(1, 20):
        y = MENZURA * (1 - 2 ** (-i / 12.0))
        for xa, xb in polosy: box("лад %d" % i, xa, xb, y - 0.45, y + 0.45, 0.0, 0.22, SEREBRO(), root)
    for i in range(6):
        x = -21.0 + 8.4 * i
        if any(xa + 0.5 < x < xb - 0.5 for xa, xb in polosy): box("струна %d (нарисована)" % (6 - i), x - 0.18, x + 0.18, 2, NECK_L, 0.0, 0.1, SEREBRO(), root)
    for lad in (3, 5, 7, 9, 12, 15, 17):
        y = MENZURA * (1 - 2 ** (-(lad - 0.5) / 12.0))
        for dx in ((-9.0, 9.0) if lad == 12 else (0.0,)): kolco("метка лада %d" % lad, 0, 2.6, 0.12, dx, y, KOST(), root)
    tekst(zagolovok, root, (0, 1010, Z_TOP - DEPTH + 0.5), 30.0, NADPIS())
    # струны правой руки в деке (вики «Т. Струны»): шесть печатных струн-пластин 2 × 10 × 100 на пружинах, шаг 12 мм, под каждой датчик Холла
    for y0, y1 in ((498.0, 516.0), (624.0, 642.0)): box("опора струн: пружины и датчики", -40.0, 40.0, y0, y1, Z_TOP - 0.5, Z_TOP + 13.0, GRAFIT(), root, 2.5)
    for i in range(6): box("струна %d правой руки: пластина на пружинах, щипать" % (6 - i), -30.0 + 12.0 * i - 1.0, -30.0 + 12.0 * i + 1.0, 514.0, 626.0, Z_TOP + 2.5, Z_TOP + 12.0, KOST(), root, 0.6)
    pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
    return root, pl


def poezd(pl, chasti, shcheli, telezhki, z_kr, z_tel, hvost, upory=(), niz=(), tolk=(25.0, 15.0)):
    """chasti: (имя, x-полуширина, y0, y1, высота, радиус); щели и тележки — поперёк грифа; hvost — где начинается толкатель;
    upory — y двух упоров снизу; niz — блоки под грифом (имя, y0, y1, глубина); tolk — полуширина и высота толкателя"""
    for name, w, y0, y1, h, r in chasti: box(name, -w, w, y0, y1, 0.0, h, GRAFIT(), pl, r)
    y_a, y_b = min(c[2] for c in chasti), max(c[3] for c in chasti)
    for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), y_a + 3, y_b - 3, -T_GR - 1.2, 0.5, GRAFIT(), pl, 0.5)
    for i, y in enumerate(shcheli):
        box("щель под тележку %d" % (i + 1), -23.0, 23.0, y - 1.3, y + 1.3, z_kr - 0.3, z_kr + 0.05, SHCHEL(), pl)
    for i, ((x, y)) in enumerate(telezhki):
        box("ТЕЛЕЖКА %d под палец" % (i + 1), x - 4.25, x + 4.25, y - 6.2, y + 6.2, z_kr + 0.25, z_tel, KOST(), pl, 1.3)
    box("ТОЛКАТЕЛЬ: уходит в деку, его двигает мотор в деке" + ("; внутри — платы" if tolk[1] > 16 else ""), -tolk[0], tolk[0], hvost - 4, hvost + L_TOLK, 1.0, tolk[1], METALL(), pl, 1.5)
    for i in range(6):                                                          # рисунок струн на толкателе (идея владельца): гриф смотрится цельным
        x = -21.0 + 8.4 * i; box("струна %d (нарисована на толкателе)" % (6 - i), x - 0.18, x + 0.18, hvost + 2, hvost + L_TOLK - 2, tolk[1] - 0.05, tolk[1] + 0.1, SEREBRO(), pl)
    for i, y in enumerate(upory):
        box("УПОР %d снизу под грифом: ребром ладони двигать поезд вдоль грифа" % (i + 1), -WP, -8.0, y - 7.0, y + 7.0, -T_GR - 13.0, -T_GR - 0.3, GRAFIT(), pl, 2.5)
    for name, y0, y1, gl in niz:
        box(name, -WP, WP, y0, y1, -T_GR - gl, -T_GR - 0.3, GRAFIT(), pl, 4.0)
    return y_b


# ================= вариант 1: моторы вдоль грифа =================
rootA, plA = gitara("A", "1 · моторы вдоль грифа")
endA = poezd(plA, (("крышка моторов у порожка: моторы лежат вдоль грифа, шире грифа", 33.0, -1.0, 38.0, 27.0, 4.0), ("площадка под пальцы", WP, 36.0, 91.0, 24.0, 1.5),
                   ("крышка моторов у деки", 33.0, 89.0, 128.0, 27.0, 4.0), ("отсек плат", WP, 126.0, 174.0, 20.0, 3.0)),
             (44.0, 57.0, 70.0, 83.0), ((-15.0, 44.0), (8.0, 57.0), (-4.0, 70.0), (18.0, 83.0)), 24.0, 26.6, 174.0, upory=(41.0, 86.0))
# ================= вариант 2: плашмя =================
rootB, plB = gitara("B", "2 · плашмя (моторы стоя)")
endB = poezd(plB, (("«гиря» у порожка: два мотора стоят", WP, -0.5, 30.0, 48.5, 4.0), ("площадка под пальцы", WP, 28.0, 106.0, 19.8, 1.5),
                   ("«гиря» у деки: два мотора стоят", WP, 104.0, 134.6, 48.5, 4.0), ("отсек плат", WP, 132.6, 180.6, 19.8, 3.0)),
             (42.35, 58.8, 75.3, 91.75), ((-12.0, 42.35), (9.0, 58.8), (-6.0, 75.3), (14.0, 91.75)), 19.8, 22.0, 180.6, upory=(35.0, 99.0))
# ================= вариант 3 (идея владельца 09.12): блоки моторов снизу — они же планки для руки; электроника внутри толкателя =================
# Механика — та же «плашмя», только моторы висят под грифом ротором вверх, валы проходят сквозь две прорези грифа. Сверху ровная площадка 20 мм.
rootC, plC = gitara("C", "3 · моторы снизу", prorezi=True)
endC = poezd(plC, (("площадка под пальцы: ровная, моторы под ней снизу", WP, -0.5, 134.6, 19.8, 2.0),),
             (42.35, 58.8, 75.3, 91.75), ((-12.0, 42.35), (9.0, 58.8), (-6.0, 75.3), (14.0, 91.75)), 19.8, 22.0, 134.6,
             niz=(("БЛОК МОТОРОВ СНИЗУ у порожка: он же планка — ребром ладони двигать поезд", -0.5, 30.0, 31.0), ("БЛОК МОТОРОВ СНИЗУ у деки: он же планка для руки", 104.0, 134.6, 31.0)), tolk=(WP, 19.8))
for pl, end in ((plA, endA), (plB, endB), (plC, endC)):
    T = NECK_L - 5.0 - end - Y_START
    for fr in range(1, FR + 2, 6):
        pl.location.y = Y_START + T * 0.5 * (1 - math.cos(2 * math.pi * (fr - 1) / FR)); pl.keyframe_insert("location", index=1, frame=fr)
    pl.lock_location = (True, False, True); pl.lock_rotation = (True, True, True)
sc.frame_set(1)
podium = box("подиум", -3500, 3500, -2500, 3500, Z_TOP - DEPTH - 2.0, Z_TOP - DEPTH, POL(), None)
# ---- свет и мир
w = bpy.data.worlds.new("мир"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; bg = nt.nodes.get("Background"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
cr.color_ramp.elements[0].position = 0.50; cr.color_ramp.elements[0].color = (0.010, 0.010, 0.012, 1); cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.30, 0.31, 0.34, 1)
bg.inputs["Strength"].default_value = 1.0
for name, rot, st, ang, col in (("ключевой свет", (48, 0, -40), 4.4, 12, (1.0, 0.96, 0.90)), ("заполняющий", (62, 0, 120), 1.1, 30, (0.85, 0.90, 1.0)), ("контровой", (72, 0, 200), 2.0, 8, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 330, 0); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-700, -520, 560); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 50
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
try:
    sc.eevee.taa_render_samples = 96; sc.eevee.use_raytracing = True
except Exception as e: print("eevee:", e)
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.render.film_transparent = False
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'MATERIAL'; sp.clip_start, sp.clip_end = 5.0, 30000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 300, 0); r3.view_distance = 1700; r3.view_rotation = mathutils.Euler((math.radians(55), 0, math.radians(-25))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "maket_gitara_premium.blend"), compress=True); print("saved; движок:", sc.render.engine)

if "render" in ARGS:
    def deti(o):
        r = [o]
        for ch in o.children: r += deti(ch)
        return r
    G = {"A": deti(rootA), "B": deti(rootB), "C": deti(rootC)}; K = 61
    only = [a for a in ARGS if a.startswith("p_")]
    fon = box("фон для вида сбоку (только на картинках)", 0.0, 2.0, -2500, 3500, Z_TOP - DEPTH, 1500, mat("фон", (0.16, 0.165, 0.18), 0.9), None); fon.hide_render = True; fon.hide_viewport = True
    ld = bpy.data.lights.new("свет снизу (только для вида снизу)", 'SUN'); ld.energy = 0.0; ld.angle = math.radians(25)
    niz_svet = bpy.data.objects.new("свет снизу", ld); sc.collection.objects.link(niz_svet); niz_svet.rotation_euler = (math.radians(150), 0, math.radians(-50))
    shots = [("p_0_vse", (-1150, -700, 800), (40, 330, -20), 50, K, [], None)]
    for n, v in ((1, "A"), (2, "B"), (3, "C")):
        X = X0[v]; drugie = [o for u in G if u != v for o in G[u]]
        shots += [("p_%d_gitara" % n, (X - 420, -330, 400), (X + 20, 300, -10), 50, K, drugie, None),
                  ("p_%d_poezd" % n, (X - 190, 70, 150), (X, 262, 6), 60, K, drugie, None),
                  ("p_%d_sboku" % n, (X - 520, 250, 6), (X, 250, 6), 50, K, drugie, 290.0),
                  ("p_%d_sverhu" % n, (X, 250, 620), (X, 251, 0), 50, K, drugie, 300.0),
                  ("p_%d_snizu" % n, (X - 230, 60, -115), (X, 255, -8), 60, K, drugie, None)]
    for name, loc, tl, lens, fr, hide, orto in shots:
        if only and name not in only: continue
        sc.frame_set(fr); cam.data.type = 'ORTHO' if orto else 'PERSP'
        if orto: cam.data.ortho_scale = orto
        sboku = name.endswith("sboku"); fon.hide_render = not sboku; fon.location.x = loc[0] + 520 + 120
        verh = name.endswith("sverhu"); cc.mute = verh                          # вид сверху: гриф горизонтально, дека слева — как на профиле
        if verh: cam.rotation_euler = (0, 0, math.radians(-90))
        niz = name.endswith("snizu"); podium.hide_render = niz; ld.energy = 2.6 if niz else 0.0
        for o in hide: o.hide_render = True
        cam.location = loc; tg.location = tl; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
        for o in hide: o.hide_render = False
    print("rendered")
