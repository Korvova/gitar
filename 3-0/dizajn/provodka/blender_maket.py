# Макет «лента + тележка + кнопка» (maket.py) в Blender: детали из maket/*.stl, картинки с подписями.
# Запуск: blender -b -P blender_maket.py [-- папка картинок]  → maket/maket.blend
# В сцене собран вариант с тележкой А (на болте). Тележка Б (плавающая) со своим положением винта лежит рядом, перед макетом.
import bpy, os, sys, json, math, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "maket"); P = json.load(open(os.path.join(D, "param.json"), encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
XR, ZM, Z0, Z1, ZT = P["XR"], P["ZM"], P["Z0"], P["Z1"], P["Z_TEL"]


def det(fajl, imya, rgb):
    bpy.ops.wm.stl_import(filepath=os.path.join(D, fajl + ".stl")); o = bpy.context.selected_objects[0]; o.name = imya
    m = bpy.data.materials.new(imya); m.diffuse_color = (*rgb, 1); o.data.materials.append(m); return o


SER, LEN = (0.78, 0.79, 0.82), (0.12, 0.12, 0.13)
osn = det("osnova", "Основа: пол, спинка, оси, опоры доски", (0.3, 0.32, 0.37)); stp = det("stolbik", "Передний столбик ролика", (0.42, 0.44, 0.5)); shb = det("shajba", "Шайба на оси звёздочки", (0.85, 0.6, 0.15))
zv = det("zvezdochka", "Звёздочка с ручкой", (0.85, 0.6, 0.15)); rol = det("rolik", "Ролик", (0.6, 0.62, 0.66)); kl = det("klavisha", "Доска-клавиша", (0.05, 0.42, 0.16))
kn = det("knopka", "Кнопка 6 × 3 × 4,3", (0.1, 0.14, 0.75)); sht = det("shtok", "Шток кнопки", SER)
vt = det("vtulka", "Втулка с буртиком на болте крепления доски", (0.95, 0.35, 0.05)); bt = det("bolt", "Болт М2 × 8 крепления доски", SER)
tel = det("telezhka", "Тележка А (на болте)", (0.69, 0.55, 0.34)); vn = det("vint", "Винт М2 × 5 тележки А", SER)
uA = det("ushkoA", "Конец ленты А с ушком", LEN); uB = det("ushkoB", "Конец ленты Б с ушком и бобышкой", LEN); sA = det("usikA", "Усик ленты А", LEN); sB = det("usikB", "Усик ленты Б", LEN); ln = det("lenta", "Лента", LEN)
telf = det("telezhka_f", "Тележка Б (плавающая), сменная", (0.55, 0.62, 0.3)); vnf = det("vint_f", "Винт М2 × 5: так он стоит с тележкой Б", SER)
SDV = mathutils.Vector((-11.0, 13.5, -(Z0 - P["ZAZ_T"]) + P["Z_N"]))                                    # тележка Б лежит на столе перед макетом
telf.location = SDV; vnf.hide_render = True; vnf.hide_viewport = True                                   # её винт показан только на разрезе (shema_maket.py)
stol = bpy.data.meshes.new("стол"); stol.from_pydata([(-70, -40, P["Z_N"]), (70, -40, P["Z_N"]), (70, 60, P["Z_N"]), (-70, 60, P["Z_N"])], [], [(0, 1, 2, 3)])
so = bpy.data.objects.new("Стол", stol); sc.collection.objects.link(so); ms = bpy.data.materials.new("стол"); ms.diffuse_color = (0.16, 0.16, 0.17, 1); stol.materials.append(ms)

tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 5000
trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam; cam.location = (60, 85, 62); tg.location = (0, 2, 9); cam.data.lens = 50
w = bpy.data.worlds.new('фон'); w.color = (0.05, 0.05, 0.055); sc.world = w
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "maket.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True); sc.render.resolution_x, sc.render.resolution_y = 1500, 900; shots = []

    def shot(name, title, loc, target, lens, labels, hide=()):
        for o in hide: o.hide_render = True
        cam.location = loc; tg.location = target; cam.data.lens = lens; bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True)
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        for o in hide: o.hide_render = False
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": lab})

    shot("m1_sobrano", "Макет: один узел платформы без мотора. Ширина 52 мм, от стола до верха тележки 25 мм", (62, 88, 60), (0, 2.5, 9), 50,
         [("Ручка на звёздочке: крутить — тележка едет", (XR, 12.0, ZM + P["KN_R"])), ("Тележка А, привинчена к ушкам ленты винтом М2 × 5", (0.5, 0.5, ZT)), ("Доска-клавиша (та же, что в пробе)", (-13, -1.0, Z1 + 0.2)),
          ("Лента", (9.0, 2.4, ZM - P["R"] - 0.2)), ("Передний столбик ролика, обрезан до 13,7; два винта М2 снизу", (-XR, P["Y_ST1"], 9.0)), ("Основа: пол и спинка одной деталью", (-23.0, P["Y_POL"], 0.0)),
          ("Упор хода тележки", (P["X_UP"] + 0.3, P["Y_UP"] - 0.6, P["Z_UP"])), ("Шайба с винтом М2: звёздочка не сходит с оси", (XR, P["Y_PIN"] + P["SH_T"], ZM - 3.0)),
          ("Тележка Б, плавающая — сменная, под тот же винт", (SDV.x, SDV.y + 1.0, ZT + SDV.z))])
    shot("m2_bez_doski", "Доска и тележка сняты: кнопка на спинке, гребни под доску, стык ленты с болтом", (-46, 80, 78), (0, -1.0, 11), 50,
         [("Кнопка 6 × 3 × 4,3: ножки в двух отверстиях спинки", (P["XK"], P["Y_K2"] + 1.6, P["Z_KN"] + 1.75)), ("Колонна с гребнем: на гребнях качается доска", (P["X_KOL"] + 1.2, P["Y_OS"], Z0)),
          ("Гребень, упор и шип концевой опоры", (-25.2, P["Y_OS"] + 1.2, Z0)), ("Ролик: ленту держит задняя половина, передняя ниже на 0,64 мм", (-XR, 1.2, ZM + 4.3)), ("Звёздочка на оси основы", (XR, 0.8, ZM + P["R"] + 0.6)),
          ("Ушко ленты с бобышкой и винтом, по бокам усики", (0.3, P["Y_V"] + 1.2, P["Z_BOB"])), ("Шейка звёздочки Ø6,8: над ней проходят ушки и кончик винта", (XR, 5.0, ZM + P["NECK_R"])),
          ("Спинка: печатается на столе этой гранью вниз", (12.0, P["Y_SP0"] + 0.5, P["Z_SP"])), ("Болт со втулкой в бобышке основы: на втулку надевается язычок доски", (P["X3"], P["Y_G3"] + 0.4, P["Z3"] + 2.0))],
         hide=(kl, tel, telf))
    x3, z3, yg = P["X3"], P["Z3"], P["Y_G3"]
    shot("m6_kreplenie_doski", "Крепление доски: болт спереди сквозь щель в язычке, на болте втулка с буртиком", (-36, 60, 23), (-7.0, -3.0, 11.0), 72,
         [("Болт М2 × 8: затягивается до упора, зазоры задаёт втулка", (x3, yg + P["T_BT"] + P["V3_GOL"], z3)), ("Буртик втулки Ø5 — упор: дальше доска вверх не повернётся", (x3 + 1.6, yg + 0.4, z3 + 1.8)),
          ("Язычок доски расширен влево; в нём щель под втулку", (x3 + 3.2, -3.1, 13.0)), ("«Ботик» под щелью: за него втулка не пускает доску вверх", (x3 + 1.0, -3.5, P["Z_B3"] + 0.6)),
          ("Нижняя ветвь ленты: буртик над ней на 0,5 мм", (5.0, 2.5, ZM - P["R"] - 0.2)), ("Верхняя ветвь ленты", (7.0, 2.5, ZM + P["R"] + 0.3)), ("Пол целый", (2.0, 6.5, P["Z_N"] + 3.0))], hide=(telf,))
    xl, xr = P["XY3"] - P["ZAZ_N"], P["PL_X1"] + P["ZAZ_N"]
    shot("m7_pazy_yazychka", "Направляющие язычка: доска опускается сверху, язычок сам встаёт в паз между двумя столбиками", (-34, 64, 44), (-7.0, -3.0, 9.0), 70,
         [("Столбик-ребро от спинки", (xl - 0.7, -4.5, P["NAP_ZT"])), ("Столбик от полки кнопки", (xr + 0.7, -4.5, P["NAP_ZT"])),
          ("Заходные фаски: язычок не надо ловить", (xl - 0.3, -3.3, P["NAP_ZT"] - 0.4)), ("Губа-клин: дальше покоя доска вверх не поворачивается", (xr - 0.3, P["Y_LIP"] + 0.6, P["NAP_Z1"] + 1.0)),
          ("Язычок доски между столбиками, по бокам по 0,2 мм", ((xl + xr) / 2 + 2.5, -3.1, 8.9)), ("Болт со втулкой — единственный крепёж доски", (x3, yg + P["T_BT"] + P["V3_GOL"], z3)),
          ("Нижняя ветвь ленты", (6.0, 2.5, ZM - P["R"] - 0.2))], hide=(telf, tel, vn, uA, uB, sA, sB))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 13.0
    shot("m8_torec_bez_shcheli", "Вид с торца: под задней кромкой доски сплошная стенка, щели нет", (300, -3.6, 18.9), (0, -3.6, 18.9), 50,
         [("Упор хода тележки и задняя стенка гнезда доски — одним куском", (26.0, -6.4, 19.2)), ("Здесь была щель — заполнена", (26.0, -4.95, 18.0)),
          ("За доской 0,15 мм, под ней 0,2 мм — чтобы качалась", (26.0, -5.07, 19.6)), ("Гребень: на нём качается доска", (26.0, P["Y_OS"], Z0 - 0.1)),
          ("Упор и шип в пазу торца доски", (26.0, -2.2, 19.3)), ("Доска-клавиша", (26.0, 0.5, 20.6))], hide=(telf, tel, vn, uA, uB, sA, sB, zv, shb))
    cam.data.type = 'PERSP'
    # --- вторая сцена: тележка Б стоит на месте у края хода, над звёздочкой; анимация нажатия (кадры 1–60) → maket/maket_B_nad_zvezdochkoj.blend ---
    import bmesh
    XT = P["TRAVEL"]; T = mathutils.Matrix.Translation; TH_M, A0 = P["TH_M"], P["A0"]; H_PL = P["KN_HOD"] / P["TH"]
    for o in (tel, vn, sA, sB): o.hide_render = True; o.hide_viewport = True                            # тележка А с её винтом убраны; усики у края огибают звёздочку — не показаны
    for o in (uA, uB, vnf): o.location = (XT, 0, 0)
    vnf.hide_render = False; vnf.hide_viewport = False; vnf.name = "Винт М2 × 5: головка сидит на бобышке, стоит на месте"
    c = mathutils.Vector((XR, 0, ZM)); zv.matrix_world = T(c) @ mathutils.Matrix.Rotation(XT / P["RN"], 4, 'Y') @ T(-c) @ zv.matrix_world
    pt = mathutils.Vector((0, P["Y_OS"], Z0)); os_ = bpy.data.objects.new("Ось качания доски", None); sc.collection.objects.link(os_); os_.empty_display_size = 2; os_.location = pt
    for o in (kl, telf): o.parent = os_; o.matrix_parent_inverse = T(-pt)
    telf.location = (XT, 0, 0); telf.name = "Тележка Б (плавающая) над звёздочкой"
    me = bpy.data.meshes.new("палец"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0); bm.to_mesh(me); bm.free()
    mp = bpy.data.materials.new("палец"); mp.diffuse_color = (0.93, 0.72, 0.6, 1); me.materials.append(mp)
    for q in me.polygons: q.use_smooth = True
    pal = bpy.data.objects.new("Палец (показ)", me); sc.collection.objects.link(pal); pal.scale = (4.2, 5.0, 9.0); msh = sht.data.materials[0]
    for f, nz, vv in ((1, 0.0, 3.0), (10, 0.0, 0.0), (22, 1.0, 0.0), (38, 1.0, 0.0), (50, 0.0, 0.0), (60, 0.0, 3.0)):   # nz — нажато (1 — до упора кнопки), vv — палец над тележкой
        th = nz * TH_M; os_.rotation_euler = (-th, 0, 0); os_.keyframe_insert("rotation_euler", frame=f)
        sht.location = (0, -min(H_PL * th, P.get("KN_MAX", 0.35)), 0); sht.keyframe_insert("location", frame=f)
        msh.diffuse_color = ((0.95, 0.1, 0.08, 1) if th >= P["TH"] else (*SER, 1)); msh.keyframe_insert("diffuse_color", frame=f)
        pal.location = (XT, 0.3, ZT - P["ZAZ_T"] + 9.0 + vv - (0.3 - P["Y_OS"]) * (th - A0)); pal.keyframe_insert("location", frame=f)
    sc.frame_start, sc.frame_end = 1, 60; sc.render.fps = 24; sc.frame_set(30); cam.location = (66, 52, 40); tg.location = (17, 1.5, 15.5); cam.data.lens = 70
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "maket_B_nad_zvezdochkoj.blend")); print("saved B")
    shot("m5_B_nad_zvezdochkoj", "Тележка Б у края хода, над звёздочкой, нажата до упора кнопки: лента и винт на месте", (66, 52, 40), (17, 1.5, 15.5), 70,
         [("Тележка Б лежит на доске и опускается вместе с ней", (XT - 1.5, -1.0, ZT - P["ZAZ_T"])), ("Палец", (XT, 0.3, ZT + 8.0)), ("Доска-клавиша", (6.0, 0.5, Z1)),
          ("Головка винта в кармане тележки: винт и ушки ленты стоят", (XT, P["Y_V"] + 1.6, P["Z_VGF"] - 0.3)), ("Лента лежит на звёздочке", (XR + 3.6, 1.5, ZM + 3.0)),
          ("Шейка звёздочки", (XR, 5.0, ZM + P["NECK_R"] - 0.3)), ("Упор хода тележки", (P["X_UP"] + 0.3, P["Y_UP"] - 0.6, P["Z_UP"]))])
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
