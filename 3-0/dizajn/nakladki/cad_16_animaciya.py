# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 16: анимация «как это будет в работе» поверх собранной сцены.
# 11.12, владелец: «покажешь итоговую сбоку в блендер и сделать анимацию, как это будет в работе в итоге»; «давай в корпус двигатели, чтобы было
# эстетично и красиво, чтобы только тележки были видны». 14.12: «теперь надо сделать, чтобы тележка была нажимаемой, то есть если надавить — будет
# клик. Дома я это проработал… как сделаешь итоговую — открой в блендер, посмотрю».
# Берёт sborka_deki_4.blend (cad_9_blender.py), добавляет ключи, пальцы и камеры, сохраняет sborka_deki_9_kreplenie.blend (исходную сцену не меняет;
# имя новой сцены менять, если прежняя открыта у владельца в Blender) и рисует кадры в anim_kadry/, anim_kadry_pl/, anim_kadry_n/ (ролики — cad_17_rolik.py).
#   ход платформы  — толкатель (обе части и крышки канала), кожухи моторов, низ кожуха, боковые стенки и платформа едут вдоль грифа: от деки к порожку,
#                    назад до середины, потом к деке; шестерня привода при этом крутится по зацеплению;
#   тележки        — на остановках четыре тележки расходятся поперёк грифа по шести «струнам» (шаг 8,4 мм), каждая по-своему;
#   нажатие        — на остановках пальцы по очереди нажимают тележки. Движение в настоящую величину (числа из provodka/klavisha_proba.py — KLAV
#                    в cad_shema2_param.py): тележка садится на доску (0,25 мм) и вместе с ней поворачивается вокруг заднего нижнего ребра доски;
#                    доска от покоя до щелчка поворачивается на 2,65°, до упора кнопки — на 3,71°; палка доски вдавливает шток кнопки на 0,25 / 0,35 мм;
#   пальцы         — условные (коллекция «Пальцы (условно)», можно скрыть): лежат на тележках и перед нажатием приподнимаются на 1,5 мм, чтобы
#                    нажатие было видно в общем виде;
#   цвета          — итоговые: кожухи и стенки — графит, как бока деки; тележки — бронза, как «бутылка»; доски, ленты и всё под грифом тёмное;
#   камеры         — «Камера: платформа» (крупно, едет вместе с платформой; с ней открывается сцена), «Камера: нажатие (разрез)» (вдоль досок, срез
#                    по оси болта крепления доски, x = −8,3 мм: видно доску с язычком, болт со втулкой, кнопку и шток узла 1), «Камера: платформа снизу»,
#                    «Камера: работа» (вся гитара), «Камера: сбоку».
# Ленты и звёздочки платформы не вращаются — платформа условная.
# Запуск:  blender -b --factory-startup -P cad_16_animaciya.py -- <эта папка>
import bpy, bmesh, sys, os, math
from mathutils import Vector
H = sys.argv[sys.argv.index("--") + 1]; sys.path.insert(0, H); import cad_shema2_param as S
SRC, DST, KADRY = "sborka_deki_4.blend", "sborka_deki_9_kreplenie.blend", os.path.join(H, "anim_kadry")
bpy.ops.wm.open_mainfile(filepath=os.path.join(H, SRC)); sc = bpy.context.scene; ob = bpy.data.objects; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 240
# ---------------------------------------------------------------- ход платформы и шестерня
HODY = [(1, 0.0), (30, 0.0), (80, 1.0), (130, 1.0), (170, 0.45), (205, 0.45), (240, 0.0)]            # кадр → доля хода (0 — у деки, 1 — у порожка)
plat = next(o for o in ob if o.type == 'EMPTY' and o.name.startswith("ПЛАТФОРМА"))
edut = [ob[n] for n in ("Толкатель 1 (с рейкой)", "Толкатель 2 (к платформе)", "Крышка канала 1", "Крышка канала 2", "Кожух моторов у порожка", "Кожух моторов у деки", "Низ кожуха у порожка (выступ под руку)",
                        "Стенка у тележек левая", "Стенка у тележек правая")] + [plat]
