# -*- coding: utf-8 -*-
# ДИЗАЙН «МОНОЛИТ» (09.12.2026) — свой, в духе «как сделали бы Apple или Tesla»: одна линия от головки до хвоста, матовый тёмный металл, без видимого крепежа.
# Владелец показал для настроения умную гитару другой фирмы и попросил «очень стильную»; здесь форма своя, чужую не повторяем.
#   • ХРЕБЕТ: гриф продолжается сквозь тонкий корпус (40 мм) — в хребте ходит толкатель, на нём же стоят струны правой руки (вики «Т. Струны»).
#   • ПОЕЗД по варианту 3: сверху ровная площадка 20 мм с четырьмя тележками, блоки моторов снизу (они же планки для руки), электроника в толкателе.
#   • ГОЛОВКА — наклонный дисплей. Свет — две тонкие линии вдоль хребта и кольцо у регулятора.
# Запуск: blender -b --factory-startup -P blender_gitara_monolit.py [-- render]  →  gitara_monolit.blend (+ img/w_*.png)
import bpy, bmesh, os, sys, math, mathutils
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
NECK_L, WG, WP, T_GR, MENZURA = 480.0, 24.0, 26.0, 3.0, 650.0
ZB1, ZB0, ZS = 4.0, -36.0, 24.0                      # корпус-крылья: верх и низ; верх хребта
Y_HR, L_TOLK, Y_START, HOD = 468.0, 350.0, 15.0, 316.0   # начало хребта; длина толкателя; ближнее к порожку положение поезда; ход по ладам
TEMA = "belyj" if "belyj" in ARGS else "seryj"
_M = {}


def mat(k, base, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    if k not in _M:
        m = bpy.data.materials.new(k)
        try: m.use_nodes = True
        except Exception: pass
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.04
        if emit: b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
        m.diffuse_color = (*base, 1); m.roughness = rough; m.metallic = metal; _M[k] = m
    return _M[k]


if TEMA == "belyj":
    KORPUS = lambda: mat("корпус: белая керамика", (0.86, 0.86, 0.84), 0.30, 0.0, 0.6)
    GRIF = lambda: mat("гриф и поезд: тёмный металл", (0.060, 0.062, 0.068), 0.42, 1.0)
else:
    KORPUS = lambda: mat("корпус: тёмный матовый металл", (0.085, 0.088, 0.096), 0.42, 1.0)
    GRIF = lambda: mat("гриф и поезд: чёрный металл", (0.040, 0.041, 0.045), 0.44, 1.0)
BEL = lambda: mat("белая керамика (тележки, струны)", (0.90, 0.90, 0.88), 0.22)
STEKLO = lambda: mat("чёрное стекло", (0.004, 0.005, 0.008), 0.04, 0.0, 1.0)
SVET = lambda: mat("свет (линии)", (1.0, 0.80, 0.55), 0.4, 0.0, 0.0, 7.0)
UI = lambda: mat("картинка на дисплее", (1.0, 0.78, 0.50), 0.4, 0.0, 0.0, 5.0)
STAL = lambda: mat("сталь (лады, регулятор)", (0.72, 0.72, 0.74), 0.24, 1.0)
SHCHEL = lambda: mat("щель", (0.004, 0.004, 0.004), 0.9)
POL = lambda: mat("студия", (0.50, 0.51, 0.53), 0.65)


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o


def okrugl(o, r, seg=6, ang=40.0):
    for p in o.data.polygons: p.use_smooth = True
    md = o.modifiers.new("скругление", 'BEVEL'); md.width = r; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(ang)
    wn = o.modifiers.new("нормали", 'WEIGHTED_NORMAL'); wn.keep_sharp = False; return o


def box(name, x0, x1, y0, y1, z0, z1, m, parent, r=0.0):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    o = mesh_obj(name, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent)
    return okrugl(o, r) if r else o


def prizma(name, pts, z0, z1, m, parent, r=0.0, ang=40.0, seg=6):
    n = len(pts); v = [(x, y, z1) for x, y in pts] + [(x, y, z0) for x, y in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, v, f, m, parent); return okrugl(o, r, seg, ang) if r else o


def okruzhnost(x, y, r, n=64): return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rrect(x0, x1, y0, y1, r, n=10):
    """контур прямоугольника со скруглёнными углами"""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts


def kolco(name, r0, r1, z, x, y, m, parent, n=96):
    v = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for r in (r0, r1) for i in range(n)]
    return mesh_obj(name, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, parent)


