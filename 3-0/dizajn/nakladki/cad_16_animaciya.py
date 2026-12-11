# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 16 (12.12.2026): анимация «как это будет в работе» поверх собранной сцены.
# Просьба владельца: «покажешь итоговую сбоку в блендер и сделать анимацию, как это будет в работе в итоге».
# Берёт sborka_deki_4.blend (cad_9_blender.py), добавляет ключи и две камеры, сохраняет sborka_deki_5_animaciya.blend (исходную сцену не меняет)
# и рисует кадры в anim_kadry/ (из них cad_17_rolik.py собирает ролик).
#   ход платформы  — толкатель (обе части и крышки канала), выступ под руку и платформа едут вдоль грифа: от деки к порожку (весь ход),
#                    назад до середины, потом к деке; шестерня привода при этом крутится по зацеплению;
#   тележки        — на остановках четыре тележки ходят поперёк грифа по шести «струнам» (шаг 8,4 мм), каждая по-своему;
#   камеры         — «Камера: сбоку» (вид сбоку, с ней открывается сцена) и «Камера: работа» (три четверти, с неё рисуются кадры).
# Ленты и звёздочки платформы не вращаются — это условная платформа, двигаются только тележки.
# Запуск:  blender -b --factory-startup -P cad_16_animaciya.py -- <эта папка>
import bpy, sys, os
from mathutils import Vector
H = sys.argv[sys.argv.index("--") + 1]; sys.path.insert(0, H); import cad_shema2_param as S
SRC, DST, KADRY = "sborka_deki_4.blend", "sborka_deki_5_animaciya.blend", os.path.join(H, "anim_kadry")
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, SRC)); sc = bpy.context.scene; ob = bpy.data.objects; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 240
# ---------------------------------------------------------------- ход платформы и шестерня
HODY = [(1, 0.0), (30, 0.0), (80, 1.0), (130, 1.0), (170, 0.45), (205, 0.45), (240, 0.0)]            # кадр → доля хода (0 — у деки, 1 — у порожка)
plat = next(o for o in ob if o.type == 'EMPTY' and o.name.startswith("ПЛАТФОРМА"))
edut = [ob[n] for n in ("Толкатель 1 (с рейкой)", "Толкатель 2 (к платформе)", "Крышка канала 1", "Крышка канала 2", "Выступ под руку у порожка (условно)")] + [plat]
for o in edut:
    y0 = o.location.y
    for f, p in HODY: o.location.y = y0 - S.HOD * p; o.keyframe_insert("location", index=1, frame=f)
sh = next(o for o in ob if o.name.startswith("Шестерня") and "выдвинут" not in o.name); z0 = sh.rotation_euler.z
for f, p in HODY: sh.rotation_euler.z = z0 - S.HOD * p / S.RD; sh.keyframe_insert("rotation_euler", index=2, frame=f)
# ---------------------------------------------------------------- тележки: поперёк грифа по «струнам»
def centr_y(o): return sum((Vector(b) for b in o.bound_box), Vector()).y / 8.0


deti = list(plat.children); tel = sorted([c for c in deti if "telezhka" in c.name], key=centr_y); gn = [c for c in deti if "gnezdo" in c.name]
KD = [1, 10, 20, 30, 80, 92, 104, 116, 130, 170, 182, 194, 205, 240]                                 # кадры ключей тележек (на остановках платформы)
SEQ = [[3, 5, 2, 3, 3, 1, 4, 2, 3, 3, 4, 2, 3, 3], [2, 0, 3, 2, 2, 4, 1, 5, 2, 2, 1, 3, 2, 2], [4, 2, 5, 4, 4, 0, 3, 1, 4, 4, 5, 3, 4, 4], [1, 3, 0, 1, 1, 5, 2, 4, 1, 1, 2, 0, 1, 1]]
for k, t in enumerate(tel):
    para = [t] + [g for g in gn if abs(centr_y(g) - centr_y(t)) < 3.0]                               # тележка и выступ ленты под ней
    for o in para:
        x0 = o.location.x
        for f, i in zip(KD, SEQ[k % 4]): o.location.x = x0 + S.STRUNY_X[i]; o.keyframe_insert("location", index=0, frame=f)
print("анимация: едут %d объектов, тележек %d (с выступами лент %d), ход %.1f мм, шестерня на %.1f оборота" % (len(edut), len(tel), len(gn), S.HOD, S.HOD / S.RD / 6.2832))
# ---------------------------------------------------------------- камеры
def kamera(name, loc, target, massh):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = massh; cd.clip_start = 1.0; cd.clip_end = 6000.0
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return c


kam_rab = kamera("Камера: работа", (-470.0, -90.0, 360.0), (0.0, 330.0, 8.0), 520.0); kam_bok = kamera("Камера: сбоку", (-1500.0, 360.0, 0.0), (0.0, 360.0, 0.0), 660.0)
# ---------------------------------------------------------------- кадры
os.makedirs(KADRY, exist_ok=True); r = sc.render; r.image_settings.file_format = 'PNG'; r.resolution_percentage = 100; r.film_transparent = False
sc.camera = kam_rab; r.resolution_x, r.resolution_y = 960, 540
for f in range(1, 241, 2):
    sc.frame_set(f); r.filepath = os.path.join(KADRY, "k_%03d.png" % f); bpy.ops.render.render(write_still=True)
sc.camera = kam_bok; r.resolution_x, r.resolution_y = 1600, 560
for f, nm in ((1, "sboku_u_deki"), (80, "sboku_u_porozhka")):
    sc.frame_set(f); r.filepath = os.path.join(H, "img", "anim_%s.png" % nm); bpy.ops.render.render(write_still=True)
# ---------------------------------------------------------------- сцена открывается видом сбоку, на первом кадре
sc.frame_set(1); r.resolution_x, r.resolution_y = 1600, 900
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            for sp in a.spaces:
                if sp.type == 'VIEW_3D' and sp.region_3d is not None: sp.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, DST)); print("сохранено:", DST, "| кадров:", len(os.listdir(KADRY)))