for o in edut:
    y0 = o.location.y
    for f, p in HODY: o.location.y = y0 - S.HOD * p; o.keyframe_insert("location", index=1, frame=f)
sh = next(o for o in ob if o.name.startswith("Шестерня") and "выдвинут" not in o.name); z0 = sh.rotation_euler.z
for f, p in HODY: sh.rotation_euler.z = z0 - S.HOD * p / S.RD; sh.keyframe_insert("rotation_euler", index=2, frame=f)
# ---------------------------------------------------------------- тележки: поперёк грифа по «струнам» и нажатие
K = S.KLAV; deti = {c.name: c for c in plat.children}
POZY = [[3, 2, 4, 2], [2, 4, 1, 3], [3, 1, 3, 5], [2, 3, 0, 4], [4, 2, 5, 3], [3, 5, 2, 2]]                  # на какой струне (0…5) стоит каждая из четырёх тележек; узел 1 всегда на струнах 2…4 — он виден в разрезе
KLYUCHI = [(1, 0), (12, 0), (20, 1), (80, 1), (88, 2), (102, 2), (110, 3), (124, 3), (132, 4), (170, 4), (178, 5), (192, 5), (205, 5), (240, 0)]   # кадр → номер расстановки
NAZH = [2, 22, 90, 112, 180]                                                                               # кадры, с которых пальцы начинают нажимать (тележки в это время стоят)
PROF = [(0, 0.0, 0.0), (2, K["TH"], 1.0), (3, K["TH_M"], 1.0), (5, K["TH_M"], 1.0), (7, 0.0, 0.0)]         # нажатие: кадр от начала → поворот доски от покоя, рад; села ли тележка на доску
PALEC = [(-3, 0.0), (-1, 1.5), (2, 0.0), (5, 0.0), (7, 0.0)]                                              # палец перед нажатием приподнимается (мм над тележкой)
pal_kol = bpy.data.collections.new("Пальцы (условно)"); sc.collection.children.link(pal_kol)
m_pal = bpy.data.materials.new("палец (условно)"); m_pal.diffuse_color = (0.93, 0.74, 0.60, 0.5); NAKLON, PAL_R = math.radians(22.0), (4.8, 5.4, 12.0)   # палец: вытянутая «капля», наклонена к стороне кнопок


def ellipsoid(name, rx, ry, rz):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
    bm.to_mesh(me); bm.free(); me.materials.append(m_pal)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); pal_kol.objects.link(o); return o


def klyuch_povorota(o, f, a, yc, zc, dz=0.0):
    """ключ: объект (ребёнок пустышки платформы, его координаты = координаты платформы) опущен на dz и повёрнут на угол a вокруг оси x, проходящей через (yc, zc)"""
    c, s_ = math.cos(a), math.sin(a); o.rotation_euler.x = a; o.location.y = yc - (yc * c - zc * s_) + dz * s_; o.location.z = zc - (yc * s_ + zc * c) - dz * c
    o.keyframe_insert("rotation_euler", index=0, frame=f); o.keyframe_insert("location", index=1, frame=f); o.keyframe_insert("location", index=2, frame=f)


