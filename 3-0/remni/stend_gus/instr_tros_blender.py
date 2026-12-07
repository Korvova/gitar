# Инструкция «как завести нить» — рендеры шагов со стрелками (Blender, фон).
# blender -b -P instr_tros_blender.py -- <папка_вывода>   → step1.png … step6.png + labels.json (подписи дорисовывает instr_tros_podpisi.py)
# Детали — из asm_k4 (klepka4.py). Нить А (оранжевая): передний ряд тележки → ближний отсек барабана → винт М2 × 4.
# Нить Б (синяя): задний ряд → вокруг ролика → под низом → дальний отсек барабана → винт М2 × 6.
import bpy, os, sys, math, json, mathutils
from bpy_extras.object_utils import world_to_camera_view
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm_k4")
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True)
X_R, Z_M, R, RT = 20.2, 14.0, 5.0, 0.2           # ось барабана/ролика, радиус, радиус нити
Y_A, Y_B, X_ANC, TZ0, Z_RB1 = 1.1, -1.1, 2.6, 20.0, 21.0
Y_FACE = 2.5                                     # передний торец барабана (головки винтов)
SCR_A, SCR_B = (X_R + 2.8, Z_M), (X_R, Z_M - 2.8)   # винт А — справа от оси (наружу), винт Б — под осью
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
sh.show_shadows = False; sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.96, 0.96, 0.97)
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.render.film_transparent = False


def mat(name, c):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = c; return m


def imp(n, c, name=None):
    p = os.path.join(A, n + ".stl")
    if not os.path.exists(p): return None
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]; o.name = name or n
    o.data.materials.append(mat(o.name, c)); return o


P = {n: imp(n, c) for n, c in (("osnova", (0.62, 0.64, 0.68, 1)), ("salazki", (0.55, 0.45, 0.75, 1)), ("motor", (0.15, 0.15, 0.17, 1)),
                               ("perehodnik", (0.3, 0.55, 0.95, 1)), ("platforma", (0.95, 0.8, 0.25, 1)), ("vinty_m2", (0.8, 0.8, 0.82, 1)),
                               ("rolik", (0.86, 0.86, 0.88, 1)), ("stolbik", (0.85, 0.6, 0.3, 1)), ("stolbik_p", (0.8, 0.5, 0.2, 1)),
                               ("ugolki", (0.85, 0.6, 0.3, 1)), ("rejka", (0.3, 0.38, 0.85, 1)), ("tel", (0.15, 0.65, 0.25, 1)),
                               ("vinty_st", (0.8, 0.8, 0.82, 1)), ("vinty_ug", (0.8, 0.8, 0.82, 1)))}
P = {k: v for k, v in P.items() if v}
OR, BL, RED = (1.0, 0.5, 0.05, 1), (0.1, 0.45, 1.0, 1), (0.9, 0.05, 0.05, 1)


def curve(name, pts, r, c):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(mat(name, c)); return o


def cone(name, p, d, r, h, c):                   # наконечник стрелки: из p вдоль d
    d = mathutils.Vector(d).normalized()
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0, depth=h, location=mathutils.Vector(p) + d * h / 2)
    o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(mat(name, c)); return o


def arrow(name, pts, r=0.35, c=RED, head=2.2):   # стрелка по ломаной, наконечник в конце
    pts = [mathutils.Vector(p) for p in pts]; d = (pts[-1] - pts[-2]).normalized()
    objs = [curve(name, [tuple(p) for p in pts[:-1]] + [tuple(pts[-1] - d * head * 0.8)], r, c), cone(name + "_н", pts[-1] - d * head, d, r * 3.2, head, c)]
    return objs


