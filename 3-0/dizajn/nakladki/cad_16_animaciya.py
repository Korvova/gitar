# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 16 (11.12.2026): анимация «как это будет в работе» поверх собранной сцены.
# Просьба владельца: «покажешь итоговую сбоку в блендер и сделать анимацию, как это будет в работе в итоге».
# 11.12, владелец: «давай в корпус двигатели, чтобы было эстетично и красиво, чтобы только тележки были видны» — в сцене кожухи моторов и итоговые цвета.
# Берёт sborka_deki_4.blend (cad_9_blender.py), добавляет ключи и камеры, сохраняет sborka_deki_7_flazhki.blend (исходную сцену не меняет;
# sborka_deki_6_korpus.blend — прежняя сцена с платформой из блоков klepka2, в ней владелец ставил свои наброски — её не перезаписывать)
# и рисует кадры в anim_kadry/ и anim_kadry_pl/ (из них cad_17_rolik.py собирает ролики). Имя новой сцены менять, если прежняя открыта у владельца в Blender.
#   ход платформы  — толкатель (обе части и крышки канала), кожухи моторов, низ кожуха и платформа едут вдоль грифа: от деки к порожку (весь ход),
#                    назад до середины, потом к деке; шестерня привода при этом крутится по зацеплению;
#   тележки        — на остановках четыре тележки ходят поперёк грифа по шести «струнам» (шаг 8,4 мм), каждая по-своему;
#   цвета          — итоговые: кожухи — графит, как бока деки; тележки — бронза, как «бутылка»; ленты чёрные; всё под грифом тёмное;
#   камеры         — «Камера: платформа» (крупно, едет вместе с платформой; с ней открывается сцена), «Камера: платформа снизу», «Камера: работа»
#                    (вся гитара, три четверти) и «Камера: сбоку».
# Ленты и звёздочки платформы не вращаются — это условная платформа, двигаются только тележки.
# Запуск:  blender -b --factory-startup -P cad_16_animaciya.py -- <эта папка>
import bpy, sys, os
from mathutils import Vector
H = sys.argv[sys.argv.index("--") + 1]; sys.path.insert(0, H); import cad_shema2_param as S
SRC, DST, KADRY = "sborka_deki_4.blend", "sborka_deki_7_flazhki.blend", os.path.join(H, "anim_kadry")
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, SRC)); sc = bpy.context.scene; ob = bpy.data.objects; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 240
# ---------------------------------------------------------------- ход платформы и шестерня
HODY = [(1, 0.0), (30, 0.0), (80, 1.0), (130, 1.0), (170, 0.45), (205, 0.45), (240, 0.0)]            # кадр → доля хода (0 — у деки, 1 — у порожка)
plat = next(o for o in ob if o.type == 'EMPTY' and o.name.startswith("ПЛАТФОРМА"))
edut = [ob[n] for n in ("Толкатель 1 (с рейкой)", "Толкатель 2 (к платформе)", "Крышка канала 1", "Крышка канала 2", "Кожух моторов у порожка", "Кожух моторов у деки", "Низ кожуха у порожка (выступ под руку)", "Стенка у тележек левая", "Стенка у тележек правая")] + [plat]
for o in edut:
    y0 = o.location.y
    for f, p in HODY: o.location.y = y0 - S.HOD * p; o.keyframe_insert("location", index=1, frame=f)
sh = next(o for o in ob if o.name.startswith("Шестерня") and "выдвинут" not in o.name); z0 = sh.rotation_euler.z
for f, p in HODY: sh.rotation_euler.z = z0 - S.HOD * p / S.RD; sh.keyframe_insert("rotation_euler", index=2, frame=f)
# ---------------------------------------------------------------- тележки: поперёк грифа по «струнам»
def centr_y(o): return sum((Vector(b) for b in o.bound_box), Vector()).y / 8.0


deti = list(plat.children); tel = sorted([c for c in deti if c.name.startswith("telezhka")], key=centr_y); gn = [c for c in deti if any(k in c.name for k in ("gnezdo", "flazhok", "vint_telezhki"))]   # с тележкой едут флажки ленты и её винт
KD = [1, 10, 20, 30, 80, 92, 104, 116, 130, 170, 182, 194, 205, 240]                                 # кадры ключей тележек (на остановках платформы)
SEQ = [[3, 5, 2, 3, 3, 1, 4, 2, 3, 3, 4, 2, 3, 3], [2, 0, 3, 2, 2, 4, 1, 5, 2, 2, 1, 3, 2, 2], [4, 2, 5, 4, 4, 0, 3, 1, 4, 4, 5, 3, 4, 4], [1, 3, 0, 1, 1, 5, 2, 4, 1, 1, 2, 0, 1, 1]]
for k, t in enumerate(tel):
    para = [t] + [g for g in gn if abs(centr_y(g) - centr_y(t)) < 5.0]                               # тележка и то, что к ней привинчено (флажки ленты, винт)
    for o in para:
        x0 = o.location.x
        for f, i in zip(KD, SEQ[k % 4]): o.location.x = x0 + S.STRUNY_X[i]; o.keyframe_insert("location", index=0, frame=f)
