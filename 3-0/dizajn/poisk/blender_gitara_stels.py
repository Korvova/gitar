# -*- coding: utf-8 -*-
# ДИЗАЙН «СТЕЛС» (09.12.2026) — гранёный: плоские грани и острые рёбра, как у самолёта-невидимки и угловатых машин. Форма своя.
# Просьба владельца: «можешь сделать в стиле стелс или ламборджини или машины тесла». Два цвета: матовый чёрный с оранжевым светом и «нержавейка».
# Устройство то же, что у «Монолита»: сквозной хребет, поезд по варианту 3 (моторы снизу), электроника в толкателе, струны в корпусе, головка-дисплей.
# Запуск: blender -b --factory-startup -P blender_gitara_stels.py [-- render [stal]]  →  gitara_stels.blend / gitara_stels_stal.blend (+ img/s_*.png)
import bpy, bmesh, os, sys, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
WG, WP, T_GR, MENZURA = 24.0, 26.0, 3.0, 650.0
ZB1, ZBM, ZB0, ZS = 31.0, 9.0, -17.0, 31.0           # корпус: верх, пояс (острое ребро по контуру), низ. Верх — одна плоскость: хребет не торчит (замечание владельца), толкатель уходит внутрь корпуса
Y_HR, L_TOLK, Y_START, HOD = 468.0, 360.0, 15.0, 320.0
STAL_TEMA = "stal" in ARGS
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


if STAL_TEMA:
    KORPUS = lambda: mat("корпус: шлифованная нержавейка", (0.56, 0.57, 0.59), 0.30, 1.0)
    DET = lambda: mat("детали: чёрный матовый", (0.020, 0.020, 0.022), 0.55, 0.2)
    SVET = lambda: mat("свет: белый", (0.85, 0.92, 1.0), 0.4, 0.0, 0.0, 8.0)
    KLAV = lambda: mat("тележки: чёрные", (0.020, 0.020, 0.022), 0.45, 0.2)
else:
    KORPUS = lambda: mat("корпус: матовый чёрный", (0.022, 0.022, 0.025), 0.52, 0.35)
    DET = lambda: mat("детали: графит", (0.050, 0.051, 0.055), 0.45, 0.6)
    SVET = lambda: mat("свет: оранжевый", (1.0, 0.33, 0.04), 0.4, 0.0, 0.0, 9.0)
    KLAV = lambda: mat("тележки: шлифованная сталь", (0.62, 0.63, 0.65), 0.28, 1.0)
STEKLO = lambda: mat("чёрное стекло", (0.004, 0.005, 0.008), 0.04, 0.0, 1.0)
STAL = lambda: mat("сталь (лады, струны)", (0.70, 0.70, 0.72), 0.26, 1.0)
SHCHEL = lambda: mat("щель", (0.003, 0.003, 0.003), 0.95)
POL = lambda: mat("студия", (0.30, 0.31, 0.33) if STAL_TEMA else (0.16, 0.165, 0.18), 0.6)


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o


def vnutr(pts, d):
    """контур, сдвинутый внутрь на d (углы — в стык, без скруглений)"""
    n = len(pts); S = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1.0 if S > 0 else -1.0; out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); return (-dy / L * sg, dx / L * sg)
        n1, n2 = nrm(a, b), nrm(b, c); k = d / (1.0 + n1[0] * n2[0] + n1[1] * n2[1]); out.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return out


def gran(name, pts, zb, zm, zt, d_top, d_bot, m, parent):
    """гранёное тело: контур pts на высоте пояса zm, кверху сужается на d_top (до zt), книзу — на d_bot (до zb). Грани плоские, рёбра острые."""
    n = len(pts); top = vnutr(pts, d_top) if d_top else pts; bot = vnutr(pts, d_bot) if d_bot else pts; v = [(x, y, zt) for x, y in top]; f = [tuple(range(n))]
    if zm < zt - 1e-6 and zm > zb + 1e-6:
        v += [(x, y, zm) for x, y in pts] + [(x, y, zb) for x, y in bot]
        f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(3 * n - 1, 2 * n - 1, -1))]
    else:
        v += [(x, y, zb) for x, y in bot]; f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(2 * n - 1, n - 1, -1))]
    return mesh_obj(name, v, f, m, parent)


def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(name, x0, x1, y0, y1, z0, z1, m, parent): return gran(name, rect(x0, x1, y0, y1), z0, z0, z1, 0.0, 0.0, m, parent)


def ngon(cx, cy, r, n, a0=0.0): return [(cx + r * math.cos(math.radians(a0) + 2 * math.pi * i / n), cy + r * math.sin(math.radians(a0) + 2 * math.pi * i / n)) for i in range(n)]


def ploskie(name, polys, z, m, parent):
    v, f = [], []
    for pg in polys:
        k = len(v); v += [(x, y, z) for x, y in pg]; f.append(tuple(range(k, k + len(pg))))
    return mesh_obj(name, v, f, m, parent)


