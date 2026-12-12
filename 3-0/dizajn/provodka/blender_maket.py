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
          ("Лента", (9.0, 2.4, ZM - P["R"] - 0.2)), ("Передний столбик ролика, два винта М2 снизу", (-XR, P["Y_ST1"], 11.0)), ("Основа: пол и спинка одной деталью", (-23.0, P["Y_POL"], 0.0)),
          ("Упор хода тележки", (P["X_UP"] + 0.3, P["Y_UP"] - 0.6, P["Z_UP"])), ("Шайба с винтом М2: звёздочка не сходит с оси", (XR, P["Y_PIN"] + P["SH_T"], ZM - 3.0)),
          ("Тележка Б, плавающая — сменная, под тот же винт", (SDV.x, SDV.y + 1.0, ZT + SDV.z))])
    shot("m2_bez_doski", "Доска и тележка сняты: кнопка на спинке, гребни под доску, стык ленты с болтом", (-46, 80, 78), (0, -1.0, 11), 50,
         [("Кнопка 6 × 3 × 4,3: ножки в двух отверстиях спинки", (P["XK"], P["Y_K2"] + 1.6, P["Z_KN"] + 1.75)), ("Колонна с гребнем: на гребнях качается доска", (P["X_KOL"] + 1.2, P["Y_OS"], Z0)),
          ("Гребень, упор и шип концевой опоры", (-25.2, P["Y_OS"] + 1.2, Z0)), ("Ролик на трубке основы", (-XR, 0.5, ZM + P["R"])), ("Звёздочка на оси основы", (XR, 0.8, ZM + P["R"] + 0.6)),
          ("Ушко ленты с бобышкой и винтом, по бокам усики", (0.3, P["Y_V"] + 1.2, P["Z_BOB"])), ("Шейка звёздочки Ø7: над ней проходят ушки и кончик винта", (XR, 5.0, ZM + P["NECK_R"])),
          ("Спинка: печатается на столе этой гранью вниз", (12.0, P["Y_SP0"] + 0.5, P["Z_SP"]))], hide=(kl, tel, telf))
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
