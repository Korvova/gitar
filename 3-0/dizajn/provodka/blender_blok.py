# ПОЛНЫЙ БЛОК в сцене платформы: новые доски-клавиши, кнопки, держатели, боковины и тележки вместе с лентами, звёздочками, роликами и моторами; провода.
# Запуск: blender -b ..\nakladki\sborka_deki_7_flazhki.blend -P blender_blok.py [-- папка картинок]  → blok/blok_s_knopkami.blend
# Исходную сцену не меняет. Старые доски, уголки, тележки с винтами и наружные стенки скрыты: их заменяют детали из blok.py.
# Провода — прикидка пути: два жгута по полу под нижними ветвями лент и спуски от ножек кнопок. Внутри кожухов путь не начерчен.
import bpy, bmesh, os, sys, json, math, mathutils
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "blok"); P = json.load(open(os.path.join(D, "param.json"), encoding="utf-8"))
sc = bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.animation_data: mw = o.matrix_world.copy(); o.animation_data_clear(); o.matrix_world = mw
bpy.context.view_layer.update()
PAR = bpy.data.objects["ПЛАТФОРМА (условно, двигать за эту пустышку)"]
co = bpy.data.collections.new("Блок с кнопками (12.12)"); sc.collection.children.link(co)


def bbox(n):
    o = bpy.data.objects[n]; v = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]


def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m


MT = {"klavisha": mat("доска-клавиша", (0.05, 0.42, 0.16)), "telezhka": mat("тележка", (0.55, 0.42, 0.24)), "knopka": mat("кнопка", (0.1, 0.14, 0.75)), "shtok": mat("шток", (0.8, 0.8, 0.82)),
      "derzhatel_kraj": mat("держатель кнопки", (0.95, 0.6, 0.1)), "derzhatel_para": mat("держатель пары", (0.95, 0.6, 0.1)), "bokovina_L": mat("боковина", (0.42, 0.45, 0.52)), "bokovina_P": mat("боковина", (0.42, 0.45, 0.52)),
      "zhgut": mat("жгут", (0.85, 0.08, 0.08)), "provod": mat("провод кнопки", (1.0, 0.55, 0.0)), "vint": mat("винт", (0.75, 0.76, 0.8))}
novye = []


def det(fajl, imya, M):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, fajl + ".stl")); o = bpy.context.selected_objects[0]; o.name = imya; o.data.materials.append(MT[fajl])
    for c in list(o.users_collection): c.objects.unlink(o)
    co.objects.link(o); o.matrix_world = M; novye.append(o); return o


