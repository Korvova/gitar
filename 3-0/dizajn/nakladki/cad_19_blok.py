# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 19 (14.12.2026): ОТДЕЛЬНАЯ СЦЕНА БЛОКА НА ЧЕТЫРЕ ТЕЛЕЖКИ. Владелец: «открой отдельно только блок из 4-х тележек, пока чтобы он
# не двигался по грифу, чтобы всё детально рассмотреть и правки внести».
# Берёт платформу из stl_platforma/<PLAT_FAJL> (platforma_9_klavishi.py + platforma_6_ugly.py: блок с досками-клавишами и креплением досок) и корпус из
# stl_shema2/ (кожухи, низ кожуха, боковые стенки — в положении «у деки», сдвинуты в оси платформы) и пишет blok_4_telezhki.blend. Анимации нет: ничего
# не едет и не нажимается. Деки, толкателя и привода в сцене нет; гриф — условный кусок плиты под блоком.
# Оси и единицы: миллиметры; x поперёк грифа, y вдоль (0 — ось ленты первой тележки, ленты через 14 мм), z вверх от верха плиты грифа.
# Детали разложены по коллекциям (можно скрывать целиком): тележки с досками и кнопками; боковины; ленты, звёздочки, ролики; моторы; пол и провода;
# корпус (кожухи и стенки — скрыт при открытии); гриф. Имена — по-русски, у деталей узлов в начале номер тележки от порожка: [1]…[4].
# Точка привязки каждой детали — в её середине, место в блоке записано в Delta Location: Location = (0, 0, 0) значит «на месте», Alt+G возвращает деталь.
# Камеры: «Камера: блок», «Камера: сверху», «Камера: крепление доски», «Камера: крепление доски (разрез по болту)» — срез по оси болта первой
# тележки (x = −8,3), «Камера: опора доски на боковине».
# Существующий файл сцены не перезаписывается (владелец вносит в нём правки): следующий запуск пишет blok_4_telezhki_2.blend и так далее.
# Запуск:  blender -b --factory-startup -P cad_19_blok.py -- <эта папка>      (потом открыть blok_4_telezhki.blend)
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
H = sys.argv[sys.argv.index("--") + 1]; sys.path.insert(0, H); import cad_shema2_param as S
DST, n_ = "blok_4_telezhki.blend", 1
while os.path.exists(os.path.join(H, DST)): n_ += 1; DST = "blok_4_telezhki_%d.blend" % n_      # существующую сцену не перезаписывать: владелец правит в ней
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; sc.name = "Блок на четыре тележки"; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
KOL = ["1. Тележки, доски-клавиши, кнопки", "2. Боковины", "3. Ленты, звёздочки, ролики", "4. Моторы", "5. Пол и провода", "6. Корпус: кожухи и стенки (скрыт)", "7. Гриф (кусок плиты, условно)"]
kol = []
for n in KOL: c = bpy.data.collections.new(n); sc.collection.children.link(c); kol.append(c)
NOMER = {"1": 1, "2": 2, "2_zerk": 3, "1_zerk": 4}
UZEL = (("klavisha", "Доска-клавиша", 0), ("telezhka", "Тележка", 0), ("vint_telezhki", "Винт М2 × 5 тележки", 0), ("planka", "Планка тележки", 0), ("bobyshka", "Бобышка ушка ленты (надставка)", 0), ("lenta_flazhok_A", "Ушко ленты А", 0), ("lenta_flazhok_B", "Ушко ленты Б (с бобышкой)", 0),
        ("knopka", "Кнопка 6 × 3 × 4,3", 0), ("shtok", "Шток кнопки", 0), ("vtulka", "Втулка болта доски", 0), ("bolt_doski", "Болт М2 × 8 доски", 0), ("derzhatel_kraj", "Держатель кнопки с креплением доски (крайний узел)", 0),
        ("provod_knopki", "Провод кнопки", 4), ("lenta", "Лента", 2), ("zvezdochka", "Звёздочка", 2), ("rolik", "Ролик", 2), ("stolbik_pered", "Передний столбик ролика", 2), ("stolbik_rolika", "Столбик ролика с трубкой", 2),
        ("vint_stolbika", "Винты столбика", 2), ("vint_zvezdochki", "Винт звёздочки", 2))
