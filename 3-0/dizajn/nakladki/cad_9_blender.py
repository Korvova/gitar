# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 9 (11.12.2026): сборка деталей вокруг короба — файлом Blender (владелец: «можешь открыть в блендер сборную модель?»).
# Берёт все STL деталей из stl_nakladki/ по SPISOK.txt (их пишет cad_4_nakladki.py; «Короб 1» и «Короб 2» — обычные детали) и привод толкателя из stl_privod/
# (cad_10_privod.py; второе положение толкателя — в скрытой коллекции «Привод: толкатель выдвинут») и гриф из stl_grif/ (cad_12_grif.py, коллекция «Гриф»),
# даёт имена и цвета и сохраняет sborka_deki_3.blend.
# Единицы — миллиметры, координаты те же, что в CAD и в сцене гитары (x поперёк, y вдоль грифа, z вверх).
# В сцене есть пустышка «РАЗНЕСТИ»: её свойство raznesti (0…1) раздвигает детали — видно, как они собираются вокруг короба.
# У каждой детали (деки, привода и грифа) точка привязки — в её середине (стрелки перемещения стоят на самой детали). Место детали в сборке записано в Delta Location,
# поэтому Location = (0, 0, 0) значит «собрано»: деталь можно свободно двигать рукой, а Alt+G возвращает её на место.
# Запуск:  blender.exe -b --factory-startup -P cad_9_blender.py -- <эта папка>      (потом открыть sborka_deki_3.blend в Blender)
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
H = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "stl_nakladki")
CVET = {"Бок у грифа": (0.30, 0.36, 0.48, 1), "Бок у хвоста": (0.17, 0.21, 0.30, 1), "Бутылка": (0.72, 0.50, 0.24, 1), "Дно": (0.045, 0.047, 0.055, 1), "Короб": (0.80, 0.82, 0.85, 1)}
CV_PRIVOD = (("Мотор", (0.36, 0.38, 0.44)), ("Стол", (0.95, 0.58, 0.18)), ("Скоба", (0.98, 0.82, 0.30)), ("Шестерня", (0.85, 0.18, 0.18)), ("Толкатель", (0.20, 0.47, 0.85)),   # цвета привода — как CV в cad_11_privod_kartinki.py
             ("Крышка", (0.60, 0.78, 0.96)), ("Шлейф", (0.12, 0.62, 0.32)), ("Место", (0.62, 0.86, 0.66)))
CV_GRIF = (("Подложка грифа 1", (0.55, 0.36, 0.62)), ("Подложка грифа 2", (0.36, 0.62, 0.58)), ("Плита", (0.13, 0.13, 0.15)), ("Блок", (0.90, 0.52, 0.30)))   # как CV в cad_13_grif_kartinki.py
VYD = " — выдвинут"

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)   # пустая сцена: без куба, лампы и камеры из заводского файла
sc = bpy.context.scene; sc.name = "Сборка деки (CAD)"; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
kol = bpy.data.collections.new("Детали вокруг короба"); sc.collection.children.link(kol)
kol_pr = bpy.data.collections.new("Привод толкателя"); sc.collection.children.link(kol_pr)
kol_gr = bpy.data.collections.new("Гриф"); sc.collection.children.link(kol_gr)
kol_vyd = bpy.data.collections.new("Привод: толкатель выдвинут"); sc.collection.children.link(kol_vyd); kol_vyd.hide_render = True
bpy.context.view_layer.layer_collection.children[kol_vyd.name].hide_viewport = True          # второе положение толкателя скрыто (глаз в Outliner) и не рендерится


def material(name, rgba, metall=0.0, sher=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = rgba; m.metallic = metall; m.roughness = sher
    b = m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Base Color"].default_value = rgba; b.inputs["Metallic"].default_value = metall; b.inputs["Roughness"].default_value = sher
    return m


MAT = {"Бок у грифа": material("бок у грифа — графит светлый", CVET["Бок у грифа"], 0.2, 0.42), "Бок у хвоста": material("бок у хвоста — графит тёмный", CVET["Бок у хвоста"], 0.2, 0.42),
       "Бутылка": material("«бутылка» — бронза", CVET["Бутылка"], 0.7, 0.35), "Дно": material("дно — чёрный сатин", CVET["Дно"], 0.0, 0.5), "Короб": material("короб — светло-серый", CVET["Короб"], 0.0, 0.6)}
for k, c in CV_PRIVOD: MAT[k] = material("привод — " + k.lower(), c + (1,), 0.0, 0.5)
for k, c in CV_GRIF: MAT[k] = material("гриф — " + k.lower(), c + (1,), 0.0, 0.5)


def vid(nm):
    if nm.startswith("Бок"): return "Бок у грифа" if "у грифа" in nm else "Бок у хвоста"
    return "Бутылка" if nm.startswith("Бут") else "Дно" if nm.startswith("Дно") else "Короб"


def sdvig(nm):
    """куда уезжает деталь, когда свойство raznesti = 1"""
    if nm.startswith("Бок"): return Vector(((-75.0 if "левый" in nm else 75.0), (-28.0 if "у грифа" in nm else 28.0), 0.0))
    n = int(nm.split()[-1]) if nm[-1].isdigit() else 1
    if nm.startswith("Бут"): return Vector((0.0, (n - 2) * 22.0, 78.0))
    if nm.startswith("Дно"): return Vector((0.0, (n - 1.5) * 44.0, -62.0))
    return Vector((0.0, 0.0, 0.0))


upr = bpy.data.objects.new("РАЗНЕСТИ (свойство raznesti: 0 — собрано, 1 — разнесено)", None); upr.empty_display_type = 'PLAIN_AXES'; upr.empty_display_size = 20.0; upr.delta_location = (0.0, 440.0, 0.0); kol.objects.link(upr)
upr["raznesti"] = 0.0
try: upr.id_properties_ui("raznesti").update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description="0 — детали собраны вокруг короба, 1 — разнесены")
except Exception as e: print("свойство без границ:", e)
det = []


