# Накладка на конец грифа в сцене гитары. Запуск: blender -b ..\nakladki\sborka_deki_7_flazhki.blend -P blender_nakonechnik.py [-- папка картинок]
# Исходную сцену не меняет: добавляет накладку и сохраняет копию grif_s_nakladkoj_pryam.blend рядом с этим скриптом.
import bpy, os, sys, json, math, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, "param.json"), encoding="utf-8"))
sc = bpy.context.scene
co = bpy.data.collections.new("Накладка на конец грифа (прямоугольник со скосом, 11.12)"); sc.collection.children.link(co)
bpy.ops.wm.stl_import(filepath=os.path.join(H, "nakonechnik.stl")); o = bpy.context.selected_objects[0]; o.name = "Накладка на конец грифа"
m = bpy.data.materials.new("накладка"); m.diffuse_color = (0.22, 0.24, 0.29, 1); o.data.materials.append(m)
for cc in list(o.users_collection): cc.objects.unlink(o)
co.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "grif_s_nakladkoj_pryam.blend")); print("saved")

if "--" in sys.argv:
    out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
    tg = bpy.data.objects.new("ц накладки", None); sc.collection.objects.link(tg)
    cam = bpy.data.objects.new("Камера: накладка", bpy.data.cameras.new("Камера: накладка")); sc.collection.objects.link(cam); cam.data.clip_start = 1; cam.data.clip_end = 50000
    trk = cam.constraints.new('TRACK_TO'); trk.target = tg; trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'; sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_object_outline = True
    sc.render.resolution_x, sc.render.resolution_y = 1500, 850; sc.frame_set(sc.frame_start)
    shots = []

    def shot(name, title, loc, target, lens, labels, ortho=None):
        if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
        else: cam.data.type = 'PERSP'; cam.data.lens = lens
        cam.location = loc; tg.location = target; bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name + "_raw.png"); bpy.ops.render.render(write_still=True)
        lab = []
        for text, p in labels:
            v = world_to_camera_view(sc, cam, mathutils.Vector(p)); lab.append([text, v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y])
        shots.append({"raw": name + "_raw.png", "out": name + ".png", "title": title, "labels": lab})

    yt, y1, zt, w = P["Y0"], P["Y1"], P["Z_TOP"], P["W"] / 2
    xs, sx, sy = P["SK_ZN"], P["SK_X"], P["SK_Y"]
    shot("n1_vblizi", "Накладка на конец грифа: брусок 52 × 123 × 6,9 мм со скосом угла на конце", (125, -75, 95), (0, 85, 0), 50,
         [("Скос угла 19 × 14 мм", (xs * (w - sx / 2), yt + sy / 2, zt)), ("Фаска кромки 1 мм", (-xs * w, 60, zt - 0.5)),
          ("Край у порожка", (0, y1, zt)), ("Плита грифа уходит под накладку на 14 мм", (26, 137, -1))])
    shot("n2_obshchij", "Гитара с накладкой на конце грифа", (430, -330, 380), (0, 340, 0), 36,
         [("Накладка на конец грифа", (0, 70, zt)), ("Платформа с тележками", (0, 420, 25))])
    shot("n3_sverhu", "Вид сверху: конец грифа с накладкой", (0, 95, 400), (0, 95, 0), 50,
         [("Скос угла: 19 мм поперёк, 14 вдоль", (xs * (w - sx / 2), yt + sy / 2, zt)), ("Край у порожка, y = 139", (20, y1, zt)), ("Порожек, y = 145", (-20, P["Y_POR"], 0)),
          ("Дальний конец, y = 16", (-xs * 10, yt, zt))], ortho=330)
    shot("n4_snizu", "Снизу: накладка лежит на плите грифа внахлёст, два самореза М3 × 6 сквозь готовые отверстия плиты", (150, -70, -120), (0, 85, 0), 50,
         [("Отверстие плиты под саморез", (P["VINT"][1][0], P["VINT"][1][1], -2)), ("Низ накладки вровень с низом плиты", (0, 70, -2)), ("Стык: торец плиты", (20, P["Y_PL"], -2))])
    json.dump(shots, open(os.path.join(out, "podpisi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rendered")