def arc(cx, cz, y, rr, a0, a1, n=40, plane="xz"):
    return [(cx + rr * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, cz + rr * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def tangent(px, pz, cx, cz, rr, upper=True, side=1):
    dx, dz = px - cx, pz - cz; d = math.hypot(dx, dz); a = math.atan2(dz, dx); b = math.acos(rr / d)
    return math.degrees(a - side * b)


def spiral(cx, cz, y0, y1, a0, a1, rr=R + RT, n=None):
    n = n or max(8, int(abs(a1 - a0) / 6))
    return [(cx + rr * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y0 + (y1 - y0) * i / n, cz + rr * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def nit_A(xc, turns_extra):                      # от узелка в тележке → верх барабана → наружу вниз … → в каплю (вдоль x) снаружи → насквозь
    x0 = xc - X_ANC
    pts = [(x0, Y_A, Z_RB1 - 0.3), (x0, Y_A, TZ0 - 0.2)]
    if x0 < X_R - 1:
        a_t = tangent(x0, TZ0 - 0.2, X_R, Z_M, R + RT, side=1)    # верхняя касательная
    else:
        a_t = 90.0
    a_end = 0.0 - 360.0 * turns_extra           # заходит в наружное отверстие капли (угол 0°)
    pts += spiral(X_R, Z_M, Y_A + 0.35, Y_A - 0.35, a_t, a_end)
    pts += [(X_R + R - 0.3, Y_A - 0.35, Z_M), (X_R - R - 2.5, Y_A - 0.35, Z_M)]   # насквозь, хвост внутрь
    return pts


def nit_B(xc, turns):                            # узелок → верх ролика → вокруг ролика снаружи → низ → барабан снизу → в каплю (вертикальная) снизу → насквозь вверх
    x0 = xc + X_ANC
    pts = [(x0, Y_B, Z_RB1 - 0.3), (x0, Y_B, TZ0 - 0.2)]
    a_t = tangent(x0, TZ0 - 0.2, -X_R, Z_M, R + RT, side=-1)   # верхняя касательная
    pts += spiral(-X_R, Z_M, Y_B, Y_B, a_t, 270.0)
    a_end = -90.0 + 360.0 * turns
    pts += spiral(X_R, Z_M, Y_B - 0.35, Y_B + 0.35, -90.0, a_end)[0:]
    pts += [(X_R, Y_B + 0.35, Z_M - R + 0.3), (X_R, Y_B + 0.35, Z_M + R + 2.5)]
    return pts


def plen(pts):
    return sum((mathutils.Vector(pts[i + 1]) - mathutils.Vector(pts[i])).length for i in range(len(pts) - 1))


def heads(name, pts, every, c, r=0.9, h=1.8, skip=0):   # стрелочки-наконечники вдоль нити
    out, acc = [], -skip
    for i in range(len(pts) - 1):
        a, b = mathutils.Vector(pts[i]), mathutils.Vector(pts[i + 1]); L = (b - a).length; acc += L
        if acc >= every and L > 0.05:
            acc = 0.0; out.append(cone("%s_%d" % (name, i), a + (b - a) * 0.5 - (b - a).normalized() * h / 2, b - a, r, h, c))
    return out


def vint(name, x, z):                            # головка потайного М2 на торце барабана
    bpy.ops.mesh.primitive_cylinder_add(radius=1.9, depth=0.25, location=(x, Y_FACE + 0.1, z), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(mat(name, (0.75, 0.75, 0.78, 1)))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, Y_FACE + 0.25, z), scale=(2.6, 0.12, 0.45))
    s = bpy.context.object; s.name = name + "_шлиц"; s.data.materials.append(mat("шлиц", (0.2, 0.2, 0.2, 1)))
    return [o, s]


def knot(name, x, y, c):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(x, y, Z_RB1 + 0.2)); o = bpy.context.object; o.name = name
    o.data.materials.append(mat(name, c)); return o


VA = vint("винт А М2×4", *SCR_A); VB = vint("винт Б М2×6", *SCR_B)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = 0.5
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
c_ = cam.constraints.new('TRACK_TO'); c_.target = tgt; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
labels = {}
temp = []


def clear_temp():
    global temp
    for o in temp:
        try: bpy.data.objects.remove(o, do_unlink=True)
        except Exception: pass
    temp = []


def show(names):
    for n, o in P.items(): o.hide_render = n not in names
    for o in VA + VB: o.hide_render = "винты" not in names


def move(o, dx=0, dy=0, dz=0):
    o.location = (dx, dy, dz)


def shot(i, loc, look, lens, lab):
    cam.location = loc; tgt.location = look; cam.data.lens = lens
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, "step%d.png" % i); bpy.ops.render.render(write_still=True)
    L = []
    for text, p3, off in lab:
        v = world_to_camera_view(sc, cam, mathutils.Vector(p3))
        L.append({"text": text, "x": v.x, "y": 1 - v.y, "off": off})
    labels["step%d" % i] = L


ALL = set(P) | {"винты"}
# ---------- шаг 1: нити в тележку (тележка отдельно, вид с торца в тоннель) ----------
show({"tel"})
xc = 0.0
temp += [curve("A1", [(xc - X_ANC, Y_A, Z_RB1 + 0.2), (xc - X_ANC, Y_A, TZ0 - 6)], RT * 1.6, OR), knot("узел А", xc - X_ANC, Y_A, OR)]
temp += [curve("B1", [(xc + X_ANC, Y_B, Z_RB1 + 0.2), (xc + X_ANC, Y_B, TZ0 - 6)], RT * 1.6, BL), knot("узел Б", xc + X_ANC, Y_B, BL)]
temp += arrow("стр1а", [(xc - X_ANC, Y_A, Z_RB1 + 3.5), (xc - X_ANC, Y_A, Z_RB1 + 1.2)], r=0.18, head=1.0)
shot(1, (25, 7, 23.6), (0, 0, 20.9), 62, [
    ("Нить А (10 см) — ПЕРЕДНИЙ ряд (к тебе), дальняя от барабана дырка: конец сверху вниз, узелок ложится в лунку", (xc - X_ANC, Y_A, Z_RB1 + 0.4), (60, -300)),
    ("Нить Б (20 см) — ЗАДНИЙ ряд, ближняя к барабану дырка: так же, узелок в лунку. Смотрим с торца тележки со стороны барабана", (xc + X_ANC, Y_B, Z_RB1 + 0.4), (-200, 200))])
clear_temp()
# ---------- шаг 2: тележку на доску с торца, доску на уголки ----------
show(ALL - {"vinty_st", "vinty_ug"})
for n in ("rejka", "tel"): move(P[n], 0, 0, 7)
P["tel"].location = (31, 0, 7)
temp += arrow("стр2а", [(31, 0, 33), (12, 0, 33)], r=0.45)
temp += arrow("стр2б", [(-30, 8, 34), (-30, 8, 26)], r=0.45); temp += arrow("стр2в", [(30, 8, 34), (30, 8, 26)], r=0.45)
shot(2, (75, 120, 95), (0, 0, 12), 45, [
    ("1) Надеть тележку на доску с торца (нити свисают вниз)", (20, 0, 33), (-200, -110)),
    ("2) Доску — на колонки уголков (капля клея), тележку — в середину", (-30, 8, 30), (-60, -150))])
for n in ("rejka", "tel"): move(P[n])
P["tel"].location = (0, 0, 0)
clear_temp()
# ---------- шаг 3: нить А на барабан, в каплю, винт А ----------
show(ALL - {"ugolki", "vinty_st", "vinty_ug"})
pa = nit_A(0.0, 0.0)
temp.append(curve("нить А", pa, RT * 2.4, OR)); temp += heads("нА", pa, 9.0, RED, r=0.8, h=1.6, skip=4)
temp += arrow("стр3", [(SCR_A[0] + 4.5, Y_FACE + 9, SCR_A[1] + 3), (SCR_A[0] + 0.6, Y_FACE + 1.2, SCR_A[1] + 0.3)], r=0.3)
shot(3, (62, 58, 34), (16, 0, 15), 55, [
    ("Нить А — по верху барабана в БЛИЖНИЙ отсек (к тебе)", (X_R - 2, Y_A, Z_M + R + 0.5), (-420, -120)),
    ("вниз по наружной стороне и в дырку-каплю (повернуть барабан, чтобы капля смотрела наружу); вытянуть насквозь пинцетом", (X_R + R + 0.3, Y_A, Z_M), (60, 120)),
    ("винт М2×4 (короткий) — затянуть, он пережимает нить в капле", (SCR_A[0], Y_FACE + 0.3, SCR_A[1]), (80, -200))])
clear_temp()
# ---------- шаг 4: крутить барабан — тележка к барабану до упора ----------
pa = nit_A(21.0, 0.7)
temp.append(curve("нить А", pa, RT * 2.4, OR))
P["tel"].location = (21.0, 0, 0)
temp += arrow("стр4а", arc(X_R, Z_M, Y_FACE + 3, 9.5, 150, 20), r=0.45)
temp += arrow("стр4б", [(0, 7, 28), (16, 7, 28)], r=0.45)
shot(4, (55, 75, 45), (10, 0, 15), 50, [
    ("Крутить барабан рукой — верх барабана от тележки: нить А наматывается в свой отсек", (X_R - 8, Y_FACE + 3, Z_M + 6), (-330, -170)),
    ("тележка едет к барабану — до упора в колонки уголков", (8, 7, 28), (-200, -120))])
clear_temp()
# ---------- шаг 5: нить Б — маршрут вокруг ролика ----------
P["tel"].location = (21.0, 0, 0)
pa = nit_A(21.0, 0.7); pb = nit_B(21.0, 0.0)
temp += [curve("нить А", pa, RT * 2.4, OR), curve("нить Б", pb, RT * 2.4, BL)]
temp += heads("нБ", pb, 10.0, RED, r=0.8, h=1.6, skip=3)
shot(5, (2, 70, 15), (0, 0, 13.5), 40, [
    ("Тележка у барабана (до упора). Нить Б — к ролику, по верху ролика", (-X_R, Y_B, Z_M + R + 0.3), (-60, -170)),
    ("вокруг ролика с дальней стороны и под низом назад", (-X_R - R - 0.3, Y_B, Z_M), (-40, 160)),
    ("под барабан — в ДАЛЬНИЙ отсек (у мотора)", (X_R - 3, Y_B, Z_M - R - 0.3), (40, 170))])
clear_temp()
# ---------- шаг 6: нить Б в каплю снизу, натянуть, винт Б ----------
show(ALL - {"ugolki", "vinty_st", "vinty_ug", "rejka", "tel"})
pa = nit_A(21.0, 0.7); pb = nit_B(21.0, 0.0)
pb = pb[next(i for i, q in enumerate(pb) if q[0] < -X_R and q[2] < Z_M - R + 0.5):]     # тележка скрыта — нить Б от низа ролика
temp += [curve("нить А", pa, RT * 2.4, OR), curve("нить Б", pb, RT * 2.4, BL)]
temp += arrow("стр6а", [(X_R, Y_B + 0.35, Z_M + R + 2.5), (X_R, Y_B + 0.35, Z_M + R + 9)], r=0.3)
temp += arrow("стр6б", [(SCR_B[0] + 3.5, Y_FACE + 8, SCR_B[1] - 4), (SCR_B[0] + 0.5, Y_FACE + 1.2, SCR_B[1] - 0.4)], r=0.3)
shot(6, (50, 19, 5), (19, -0.8, 12.5), 34, [
    ("нить Б из-под барабана — в каплю дальнего отсека и насквозь (если капля не внизу — обвести нить по наружной стороне до неё)", (X_R, Y_B, Z_M - R - 0.3), (-470, 130)),
    ("хвост Б тянуть пассатижами (тележка прижата к упору) — нить натянута как струна", (X_R, Y_B + 0.35, Z_M + R + 4), (-560, -40)),
    ("и, не отпуская, затянуть винт М2×6 (длинный)", (SCR_B[0], Y_FACE + 0.3, SCR_B[1]), (90, 120)),
    ("нить А уже зажата в ближнем отсеке", (X_R + R, Y_A, Z_M + 1), (60, -150))])
clear_temp()
# ---------- шаг 7: проверка ----------
show(ALL - {"ugolki", "vinty_st", "vinty_ug"})
P["tel"].location = (0, 0, 0)
pa = nit_A(0.0, 0.0); pb = nit_B(0.0, 0.7)
temp += [curve("нить А", pa, RT * 2.4, OR), curve("нить Б", pb, RT * 2.4, BL)]
temp += arrow("стр7а", arc(X_R, Z_M, Y_FACE + 3, 9.5, 150, 20), r=0.4) + arrow("стр7б", arc(X_R, Z_M, Y_FACE + 3, 11.5, 30, 160), r=0.4)
temp += arrow("стр7в", [(-2, 7, 28), (-16, 7, 28)], r=0.45) + arrow("стр7г", [(2, 7, 28), (16, 7, 28)], r=0.45)
shot(7, (40, 95, 60), (2, 0, 14), 52, [
    ("Покрутить барабан туда-обратно: тележка ходит от упора до упора, каждая нить — в своём отсеке", (0, 7, 28), (-300, -150)),
    ("Провисло? Ослабить М2×6 → подтянуть хвост Б → затянуть. Хвосты обрезать, оставить 3 мм", (SCR_B[0], Y_FACE + 0.3, SCR_B[1]), (-640, 40))])
clear_temp()
print("длина нити А до барабана+в каплю ≈ %.0f мм, нити Б ≈ %.0f мм" % (plen(nit_A(0.0, 0.0)), plen(nit_B(21.0, 0.0))))
json.dump(labels, open(os.path.join(OUT, "labels.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rendered")