PROCH = (("derzhatel_para", "Держатель кнопок средней пары с креплением досок", 0), ("bokovina_L", "Боковина левая", 1), ("bokovina_P", "Боковина правая", 1), ("shtyk_dlinnyj_B", "Длинный штык мотора Б (условно)", 2),
         ("motor_A", "Мотор А", 3), ("motor_B", "Мотор Б", 3), ("perehodnik_A", "Переходник мотора А", 3), ("perehodnik_B", "Переходник мотора Б", 3), ("platforma_B", "Платформа мотора Б", 3),
         ("shtyk_platforma_A", "Платформа со штыком мотора А", 3), ("salazki_A", "Салазки мотора А", 3), ("salazki_B", "Салазки мотора Б", 3), ("vint_motora_A", "Винты мотора А", 3), ("vint_motora_B", "Винты мотора Б", 3),
         ("dno", "Пол платформы (условно)", 4), ("zhgut_L", "Жгут проводов левый", 4), ("zhgut_P", "Жгут проводов правый", 4))


def kto(nm):
    """имя сетки платформы → (имя в сцене, номер коллекции)"""
    for b, ru, k in UZEL:                                                                             # детали узлов: в конце имени — узел (1, 2, 2_zerk, 1_zerk), у проводов ещё буква
        if not nm.startswith(b): continue
        h = nm[len(b):]; bukva = ""
        if b == "provod_knopki": h, bukva = h[:-2], " " + h[-1]
        if h in NOMER: return "[%d] %s%s" % (NOMER[h], ru, bukva), k
    for b, ru, k in PROCH:
        if nm == b: return ru + (" (у порожка)" if k == 3 or b == "shtyk_dlinnyj_B" else ""), k
        if nm == b + "_zerk": return ru + " (у деки)", k
    return nm, 4


def material(name, rgb, alfa=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (rgb[0], rgb[1], rgb[2], alfa); m.roughness = 0.5
    b = m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return m


def setka(name, v, f, m, k):
    """сетка вокруг своей середины, место — в Delta Location"""
    v = np.asarray(v, float); c = 0.5 * (v.min(0) + v.max(0)); me = bpy.data.meshes.new(name); me.from_pydata((v - c).tolist(), [], np.asarray(f, int).tolist()); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); kol[k].objects.link(o); o.delta_location = c.tolist(); return o


PL = np.load(os.path.join(H, "stl_platforma", S.PLAT_FAJL), allow_pickle=False); mats = {}; n_pl = 0
for i, nm in enumerate(str(x) for x in PL["imena"]):
    ru, k = kto(nm); rgb = tuple(round(float(c), 3) for c in PL["cveta"][i]); m = mats.get(rgb) or mats.setdefault(rgb, material("цвет %.2f %.2f %.2f" % rgb, rgb)); setka(ru, PL["v%d" % i], PL["f%d" % i], m, k); n_pl += 1
# ---------------------------------------------------------------- корпус: STL схемы 2 в положении «у деки», в оси платформы
SS = os.path.join(H, "stl_shema2"); m_k = material("корпус — графит", (0.30, 0.34, 0.42)); m_n = material("низ кожуха", (0.20, 0.22, 0.27)); n_k = 0
for line in open(os.path.join(SS, "SPISOK.txt"), encoding="utf-8"):
    if not line.startswith("shema2_"): continue
    fn, nm = [x.strip() for x in line.split("—", 1)]
    if "выдвинут" in nm or not nm.startswith(("Кожух", "Низ кожуха", "Стенка у тележек")): continue
    pered = set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=os.path.join(SS, fn)); o = [x for x in bpy.data.objects if x not in pered][0]; me = o.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co[:, 1] -= S.PLAT_SD; f = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o, do_unlink=True)
    setka(nm, co, f, m_n if nm.startswith("Низ") else m_k, 5); n_k += 1
