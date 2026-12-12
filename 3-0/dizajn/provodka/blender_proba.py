# Пробный узел клавиши (klavisha_proba.py, средняя пара) в Blender: детали из proba/*.stl, анимация нажатия, картинки.
# Запуск: blender -b -P blender_proba.py [-- папка картинок]  → proba/klavisha_proba.blend
# Анимация (узел А, клавиша со скосом): кадры 1–47 — нажатие посередине доски, 47–52 — тележка уезжает к крайней струне (x = 21), 52–98 — нажатие там.
import bpy, bmesh, os, sys, json, math, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "proba"); P = json.load(open(os.path.join(D, "param.json"), encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
Z0, Z1, Y_OS, TH, XK, YS = P["Z0"], P["Z1"], P["Y_OS"], P["TH"], P["XK"], P["Y_SR"]; SER = (0.8, 0.8, 0.82); KRASN = (0.95, 0.1, 0.08)


def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m


def det(fajl, imya, rgb):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, fajl + ".stl")); o = bpy.context.selected_objects[0]; o.name = imya; o.data.materials.append(mat(imya, rgb)); return o


osn = det("osnovanie", "Основание: концевые опоры и держатель пары", (0.3, 0.32, 0.37))
kl = det("klavisha_A", "Клавиша А", (0.05, 0.42, 0.16)); klB = det("klavisha_B", "Клавиша Б (та же, повёрнута)", (0.1, 0.5, 0.3)); tel = det("telezhka", "Тележка-пробник со ступенькой", (0.55, 0.42, 0.24))
knA = det("knopka_A", "Кнопка А 6 × 3 × 4,3", (0.1, 0.14, 0.75)); knB = det("knopka_B", "Кнопка Б 6 × 3 × 4,3", (0.1, 0.14, 0.75)); sht = det("shtok_A", "Шток кнопки А", SER); shtB = det("shtok_B", "Шток кнопки Б", SER)
os_ = bpy.data.objects.new("Ось качания доски А", None); sc.collection.objects.link(os_); os_.empty_display_size = 2; pt = mathutils.Vector((0, Y_OS, Z0)); os_.location = pt
kl.parent = os_; kl.matrix_parent_inverse = mathutils.Matrix.Translation(-pt)
me = bpy.data.meshes.new("палец"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0); bm.to_mesh(me); bm.free(); me.materials.append(mat("палец", (0.93, 0.72, 0.6)))
for p in me.polygons: p.use_smooth = True
pal = bpy.data.objects.new("Палец (показ)", me); sc.collection.objects.link(pal); pal.scale = (4.2, 5.0, 9.0)
msh = sht.data.materials[0]; pl_t = (P["Y_ST1"] - Y_OS) * TH                                             # на столько опускается доска под ступенькой тележки у щелчка
SHAGI = [(0, "v"), (8, "k"), (14, "o"), (24, "n"), (32, "n"), (40, "k"), (46, "v")]                     # v — палец над тележкой, k — коснулся, o — тележка легла на доску, n — нажато


def pokaz(xc, f0):
    A0 = P["A0"]                                                                                        # в покое доска повёрнута передним краем вверх (запас), тележка лежит на ней
    for df, st in SHAGI:
        f = f0 + df; a = A0 - TH if st == "n" else A0
        R = mathutils.Matrix.Translation(pt) @ mathutils.Matrix.Rotation(a, 4, 'X') @ mathutils.Matrix.Translation(-pt)
        tel.matrix_world = R @ mathutils.Matrix.Translation((xc, 0, 0)); tel.keyframe_insert("location", frame=f); tel.keyframe_insert("rotation_euler", frame=f)
        os_.rotation_euler = (a, 0, 0); os_.keyframe_insert("rotation_euler", frame=f)
        sht.location = (0, -P["KN_HOD"] if st == "n" else 0.0, 0); sht.keyframe_insert("location", frame=f)
        msh.diffuse_color = (*(KRASN if st == "n" else SER), 1); msh.keyframe_insert("diffuse_color", frame=f)
        zp = P["Z_TEL"] + 9.0 + (3.0 if st == "v" else 0.0) + (P["Y_ST1"] + 0.3 - Y_OS) * math.sin(a)
        pal.location = (xc, P["Y_ST1"] + 0.3, zp); pal.keyframe_insert("location", frame=f)