def stl(path, nm, kuda):
    """загрузить STL, сетку — вокруг середины детали, место в сборке — в Delta Location"""
    pered = set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=path); ob = [o for o in bpy.data.objects if o not in pered][0]
    ob.name = nm; ob.data.name = nm
    for c in list(ob.users_collection): c.objects.unlink(ob)
    kuda.objects.link(ob); me = ob.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); c = Vector(0.5 * (co.min(0) + co.max(0)))
    me.transform(Matrix.Translation(-c)); me.update(); ob.delta_location = c                        # сетка — вокруг своей середины, место в сборке — в Delta Location
    try: me.set_sharp_from_angle(angle=math.radians(28.0)); me.shade_smooth()                        # гладкие грани, острые рёбра
    except Exception as e: print("сглаживание:", e)
    return ob


for line in open(os.path.join(S, "SPISOK.txt"), encoding="utf-8"):                              # детали деки — все по списку
    if not line.startswith("detal_"): continue
    fn, nm = [x.strip() for x in line.split("—", 1)]; ob = stl(os.path.join(S, fn), nm, kol); ob.data.materials.append(MAT[vid(nm)]); det.append(ob)
SP = os.path.join(H, "stl_privod"); pr = []
for line in open(os.path.join(SP, "SPISOK.txt"), encoding="utf-8"):                             # привод толкателя: основное положение и « — выдвинут»
    if not line.startswith("privod_"): continue
    fn, nm = [x.strip() for x in line.split("—", 1)]; ob = stl(os.path.join(SP, fn), nm, kol_vyd if nm.endswith(VYD) else kol_pr)
    ob.data.materials.append(next((MAT[k] for k, _ in CV_PRIVOD if nm.startswith(k)), MAT["Короб"])); pr.append(ob)
SG = os.path.join(H, "stl_grif"); gr = []
for line in open(os.path.join(SG, "SPISOK.txt"), encoding="utf-8"):                              # гриф: подложка, плита, условный блок тележек; при разнесении стоит на месте
    if not line.startswith("grif_"): continue
    fn, nm = [x.strip() for x in line.split("—", 1)]; ob = stl(os.path.join(SG, fn), nm, kol_gr)
    ob.data.materials.append(next((MAT[k] for k, _ in CV_GRIF if nm.startswith(k)), MAT["Короб"])); gr.append(ob)
for ob in det:                                                                                   # разнесённый вид: Delta Location = место в сборке + сдвиг × raznesti; само положение (Location) свободно — деталь можно двигать рукой
    d = sdvig(ob.name); c = ob.delta_location.copy()
    for i in range(3):
        if abs(d[i]) < 1e-9: continue
        fc = ob.driver_add("delta_location", i); dr = fc.driver; dr.type = 'SCRIPTED'; v = dr.variables.new(); v.name = "k"; v.type = 'SINGLE_PROP'; v.targets[0].id = upr; v.targets[0].data_path = '["raznesti"]'; dr.expression = "%.4f+k*%.3f" % (c[i], d[i])
# ---- вид в окне: сплошная заливка цветами материалов, обзор три четверти со стороны хвоста
cam_p, cel = Vector((-1030.0, 1620.0, 1010.0)), Vector((0.0, 600.0, -8.0)); rot = (cel - cam_p).to_track_quat('-Z', 'Y')   # вся гитара: гриф от y = 125 до хвоста y = 880
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces.active; sp.clip_start = 1.0; sp.clip_end = 20000.0; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.light = 'STUDIO'; sp.shading.show_cavity = True; sp.overlay.grid_scale = 0.01
        try: r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = cel; r3.view_rotation = rot; r3.view_distance = 1750.0
        except Exception as e: print("вид:", e)
# ---- картинка-предпросмотр (то же, что будет видно в окне)
cam = bpy.data.objects.new("Камера (предпросмотр)", bpy.data.cameras.new("Камера")); cam.location = cam_p; cam.rotation_euler = rot.to_euler(); cam.data.lens = 60.0; cam.data.clip_start = 10.0; cam.data.clip_end = 20000.0; kol.objects.link(cam); sc.camera = cam; cam.hide_viewport = True; cam.delta_location = cam.location.copy(); cam.location = (0.0, 0.0, 0.0)   # Location = 0 у всех объектов
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True; sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.render.film_transparent = False
for k, name in ((0.0, "sborka_blender.png"), (1.0, "sborka_blender_razneseno.png")):
    upr["raznesti"] = k; upr.update_tag(); bpy.context.view_layer.update(); sc.frame_set(sc.frame_current); sc.render.filepath = os.path.join(H, "img", name); bpy.ops.render.render(write_still=True)
upr["raznesti"] = 0.0; upr.update_tag(); bpy.context.view_layer.update(); sc.frame_set(sc.frame_current); bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "sborka_deki_3.blend")); print("СОХРАНЕНО: sborka_deki_3.blend, деталей деки", len(det), "+ привод", len(pr), "+ гриф", len(gr))