tel_vse = []
for k, (u, ya, r) in enumerate(K["UZLY"]):
    tel = deti["telezhka" + u]; s_nej = [deti[n] for n in ("lenta_flazhok_A" + u, "lenta_flazhok_B" + u, "vint_telezhki" + u, "planka" + u, "bobyshka" + u) if n in deti]; doska = deti["klavisha" + u]; shtok = deti["shtok" + u]; tel_vse.append(tel)
    zn = -1.0 if r < 0 else 1.0; yos = ya - zn * K["Y_OS"]; zos = K["Z_OS"]                             # ось качания доски — передний нижний угол её ребра; zn — куда поворот опускает передний край
    for o in [tel] + s_nej:                                                                           # поперёк грифа: тележка и то, что её возит (ушки ленты, винт, планка, бобышка)
        x0 = o.location.x
        for f, n in KLYUCHI: o.location.x = x0 + S.STRUNY_X[POZY[n][k]]; o.keyframe_insert("location", index=0, frame=f)
    zp0 = K["Z_TEL"] + math.hypot(PAL_R[2] * math.cos(NAKLON), PAL_R[0] * math.sin(NAKLON))            # центр наклонённого эллипсоида, когда он касается верха тележки
    pal = ellipsoid("Палец %d (условно)" % (k + 1), *PAL_R); pal.parent = tel; pal.rotation_euler.y = -NAKLON; pal.location = (0.0, ya - zn * 0.35, zp0); pal.keyframe_insert("location", index=2, frame=1)
    for f0 in NAZH:
        f0 += k                                                                                       # пальцы нажимают по очереди, через кадр
        for df, th, sela in PROF:
            klyuch_povorota(doska, f0 + df, zn * th, yos, zos)                                         # доска: передний край вниз
            klyuch_povorota(tel, f0 + df, zn * th, yos, zos)                                           # тележка лежит на доске и качается вместе с ней; планка, винт и концы ленты стоят
            shtok.location.y = zn * K["PLECHO"] * th; shtok.keyframe_insert("location", index=1, frame=f0 + df)            # палка доски вдавливает шток
        for df, dz in PALEC: pal.location.z = zp0 + dz; pal.keyframe_insert("location", index=2, frame=f0 + df)
print("анимация: едут %d объектов, тележек %d, нажатий на каждую %d; ход %.1f мм, шестерня на %.1f оборота; при щелчке тележка у оси ленты опускается на %.2f мм, доска поворачивается на %.2f°"
      % (len(edut), len(tel_vse), len(NAZH), S.HOD, S.HOD / S.RD / 6.2832, (0.0 - K["Y_OS"]) * K["TH"], math.degrees(K["TH"])))
# ---------------------------------------------------------------- итоговые цвета: на виду только тележки (бронза, как «бутылка» деки), кожухи — как бока деки
def mat(nm, c, met=0.0, sher=0.5):
    m = bpy.data.materials.new(nm); m.diffuse_color = (c[0], c[1], c[2], 1.0); m.metallic = met; m.roughness = sher; return m


M_TEL = bpy.data.materials.get("«бутылка» — бронза") or mat("итог: тележка", (0.72, 0.50, 0.24), 0.7, 0.35); M_KOZH = bpy.data.materials.get("бок у грифа — графит светлый") or mat("итог: кожух", (0.30, 0.36, 0.48), 0.2, 0.42)
M_LEN, M_TEM, M_MET, M_NIZ = mat("итог: лента", (0.035, 0.035, 0.04)), mat("итог: доски и стойки", (0.13, 0.14, 0.17)), mat("итог: металл", (0.33, 0.34, 0.37), 0.6, 0.4), mat("итог: низ кожуха и толкатель", (0.10, 0.11, 0.13), 0.1, 0.5)
M_KN, M_SHT, M_DER, M_ZHG = mat("итог: кнопка", (0.10, 0.14, 0.75)), mat("итог: шток кнопки", (0.85, 0.85, 0.88)), mat("итог: держатель кнопки", (0.42, 0.29, 0.12)), mat("итог: провода", (0.30, 0.06, 0.06))
M_DOS = mat("итог: доска-клавиша", (0.21, 0.23, 0.29))                                                 # чуть светлее стоек: в разрезе доску с палкой видно отдельно
TEMNOE = ("dno", "korob", "balka", "motor", "perehodnik", "platforma", "doska", "klavisha", "bokovina", "ugolok", "stolbik", "salazki", "shtyk")
for c in plat.children:
    if c.type != 'MESH' or c.name.startswith("Палец"): continue
    n = c.name
    m = (M_TEL if n.startswith("telezhka") else M_LEN if any(k in n for k in ("remen", "gnezdo", "lenta")) else M_KN if n.startswith("knopka") else M_SHT if n.startswith("shtok") else M_DER if n.startswith("derzhatel") else M_DOS if n.startswith("klavisha") else
         M_ZHG if n.startswith(("zhgut", "provod")) else M_TEM if any(k in n for k in TEMNOE) else M_MET)
    c.data.materials.clear(); c.data.materials.append(m)