def tochki(name, centry, r, z, m, parent, n=10):
    v, f = [], []
    for cx, cy in centry:
        k = len(v); v += [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]; f.append(tuple(range(k, k + n)))
    return mesh_obj(name, v, f, m, parent)


# ---- контур корпуса: классическая «восьмёрка» из 2-0/gitara_korpus.py, чуть короче и уже — узнаваемая гитара, но тонкая и гладкая
PROF = [(480, 60), (492, 100), (510, 124), (535, 138), (560, 140), (590, 134), (620, 124), (650, 118), (668, 117), (690, 121), (720, 136), (750, 158), (775, 174), (800, 183), (830, 185),
        (860, 181), (890, 168), (915, 147), (935, 118), (950, 82), (958, 44), (960, 0)]
PROF = [(480 + (y - 480) * 0.875, x * 0.93) for y, x in PROF]


def catmull(pts, per_seg=10):
    p = np.array(pts, float); p = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, per_seg, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p[i]) + (-p[i - 1] + p[i + 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t2 + (-p[i - 1] + 3 * p[i] - 3 * p[i + 1] + p[i + 2]) * t3))
    out.append(p[-2]); return np.array(out)


half = catmull(PROF); east = np.c_[half[:, 1], half[:, 0]][::-1]; west = np.c_[-half[:, 1], half[:, 0]]
KONTUR = np.vstack([east, np.array([[x, 480.0] for x in np.linspace(50, -50, 12)]), west[:-1]]); Y_HV = float(KONTUR[:, 1].max())
root = emp("ГИТАРА «Монолит»", None, (0, 0, 0), 30.0)
# ---- корпус и хребет
prizma("корпус: цельный, тонкий — 40 мм", [tuple(p) for p in KONTUR], ZB0, ZB1, KORPUS(), root, 14.0, 55.0, 9)
prizma("ХРЕБЕТ: гриф продолжается сквозь корпус; внутри ходит толкатель, сверху — струны", [(-29, Y_HR), (29, Y_HR), (42, 548), (42, Y_HV - 8), (-42, Y_HV - 8), (-42, 548)], ZB1 - 2, ZS, KORPUS(), root, 7.0, 40.0, 7)
for sx in (-1, 1): box("линия света вдоль хребта", *sorted((sx * 42.0, sx * 43.0)), 565, Y_HV - 30, ZB1 + 0.02, ZB1 + 0.7, SVET(), root)
# ---- струны правой руки на хребте (вики «Т. Струны»: шесть пластин 2 × 10 × 100 на пружинах, шаг 12)
box("окно под струнами: чёрное стекло", -37, 37, 549, 671, ZS, ZS + 0.3, STEKLO(), root)
for y0, y1 in ((536.0, 551.0), (669.0, 684.0)): box("опора струн: внутри пружины и датчики", -39, 39, y0, y1, ZS - 1, ZS + 12.5, KORPUS(), root, 3.5)
for i in range(6): box("струна %d правой руки: щипать" % (6 - i), -30.0 + 12.0 * i - 1.0, -30.0 + 12.0 * i + 1.0, 550, 670, ZS + 3.0, ZS + 11.5, BEL(), root, 0.6)
# ---- динамик (точки) и регулятор
cx, cy, R, sh = -106.0, Y_HV - 150.0, 44.0, 6.4; cen = []
for i in range(-10, 11):
    for j in range(-10, 11):
        x, y = cx + (i + 0.5 * (j % 2)) * sh, cy + j * sh * 0.866
        if math.hypot(x - cx, y - cy) <= R: cen.append((x, y))
