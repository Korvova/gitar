# КОНЦЕПТ 5 (11.12.2026): доска-клавиша с палкой. Идея владельца: доска качается, от неё по центру вниз палка, палка давит на кнопку сбоку.
# Кнопка уходит из высоты совсем: над лентой остаётся одна доска. Не для печати — показать идею владельцу.
# Запуск: blender -b ..\nakladki\sborka_deki_7_flazhki.blend -P blender_knopka_centr.py [-- папка картинок]
# Исходную сцену не меняет: всё новое кладёт в свою коллекцию и сохраняет копию knopka_palka.blend рядом с этим скриптом.
# История: 1) плата на двух кнопках по концам — отклонено: посередине щёлкала бы то одна, то другая. 2–4) одна кнопка по центру на плате-основании,
# сверху крышка-клавиша — отклонено: стопка плата + кнопка + крышка = 4,15 мм «сильно высоту съедает» (владелец меряет от низа плиты грифа до верха
# тележки и хочет около 25 мм; в исходной сцене 26,65).
# Концепт 5: доска 2,5 мм (как сейчас) лежит задним нижним ребром на трёх опорах — два конца на боковинах и стойка кнопки посередине — и качается на нём.
# Под задней кромкой по центру вниз идёт палка, в щели за лентой. За палкой стоит на ребре плата с кнопкой 5,2 × 5,2 × 1,5, шток смотрит на палку.
# Палец давит на тележку → передний край доски идёт вниз → низ палки уходит назад на 0,2 мм → щелчок. Плечо пальца и плечо палки по 5,4 мм: усилие пальца
# равно усилию кнопки в любом месте доски (доска 2,5 мм на кручение жёсткая).
# Доска опущена вплотную к звёздочке (0,5 мм над зубьями), тележка опущена на 1,65 мм: от низа плиты грифа до верха тележки 25,0.
# Для этого тележку надо укоротить снизу (в концепте низ просто срезан) и взять винт короче — это правка узла ленты, здесь не сделана.
# Ошибка первой сборки концепта 5 (заметил владелец): тележка опущена вместе с прежним винтом М2 × 6, кончик вылез под ленту на 1,85 мм и у края хода
# (от 15,5 мм) упирался в передний столбик ролика. Исправлено: винт срезан до прежней высоты кончика. Проверка — proverka_palka.py.
# Всё прежнее движение в копии сцены убрано, анимация одна — нажатие: кадры 1–47 тележка 1 (у середины), кадры 52–98 тележка 1_zerk у крайней струны.
import bpy, bmesh, os, sys, json, math, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__))
sc = bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update()
for o in bpy.data.objects:                       # всё стоит как в кадре 1
    if o.animation_data: mw = o.matrix_world.copy(); o.animation_data_clear(); o.matrix_world = mw
bpy.context.view_layer.update()

PAR = bpy.data.objects["ПЛАТФОРМА (условно, двигать за эту пустышку)"]
co = bpy.data.collections.new("Доска-клавиша с палкой (концепт 5, 11.12)"); sc.collection.children.link(co)
Z0, T_D, W_D = 18.65, 2.5, 7.3                   # низ доски: 0,5 над зубьями звёздочки (18,14); доска 2,5 × 7,3, как сейчас
Z1 = Z0 + T_D                                    # верх доски 21,15 (сейчас 22,8)
DZ_TEL = Z1 - 22.8                               # тележка опускается на 1,65
ZAZ_T, Z_TEL, Y_PAL = 0.25, 24.65 + DZ_TEL, 0.4  # зазор тележки над доской; верх тележки 23,0 над плитой (25,0 от её низа); палец от оси ленты к переднему краю
KN, KN_K, KN_SH, KN_HOD = 5.2, 1.1, 0.4, 0.2     # кнопка 5,2 × 5,2, корпус и шток — вместе 1,5 по чертежу; ход до щелчка
PL_OT, PL_T, PL_X = 0.8, 1.2, 3.0                # палка: отступ от заднего края доски, толщина, полуширина вдоль доски
H_PL = 5.4                                       # плечо палки: от оси качания до оси кнопки
Z_KN = Z0 - H_PL                                 # ось кнопки 13,25
T_PK, X_PK = 1.0, 4.5                            # плата кнопки: толщина, полуширина
X_B0, X_B1 = 24.5, 26.0                          # боковина
TH = KN_HOD / H_PL                               # поворот доски до щелчка
Z_VINT = 17.24                                   # кончик винта тележки — где был в исходной сцене (столбик ролика до 16,7): винт вместо М2 × 6 нужен М2 × 4