g = setka("Гриф: кусок плиты 52 × 2 (условно)", [(x, y, z) for x in (-S.GW / 2, S.GW / 2) for y in (S.Y_K_NPZ[0] - 25.0, S.Y_K_NPZ[1] + 5.0) for z in (-S.PL_T, 0.0)],
          [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material("гриф — чёрный", (0.06, 0.06, 0.07)), 6)
lk = bpy.context.view_layer.layer_collection.children; lk[KOL[5]].hide_viewport = True                 # корпус скрыт (глаз в Outliner), чтобы было видно механику
# ---------------------------------------------------------------- вид в окне и камеры
yc = 0.5 * (S.PLAT_KOR_NPZ[0] + S.PLAT_KOR_NPZ[1])


def kamera(name, loc, target, massh, srez=1.0):
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = massh; cd.clip_start = srez; cd.clip_end = 3000.0
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return c


kam = kamera("Камера: блок", (-150.0, yc - 130.0, 150.0), (0.0, yc, 8.0), 175.0); kam_v = kamera("Камера: сверху", (0.0, yc, 300.0), (0.0, yc, 0.0), 175.0)
X_B = -8.3; kam_r = kamera("Камера: крепление доски (разрез по болту)", (-80.0, -3.5, 12.5), (0.0, -3.5, 12.5), 34.0, srez=X_B + 80.0)
kam_k = kamera("Камера: крепление доски", (-52.0, 44.0, 44.0), (-7.0, -4.0, 10.0), 44.0)
kam_o = kamera("Камера: опора доски на боковине", (-80.0, -14.0, 27.0), (-26.0, -1.0, 18.2), 17.0)   # снаружи на левую боковину первой тележки: ребро доски лежит в угловом гнезде
kam_t = kamera("Камера: тележка и планка", (-26.0, 40.0, 46.0), (0.0, 1.5, 21.0), 26.0)               # первая тележка сверху-спереди: сплошной верх, спереди в кармане планка на винте
kam_tr = kamera("Камера: тележка (разрез по винту)", (-80.0, 0.8, 19.6), (0.0, 0.8, 19.6), 21.0, srez=80.0)   # разрез по оси винта первой тележки: планка, бобышка ушка, доска с ребром
cam_p, cel = Vector((-150.0, yc - 130.0, 150.0)), Vector((0.0, yc, 8.0)); rot = (cel - cam_p).to_track_quat('-Z', 'Y')
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces.active; sp.clip_start = 0.5; sp.clip_end = 5000.0; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.light = 'STUDIO'; sp.shading.show_cavity = True; sp.overlay.grid_scale = 0.01
        try: r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = cel; r3.view_rotation = rot; r3.view_distance = 230.0
        except Exception as e: print("вид:", e)
# ---------------------------------------------------------------- картинки
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'MATERIAL'; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_object_outline = True; sh.object_outline_color = (0.0, 0.0, 0.0)
r = sc.render; r.resolution_x, r.resolution_y = 1600, 900; r.film_transparent = False; r.image_settings.file_format = 'PNG'


def kadr(k, name, skryt=()):
    sp = [o for o in bpy.data.objects if o.name.startswith(skryt)] if skryt else []
    for o in sp: o.hide_render = True
    sc.camera = k; r.filepath = os.path.join(H, "img", name); bpy.ops.render.render(write_still=True)
    for o in sp: o.hide_render = False


for o in kol[5].objects: o.hide_render = True                                                           # на картинках корпус тоже скрыт
kadr(kam, "blok_obshij.png"); kadr(kam_v, "blok_sverhu.png"); kadr(kam_r, "blok_kreplenie_razrez.png"); kadr(kam_o, "blok_opora.png", skryt=("[1] Тележка", "[1] Винт М2", "[1] Ушко", "[1] Планка", "[1] Бобышка"))
kadr(kam_t, "blok_telezhka.png", skryt=("[2]", "[3]", "[4]", "Держатель кнопок средней")); kadr(kam_tr, "blok_telezhka_razrez.png")
kadr(kam_k, "blok_kreplenie.png", skryt=("[1] Тележка", "[1] Винт", "[1] Ушко", "[1] Планка", "[1] Бобышка", "[1] Лента", "[1] Звёздочка", "[1] Ролик", "[1] Передний столбик", "[1] Столбик", "[2]", "[3]", "[4]", "Боковина", "Держатель кнопок средней", "Мотор", "Переходник",
                                        "Платформа", "Салазки", "Винты мотора", "Длинный штык"))
for o in kol[5].objects: o.hide_render = False
sc.camera = kam; bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, DST)); print("СОХРАНЕНО: %s — деталей платформы %d, корпуса %d (скрыт), кусок грифа; анимации нет" % (DST, n_pl, n_k))