root = emp("ГИТАРА «Стелс»", None, (0, 0, 0), 30.0)
# ---- корпус: угловатая «восьмёрка» — плечи, талия, нижняя часть; по контуру острое ребро-пояс, сверху и снизу скошенные грани
KONT = [(34, 470), (150, 562), (118, 652), (178, 792), (112, 902), (-112, 902), (-178, 792), (-118, 652), (-150, 562), (-34, 470)]
gran("корпус: гранёный, верх — одна плоскость; толкатель уходит внутрь", KONT, ZB0, ZBM, ZB1, 30.0, 20.0, KORPUS(), root)
for sx in (-1, 1): box("линия света: продолжение грифа по корпусу", *sorted((sx * 41.6, sx * 42.6)), 566, 872, ZB1 + 0.02, ZB1 + 0.6, SVET(), root)
box("световая полоса на хвосте", -96, 96, 866, 868.2, ZB1 + 0.02, ZB1 + 0.6, SVET(), root)
# ---- струны правой руки на хребте
box("окно под струнами: чёрное стекло", -32, 32, 549, 671, ZS, ZS + 0.3, STEKLO(), root)
for y0, y1 in ((536.0, 551.0), (669.0, 684.0)): gran("опора струн: внутри пружины и датчики", rect(-33.5, 33.5, y0, y1), ZS - 0.5, ZS - 0.5, ZS + 12.5, 3.0, 0.0, DET(), root)
for i in range(6): box("струна %d правой руки: щипать" % (6 - i), -30.0 + 12.0 * i - 1.0, -30.0 + 12.0 * i + 1.0, 550, 670, ZS + 3.0, ZS + 11.5, STAL(), root)
# ---- динамик: косые прорези; регулятор — шестигранник
sl = []
for i in range(7):
    x0, y0 = -128.0 + 9.0 * i, 742.0; sl.append([(x0, y0), (x0 + 3.2, y0), (x0 + 3.2 + 20.0, y0 + 46.0), (x0 + 20.0, y0 + 46.0)])
ploskie("динамик: косые прорези", sl, ZB1 + 0.03, SHCHEL(), root)
gran("регулятор: шестигранник", ngon(98, 752, 15.5, 6, 30), ZB1 - 0.5, ZB1 - 0.5, ZB1 + 10.5, 3.2, 0.0, STAL() if not STAL_TEMA else DET(), root)
ploskie("метка у регулятора", [rect(88, 108, 776.5, 778.3)], ZB1 + 0.04, SVET(), root)
# ---- гриф: сплошная плита (прорези под валы владелец отклонил: «не проканает, что дырки будут» — моторы остаются сверху)
POLOSY = ((-WG, WG),)
for xa, xb in POLOSY: box("гриф: сплошная плита 48 × 3", xa, xb, 0, Y_HR + 14, -T_GR, 0.0, DET(), root)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на грифе)" % (6 - i), x - 0.18, x + 0.18, 2, Y_HR, 0.0, 0.1, STAL(), root)
for i in range(1, 19):
    y = MENZURA * (1 - 2 ** (-i / 12.0))
    for xa, xb in POLOSY: box("лад %d" % i, xa, xb, y - 0.4, y + 0.4, 0.0, 0.2, STAL(), root)
for lad in (3, 5, 7, 9, 12, 15, 17):
    y = MENZURA * (1 - 2 ** (-(lad - 0.5) / 12.0)); ploskie("метка лада %d" % lad, [ngon(dx, y, 2.6, 4) for dx in ((-3.4, 3.4) if lad == 12 else (0.0,))], 0.1, SVET(), root)
box("порожек", -WG, WG, -1.5, 1.5, 0.0, 2.0, STAL(), root)
# ---- головка — гранёный наклонный дисплей
gol = emp("ГОЛОВКА-ДИСПЛЕЙ — наклоняется (вращать по оси X)", root, (0, 0, 0), 25.0); gol.rotation_euler = (math.radians(-26), 0, 0)
GOL = [(-24, -4), (24, -4), (37, -42), (31, -136), (0, -158), (-31, -136), (-37, -42)]
gran("головка: корпус дисплея", GOL, -8.0, -4.0, 0.0, 2.5, 3.5, KORPUS(), gol)
ploskie("дисплей: чёрное стекло", [vnutr(GOL, 6.5)], 0.03, STEKLO(), gol)
ploskie("дисплей: струны", [rect(-15.0 + 6.0 * i - 0.25, -15.0 + 6.0 * i + 0.25, -120, -56) for i in range(6)], 0.08, SVET(), gol)
ploskie("дисплей: ноты", [ngon(-15.0 + 6.0 * i, y, 2.6, 4) for i, y in ((0, -110.0), (2, -98.0), (1, -86.0), (4, -74.0), (3, -64.0))], 0.1, SVET(), gol)
ploskie("дисплей: заголовок", [rect(-20, 6, -44, -41)], 0.08, SVET(), gol)
box("шарнир головки", -20, 20, -3.0, 3.0, -7.5, -0.6, STAL(), root)
# ---- поезд: моторы сверху, лежат вдоль грифа (решение владельца после отказа от прорезей); электроника в толкателе; снизу — выемка под руку
pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
for name, y0, y1 in (("крышка моторов у порожка: два мотора лежат вдоль грифа", -1.0, 38.0), ("крышка моторов у деки", 89.0, 128.0)):
    gran(name, rect(-33.0, 33.0, y0, y1), 0.0, 14.0, 27.0, 5.0, 3.0, KORPUS(), pl)