def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m


SER = (0.8, 0.8, 0.82); KRASN = (0.95, 0.1, 0.08)
M_D, M_PLK, M_KN, M_SHT, M_PK, M_NOV, M_PR, M_PAL = (mat("доска-клавиша", (0.05, 0.42, 0.16)), mat("палка", (0.62, 0.64, 0.68)), mat("кнопка", (0.1, 0.14, 0.75)), mat("вывод", SER),
                                                     mat("плата кнопки", (0.02, 0.22, 0.1)), mat("новое: опоры и стойка", (0.95, 0.6, 0.1)), mat("провод", (0.85, 0.08, 0.08)), mat("палец", (0.93, 0.72, 0.6)))


def pod(o, show=True, par=None, pt=None):
    co.objects.link(o)
    if par is None: o.parent = PAR; o.matrix_parent_inverse = PAR.matrix_world.inverted()
    else: o.parent = par; o.matrix_parent_inverse = mathutils.Matrix.Translation(-mathutils.Vector(pt))   # par стоит в точке pt без поворота
    o.hide_render = not show; o.hide_viewport = not show; return o


def box(name, x0, x1, y0, y1, z0, z1, m=None, show=True, par=None, pt=None):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = bpy.data.objects.new(name, me)
    if m: me.materials.append(m)
    return pod(o, show, par, pt)


def cyl_y(name, x, y0, y1, z, r, m):
    y0, y1 = min(y0, y1), max(y0, y1); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r, radius2=r, depth=y1 - y0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, (y0 + y1) / 2, z)); bm.to_mesh(me); bm.free(); me.materials.append(m)
    return pod(bpy.data.objects.new(name, me))


def provod(name, pts):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.3; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    cu.materials.append(M_PR); return pod(bpy.data.objects.new(name, cu))


def bbox(n):
    o = bpy.data.objects[n]; v = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]


for o in bpy.data.objects:
    if o.name.startswith(("Стенка у тележек", "vint_ugolka")): o.hide_render = True; o.hide_viewport = True     # наружных стенок нет; винты уголков в концепте не показаны
    if o.name.startswith(("telezhka", "vint_telezhki")): o.location.z += DZ_TEL                                # тележка и её винт — ниже на 1,65
