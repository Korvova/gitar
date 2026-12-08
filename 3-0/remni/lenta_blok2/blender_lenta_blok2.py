# Сцена «блок на две тележки с лентой, под печать» (lenta_blok2.py). blender -b -P blender_lenta_blok2.py [-- папка картинок] → lenta_blok2.blend
# Коллекции пронумерованы в порядке сборки: включайте по одной сверху вниз — это и есть сборка. Движения в этой сцене нет (оно — в lenta_kanat/lenta_kanat_blok_stoja.blend).
import bpy, os, math, sys, json, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); A_ = os.path.join(H, "asm"); S_ = os.path.join(H, "stl")
P = json.load(open(os.path.join(A_, "param.json"), encoding="utf-8")); LP = P["loops"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'


def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c


C = [coll(n) for n in ("1 Пол: гнездо и рёбра нижней звёздочки, оси роликов, порог, бобышки, столбик", "2 Нижняя звёздочка, нижние ролики, нижняя лента (38 шагов)", "3 Палуба с рёбрами верхней звёздочки + 4 потайных винта",
                       "4 Верхняя звёздочка, верхние ролики, верхняя лента (31 шаг)", "5 Тележки + по винту (блок уже ходит от руки)", "6 Кронштейн с моторами: квадратные штыки платформ — в гнёзда звёздочек",
                       "7 Четыре винта сбоку")]
C_ST = coll("Стол печати PLA: крупные (слой 0.2)"); C_SM = coll("Стол печати PLA: мелкие (слой 0.12)"); C_SL = coll("Стол печати: ленты PETG")
GREY, DARK, SCR, TAPE = (0.62, 0.64, 0.68, 1), (0.12, 0.12, 0.14, 1), (0.2, 0.2, 0.22, 1), (0.95, 0.55, 0.15, 1)
COL = {"up": (0.62, 0.35, 0.82, 1), "lo": (0.25, 0.45, 0.92, 1)}; RUC = {"up": "ближняя тележка, верхняя лента", "lo": "дальняя тележка, нижняя лента"}


def light(c, k=0.45): return tuple(v + (1 - v) * k for v in c[:3]) + (1,)


def imp(path, name, c, co, loc=None):
    bpy.ops.wm.stl_import(filepath=path); o = bpy.context.selected_objects[0]; o.name = name
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    for cc in list(o.users_collection): cc.objects.unlink(o)
    co.objects.link(o)
    if loc: o.location = loc
    return o


AP = lambda n: os.path.join(A_, n + ".stl")
imp(AP("pol"), "пол", GREY, C[0])
imp(AP("lo_venec"), "звёздочка нижняя (шейкой в гнезде пола)", (0.95, 0.78, 0.15, 1), C[1]); imp(AP("lo_roliki"), "нижние ролики", (0.9, 0.9, 0.92, 1), C[1]); imp(AP("lo_lenta"), "нижняя лента PETG, 38 шагов", TAPE, C[1])
imp(AP("paluba"), "палуба", (0.95, 0.9, 0.55, 1), C[2]); imp(AP("vinty_paluby"), "винты палубы: 4 потайных М2 × 6", SCR, C[2])
imp(AP("up_venec"), "звёздочка верхняя (шейкой в отверстии палубы)", (0.95, 0.78, 0.15, 1), C[3]); imp(AP("up_roliki"), "верхние ролики", (0.9, 0.9, 0.92, 1), C[3]); imp(AP("up_lenta"), "верхняя лента PETG, 31 шаг", (0.98, 0.72, 0.2, 1), C[3])
imp(AP("kronshtejn"), "кронштейн моторов", (0.55, 0.45, 0.75, 1), C[5])
MOT = {"up": [], "lo": []}
for q in ("up", "lo"):
    imp(AP(q + "_tel"), "тележка: " + RUC[q], light(COL[q]), C[4]); imp(AP(q + "_vint"), "винт тележки М2 × 6, " + RUC[q], SCR, C[4])
    MOT[q] = [imp(AP(q + "_motor"), "мотор GB1806, " + RUC[q], DARK, C[5]), imp(AP(q + "_perehodnik"), "переходник, " + RUC[q], (0.45, 0.6, 0.5, 1), C[5]),
              imp(AP(q + "_platforma"), "платформа с квадратным штыком, " + RUC[q], COL[q], C[5]), imp(AP(q + "_vinty_privoda"), "винты привода, " + RUC[q], SCR, C[5])]
imp(AP("vinty_kronshtejna"), "винты кронштейна: 4 потайных М2 × 6 сбоку", (0.85, 0.2, 0.2, 1), C[6])
ST1, ST2, ST3 = (45, -20, 0), (-190, -20, 0), (110, -20, 0)
imp(os.path.join(S_, "STOL_lenta_blok2_PLA_krupnye.stl"), "стол PLA крупные (в файле 3mf — 3 отдельных объекта)", (0.9, 0.6, 0.2, 1), C_ST, ST1)
imp(os.path.join(S_, "STOL_lenta_blok2_PLA_melkie.stl"), "стол PLA мелкие (в файле 3mf — 12 отдельных объектов)", (0.85, 0.7, 0.3, 1), C_SM, ST3)
imp(os.path.join(S_, "STOL_lenta_blok2_lenty_PETG.stl"), "стол PETG: ленты (в файле 3mf — 8 отдельных объектов)", TAPE, C_SL, ST2)
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg); tg.location = (0, 14, 10)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (100, 125, 95); cam.data.clip_start = 1; cam.data.clip_end = 50000; cam.data.lens = 50
trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_blok2.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True; sh.show_specular_highlight = False
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.93, 0.94, 0.96); sc.render.resolution_x, sc.render.resolution_y = 1500, 850
    ALL = C + [C_ST, C_SM, C_SL]; shots = []

    def shot(name, title, view, show, labels, hide=(), lift=0.0):
        for c_ in ALL:
            for o in c_.objects: o.hide_render = (c_ not in show) or any(h in o.name for h in hide)
        for q in MOT:
            for o in MOT[q]: o.location.z = lift
        if view[0] == "persp": cam.data.type = 'PERSP'; cam.data.lens = view[3]; trk.mute = False; cam.location = view[1]; tg.location = view[2]
        else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = view[1]; trk.mute = True; cam.location = (view[2][0], view[2][1], 400); cam.rotation_euler = (0, 0, view[3])
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True)
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": lab})
        for q in MOT:
            for o in MOT[q]: o.location.z = 0.0

    U, L = LP["up"], LP["lo"]; zd0, zd1 = P["ZDK"]; XR = P["X_RO"]
    V = ("persp", (105, 130, 100), (0, 12, 12), 40); VB = ("persp", (-70, -95, 80), (0, 4, 6), 55); VL = ("persp", (60, 120, 110), (0, 12, 4), 40)

    def rb(q, i, r=6.6): a = math.radians(LP[q]["rebra"][i]); return (LP[q]["xs"] + r * math.cos(a), LP[q]["ys"] + r * math.sin(a), LP[q]["z1"])
    shot("s1_pol", "Шаг 1. Пол: всё остальное ставится на него сверху", V, C[:1],
         [("Оси нижних роликов", (XR, L["yr"], L["z1"])), ("Круглое гнездо нижней звёздочки", (L["xs"], L["ys"], 0.6)), ("Рёбра у нижней звёздочки", rb("lo", 1, 8.5)), ("Опоры палубы", (4, 20, zd0)),
          ("Паз «ласточкин хвост» дальней тележки: с этого края открыт — заход тележки", (25.5, P["Y0F"] + 6.55, 0)), ("Столбик под палубу, в него винт", (P["DK_SCR"][3][0], P["DK_SCR"][3][1], zd0)),
          ("Порог: за него встанет задняя стенка кронштейна, на него ляжет край палубы", (0, sum(P["Y_RL"]) / 2, P["Z_RL"]))])
    shot("s1b_rebra", "Пол сзади: круглое гнездо и прижимные рёбра нижней звёздочки (зазор до ленты 0.35 мм, паз под зубья), порог и бобышки под винты кронштейна", VB, C[:1],
         [("Гнездо под шейку звёздочки: глубина 1.9 мм, вокруг буртик", (L["xs"], L["ys"], 0.6)), ("Дуга-стенка и 4 ребра", rb("lo", 2, 8.5)), ("Паз под зубья, над ним скос 45°", rb("lo", 0, 5.9)),
          ("Столбик под палубу", (P["DK_SCR"][3][0], P["DK_SCR"][3][1], zd0)), ("Порог с отверстиями под задние винты", (-P["X_BV"], sum(P["Y_RL"]) / 2, P["Z_RL"])), ("Бобышка под боковой винт", (-21.6, 1, P["Z_RL"]))])
    shot("s2_nizhnyaya_lenta", "Шаг 2. Нижнюю звёздочку вставить шейкой в гнездо пола (зубья — между рёбрами), ролики — на оси; нижнюю ленту (38 шагов) надеть дырками на зубья и обвести вокруг роликов", VL, C[:2],
         [("Звёздочка: шейкой в гнезде, свободно крутится", (L["xs"], L["ys"], 4.2)), ("Ролик", (XR, L["yr"], L["z1"])), ("Ролик", (-XR, L["yr"], L["z1"])), ("Рёбра держат ленту на зубьях", rb("lo", 1, 7.0)),
          ("Концы ленты с флажками: здесь встанет дальняя тележка", (0, P["Y0F"], L["z1"] + 4))])
    shot("s2b_zvezdochka", "Нижняя звёздочка в гнезде пола: сплошная, 8 зубьев; сверху квадратное гнездо — в него войдёт квадратный штык платформы мотора", ("persp", (L["xs"] + 3, L["ys"] - 38, 30), (L["xs"], L["ys"], 2.5), 80), C[:2],
         [("Квадратное гнездо 4.9 мм под штык мотора", (L["xs"], L["ys"], 2.2)), ("Барабан лежит на буртике пола; ниже — шейка в круглом гнезде", (L["xs"] + 4.6, L["ys"] + 1.5, 0.7)), ("Зуб в дырке ленты", (L["xs"] - 3.5, L["ys"] - 4.2, 3.2)),
          ("Ребро: зазор до ленты 0.35 мм", rb("lo", 1, 6.6))])
    shot("s3_paluba", "Шаг 3. Палуба — на опоры пола, 4 потайных винта М2 × 6 заподлицо. Палуба накрывает нижнюю ленту целиком", V, C[:3],
         [("Потайной винт", (P["DK_SCR"][1][0], P["DK_SCR"][1][1], zd1)), ("Потайной винт", (P["DK_SCR"][0][0], P["DK_SCR"][0][1], zd1)), ("Потайной винт", (P["DK_SCR"][2][0], P["DK_SCR"][2][1], zd1)),
          ("Оси верхних роликов", (XR, U["yr"], U["z1"])), ("Паз «ласточкин хвост» ближней тележки: заход с этого края", (25.5, P["Y0N"] + 6.55, zd1)),
          ("Окно над нижней звёздочкой: сюда опустится платформа мотора", (L["xs"], L["ys"], zd1)), ("Отверстие под шейку и рёбра верхней звёздочки", rb("up", 1, 8.5))])
    shot("s3b_paluba_szadi", "Палуба сзади: отверстие под шейку верхней звёздочки и её рёбра; в окне видна нижняя звёздочка с квадратным гнездом", VB, C[:3],
         [("Отверстие под шейку верхней звёздочки, вокруг буртик", (U["xs"], U["ys"], zd1 + 0.3)), ("Дуга-стенка и 3 ребра", rb("up", 1, 8.5)), ("Окно: нижняя звёздочка под палубой, вынуть её нельзя", (L["xs"], L["ys"], zd1)),
          ("Четвёртый винт палубы — в столбик", (P["DK_SCR"][3][0], P["DK_SCR"][3][1], zd1)), ("Край палубы лежит на пороге", (8, -11.2, zd1))])
    shot("s4_verhnyaya_lenta", "Шаг 4. Верхнюю звёздочку вставить шейкой в отверстие палубы, ролики — на оси; верхнюю ленту (31 шаг) надеть на зубья и обвести вокруг роликов", V, C[:4],
         [("Верхняя звёздочка", (U["xs"], U["ys"], U["z1"] - 1.7)), ("Ролик", (XR, U["yr"], U["z1"])), ("Ролик", (-XR, U["yr"], U["z1"])), ("Лента лежит над палубой, рёбра держат её на зубьях", rb("up", 1, 7.0)),
          ("Концы ленты с флажками: здесь встанет ближняя тележка", (0, P["Y0N"], U["z1"] + 4))])
    shot("s5_telezhki", "Шаг 5. Тележки вдвинуть в пазы с открытого края; флажки ленты — в гнездо тележки со стороны ленты, один винт М2 × 6 с торца. Блок уже ходит от руки", V, C[:5],
         [("Ближняя тележка едет по палубе", (0, P["Y0N"] + 6, P["Z_P1"])), ("Дальняя тележка едет по полу", (0, P["Y0F"] + 6, P["Z_P1"])), ("Винт тележки вкручивается с этого торца", (0, P["Y0F"] + 11.6, 6)),
          ("Звёздочки крутятся вслед за тележками — моторов ещё нет", (U["xs"], U["ys"], U["z1"] - 1.7)), ("Между тележками 4.1 мм", (4.5, (P["Y0N"] + 11.6 + P["Y0F"] - 0.8) / 2, P["Z_P1"]))])
    shot("s5c_hvost", "Вид с края грифа, со стороны захода: шип тележки — трапеция в пазу со скосами 45°. Тележку не поднять и не наклонить", ("persp", (140, 34, 9), (0, 34, 9), 110), C[:5],
         [("Ближняя тележка: паз в палубе", (26, P["Y0N"] + 6.55, zd1)), ("Дальняя тележка: паз в полу", (26, P["Y0F"] + 6.55, 0)), ("Палуба", (26, 12, zd1)), ("Пол", (26, 47, -1.2))])
    shot("s6a_shtyk", "Перед шагом 6 (моторы приподняты, кронштейн скрыт): квадратный штык платформы входит в квадратное гнездо звёздочки",
         ("persp", (-48, -78, 52), (0, -1, 13), 60), C[:6],
         [("Квадратный штык 4.6 мм, конец со скосом", (U["xs"], U["ys"], U["z1"] - 3.2 + 9)), ("Квадратное гнездо верхней звёздочки", (U["xs"], U["ys"], U["z1"] - 1.7)), ("Платформа с длинной шейкой пройдёт в окно палубы", (L["xs"], L["ys"], zd1 + 9)),
          ("Гнездо нижней звёздочки видно в окне", (L["xs"], L["ys"], zd1)), ("Переходник на роторе", (U["xs"], U["ys"] - 11, 20 + 9))], hide=("кронштейн моторов",), lift=9.0)
    shot("s6_kronshtejn", "Шаг 6. Кронштейн с моторами опустить сверху: квадратные штыки входят в гнёзда звёздочек (ротор довернуть пальцем — спереди кронштейн открыт)", V, C[:6],
         [("Моторы привинчены к навесу сверху, 6 × М2 на мотор", (U["xs"], U["ys"], P["Z_ST"] + 2.5)), ("Спереди кронштейн открыт: ротор можно довернуть пальцем", (U["xs"], U["ys"] + 11, 18)),
          ("Боковая стенка стоит снаружи бобышки пола", (26, -6, 12))])
    shot("s7_vinty", "Шаг 7. Четыре потайных винта М2 × 6 сбоку: два сзади и по одному с боков — блок переворачивать не надо", ("persp", (95, -105, 60), (0, -4, 12), 55), C[:7],
         [("Винт сзади", (P["X_BV"], P["Y_BK0"], P["Z_HV"])), ("Винт сзади", (-P["X_BV"], P["Y_BK0"], P["Z_HV"])), ("Винт сбоку (такой же — с другой стороны)", (26, sum(P["Y_SB"]["1"]) / 2, P["Z_HV"]))])
    shot("s8_gotovo", "Готовый блок: %.1f × 52 мм; два таких блока зеркально — четыре пальца, %.1f мм" % (P["Y_MIR"] - P["Y_FL0"], 2 * (P["Y_MIR"] - P["Y_FL0"])), V, C[:7],
         [("Кронштейн с двумя моторами", (0, -3, P["Z_ST"] + 2.5)), ("Ближняя тележка", (0, P["Y0N"] + 6, P["Z_P1"])), ("Дальняя тележка", (0, P["Y0F"] + 6, P["Z_P1"])), ("Верхние ролики", (XR, U["yr"], U["z1"]))])
    shot("s8b_sverhu", "Вид сверху", ("top", 90, (0, 16.5), math.radians(90)), C[:7],
         [("Кронштейн с двумя моторами", (0, -3, P["Z_ST"] + 2.5)), ("Ближняя тележка", (0, P["Y0N"] + 6, P["Z_P1"])), ("Дальняя тележка", (0, P["Y0F"] + 6, P["Z_P1"]))])
    s1, s2, s3 = P["stol_krup"], P["stol_lenty"], P["stol_melk"]; M1 = {m[0]: m for m in P["mesto_krup"]}; M3 = {}
    for m in P["mesto_melk"]: M3.setdefault(m[0], m)
    shot("s0_stol_krupnye", "Стол PLA, крупные детали (слой 0.2): %.0f × %.0f мм, высота %.1f мм — 3 отдельных объекта" % tuple(s1), ("persp", (ST1[0] + s1[0] / 2 + 85, ST1[1] - 125, 175), (ST1[0] + s1[0] / 2, ST1[1] + s1[1] / 2, 8), 50), [C_ST],
         [("Пол", (ST1[0] + M1["pol"][1], ST1[1] + M1["pol"][2], 6)), ("Кронштейн вверх ногами (навесом на стол)", (ST1[0] + M1["kronshtejn_vverh_nogami"][1], ST1[1] + M1["kronshtejn_vverh_nogami"][2], 46)),
          ("Палуба", (ST1[0] + M1["paluba"][1], ST1[1] + M1["paluba"][2], 3))])
    shot("s0_stol_melkie", "Стол PLA, мелкие детали (слой 0.12): %.0f × %.0f мм, высота %.1f мм — 12 отдельных объектов" % tuple(s3), ("persp", (ST3[0] + s3[0] / 2 + 35, ST3[1] - 105, 125), (ST3[0] + s3[0] / 2, ST3[1] + s3[1] / 2 - 2, 4), 50), [C_SM],
         [("Тележка ближняя (площадкой на стол)", (ST3[0] + M3["telezhka_blizhnyaya"][1], ST3[1] + M3["telezhka_blizhnyaya"][2], 11)), ("Тележка дальняя", (ST3[0] + M3["telezhka_dalnyaya"][1], ST3[1] + M3["telezhka_dalnyaya"][2], 20)),
          ("2 переходника", (ST3[0] + M3["perehodnik"][1], ST3[1] + M3["perehodnik"][2], 5)), ("Платформа короткая — под верхнюю ленту", (ST3[0] + M3["platforma_korotkaya_verhnyaya_lenta"][1], ST3[1] + M3["platforma_korotkaya_verhnyaya_lenta"][2], 8)),
          ("Платформа с длинной шейкой — под нижнюю ленту", (ST3[0] + M3["platforma_dlinnaya_nizhnyaya_lenta"][1], ST3[1] + M3["platforma_dlinnaya_nizhnyaya_lenta"][2], 15)),
          ("2 звёздочки, зубьями на стол, шейкой вверх", (ST3[0] + M3["zvezdochka"][1], ST3[1] + M3["zvezdochka"][2], 6)), ("4 ролика", (ST3[0] + M3["rolik"][1] + 20, ST3[1] + M3["rolik"][2], 5))])
    shot("s0_stol_lenty", "Стол печати PETG, ленты плашмя флажками вверх: 4 длины по 31 шагу и 4 по 38 шагов (зарубок 0 / 1 / 2 / 3 — чем больше, тем длиннее)", ("top", 175, (ST2[0] + s2[0] / 2, ST2[1] + s2[1] / 2), 0.0), [C_SL],
         [("31 шаг — верхняя лента (ближняя тележка)", (ST2[0] + 62, ST2[1] + 14, 1)), ("38 шагов — нижняя лента (дальняя тележка)", (ST2[0] + 76, ST2[1] + 62, 1)), ("Флажок Б с колышком", (ST2[0] + 125, ST2[1] + 5, 3))])
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rendered")