tochki("динамик: поле отверстий", cen, 1.25, ZB1 + 0.03, SHCHEL(), root)
prizma("регулятор: один на всё (громкость, режим, уроки)", okruzhnost(106, Y_HV - 170, 14), ZB1 - 1, ZB1 + 10.5, STAL(), root, 1.8)
kolco("кольцо света у регулятора", 16.0, 17.2, ZB1 + 0.04, 106, Y_HV - 170, SVET(), root)
kolco("индикатор", 0.01, 2.0, ZB1 + 0.04, 106, Y_HV - 128, SVET(), root, 24)
# ---- гриф: три полосы с двумя прорезями — сквозь прорези проходят валы моторов, висящих снизу
POLOSY = ((-WG, -16.25), (-7.25, 7.25), (16.25, WG))
for xa, xb in POLOSY: box("гриф: плита 48 × 3 с двумя прорезями под валы моторов", xa, xb, 0, Y_HR + 14, -T_GR, 0.0, GRIF(), root, 0.6)
for i in range(1, 19):
    y = MENZURA * (1 - 2 ** (-i / 12.0))
    for xa, xb in POLOSY: box("лад %d" % i, xa, xb, y - 0.4, y + 0.4, 0.0, 0.2, STAL(), root)
for lad in (3, 5, 7, 9, 12, 15, 17):
    y = MENZURA * (1 - 2 ** (-(lad - 0.5) / 12.0)); tochki("метка лада %d" % lad, [(-3.2, y), (3.2, y)] if lad == 12 else [(0.0, y)], 2.2, 0.1, BEL(), root, 24)
box("порожек", -WG, WG, -1.5, 1.5, 0.0, 2.0, BEL(), root, 0.5)
# ---- головка — наклонный дисплей
gol = emp("ГОЛОВКА-ДИСПЛЕЙ — наклоняется (вращать по оси X)", root, (0, 0, 0), 25.0); gol.rotation_euler = (math.radians(-26), 0, 0)
prizma("головка: корпус дисплея", rrect(-34, 34, -140, -5, 14), -8.0, 0.0, KORPUS(), gol, 2.6, 60.0)
prizma("дисплей: чёрное стекло", rrect(-30, 30, -135, -12, 10), 0.0, 0.35, STEKLO(), gol)
for i in range(6): box("дисплей: струна", -17.5 + 7.0 * i - 0.2, -17.5 + 7.0 * i + 0.2, -124, -52, 0.35, 0.42, UI(), gol)
for i, y in ((0, -114.0), (2, -100.0), (1, -88.0), (4, -76.0), (3, -64.0)): tochki("дисплей: нота", [(-17.5 + 7.0 * i, y)], 2.3, 0.44, UI(), gol, 20)
box("дисплей: заголовок", -22, 4, -40, -37, 0.35, 0.42, UI(), gol)
box("шарнир головки", -20, 20, -3.2, 3.2, -7.5, -0.6, STAL(), root, 2.8)
# ---- поезд (вариант 3): сверху ровная площадка, блоки моторов снизу, электроника в толкателе
pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
box("площадка под пальцы: ровная, 20 мм", -WP, WP, -0.5, 134.6, 0.0, 19.8, KORPUS(), pl, 2.4)
for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), 3, 131, -T_GR - 1.2, 0.5, KORPUS(), pl, 0.5)
for i, (x, y) in enumerate(((-12.0, 42.35), (9.0, 58.8), (-6.0, 75.3), (14.0, 91.75))):
    box("щель под тележку %d" % (i + 1), -23.0, 23.0, y - 1.3, y + 1.3, 19.5, 19.85, SHCHEL(), pl)
    box("ТЕЛЕЖКА %d под палец" % (i + 1), x - 4.25, x + 4.25, y - 6.2, y + 6.2, 20.05, 22.0, BEL(), pl, 1.3)
for name, y0, y1 in (("БЛОК МОТОРОВ СНИЗУ у порожка: он же планка — ребром ладони двигать поезд", -0.5, 30.0), ("БЛОК МОТОРОВ СНИЗУ у деки: он же планка для руки", 104.0, 134.6)):
    box(name, -WP, WP, y0, y1, -T_GR - 31.0, -T_GR - 0.3, KORPUS(), pl, 5.0)