print("анимация: едут %d объектов, тележек %d (с ними флажков и винтов %d), ход %.1f мм, шестерня на %.1f оборота" % (len(edut), len(tel), len(gn), S.HOD, S.HOD / S.RD / 6.2832))
# ---------------------------------------------------------------- итоговые цвета: на виду только тележки (бронза, как «бутылка» деки), кожухи — как бока деки
def mat(nm, c, met=0.0, sher=0.5):
    m = bpy.data.materials.new(nm); m.diffuse_color = (c[0], c[1], c[2], 1.0); m.metallic = met; m.roughness = sher; return m


M_TEL = bpy.data.materials.get("«бутылка» — бронза") or mat("итог: тележка", (0.72, 0.50, 0.24), 0.7, 0.35); M_KOZH = bpy.data.materials.get("бок у грифа — графит светлый") or mat("итог: кожух", (0.30, 0.36, 0.48), 0.2, 0.42)
M_LEN, M_TEM, M_MET, M_NIZ = mat("итог: лента", (0.035, 0.035, 0.04)), mat("итог: короб тележек", (0.13, 0.14, 0.17)), mat("итог: металл", (0.33, 0.34, 0.37), 0.6, 0.4), mat("итог: низ кожуха и толкатель", (0.10, 0.11, 0.13), 0.1, 0.5)
for c in deti:
    if c.type != 'MESH': continue
    m = (M_TEL if c.name.startswith("telezhka") else M_LEN if any(k in c.name for k in ("remen", "gnezdo", "lenta")) else
         M_TEM if any(k in c.name for k in ("dno", "korob", "balka", "motor", "perehodnik", "platforma", "doska", "ugolok", "stolbik", "salazki", "shtyk")) else M_MET)
    c.data.materials.clear(); c.data.materials.append(m)
for o in ob:
    if o.type != 'MESH' or o.parent is plat: continue
    m = M_KOZH if o.name.startswith(("Кожух", "Стенка")) else M_NIZ if o.name.startswith(("Низ кожуха", "Толкатель", "Крышка канала")) else None
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
# ---------------------------------------------------------------- камеры
def kamera(name, loc, target, massh, roditel=None):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = massh; cd.clip_start = 1.0; cd.clip_end = 6000.0
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.parent = roditel; return c


yc = 0.5 * (S.PLAT_KOR_NPZ[0] + S.PLAT_KOR_NPZ[1])                                                   # середина области пальцев в координатах платформы; камеры-«дети» пустышки едут вместе с платформой
kam_rab = kamera("Камера: работа", (-430.0, -60.0, 330.0), (0.0, 320.0, 8.0), 470.0); kam_bok = kamera("Камера: сбоку", (-1500.0, 360.0, 0.0), (0.0, 360.0, 0.0), 660.0)
kam_pl = kamera("Камера: платформа", (-190.0, yc - 150.0, 150.0), (0.0, yc, 6.0), 250.0, plat); kam_niz = kamera("Камера: платформа снизу", (-175.0, yc - 150.0, -125.0), (0.0, yc, -4.0), 250.0, plat)
# ---------------------------------------------------------------- кадры
r = sc.render; r.image_settings.file_format = 'PNG'; r.resolution_percentage = 100; r.film_transparent = False
try: sc.display.shading.show_object_outline = True; sc.display.shading.object_outline_color = (0.0, 0.0, 0.0)
except Exception as e: print("контур:", e)
for kam, papka in ((kam_rab, KADRY), (kam_pl, KADRY + "_pl")):
    os.makedirs(papka, exist_ok=True); sc.camera = kam; r.resolution_x, r.resolution_y = 960, 540
    for f in range(1, 241, 2):
        sc.frame_set(f); r.filepath = os.path.join(papka, "k_%03d.png" % f); bpy.ops.render.render(write_still=True)
sc.camera = kam_bok; r.resolution_x, r.resolution_y = 1600, 560
for f, nm in ((1, "sboku_u_deki"), (80, "sboku_u_porozhka")):
    sc.frame_set(f); r.filepath = os.path.join(H, "img", "anim_%s.png" % nm); bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y = 1600, 900
for kam, nm in ((kam_pl, "korpus_blender"), (kam_niz, "korpus_blender_snizu")):                     # крупно: платформа посередине грифа, тележки разошлись по струнам
    sc.camera = kam; sc.frame_set(194); r.filepath = os.path.join(H, "img", nm + ".png"); bpy.ops.render.render(write_still=True)
# ---------------------------------------------------------------- сцена открывается камерой на платформе, на первом кадре
sc.camera = kam_pl; sc.frame_set(1); r.resolution_x, r.resolution_y = 1600, 900
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            for sp in a.spaces:
                if sp.type == 'VIEW_3D' and sp.region_3d is not None: sp.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, DST)); print("сохранено:", DST, "| кадров:", len(os.listdir(KADRY)), "+", len(os.listdir(KADRY + "_pl")))