UZLY = ["1", "2", "2_zerk", "1_zerk"]; kraja = []; inf = {}
for k, u in enumerate(UZLY):
    (bx0, by0, _), (bx1, by1, _) = bbox("doska" + u); yc = (by0 + by1) / 2
    (_, ry0, _), (_, ry1, _) = bbox("rolik" + u); ya = (ry0 + ry1) / 2; r = 1 if yc > ya else -1          # ось ленты; r — в какую сторону от ленты сдвинута доска (задний край)
    (_, uy0, _), (_, uy1, _) = bbox("ugolok" + u); kraja.append((uy0, uy1))
    yz, yp = yc + r * W_D / 2, yc - r * W_D / 2                                                          # задний и передний края доски
    d = bpy.data.objects["doska" + u]; d.hide_render = True; d.hide_viewport = True                      # прежнюю доску заменяет такая же, но ниже и с палкой
    T = "[%s] " % u; pt = (0.0, yz, Z0)                                                                  # ось качания — заднее нижнее ребро доски
    yl = yz - r * PL_OT; ysh = yl + r * KN_SH; ykn = ysh + r * KN_K; ypk = ykn + r * T_PK                # задняя грань палки; конец штока; задняя грань корпуса; задняя грань платы
    os_ = bpy.data.objects.new(T + "Ось качания доски", None); os_.empty_display_size = 1.5; pod(os_); os_.location = pt
    box(T + "Доска-клавиша 2,5", -26, 26, by0, by1, Z0, Z1, M_D, par=os_, pt=pt)
    box(T + "Палка", -PL_X, PL_X, yl, yl - r * PL_T, Z_KN - KN / 2 - 0.3, Z0, M_PLK, par=os_, pt=pt)
    msh = mat("шток " + u, SER); sht = cyl_y(T + "Шток кнопки", 0, yl, ysh, Z_KN, 1.0, msh)
    box(T + "Кнопка 5,2 × 5,2 × 1,5 на ребре", -KN / 2, KN / 2, ysh, ykn, Z_KN - KN / 2, Z_KN + KN / 2, M_KN)
    for sx in (-1, 1):
        for sz in (-1, 1): box(T + "Кнопка: вывод %d %d" % (sx, sz), sx * KN / 2, sx * 3.25, ykn - r * 0.3, ykn, Z_KN + sz * 1.85 - 0.3, Z_KN + sz * 1.85 + 0.3, M_SHT)
    box(T + "Плата кнопки", -X_PK, X_PK, ykn, ypk, 1.0, Z_KN + KN / 2 + 0.4, M_PK)
    for sx in (-1, 1):
        box(T + "Стойка кнопки: щека %d" % sx, sx * (X_PK + 0.2), sx * (X_PK + 1.8), ypk, yz - r * (PL_OT + PL_T), 1.0, Z0 - 0.65, M_NOV)          # держит плату за края и стоит на полу
        box(T + "Стойка кнопки: опора доски %d" % sx, sx * (X_PK + 0.2), sx * (X_PK + 1.8), yz, yz - r * 0.6, Z0 - 0.65, Z0, M_NOV)                   # третья опора заднего ребра — посередине
    ug = bpy.data.objects["ugolok" + u]
    for s in (-1, 1):
        rez = box(T + "рез %d" % s, s * 24.3, s * 26.05, ya + r * 6.35, ya - r * 7.15, Z0 - 0.3, 23.5, show=False)                                  # верх уголка опущен под доску и тележку
        md = ug.modifiers.new("посадка доски", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = rez; md.solver = 'EXACT'
        box(T + "Опора доски на боковине %d" % s, s * X_B0, s * X_B1, yz, yz - r * 0.6, Z0 - 0.3, Z0, M_NOV)                                       # концы заднего ребра
    tl = bpy.data.objects["telezhka" + u]; rz = box(T + "рез тележки", -40, 40, ya - 8, ya + 8, 5.0, Z0, show=False)                                # низ тележки срезан до низа доски
    md = tl.modifiers.new("укоротить снизу", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = rz; md.solver = 'EXACT'
    vt = bpy.data.objects["vint_telezhki" + u]; rv = box(T + "рез винта", -40, 40, ya - 8, ya + 8, 5.0, Z_VINT, show=False)                         # винт короче: кончик на прежней высоте, над столбиком ролика
    md = vt.modifiers.new("винт короче", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = rv; md.solver = 'EXACT'
    xm = (8.5 + 1.3 * k) * (1 if k % 2 == 0 else -1); ypr = (ykn + ypk) / 2                                                                         # провод: от платы кнопки по полу под лентами к кожуху у деки
    provod(T + "Провод кнопки", [(X_PK - 0.8, ypr, 4.0), (X_PK - 0.8, ypr, 1.6), (xm, ypr, 1.6), (xm, 425.0, 1.6)] if xm > 0 else [(-X_PK + 0.8, ypr, 4.0), (-X_PK + 0.8, ypr, 1.6), (xm, ypr, 1.6), (xm, 425.0, 1.6)])
    inf[u] = dict(yc=yc, yz=yz, yp=yp, r=r, ya=ya, os=os_, sht=sht, msh=msh, yl=yl, ykn=ykn, ypk=ypk)
ymin, ymax = 366.85, 422.25                      # область пальцев между кожухами
kraja.sort(); gr = [ymin] + [v for a, b in kraja for v in (a, b)] + [ymax]
for s in (-1, 1):                                # боковина одной деталью: промежутки между уголками закрыты
    for i in range(0, len(gr), 2):
        if gr[i + 1] - gr[i] > 0.05: box("Боковина: вставка %d %d" % (s, i // 2), s * X_B0, s * X_B1, gr[i], gr[i + 1], 0.5, Z0 - 0.3, M_NOV)

# ---------- анимация нажатия ----------
def gruppa(u): return [bpy.data.objects[n + u] for n in ("telezhka", "vint_telezhki", "lenta_flazhok_A", "lenta_flazhok_B")]


(kx0, _, _), (kx1, _, _) = bbox("telezhka1_zerk"); dx = (-21.0 if kx0 + kx1 < 0 else 21.0) - (kx0 + kx1) / 2    # тележку 1_zerk — к крайней струне
for o in gruppa("1_zerk"): o.location.x += dx
bpy.context.view_layer.update()
me = bpy.data.meshes.new("палец"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0); bm.to_mesh(me); bm.free(); me.materials.append(M_PAL)
for p in me.polygons: p.use_smooth = True
pal = pod(bpy.data.objects.new("Палец (показ)", me)); pal.scale = (4.2, 5.0, 9.0)
SHAGI = [(0, "v"), (8, "k"), (14, "o"), (24, "n"), (32, "n"), (40, "k"), (46, "v")]                     # v — палец над тележкой, k — коснулся, o — тележка легла на доску, n — нажато
palec = []


def pokaz(u, f0):
    I = inf[u]; g = gruppa(u); M0 = [o.matrix_world.copy() for o in g]; pt = mathutils.Vector((0.0, I["yz"], Z0)); r = I["r"]
    (cx0, _, _), (cx1, _, _) = bbox("telezhka" + u); xc = (cx0 + cx1) / 2; yf = I["ya"] - r * Y_PAL; plecho = abs(yf - I["yz"])
    for df, st in SHAGI:
        f = f0 + df; dz = -ZAZ_T if st in "on" else 0.0; ang = r * TH if st == "n" else 0.0
        R = mathutils.Matrix.Translation(pt) @ mathutils.Matrix.Rotation(ang, 4, 'X') @ mathutils.Matrix.Translation(-pt) @ mathutils.Matrix.Translation((0, 0, dz))
        for o, m0 in zip(g, M0): o.matrix_world = R @ m0; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        I["os"].rotation_euler = (ang, 0, 0); I["os"].keyframe_insert("rotation_euler", frame=f)
        I["sht"].location = (0, r * KN_HOD if st == "n" else 0.0, 0); I["sht"].keyframe_insert("location", frame=f)
        I["msh"].diffuse_color = (*(KRASN if st == "n" else SER), 1); I["msh"].keyframe_insert("diffuse_color", frame=f)
        zp = Z_TEL + 9.0 + {"v": 3.0, "k": 0.0, "o": -ZAZ_T, "n": -ZAZ_T - plecho * TH}[st]
        palec.append((f, (xc, yf, zp)))
    for o, m0 in zip(g, M0): o.matrix_world = m0
    I["os"].rotation_euler = (0, 0, 0); I["sht"].location = (0, 0, 0); I["msh"].diffuse_color = (*SER, 1)
    return plecho


for u, f0 in [("1", 1), ("1_zerk", 52)]: plecho = pokaz(u, f0)
for f, p in palec: pal.location = p; pal.keyframe_insert("location", frame=f)
sc.frame_start, sc.frame_end = 1, 98; sc.render.fps = 24; sc.frame_set(1); bpy.context.view_layer.update()
(_, _, _), (_, _, tz1) = bbox("telezhka1")
print("поворот доски до щелчка %.2f°; плечо пальца %.2f, плечо палки %.2f: палец = %.2f усилия кнопки; ход пальца после касания доски %.2f мм; верх тележки %.2f над плитой, %.2f от её низа"
      % (math.degrees(TH), plecho, H_PL, H_PL / plecho, plecho * TH, tz1, tz1 + 2.0))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "knopka_palka.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
    tg = bpy.data.objects.new("ц концепта", None); sc.collection.objects.link(tg)
    cam = bpy.data.objects.new("Камера: кнопка", bpy.data.cameras.new("Камера: кнопка")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 50000
    trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
    sc.render.resolution_x, sc.render.resolution_y = 1500, 900; shots = []

    def skryt(hide=(), only=()):
        skr = [o for o in bpy.data.objects if o.name.startswith(hide) and not o.hide_render] if hide else []
        if only: skr += [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and not o.hide_render and o not in skr and not o.name.startswith(only)]
        for o in skr: o.hide_render = True
        return skr

    def metki(labels):
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        return lab

    def shot(name, title, loc, target, lens, labels, hide=(), only=()):
        skr = skryt(hide + ("Палец",), only)
        cam.data.type = 'PERSP'; cam.data.lens = lens; cam.location = loc; tg.location = target; bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True)
        for o in skr: o.hide_render = False
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": metki(labels)})

    I = inf["1"]; yc, yz, yp, r, ya = I["yc"], I["yz"], I["yp"], I["r"], I["ya"]; (t0, t1) = bbox("telezhka1")
    shot("c1_obshchij", "Доска-клавиша с палкой: над лентой только доска, кнопка стоит ниже, сбоку от ленты", (105, 300, 95), (0, 392, 8), 50,
         [("Доска-клавиша: та же доска 2,5 мм, опущена к звёздочке", (-10, yc, Z1)), ("Тележка без проводов; её верх — 25,0 мм от низа плиты грифа", ((t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2, t1[2])),
          ("Боковина одной деталью, стенок снаружи нет, ширина 52", (26, 380.5, 10)), ("Кожух моторов у деки — туда уходят провода", (20, 440, 26))])
    shot("c2_uzel", "Один узел сзади: палка под доской по центру, за ней кнопка на своей плате", (18, yc + r * 80, 33), (0, yc + r * 2, 13.5), 40,
         [("Доска-клавиша: качается на заднем нижнем ребре", (-14, yz, Z1 - 0.8)), ("Палка: идёт от доски вниз в щели за лентой", (PL_X - 0.5, I["yl"], Z_KN + 4.2)),
          ("Кнопка 5,2 × 5,2 × 1,5 — с той стороны платы, шток смотрит на палку", (0, I["ypk"], Z_KN)), ("Плата кнопки, провода от неё по полу", (-X_PK + 1.0, I["ypk"], 6.0)),
          ("Стойка кнопки: держит плату и подпирает доску посередине", (X_PK + 1.8, I["ypk"], 9.0)), ("Опора доски на боковине", (25.6, yz, Z0 - 0.15)), ("Лента", (-12, ya, 17.84))],
         only=("ugolok1", "lenta1", "zvezdochka1", "rolik1", "[1] "))
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")

    # ролик: вид вдоль доски, настоящие размеры хода
    gd = os.path.join(out, "gif_raw"); os.makedirs(gd, exist_ok=True)
    skr = skryt(("[1] Стойка кнопки", "[1] Провод"), ("[1] ", "telezhka1", "vint_telezhki1", "lenta1", "Палец"))
    sc.render.resolution_x, sc.render.resolution_y = 900, 600
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 27.0; yv = ya + r * 1.6; zv = 18.6; cam.location = (300, yv, zv); tg.location = (0, yv, zv); bpy.context.view_layer.update()
    lab = metki([("доска-клавиша", (26, yc - r * 1.0, Z1 - 1.2)), ("опора: на ней доска качается", (26, yz, Z0 - 0.15)), ("палка", (26, I["yl"] - r * 0.6, Z_KN + 3.6)),
                 ("кнопка", (26, (I["yl"] + r * KN_SH + I["ykn"]) / 2, Z_KN - 1.5)), ("плата кнопки", (26, (I["ykn"] + I["ypk"]) / 2, 11.0)),
                 ("тележка", (26, ya - r * 5.5, Z1 - 0.9)), ("лента", (26, ya - r * 1.0, 17.64))])
    for f in range(1, 49):
        sc.frame_set(f); sc.render.filepath = os.path.join(gd, "f%03d.png" % f); bpy.ops.render.render(write_still=True)
    for o in skr: o.hide_render = False
    json.dump({"labels": lab, "frames": 48, "shagi": SHAGI}, open(os.path.join(gd, "gif.json"), "w", encoding="utf-8"), ensure_ascii=False); print("gif frames")