for o in ob:
    if o.type != 'MESH' or o.parent is plat or o.name.startswith("Палец"): continue
    m = M_KOZH if o.name.startswith(("Кожух", "Стенка")) else M_NIZ if o.name.startswith(("Низ кожуха", "Толкатель", "Крышка канала")) else None
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
# ---------------------------------------------------------------- камеры
def kamera(name, loc, target, massh, roditel=None, srez=1.0):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = massh; cd.clip_start = srez; cd.clip_end = 6000.0
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.parent = roditel; return c


yc = 0.5 * (S.PLAT_KOR_NPZ[0] + S.PLAT_KOR_NPZ[1])                                                   # середина области пальцев в координатах платформы; камеры-«дети» пустышки едут вместе с платформой
kam_rab = kamera("Камера: работа", (-430.0, -60.0, 330.0), (0.0, 320.0, 8.0), 470.0); kam_bok = kamera("Камера: сбоку", (-1500.0, 360.0, 0.0), (0.0, 360.0, 0.0), 660.0)
kam_pl = kamera("Камера: платформа", (-190.0, yc - 150.0, 150.0), (0.0, yc, 6.0), 250.0, plat); kam_niz = kamera("Камера: платформа снизу", (-175.0, yc - 150.0, -125.0), (0.0, yc, -4.0), 250.0, plat)
X_SR = -8.3; kam_n = kamera("Камера: нажатие (разрез)", (-80.0, -3.0, 14.5), (0.0, -3.0, 14.5), 36.0, plat, srez=X_SR + 80.0)   # смотрит вдоль досок, срез по оси болта крепления доски: болт со втулкой, язычок, кнопка и шток узла 1
# ---------------------------------------------------------------- кадры
r = sc.render; r.image_settings.file_format = 'PNG'; r.resolution_percentage = 100; r.film_transparent = False
try: sc.display.shading.show_object_outline = True; sc.display.shading.object_outline_color = (0.0, 0.0, 0.0)
except Exception as e: print("контур:", e)
for kam, papka, kadry in ((kam_rab, KADRY, range(1, 241, 2)), (kam_pl, KADRY + "_pl", range(1, 241, 2)), (kam_n, KADRY + "_n", range(84, 106))):
    os.makedirs(papka, exist_ok=True); sc.camera = kam; r.resolution_x, r.resolution_y = 960, 540
    for f in kadry:
        sc.frame_set(f); r.filepath = os.path.join(papka, "k_%03d.png" % f); bpy.ops.render.render(write_still=True)
sc.camera = kam_bok; r.resolution_x, r.resolution_y = 1600, 560
for f, nm in ((1, "sboku_u_deki"), (80, "sboku_u_porozhka")):
    sc.frame_set(f); r.filepath = os.path.join(H, "img", "anim_%s.png" % nm); bpy.ops.render.render(write_still=True)
r.resolution_x, r.resolution_y = 1600, 900
for kam, nm, f, s_palcami in ((kam_pl, "korpus_blender", 196, False), (kam_niz, "korpus_blender_snizu", 196, False), (kam_pl, "klavishi_palcy", 93, True), (kam_n, "nazhatie_pokoj", 88, True), (kam_n, "nazhatie_shchelchok", 92, True)):
    pal_kol.hide_render = not s_palcami; sc.camera = kam; sc.frame_set(f); r.filepath = os.path.join(H, "img", nm + ".png"); bpy.ops.render.render(write_still=True)   # крупно: платформа посередине грифа; нажатие узла 1 в разрезе
pal_kol.hide_render = False
# ---------------------------------------------------------------- сцена открывается камерой на платформе, на первом кадре
sc.camera = kam_pl; sc.frame_set(1); r.resolution_x, r.resolution_y = 1600, 900
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            for sp in a.spaces:
                if sp.type == 'VIEW_3D' and sp.region_3d is not None: sp.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, DST)); print("сохранено:", DST, "| кадров:", len(os.listdir(KADRY)), "+", len(os.listdir(KADRY + "_pl")), "+", len(os.listdir(KADRY + "_n")))