pokaz(0.0, 1); pokaz(21.0, 52)
sc.frame_start, sc.frame_end = 1, 98; sc.render.fps = 24; sc.frame_set(1)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 5000
trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam; cam.location = (58, 78, 66); tg.location = (0, YS, 10); cam.data.lens = 50
w = bpy.data.worlds.new('фон'); w.color = (0.05, 0.05, 0.055); sc.world = w
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "klavisha_proba.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True); sc.render.resolution_x, sc.render.resolution_y = 1500, 900; shots = []

    def shot(name, title, frame, loc, target, lens, labels, sdvig=(), hide=()):
        sc.frame_set(frame)
        for o, d in sdvig: o.delta_location = d
        for o in hide: o.hide_render = True
        cam.location = loc; tg.location = target; cam.data.lens = lens; bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True)
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        for o, d in sdvig: o.delta_location = (0, 0, 0)
        for o in hide: o.hide_render = False
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": lab})

    yB = 2 * YS                                                                                         # y → yB − y: место узла Б
    shot("p1_sobrano", "Пробный узел v3 под кнопку 6 × 3 × 4,3: средняя пара, ширина 52 мм", 1, (62, 84, 72), (0, YS, 10), 50,
         [("Клавиша А в покое чуть повёрнута передним краем вверх — запас, кнопка держит её без зазора", (12, 1.5, Z1)), ("Клавиша Б: та же деталь, повёрнута на 180°", (12, yB - 0.5, Z1)),
          ("Тележка-пробник: зуб в пазу доски — вверх не снимается", (0, 5, P["Z_TEL"] - 0.8)), ("Концевая опора — пластина в габарите 52: гребень и шип, упора нет", (26, 3.0, 12)),
          ("Между досками 4 мм — как у средней пары в платформе", (-20, YS, Z1))], hide=(pal,))
    shot("p2_razobrano", "Клавиши сняты: кнопки сидят прямо на стенках, ножками в отверстия каплей; тележка надевается с торца доски", 1, (44, 66, 84), (0, YS, 15), 50,
         [("Кнопка А: шток смотрит на палку доски А", (XK, P["Y_SH"] - 0.6, P["Z_KN"] + 0.7)), ("Кнопка Б — так же, развёрнута к доске Б", (-XK, yB - P["Y_SH"] + 0.6, P["Z_KN"] + 0.7)),
          ("Стенка кнопки А: два отверстия каплей под ножки, шаг 7,5", (XK + P["N_SHAG"] / 2 + 0.9, P["Y_K2"] - 0.5, P["Z_KAR"])), ("Полка под корпусом кнопки", (XK - 4.0, P["Y_K1"] + 0.1, P["Z_POLKA"])),
          ("Палка доски А: 6,3 × 1,9 мм", ((P["PL_X0"] + P["PL_X1"]) / 2, P["Y_Z"] + 1.9, P["Z_KN"] + 11.5)), ("Опора задней кромки доски А — козырёк над кнопкой Б", (5.0, Y_OS, Z0)),
          ("Тележка надета на доску с торца", (18, 5, P["Z_TEL"] + 10.5))],
         sdvig=((os_, (0, 0, 11)), (klB, (0, 0, 11)), (tel, (18, 0, 11))), hide=(pal,))
    shot("p3_nazhato", "Нажато у крайней струны: тележка давит ступенькой на доску, палка вдавила шток — щелчок", 78, (76, 70, 58), (6, YS + 2, 13), 55,
         [("Палец", (21, 1.5, P["Z_TEL"] + 6)), ("Тележка у края хода, x = 21", (21, 5.5, P["Z_TEL"] - 1.0)), ("Доска А повернулась вниз на %s° от покоя" % ("%.1f" % math.degrees(TH)).replace(".", ","), (2, 0.5, Z1)),
          ("Кнопка стоит в 24 мм от тележки — срабатывает так же", (XK, P["Y_Z"], Z0 + 0.5))])
    sc.frame_set(52); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 17.0
    shot("p4_zub", "Вид с торца доски: зуб тележки в пазу — вверх её не поднять, по доске ездит свободно", 52, (200, -1.3, 20.6), (0, -1.3, 20.6), 50,
         [("Зуб на задней стенке тележки", (26, P["Y_Z"] + 0.3, Z1 - 0.9)), ("Паз вдоль задней грани доски; его верхняя грань не пускает зуб вверх", (26, P["Y_Z"] + 0.6, Z1 - 0.45)),
          ("Ступенька: ею тележка давит на доску", (26, 0.3, Z1 + 0.45)), ("Паз в торце доски под шип опоры", (26, -1.5, Z1 - 1.6)), ("Тележка", (26, 5.0, Z1 - 0.5)),
          ("Доска", (26, 1.2, Z1 - 1.2))], hide=(pal, klB, knA, knB, sht, shtB))
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