def kub(imya, x0, x1, y0, y1, z0, z1, m):
    me = bpy.data.meshes.new(imya)
    me.from_pydata([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m); o = bpy.data.objects.new(imya, me); co.objects.link(o); novye.append(o); return o


def provod(imya, pts, r, m):
    cu = bpy.data.curves.new(imya, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    cu.materials.append(m); o = bpy.data.objects.new(imya, cu); co.objects.link(o); return o


uz = {}
for u, ya_n, r in P["UZLY"]:
    (_, ry0, _), (_, ry1, _) = bbox("rolik" + u); (tx0, _, _), (tx1, _, _) = bbox("telezhka" + u); uz[u] = ((ry0 + ry1) / 2, r, (tx0 + tx1) / 2)
OFF = uz["1"][0]                                                                                       # y оси ленты узла 1 в сцене = ноль блока
for o in bpy.data.objects:
    if o.name.startswith(("doska", "ugolok", "telezhka", "vint_telezhki", "vint_ugolka", "Стенка у тележек")): o.hide_render = True; o.hide_viewport = True
Rz = mathutils.Matrix.Rotation(math.pi, 4, 'Z'); T = mathutils.Matrix.Translation
# Лента в сцене платформы неподвижна: её стык нарисован посередине (x = 0) — там на ней косынки-«усики» по обе стороны ушка. Жёсткое ушко с бобышкой в сцене
# отдельная деталь и ездит с тележкой. В настоящей ленте ушко стоит вплотную между усиками, поэтому ушки, тележку и винт ставим на стык ленты.
for u in list(uz):
    ya, r, xc = uz[u]
    for nm in ("lenta_flazhok_A" + u, "lenta_flazhok_B" + u):
        o = bpy.data.objects[nm]; o.matrix_world = T((-xc, 0, 0)) @ o.matrix_world
    uz[u] = (ya, r, 0.0)
bpy.context.view_layer.update()
for u, (ya, r, xc) in uz.items():
    M = T((0, ya, 0)) @ (mathutils.Matrix.Identity(4) if r < 0 else Rz); xl = xc if r < 0 else -xc
    det("klavisha", "[%s] Доска-клавиша" % u, M); det("telezhka", "[%s] Тележка" % u, M @ T((xl, 0, 0))); det("vint", "[%s] Винт М2 × 5 тележки" % u, M @ T((xl, 0, 0))); det("knopka", "[%s] Кнопка 6 × 3 × 4,3" % u, M); det("shtok", "[%s] Шток кнопки" % u, M)
    if u in ("1", "1_zerk"): det("derzhatel_kraj", "[%s] Держатель кнопки крайнего узла" % u, M)
    if u == "2_zerk": det("derzhatel_para", "Держатель кнопок средней пары", M)
    for s in (-1, 1):                                                                                  # провода кнопки: от ножек вниз за стенкой и по полу к ближнему жгуту
        xn = P["XK"] + s * P["N_SHAG"] / 2 - s * 1.0; yb = P["Y_ST"] - 0.45 - 0.5 * (s > 0)
        provod("[%s] Провод кнопки %d" % (u, s), [tuple(M @ mathutils.Vector(p)) for p in ((xn, yb, P["Z_KN"]), (xn, yb, 1.5), (-10.0, yb, 1.5))], 0.35, MT["provod"])
rez1 = kub("рез бобышек ушек", -40, 40, OFF - 20, OFF + 70, P["Z_BOB"], 30, MT["vint"]); rez2 = kub("рез столбиков роликов", -40, 40, OFF - 20, OFF + 70, P["Z_STOLB"], 30, MT["vint"])
for rz in (rez1, rez2): rz.hide_render = True; rz.hide_viewport = True; novye.remove(rz)
for o in bpy.data.objects:                                                                              # в копии сцены — как должно стать в узле ленты: бобышка ушка Б короче на 0,5, передний столбик ролика ниже на 0,6
    rz = rez1 if o.name.startswith("lenta_flazhok_B") else rez2 if o.name.startswith("stolbik_pered") else None
    if rz: md = o.modifiers.new("укоротить", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = rz; md.solver = 'EXACT'
det("bokovina_L", "Боковина левая", T((0, OFF, 0))); det("bokovina_P", "Боковина правая", T((0, OFF, 0)))
ZH = (9.3, 15.0, 1.0, 4.5)                                                                              # жгут: от x до x, от z до z — под нижними ветвями лент (7,16), между держателями и столбиками роликов
zhL = kub("Жгут левый: 6 × 3,5 мм", -ZH[1], -ZH[0], OFF + P["Y_A"], OFF + P["Y_B"], ZH[2], ZH[3], MT["zhgut"]); zhP = kub("Жгут правый: 6 × 3,5 мм", ZH[0], ZH[1], OFF + P["Y_A"], OFF + P["Y_B"], ZH[2], ZH[3], MT["zhgut"])
bpy.context.view_layer.update()
for o in list(co.objects): mw = o.matrix_world.copy(); o.parent = PAR; o.matrix_world = mw
bpy.context.view_layer.update()

# ---------- проверка: новые детали против платформы и друг друга ----------
dg = bpy.context.evaluated_depsgraph_get()


def mesh(o, M=None):
    e = o.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); W = M if M is not None else e.matrix_world
    v = [W @ x.co for x in bm.verts]; f = [[x.index for x in fc.verts] for fc in bm.faces]; bm.free(); e.to_mesh_clear(); return v, f


def tochki(v, f, n=4):
    pts = list(v)
    for a, b, c in f:
        for i in range(n + 1):
            for j in range(n + 1 - i): pts.append(v[a] + (v[b] - v[a]) * (i / n) + (v[c] - v[a]) * (j / n))
    return pts


plat = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render or o in novye or o.name.startswith("Камера") or "выдвинут" in o.name: continue
    v, f = mesh(o)
    if f and min(p.y for p in v) < OFF + 120 and max(p.y for p in v) > OFF - 80: plat[o.name] = (BVHTree.FromPolygons(v, f), v)
spis = [(o.name, mesh(o)) for o in novye]
for u, (ya, r, xc) in uz.items():                                                                       # тележки ещё и у обоих краёв хода
    o = bpy.data.objects["[%s] Тележка" % u]; M0 = T((0, ya, 0)) @ (mathutils.Matrix.Identity(4) if r < 0 else Rz)
    for xk in (-21.0, 21.0): spis.append(("[%s] Тележка у края хода x = %+.0f" % (u, xk), mesh(o, M0 @ T((xk, 0, 0)))))
vsego = 0; blizko = []
for i, (im, (v, f)) in enumerate(spis):
    t = BVHTree.FromPolygons(v, f); pts = None; lo = [min(p[k] for p in v) for k in range(3)]; hi = [max(p[k] for p in v) for k in range(3)]
    def ryadom(vb): return not any(min(p[k] for p in vb) > hi[k] + 1.0 or max(p[k] for p in vb) < lo[k] - 1.0 for k in range(3))
    for n, (tb, vb) in plat.items():
        if not ryadom(vb): continue
        if n == "dno" and ("Держатель" in im or "Боковина" in im or "Жгут" in im): continue                 # стоят и лежат на полу
        if "Винт" in im and n.startswith("lenta_flazhok"): continue                                       # винт вкручен в бобышку и ушки
        if "Тележка у края" in im and n.startswith("lenta_flazhok"): continue                             # ушки едут вместе с тележкой, в сцене они стоят на месте
        if t.overlap(tb): vsego += 1; print("ПЕРЕСЕЧЕНИЕ %-40s × %s" % (im, n)); continue
        if pts is None: pts = tochki(v, f)
        d = min((tb.find_nearest(p)[3] or 9) for p in pts)
        if d < 0.5: blizko.append("близко %-40s × %-30s %.2f мм" % (im, n, d))
    for im2, (v2, f2) in spis[i + 1:]:
        ta, tb2 = im.split("]")[0], im2.split("]")[0]
        if ta == tb2 and im[0] == "[": continue                                                           # детали одного узла проверены в klavisha_proba.py (касаются по замыслу)
        if "средней пары" in im + im2 and ("[2" in im + im2): continue                                    # кнопки и доски пары на своём держателе — тоже там
        if not ryadom(v2): continue
        if t.overlap(BVHTree.FromPolygons(v2, f2)): vsego += 1; print("ПЕРЕСЕЧЕНИЕ %-40s × %s" % (im, im2))
for b in sorted(set(blizko)): print(b)
print("ИТОГ ПРОВЕРКИ БЛОКА: пересечений %d, мест ближе 0,5 мм: %d" % (vsego, len(set(blizko))))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "blok_s_knopkami.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
    tg = bpy.data.objects.new("ц блока", None); sc.collection.objects.link(tg)
    cam = bpy.data.objects.new("Камера: блок", bpy.data.cameras.new("Камера: блок")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 50000
    trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
    sc.render.resolution_x, sc.render.resolution_y = 1500, 900; shots = []

    def shot(name, title, loc, target, lens, labels, hide=(), ortho=None, xray=False):
        skr = [o for o in bpy.data.objects if o.name.startswith(hide) and not o.hide_render] if hide else []
        for o in skr: o.hide_render = True
        if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
        else: cam.data.type = 'PERSP'; cam.data.lens = lens
        cam.location = loc; tg.location = target; sh.show_xray = xray; sh.xray_alpha = 0.45; bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True); sh.show_xray = False
        for o in skr: o.hide_render = False
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": lab})

    yc = OFF + 21.0; y1 = OFF; Z1 = P["Z1"]
    shot("b1_blok", "Полный блок: ленты, звёздочки и моторы платформы + доски-клавиши, кнопки, тележки и боковины", (105, OFF - 72, 95), (0, yc, 8), 50,
         [("Доска-клавиша узла 1", (-10, y1 - 1.3, Z1)), ("Тележка: зуб в пазу доски", (uz["1"][2], y1 + 0.5, P["Z_TEL"])), ("Боковина: окна под концы лент, гребни и шипы под доски", (26, OFF + 7, 9)),
          ("Конец ленты выходит в окно боковины", (25.6, OFF + 14, 12)), ("Кожух моторов у деки", (20, OFF + 62, 26)), ("Жгут проводов по полу под лентами", (12, OFF - 5.5, 3))])
    shot("b2_provoda", "Провода (доски и тележки сняты): два жгута по полу под лентами, к ним спуски от ножек кнопок", (62, OFF - 70, 125), (0, yc, 4), 50,
         [("Жгут правый 6 × 3,5 мм — до 16 проводов", (12, OFF + 35, 4.5)), ("Жгут левый 6 × 3,5 мм", (-12, OFF + 8, 4.5)), ("Спуск проводов кнопки за стенкой и по полу к жгуту", (-9.0, OFF + 28 + P["Y_ST"] - 0.5, 1.5)),
          ("Кнопки средней пары стоят рядом", (0, OFF + 21, P["Z_KN"] + 2)), ("Кнопка крайнего узла — у кожуха моторов", (P["XK"], OFF + P["Y_K2"] + 1.5, P["Z_KN"] + 2)),
          ("К кожуху у деки и дальше в канал толкателя", (12, OFF + P["Y_B"], 4.5))],
         hide=tuple("[%s] Доска" % u for u in uz) + tuple("[%s] Тележка" % u for u in uz) + ("lenta_flazhok",))
    shot("b3_sboku", "Вид сбоку: боковина в габарите 52 мм, в окнах — концы лент; над перемычками лежат доски", (300, yc, 11), (0, yc, 11), 50,
         [("Окно: конец ленты на звёздочке", (26, OFF, 12)), ("Окно: конец ленты на ролике", (26, OFF + 14, 12)), ("Перемычка 1,55 мм, на ней гребень и шип доски", (26, OFF + 28 - 1.5, 17.6)),
          ("Доска-клавиша", (26, OFF + 42 + 1.5, Z1 - 1.0)), ("Тележка", (26, OFF + 28 + 4.5, P["Z_TEL"] - 0.8)), ("Пол платформы", (26, OFF + 46, 0.5))], ortho=74)
    shot("b4_razrez", "Со стороны порожка, кожух и моторы у порожка сняты: под лентами по полу свободно для жгутов", (0, OFF - 250, 12), (0, OFF, 12), 50,
         [("Жгут правый", (12, OFF, 2.7)), ("Жгут левый", (-12, OFF, 2.7)), ("Нижняя ветвь ленты, z 7,2", (5, OFF, 7.4)), ("Кнопка узла 1 и её держатель", (P["XK"], OFF, P["Z_KN"])),
          ("Доска-клавиша", (15, OFF, Z1 - 1.0)), ("Боковины, между ними 52 мм", (26, OFF, 10))],
         hide=("Кожух моторов у порожка", "Низ кожуха у порожка", "motor_A", "motor_B", "perehodnik_A", "perehodnik_B", "platforma_B", "shtyk_platforma_A", "salazki_A", "salazki_B", "vint_motora_A", "vint_motora_B", "shtyk_dlinnyj_B"), ortho=62)
    # разрез тележки через винт рисует shema_telezhka.py (blok/img/b5_telezhka.png)
    yv = OFF + P["Y_V"]
    shot("b6_usiki", "Стык ленты узла 1 (тележки сняты): болт М2 в ушке, по обе стороны ушка — усики ленты", (17, OFF + 34, 46), (0, OFF + 3.6, 18.2), 85,
         [("Болт М2 × 5: сверху сквозь тележку в бобышку и оба ушка", (0, yv, P["Z_VG"])), ("Бобышка на ушке Б — входит в гнездо тележки", (0.9, OFF + 5.9, P["Z_BOB"] - 0.9)),
          ("Усик: косынка от ушка к кромке ленты, усиливает стык", (3.6, OFF + 3.4, 17.84)), ("Второй усик — с другой стороны ушка", (-3.6, OFF + 3.4, 17.84)),
          ("Лента", (9.5, OFF + 1.6, 17.84)), ("Доска-клавиша узла 1", (-12, OFF - 1.0, P["Z1"]))],
         hide=tuple("[%s] Тележка" % u for u in uz) + ("[2] ", "Жгут"))
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
