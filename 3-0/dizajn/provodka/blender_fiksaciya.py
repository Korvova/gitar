# Два варианта крепления доски-клавиши (fiksaciya.py) на макете: В1 «язычок до пола, винт снизу» и В2 «шпильки с боков» (стоит рядом, сдвинут на 50 мм).
# Запуск: blender -b -P blender_fiksaciya.py [-- папка картинок]  → maket/fiks/fiksaciya.blend
import bpy, os, sys, json, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "maket"); F = os.path.join(D, "fiks")
P = json.load(open(os.path.join(D, "param.json"), encoding="utf-8")); Q = json.load(open(os.path.join(F, "param.json"), encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
XR, ZM, Z0, Z1, ZT, SD = P["XR"], P["ZM"], P["Z0"], P["Z1"], P["Z_TEL"], 50.0
SER, KR = (0.78, 0.79, 0.82), (0.95, 0.35, 0.05)


def det(papka, fajl, imya, rgb, dy=0.0, dx=0.0):
    bpy.ops.wm.stl_import(filepath=os.path.join(papka, fajl + ".stl")); o = bpy.context.selected_objects[0]; o.name = imya; o.location = (dx, dy, 0)
    m = bpy.data.materials.new(imya); m.diffuse_color = (*rgb, 1); o.data.materials.append(m); return o


def obshchee(dy, pref):
    return [det(D, "knopka", pref + "Кнопка 6 × 3 × 4,3", (0.1, 0.14, 0.75), dy), det(D, "shtok", pref + "Шток кнопки", SER, dy), det(D, "rolik", pref + "Ролик", (0.6, 0.62, 0.66), dy),
            det(D, "stolbik", pref + "Передний столбик ролика", (0.42, 0.44, 0.5), dy), det(D, "telezhka", pref + "Тележка", (0.69, 0.55, 0.34), dy, 12.0),
            det(D, "lenta", pref + "Лента", (0.12, 0.12, 0.13), dy)]


v1 = [det(F, "osnova_v1", "В1 Основа: в полу прорезь под винт", (0.3, 0.32, 0.37)), det(F, "klavisha_v1", "В1 Доска-клавиша: язычок до пола с башмаком", (0.05, 0.42, 0.16)),
      det(F, "vint_v1", "В1 Винт М2 × 6 снизу в башмак", KR)] + obshchee(0.0, "В1 ")
zv1 = [det(D, "zvezdochka", "В1 Звёздочка с ручкой", (0.85, 0.6, 0.15)), det(D, "shajba", "В1 Шайба", (0.85, 0.6, 0.15))]
v2 = [det(F, "osnova_v2", "В2 Основа: отверстия под шпильки с боков", (0.3, 0.32, 0.37), SD), det(F, "klavisha_v2", "В2 Доска-клавиша: два ушка снизу", (0.05, 0.42, 0.16), SD),
      det(F, "shpilka_L", "В2 Шпилька левая Ø0,8", KR, SD), det(F, "shpilka_P", "В2 Шпилька правая Ø0,8", KR, SD)] + obshchee(SD, "В2 ")
zv2 = [det(D, "zvezdochka", "В2 Звёздочка с ручкой", (0.85, 0.6, 0.15), SD), det(D, "shajba", "В2 Шайба", (0.85, 0.6, 0.15), SD)]
v3 = [det(F, "osnova_v3", "В3 Основа: бобышка под болт рядом с кнопкой", (0.3, 0.32, 0.37), -SD), det(F, "klavisha_v3", "В3 Доска-клавиша: щель в язычке, под ней ботик", (0.05, 0.42, 0.16), -SD),
      det(F, "vint_v3", "В3 Болт М2 × 8 спереди", KR, -SD)] + obshchee(-SD, "В3 ")
zv3 = [det(D, "zvezdochka", "В3 Звёздочка с ручкой", (0.85, 0.6, 0.15), -SD), det(D, "shajba", "В3 Шайба", (0.85, 0.6, 0.15), -SD)]
tg = bpy.data.objects.new("ц", None); sc.collection.objects.link(tg)
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 5000
trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam; cam.location = (-40, 58, 26); tg.location = (-5, -3, 8); cam.data.lens = 60
w = bpy.data.worlds.new('фон'); w.color = (0.05, 0.05, 0.055); sc.world = w
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(F, "fiksaciya.blend")); print("saved")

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

    xs, ys = Q["X_S"], Q["Y_S"] + Q["DY_POK"]
    shot("f1_v1_yazychok", "Вариант 1 с лентой: язычок доски продлён до пола и проходит за кромкой ленты, снизу в него вкручен винт", (-44, 56, 24), (-4, -3, 8.5), 62,
         [("Язычок доски продлён до пола", (xs - 2.0, Q["Y_UT"], 8.6)), ("Башмак на конце язычка: в него снизу вкручен винт М2 × 6", (xs + 1.5, Q["Y_BSH"] + Q["DY_POK"], Q["Z_H0"] + Q["H_BSH"] - 0.6)),
          ("Кнопка стоит как была", (P["XK"] - 2.5, P["Y_K1"] + 0.1, P["Z_KN"] + 1.6)), ("Доска-клавиша лежит на гребнях и качается, как сейчас", (-16.0, 1.5, Z1)),
          ("Пол: под башмаком прорезь, в ней ходит винт (см. вид снизу)", (xs + 4.5, 4.5, P["Z_N"] + 3.0))], hide=v2 + zv2 + v3 + zv3)
    shot("f2_v1_snizu", "Вариант 1, вид снизу: головка винта в кармане пола — доску не поднять и вбок не сдвинуть", (-24, 30, -52), (xs + 1.0, -2.0, -2.0), 70,
         [("Головка винта М2 × 6 утоплена в карман, из низа плиты не выступает", (xs, ys, P["Z_N"])), ("Прорезь 2,3 × 5 мм: при нажатии винт идёт по ней на 1,2 мм", (xs, Q["PR_Y0"] + 0.6, P["Z_N"])),
          ("Конец прорези — упор: вверх от покоя доска поворачивается не больше чем на 1,5°", (xs, Q["PR_Y1"] + 0.9, P["Z_N"])), ("Низ основы (в платформе — низ плиты грифа)", (14.0, 3.0, P["Z_N"])),
          ("Винты переднего столбика", (-20.2, 4.5, P["Z_N"]))], hide=v2 + zv2 + v3 + zv3)
    xu = (Q["XU0"] + Q["XU1"]) / 2
    shot("f3_v2_shpilki", "Вариант 2 с лентой и звёздочкой: шпилька идёт за лентой, виден только её конец на боковой грани", (46, SD + 54, 30), (17.0, SD - 3.0, 15.0), 68,
         [("Шпилька Ø0,8 (скрепка): вставляется с боковой грани грифа сквозь основу", (25.9, SD + Q["Y_P"], Q["Z_P"])), ("Ушко под доской; шпилька сидит в нём с зазором 0,3 мм", (xu, SD - 2.8, Q["Z_P"])),
          ("Доска качается на гребнях, как сейчас; шпильки не дают ей подняться", (22.0, SD + 1.0, Z1)), ("Тележка", (12.0, SD + 2.5, ZT)), ("Звёздочка и лента на месте", (XR, SD + 1.5, ZM + P["R"] + 0.5)),
          ("Вторая шпилька — с другой стороны грифа", (-20.0, SD + Q["Y_P"], Q["Z_P"] + 1.2))], hide=v1 + zv1 + v3 + zv3)
    shot("f5_v2_sverhu", "Вариант 2, вид сверху сбоку (доска и тележка сняты): шпилька проходит между спинкой и кромкой ленты", (30, SD - 2.0, 78), (16.0, SD - 2.0, 14.0), 80,
         [("Шпилька Ø0,8", (19.0, SD + Q["Y_P"], Q["Z_P"])), ("Кромка ленты: до шпильки 1,1 мм", (19.0, SD - 2.5, ZM + P["R"] + 0.4)), ("Звёздочка", (XR, SD + 1.0, ZM + P["R"] + 0.6)),
          ("Блок у звёздочки: шпилька входит с боковой грани", (25.2, SD - 6.0, 17.0)), ("Здесь под доской ушко", (xu, SD - 3.9, Q["Z_P"]))], hide=v1 + zv1 + v3 + zv3 + [v2[1], v2[8]])
    x3, z3 = Q["X3"], Q["Z3"]
    shot("f6_v3_bolt_speredi", "Вариант 3 с лентой: болт спереди сквозь щель в язычке, пол не задействован", (-36, -SD + 60, 22), (-6.5, -SD - 3, 10.5), 70,
         [("Болт М2 × 8: спереди сквозь щель вкручен в бобышку основы", (x3, -SD + Q["Y_G3"] + 1.3, z3)), ("Щель в язычке: болт сидит в ней с зазором, доска качается", (x3 + 1.3, -SD - 3.1, z3 + 0.9)),
          ("«Ботик» под щелью: за него болт не пускает доску вверх", (x3 + 2.0, -SD - 3.5, Q["Z_B3"] + 0.7)), ("Язычок доски: продлён вниз на 4 мм и расширен влево", (x3 + 2.2, -SD - 3.1, 13.6)),
          ("Нижняя ветвь ленты: головка болта над ней на 0,5 мм", (4.0, -SD + 2.5, ZM - P["R"] - 0.2)), ("Верхняя ветвь ленты", (6.0, -SD + 2.5, ZM + P["R"] + 0.3)),
          ("Пол целый: ни прорезей, ни винтов снизу", (2.0, -SD + 6.5, P["Z_N"] + 3.0))], hide=v1 + zv1 + v2 + zv2)
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
