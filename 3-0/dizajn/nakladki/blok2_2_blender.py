# -*- coding: utf-8 -*-
# СЦЕНА «БЛОК НА ДВЕ ТЕЛЕЖКИ ДЛЯ СБОРКИ ДОМА» (blok2_1_detali.py → stl_blok2/blok2.npz). Коллекции пронумерованы в порядке сборки: скрывая их
# с конца (глаз в Outliner), видно, что ставится на каждом шаге. Единицы — миллиметры.
# Камеры: «Камера: блок», «Камера: сверху», «Камера: кончик доски в щёчке», «Камера: как ставится доска», «Камера: тележка и планка», «Камера: привод».
# Картинки: img/blok2_obshij.png, blok2_sverhu.png, blok2_konchik.png (кончик доски в щёчке), blok2_raznesyon.png (боковины отодвинуты),
# blok2_telezhka.png, blok2_privod.png, blok2_val.png (привод второй дорожки по частям) и восемь кадров шагов сборки img/blok2_shag_N.png.
# Существующую сцену не перезаписывает: к имени добавляется номер.
# Запуск:  blender -b --factory-startup -P blok2_2_blender.py -- <эта папка>
import bpy, os, sys
import numpy as np
from mathutils import Vector
H = sys.argv[sys.argv.index("--") + 1]; DST, n_ = "blok2_dlya_sborki.blend", 1
while os.path.exists(os.path.join(H, DST)): n_ += 1; DST = "blok2_dlya_sborki_%d.blend" % n_
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.name = "Блок на две тележки"; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
PL = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=False); KOL = [str(x) for x in PL["kols"]]; kol = {}
for n in KOL: c = bpy.data.collections.new(n); sc.collection.children.link(c); kol[n] = c
def material(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0); m.roughness = 0.5; b = m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return m
mats = {}
for i, nm in enumerate(str(x) for x in PL["imena"]):
    rgb = tuple(round(float(c), 3) for c in PL["cvet"][i]); m = mats.get(rgb) or mats.setdefault(rgb, material("цвет %.2f %.2f %.2f" % rgb, rgb)); v = np.asarray(PL["v%d" % i], float); c = 0.5 * (v.min(0) + v.max(0))
    me = bpy.data.meshes.new(str(PL["nazv"][i])); me.from_pydata((v - c).tolist(), [], np.asarray(PL["f%d" % i], int).tolist()); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(str(PL["nazv"][i]), me); kol[str(PL["kol"][i])].objects.link(o); o.delta_location = c.tolist(); o["fajl"] = nm
def kamera(name, loc, target, massh, srez=1.0):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = massh; cd.clip_start = srez; cd.clip_end = 3000.0
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return c
YC = -13.0
kam = kamera("Камера: блок", (-150.0, YC - 130.0, 150.0), (0.0, YC, 9.0), 127.0); kam_v = kamera("Камера: сверху", (0.0, YC, 300.0), (0.0, YC, 0.0), 100.0)
kam_o = kamera("Камера: кончик доски в щёчке", (-80.0, 42.0, 48.0), (-25.0, 14.5, 17.2), 25.0)
kam_r = kamera("Камера: как ставится доска", (-95.0, 62.0, 78.0), (-9.0, 8.0, 12.5), 112.0)
kam_t = kamera("Камера: тележка и планка", (-26.0, 40.0, 46.0), (0.0, 1.5, 21.0), 26.0)
kam_p = kamera("Камера: привод", (-70.0, 90.0, 95.0), (-4.0, 2.0, 9.0), 86.0)
cam_p, cel = Vector((-95.0, 62.0, 78.0)), Vector((-8.0, 8.0, 14.0)); rot = (cel - cam_p).to_track_quat('-Z', 'Y')      # при открытии — вид на щёчку с кончиком доски 2
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces.active; sp.clip_start = 0.5; sp.clip_end = 5000.0; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.light = 'STUDIO'; sp.shading.show_cavity = True; sp.overlay.grid_scale = 0.01
        try: r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = cel; r3.view_rotation = rot; r3.view_distance = 105.0
        except Exception as e: print("вид:", e)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'MATERIAL'; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_object_outline = True; sh.object_outline_color = (0.0, 0.0, 0.0)
r = sc.render; r.resolution_x, r.resolution_y = 1600, 900; r.film_transparent = False; r.image_settings.file_format = 'PNG'
def kadr(k, name, skryt=(), tolko=None):
    sp = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith(skryt) if skryt else False) or (tolko is not None and o.type == 'MESH' and o.users_collection[0].name not in tolko)]
    for o in sp: o.hide_render = True
    sc.camera = k; r.filepath = os.path.join(H, "img", name); bpy.ops.render.render(write_still=True)
    for o in sp: o.hide_render = False
kadr(kam, "blok2_obshij.png"); kadr(kam_v, "blok2_sverhu.png"); kadr(kam_o, "blok2_konchik.png")
# боковины отодвинуты от блока, их винты — ещё дальше: видно кончики досок и дырки под них; после кадра всё возвращается на место
sdvig = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for s, g, gv in ((-1, "Боковина левая", "Винты боковины левой"), (1, "Боковина правая", "Винты боковины правой")):
        if o.name.startswith(g): sdvig[o] = (s * 13.0, 0.0, 0.0)
        if o.name.startswith(gv): sdvig[o] = (s * 23.0, 0.0, 0.0)
for o, d in sdvig.items(): o.location = d
kadr(kam_r, "blok2_raznesyon.png")
for o in sdvig: o.location = (0.0, 0.0, 0.0)
kadr(kam_t, "blok2_telezhka.png", skryt=("[2] Доска", "[2] Тележка", "[2] Планка", "[2] Винт тележки", "[2] Лента", "[2] Ушко"))
kadr(kam_p, "blok2_privod.png", tolko=KOL[:5])
# привод второй дорожки по частям вдоль вала: мотор с переходником, винт вала, платформа, вал, втулка-барабан, венец, винт
chasti = {"Мотор Б": 0.0, "Переходник мотора Б": 0.0, "Винт вала": 3.5, "Платформа мотора Б": 12.0, "Вал мотора Б": 21.0, "[2] Втулка-барабан": 27.0, "[2] Венец": 32.0, "[2] Винт венца": 41.0}; vid = []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    d = [v for k, v in chasti.items() if o.name.startswith(k)]
    if d: o.location = (0.0, d[0], 0.0); vid.append(o)
    else: o.hide_render = True
kam_w = kamera("Камера: вал мотора Б", (-110.0, 95.0, 75.0), (-20.2, 9.0, 12.5), 84.0); kadr(kam_w, "blok2_val.png")
for o in bpy.data.objects: o.hide_render = False
for o in vid: o.location = (0.0, 0.0, 0.0)
bpy.data.objects.remove(kam_w, do_unlink=True)
r.resolution_x, r.resolution_y = 1000, 640
for i in range(len(KOL)): kadr(kam, "blok2_shag_%d.png" % (i + 1), tolko=KOL[:i + 1])
r.resolution_x, r.resolution_y = 1600, 900; sc.camera = kam; bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, DST)); print("СОХРАНЕНО: %s — деталей %d, коллекций %d" % (DST, len(PL["imena"]), len(KOL)))