gran("площадка под пальцы: на 3 мм ниже крышек", rect(-WP, WP, 36.0, 91.0), 0.0, 0.0, 24.0, 0.0, 0.0, KORPUS(), pl)
for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), 3, 124, -T_GR - 1.2, 0.5, KORPUS(), pl)
for i, (x, y) in enumerate(((-15.0, 44.0), (8.0, 57.0), (-4.0, 70.0), (18.0, 83.0))):
    box("щель под тележку %d" % (i + 1), -21.5, 21.5, y - 1.3, y + 1.3, 23.7, 24.05, SHCHEL(), pl)
    gran("ТЕЛЕЖКА %d под палец" % (i + 1), rect(x - 4.25, x + 4.25, y - 6.0, y + 6.0), 24.25, 24.25, 26.4, 1.0, 0.0, KLAV(), pl)
# снизу, под грифом: накладка с выемкой под руку — два скошенных выступа по краям и впадина между ними; за выступы рука двигает поезд вдоль грифа
box("накладка снизу под грифом", -WP, WP, 0.0, 127.0, -T_GR - 3.2, -T_GR - 0.3, KORPUS(), pl)
for name, y0, y1 in (("выступ снизу у порожка: край выемки под руку", 0.0, 22.0), ("выступ снизу у деки: край выемки под руку", 105.0, 127.0)):
    gran(name, rect(-WP, WP, y0, y1), -T_GR - 14.0, -T_GR - 3.0, -T_GR - 3.0, 0.0, 6.5, KORPUS(), pl)
gran("ТОЛКАТЕЛЬ: уходит в хребет, его двигает мотор в корпусе; внутри — платы", rect(-WP, WP, 124.0, 128.0 + L_TOLK), 1.0, 1.0, 27.0, 2.6, 0.0, DET(), pl)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на толкателе)" % (6 - i), x - 0.18, x + 0.18, 132, 128.0 + L_TOLK - 4, 26.95, 27.1, STAL(), pl)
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
cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[0].color = (0.05, 0.052, 0.058, 1); cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.75, 0.77, 0.82, 1)
bg.inputs["Strength"].default_value = 1.0
for name, rot, st, ang, col in (("ключевой свет", (52, 0, -42), 4.2, 6, (1.0, 0.97, 0.93)), ("заполняющий", (64, 0, 125), 0.9, 30, (0.9, 0.94, 1.0)), ("контровой", (76, 0, 205), 2.2, 6, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
ldn = bpy.data.lights.new("свет снизу (только для вида снизу)", 'SUN'); ldn.energy = 0.0; ldn.angle = math.radians(25)
lon = bpy.data.objects.new("свет снизу", ldn); sc.collection.objects.link(lon); lon.rotation_euler = (math.radians(150), 0, math.radians(-50))
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 380, 0); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-700, -520, 640); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 55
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
suf = "_stal" if STAL_TEMA else ""
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "gitara_stels%s.blend" % suf), compress=True); print("saved; движок:", sc.render.engine, "нержавейка" if STAL_TEMA else "чёрный")

if "render" in ARGS:
    K = 61; only = [a for a in ARGS if a.startswith("s_")]
    shots = (("s_1_obshij", (-700, -520, 640), (40, 360, 0), 55, (1600, 1000), None),
             ("s_2_sverhu", (0, 380, 900), None, 50, (1600, 640), 1140.0),
             ("s_3_poezd", (-190, 60, 150), (0, 250, 6), 60, (1600, 1000), None),
             ("s_4_hvost", (330, 1250, 330), (-10, 560, 0), 60, (1600, 1000), None),
             ("s_5_profil", (-900, 380, -4), "x", 50, (1600, 420), 1140.0),
             ("s_7_snizu", (-300, 20, -150), (0, 260, -10), 55, (1600, 1000), None),
             ("s_6_korpus", (-330, 520, 260), (10, 700, 0), 55, (1600, 1000), None))
    for name, loc, tl, lens, res, orto in shots:
        if only and name not in only: continue
        sc.frame_set(K); sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO' if orto else 'PERSP'
        if orto: cam.data.ortho_scale = orto
        cc.mute = tl is None or tl == "x"
        if tl is None: cam.rotation_euler = (0, 0, math.radians(-90))
        elif tl == "x": cam.rotation_euler = (math.radians(90), 0, math.radians(-90))
        else: tg.location = tl
        niz = name.endswith("snizu"); podium.hide_render = niz; ldn.energy = 2.6 if niz else 0.0
        cam.location = loc; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + suf + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
