# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 9 (11.12.2026): сборка деталей вокруг короба — файлом Blender (владелец: «можешь открыть в блендер сборную модель?»).
# Берёт STL деталей из stl_nakladki/ (их пишет cad_4_nakladki.py), даёт им имена и цвета, ставит короб-заглушку и сохраняет sborka_deki.blend.
# Единицы — миллиметры, координаты те же, что в CAD и в сцене гитары (x поперёк, y вдоль грифа, z вверх).
# В сцене есть пустышка «РАЗНЕСТИ»: её свойство raznesti (0…1) раздвигает детали — видно, как они собираются вокруг короба.
# У каждой детали точка привязки — в её середине (стрелки перемещения стоят на самой детали). Место детали в сборке записано в Delta Location,
# поэтому Location = (0, 0, 0) значит «собрано»: деталь можно свободно двигать рукой, а Alt+G возвращает её на место.
# Запуск:  blender.exe -b --factory-startup -P cad_9_blender.py -- <эта папка>      (потом открыть sborka_deki.blend в Blender)
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
H = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "stl_nakladki")
KOROB = dict(ks=40.0, y=(495.0, 845.0), z=(-26.2, 17.8))                      # короб-заглушка, как в cad_4_nakladki.py
CVET = {"Бок у грифа": (0.30, 0.36, 0.48, 1), "Бок у хвоста": (0.17, 0.21, 0.30, 1), "Бутылка": (0.72, 0.50, 0.24, 1), "Дно": (0.045, 0.047, 0.055, 1), "Короб": (0.80, 0.82, 0.85, 1)}

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)   # пустая сцена: без куба, лампы и камеры из заводского файла
sc = bpy.context.scene; sc.name = "Сборка деки (CAD)"; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
kol = bpy.data.collections.new("Детали вокруг короба"); sc.collection.children.link(kol)


def material(name, rgba, metall=0.0, sher=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = rgba; m.metallic = metall; m.roughness = sher
    b = m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Base Color"].default_value = rgba; b.inputs["Metallic"].default_value = metall; b.inputs["Roughness"].default_value = sher
    return m


MAT = {"Бок у грифа": material("бок у грифа — графит светлый", CVET["Бок у грифа"], 0.2, 0.42), "Бок у хвоста": material("бок у хвоста — графит тёмный", CVET["Бок у хвоста"], 0.2, 0.42),
       "Бутылка": material("«бутылка» — бронза", CVET["Бутылка"], 0.7, 0.35), "Дно": material("дно — чёрный сатин", CVET["Дно"], 0.0, 0.5), "Короб": material("короб — заглушка", CVET["Короб"], 0.0, 0.6)}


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


upr = bpy.data.objects.new("РАЗНЕСТИ (свойство raznesti: 0 — собрано, 1 — разнесено)", None); upr.empty_display_type = 'PLAIN_AXES'; upr.empty_display_size = 20.0; upr.location = (0.0, 440.0, 0.0); kol.objects.link(upr)
upr["raznesti"] = 0.0
try: upr.id_properties_ui("raznesti").update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description="0 — детали собраны вокруг короба, 1 — разнесены")
except Exception as e: print("свойство без границ:", e)
det = []
for line in open(os.path.join(S, "SPISOK.txt"), encoding="utf-8"):
    if not line.startswith("detal_"): continue
    fn, nm = [x.strip() for x in line.split("—", 1)]; pered = set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=os.path.join(S, fn)); ob = [o for o in bpy.data.objects if o not in pered][0]
    ob.name = nm; ob.data.name = nm
    for c in list(ob.users_collection): c.objects.unlink(ob)
    kol.objects.link(ob); me = ob.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); c = Vector(0.5 * (co.min(0) + co.max(0)))
    me.transform(Matrix.Translation(-c)); me.update(); ob.delta_location = c                        # сетка — вокруг своей середины, место в сборке — в Delta Location
    try: me.set_sharp_from_angle(angle=math.radians(28.0)); me.shade_smooth()                        # гладкие грани, острые рёбра
    except Exception as e: print("сглаживание:", e)
    me.materials.append(MAT[vid(nm)]); det.append(ob)
bpy.ops.mesh.primitive_cube_add(size=1.0); kb = bpy.context.active_object; kb.name = "Короб (заглушка 80 × 350 × 44)"; kb.data.name = "Короб"
kb.dimensions = (2 * KOROB["ks"], KOROB["y"][1] - KOROB["y"][0], KOROB["z"][1] - KOROB["z"][0]); kb.delta_location = (0.0, 0.5 * sum(KOROB["y"]), 0.5 * sum(KOROB["z"]))
for c in list(kb.users_collection): c.objects.unlink(kb)
kol.objects.link(kb); kb.data.materials.append(MAT["Короб"]); bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); kb.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for ob in det:                                                                                   # разнесённый вид: Delta Location = место в сборке + сдвиг × raznesti; само положение (Location) свободно — деталь можно двигать рукой
    d = sdvig(ob.name); c = ob.delta_location.copy()
    for i in range(3):
        if abs(d[i]) < 1e-9: continue
        fc = ob.driver_add("delta_location", i); dr = fc.driver; dr.type = 'SCRIPTED'; v = dr.variables.new(); v.name = "k"; v.type = 'SINGLE_PROP'; v.targets[0].id = upr; v.targets[0].data_path = '["raznesti"]'; dr.expression = "%.4f+k*%.3f" % (c[i], d[i])
# ---- вид в окне: сплошная заливка цветами материалов, обзор три четверти со стороны хвоста
cam_p, cel = Vector((-520.0, 1500.0, 560.0)), Vector((0.0, 675.0, -8.0)); rot = (cel - cam_p).to_track_quat('-Z', 'Y')
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces.active; sp.clip_start = 1.0; sp.clip_end = 20000.0; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.light = 'STUDIO'; sp.shading.show_cavity = True; sp.overlay.grid_scale = 0.01
        try: r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = cel; r3.view_rotation = rot; r3.view_distance = 900.0
        except Exception as e: print("вид:", e)
# ---- картинка-предпросмотр (то же, что будет видно в окне)
cam = bpy.data.objects.new("Камера (предпросмотр)", bpy.data.cameras.new("Камера")); cam.location = cam_p; cam.rotation_euler = rot.to_euler(); cam.data.lens = 60.0; cam.data.clip_start = 10.0; cam.data.clip_end = 20000.0; kol.objects.link(cam); sc.camera = cam; cam.hide_viewport = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True; sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.render.film_transparent = False
for k, name in ((0.0, "sborka_blender.png"), (1.0, "sborka_blender_razneseno.png")):
    upr["raznesti"] = k; upr.update_tag(); bpy.context.view_layer.update(); sc.frame_set(sc.frame_current); sc.render.filepath = os.path.join(H, "img", name); bpy.ops.render.render(write_still=True)
upr["raznesti"] = 0.0; upr.update_tag(); bpy.context.view_layer.update(); sc.frame_set(sc.frame_current); bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "sborka_deki.blend")); print("СОХРАНЕНО: sborka_deki.blend, деталей", len(det), "+ короб")