box("ТОЛКАТЕЛЬ: уходит в хребет, его двигает мотор в корпусе; внутри — платы", -WP, WP, 130.6, 134.6 + L_TOLK, 1.0, 19.8, GRIF(), pl, 1.5)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на толкателе)" % (6 - i), x - 0.18, x + 0.18, 137, 134.6 + L_TOLK - 2, 19.75, 19.9, STAL(), pl)
for fr in range(1, FR + 2, 6):
    pl.location.y = Y_START + HOD * 0.5 * (1 - math.cos(2 * math.pi * (fr - 1) / FR)); pl.keyframe_insert("location", index=1, frame=fr)
pl.lock_location = (True, False, True); pl.lock_rotation = (True, True, True); sc.frame_set(1)
# ---- студия, свет
podium = box("студия: пол", -4000, 4000, -3000, 4000, ZB0 - 2.6, ZB0 - 0.6, POL(), None)
w = bpy.data.worlds.new("мир"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; bg = nt.nodes.get("Background"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx_.inputs[0]); nt.links.new(sx_.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[0].color = (0.16, 0.165, 0.18, 1); cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.95, 0.96, 1.0, 1)
bg.inputs["Strength"].default_value = 1.0
for name, rot, st, ang, col in (("ключевой свет", (50, 0, -38), 3.0, 18, (1.0, 0.97, 0.93)), ("заполняющий", (64, 0, 125), 0.8, 35, (0.9, 0.94, 1.0)), ("контровой", (74, 0, 205), 1.4, 10, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
ldn = bpy.data.lights.new("свет снизу (только для вида снизу)", 'SUN'); ldn.energy = 0.0; ldn.angle = math.radians(25)
lon = bpy.data.objects.new("свет снизу", ldn); sc.collection.objects.link(lon); lon.rotation_euler = (math.radians(150), 0, math.radians(-50))
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 380, 0); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-560, -380, 520); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 60
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
try: sc.eevee.taa_render_samples = 96; sc.eevee.use_raytracing = True
except Exception as e: print("eevee:", e)
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'MATERIAL'; sp.clip_start, sp.clip_end = 5.0, 30000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 380, 0); r3.view_distance = 1300; r3.view_rotation = mathutils.Euler((math.radians(55), 0, math.radians(-30))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "gitara_monolit%s.blend" % ("_belyj" if TEMA == "belyj" else "")), compress=True); print("saved; движок:", sc.render.engine, "тема:", TEMA)

if "render" in ARGS:
    K = 61; suf = "_belyj" if TEMA == "belyj" else ""; only = [a for a in ARGS if a.startswith("w_")]
    shots = (("w_1_obshij", (-700, -520, 640), (40, 360, 0), 55, (1600, 1000), None),
             ("w_2_sverhu", (0, 380, 900), None, 50, (1600, 640), 1140.0),
             ("w_3_poezd", (-190, 60, 150), (0, 250, 6), 60, (1600, 1000), None),
             ("w_4_struny", (-270, 420, 190), (10, 625, 20), 60, (1600, 1000), None),
             ("w_5_displej", (-150, -300, 170), (0, -62, 26), 70, (1600, 1000), None),
             ("w_6_profil", (-900, 380, -4), "x", 50, (1600, 420), 1140.0),
             ("w_7_snizu", (-300, 20, -150), (0, 260, -10), 55, (1600, 1000), None),
             ("w_8_hvost", (330, 1250, 330), (-10, 560, 0), 60, (1600, 1000), None))
    for name, loc, tl, lens, res, orto in shots:
        if only and name not in only: continue
        sc.frame_set(K); sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO' if orto else 'PERSP'
        if orto: cam.data.ortho_scale = orto
        cc.mute = tl is None or tl == "x"
        if tl is None: cam.rotation_euler = (0, 0, math.radians(-90))                     # сверху: головка справа
        elif tl == "x": cam.rotation_euler = (math.radians(90), 0, math.radians(-90))     # профиль: смотрим вдоль +x, головка справа
        else: tg.location = tl
        niz = name.endswith("snizu"); podium.hide_render = niz; ldn.energy = 2.6 if niz else 0.0
        cam.location = loc; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + suf + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
