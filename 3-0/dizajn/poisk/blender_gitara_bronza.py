# -*- coding: utf-8 -*-
# ДИЗАЙН «БРОНЗА» (09.12.2026) — по картинкам-образцам владельца (ref/obrazec_1…4, «такой можешь сделать»).
# Контуры сняты с листа пяти видов (ref/obrazec_4_pyat_vidov.png): все точки корпуса заданы в ПИКСЕЛЯХ этого листа
# (вид спереди: ось x=180, верх корпуса y=394) и переводятся в мм масштабом K. Высоты (z) — мои, по двум ракурсам в перспективе.
# Что на образце: тёмный гранёный корпус, по оси бронзовая вставка, у хвоста бронзовый «язык» в светлой рамке-«вилке»
# между двумя тёмными углами с металлическими торцами; одно крыло вровень со вставкой (плоская грань + скос вниз к хвосту),
# у другого крыла губа, под ней выемка в бронзе с оранжевой подсветкой; сзади бронзовая полоса и лючки.
# Устройство — по прежним решениям владельца: чёрное от грифа кончается у края корпуса (его красная отметка) — это толкатель,
# он уходит в корпус под вставку; гриф — сплошная плита; поезд с моторами сверху, снизу выемка под руку.
# Запуск: blender -b --factory-startup -P blender_gitara_bronza.py [-- render [имена кадров]]  →  gitara_bronza.blend (+ img/b_*.png)
import bpy, bmesh, os, sys, math, mathutils
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CH = "chernyj" in ARGS; SUF = "_chernyj" if CH else ""                 # вариант «весь чёрный» (ref/obrazec_5_chernyj.png): тот же корпус, другие материалы
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
WG, WP, T_GR, MENZURA = 24.0, 26.0, 3.0, 650.0
Y_HR, L_TOLK, Y_START, HOD, Z_T = 468.0, 352.0, 15.0, 300.0, 20.0     # Z_T — верх толкателя
ZC, Z_MID, Z_DNO = 23.0, -21.0, -25.0                                 # уровень бронзовой вставки; низ стенки; дно корпуса
K, AX, PY0, Y0 = 1.2, 180.0, 394.0, Y_HR + 2.0                        # масштаб мм/пиксель; ось и верх корпуса на листе видов
X = lambda px: -(px - AX) * K
Y = lambda py: Y0 + (py - PY0) * K
M = lambda p: (X(p[0]), Y(p[1]), p[2])
M2 = lambda p: (X(p[0]), Y(p[1]))
zer = lambda p: (2 * AX - p[0],) + tuple(p[1:])                       # зеркально относительно оси (в пикселях листа)
_M = {}


def mat(k, base, rough=0.5, metal=0.0, coat=0.0, emit=0.0, spec=None, zerno=0.0):
    if k not in _M:
        m = bpy.data.materials.new(k)
        try: m.use_nodes = True
        except Exception: pass
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.04
        if emit: b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
        if spec is not None: b.inputs["Specular IOR Level"].default_value = spec
        if zerno:                                                     # мелкое зерно, как у матового анодированного металла
            nt_ = m.node_tree; tcn = nt_.nodes.new("ShaderNodeTexCoord"); nz = nt_.nodes.new("ShaderNodeTexNoise"); bmp = nt_.nodes.new("ShaderNodeBump")
            nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3.0; bmp.inputs["Strength"].default_value = 0.12 * zerno; bmp.inputs["Distance"].default_value = 0.3
            nt_.links.new(tcn.outputs["Object"], nz.inputs["Vector"]); nt_.links.new(nz.outputs["Fac"], bmp.inputs["Height"]); nt_.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        m.diffuse_color = (*base, 1); m.roughness = rough; m.metallic = metal; _M[k] = m
    return _M[k]


GRAF = lambda: mat("корпус: матовый графит", (0.032, 0.034, 0.038), 0.50, 0.35, zerno=0.5)
SATIN = lambda: mat("углы хвоста: чёрный сатин", (0.018, 0.019, 0.022), 0.62, 0.2, zerno=0.5)
BRONZA = lambda: mat("вставка: чёрный сатин с блеском" if CH else "вставка: бронза", (0.020, 0.021, 0.024) if CH else (0.45, 0.225, 0.10), 0.34 if CH else 0.40, 0.85 if CH else 0.8, zerno=0.35)
KANT = lambda: mat("рамка и торцы: тёмный металл" if CH else "рамка и торцы: светлый металл", (0.12, 0.11, 0.09) if CH else (0.38, 0.375, 0.37), 0.42, 0.85 if CH else 0.75)
CHERN = lambda: mat("чёрный сатин (гриф, толкатель, опоры струн)", (0.014, 0.014, 0.016), 0.42, 0.3)
PLAST = lambda: mat("струны правой руки: тёмные пластины", (0.035, 0.035, 0.038), 0.33, 0.4)
SVET = lambda: mat("метки: серые" if CH else "свет: оранжевый", (0.20, 0.21, 0.22) if CH else (1.0, 0.42, 0.07), 0.4, 0.0, 0.0, 0.0 if CH else 9.0)
STAL = lambda: mat("сталь (лады, струны)", (0.66, 0.66, 0.68), 0.26, 1.0)
SHCHEL = lambda: mat("щель", (0.003, 0.003, 0.003), 0.95)
POL = lambda: mat("студия: тёмная бумага", (0.020, 0.020, 0.021), 1.0, 0.0, 0.0, 0.0, 0.08)


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent, ang=25.0, up=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002); bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if up and sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = len(f.verts) <= 8
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(ang)
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o


def vnutr(pts, d):
    n = len(pts); S = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1.0 if S > 0 else -1.0; out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1e-9; return (-dy / L * sg, dx / L * sg)
        n1, n2 = nrm(a, b), nrm(b, c); k = d / max(0.35, 1.0 + n1[0] * n2[0] + n1[1] * n2[1]); out.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return out


def gran(name, pts, zb, zm, zt, d_top, d_bot, m, parent):
    """гранёное тело: контур pts на высоте zm, кверху сужается на d_top (до zt), книзу — на d_bot (до zb)"""
    n = len(pts); top = vnutr(pts, d_top) if d_top else pts; bot = vnutr(pts, d_bot) if d_bot else pts; v = [(x, y, zt) for x, y in top]; f = [tuple(range(n))]
    if zb + 1e-6 < zm < zt - 1e-6:
        v += [(x, y, zm) for x, y in pts] + [(x, y, zb) for x, y in bot]
        f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(3 * n - 1, 2 * n - 1, -1))]
    else:
        v += [(x, y, zb) for x, y in bot]; f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(2 * n - 1, n - 1, -1))]
    return mesh_obj(name, v, f, m, parent)


def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, x1, y0, y1, r, n=8):
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts


def box(name, x0, x1, y0, y1, z0, z1, m, parent): return gran(name, rect(x0, x1, y0, y1), z0, z0, z1, 0.0, 0.0, m, parent)


def krug(cx, cy, r, n=48): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ploskie(name, polys, z, m, parent):
    v, f = [], []
    for pg in polys:
        k = len(v); v += [(x, y, z) for x, y in pg]; f.append(tuple(range(k, k + len(pg))))
    return mesh_obj(name, v, f, m, parent)


def ploskost(a, b, c):
    """плоскость через три точки (px, py, z) → функция z(px, py): чтобы грани были плоскими"""
    (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = a, b, c; ux, uy, uz, vx, vy, vz = x2 - x1, y2 - y1, z2 - z1, x3 - x1, y3 - y1, z3 - z1
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return lambda px, py: z1 - (nx * (px - x1) + ny * (py - y1)) / nz


def lenta3(P, Q):
    """полоса треугольников между двумя ломаными (px, py, z)"""
    def dl(a):
        s = [0.0]
        for i in range(1, len(a)): s.append(s[-1] + math.hypot(a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1]))
        return [v / (s[-1] or 1.0) for v in s]
    tp, tq = dl(P), dl(Q); out = []; i = j = 0
    while i < len(P) - 1 or j < len(Q) - 1:
        if j >= len(Q) - 1 or (i < len(P) - 1 and tp[i + 1] <= tq[j + 1]): out.append([P[i], P[i + 1], Q[j]]); i += 1
        else: out.append([P[i], Q[j + 1], Q[j]]); j += 1
    return out


def list3(name, polys, m, parent, tol=4.0, ang=5.0):
    """лист из граней, заданных точками (px, py, z) листа видов; толщина — вниз"""
    v, f = [], []
    for pg in polys:
        k = len(v); v += [M(p) for p in pg]; f.append(tuple(range(k, k + len(pg))))
    o = mesh_obj(name, v, f, m, parent, ang=ang, up=True)
    if tol:
        md = o.modifiers.new("толщина", 'SOLIDIFY'); md.thickness = tol; md.offset = -1.0; md.use_even_offset = True
        bv = o.modifiers.new("фаска кромок", 'BEVEL'); bv.width = 0.7; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
    return o


def polosa3(name, pts, w, zb, m, parent, ang=30.0):
    """брусок шириной w вдоль ломаной pts = (x, y, z верха) в мм; низ на высоте zb"""
    n = len(pts); Lf, Rt = [], []
    def nr(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1e-9; return (-dy / l, dx / l)
    for i in range(n):
        if i == 0: nx, ny = nr(pts[0], pts[1])
        elif i == n - 1: nx, ny = nr(pts[-2], pts[-1])
        else:
            n1, n2 = nr(pts[i - 1], pts[i]), nr(pts[i], pts[i + 1]); d = max(0.5, 1.0 + n1[0] * n2[0] + n1[1] * n2[1]); nx, ny = (n1[0] + n2[0]) / d, (n1[1] + n2[1]) / d
        Lf.append((pts[i][0] + nx * w / 2, pts[i][1] + ny * w / 2)); Rt.append((pts[i][0] - nx * w / 2, pts[i][1] - ny * w / 2))
    v = []
    for i in range(n): v += [(Lf[i][0], Lf[i][1], pts[i][2]), (Rt[i][0], Rt[i][1], pts[i][2]), (Rt[i][0], Rt[i][1], zb), (Lf[i][0], Lf[i][1], zb)]
    f = [(0, 3, 2, 1), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    for i in range(n - 1):
        a, b = 4 * i, 4 * i + 4; f += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2), (a + 3, a, b, b + 3)]
    return mesh_obj(name, v, f, m, parent, ang=ang)


def cil(name, c, os_, r, h, m, parent, n=28):
    """цилиндр: центр основания c, ось os_, радиус r, высота h"""
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.0) for i in range(n)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h) for i in range(n)]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, v, f, m, parent, ang=40.0); o.location = c; o.rotation_euler = mathutils.Vector(os_).to_track_quat('Z', 'Y').to_euler(); return o


root = emp("ГИТАРА «Чёрная»" if CH else "ГИТАРА «Бронза»", None, (0, 0, 0), 30.0)
# =====================================================================  КОРПУС  (точки — в пикселях листа видов, z — в мм)
# ---- крыло с губой (на виде спереди слева): губа у вставки выше бронзы, поверхность плавно спадает к кромке
GUBA = [(144, 398, 23.0), (137, 416, 24.5), (129, 440, 24.5), (123, 458, 24.5), (122, 470, 24.5), (122, 490, 24.5), (120.5, 530, 24.5), (120, 566, 24.5), (119, 574, 23.5),
        (124, 584, 21.5), (130, 596, 20.0), (134, 608, 19.0), (136.5, 620, 18.5), (138, 640, 18.5), (141, 660, 18.5), (144, 680.5, 18.5)]
KR_L = [(133, 398, 18.5), (119, 416, 17.5), (104, 434, 16.5), (99.5, 445, 16.0), (97.5, 462, 15.5), (96, 485, 15.0), (94.5, 510, 14.5), (92, 530, 14.0), (87, 548, 12.5), (79, 572, 11.0),
        (70, 596, 9.5), (63, 620, 8.0), (59.5, 640, 7.0), (59.5, 653, 6.5)]
Z_VYEM = [23.0, 23.0, 20.5, 18.0, 16.5, 16.5, 16.5, 16.5, 17.5, 20.0, 23.0]          # дно выемки под точками губы 0…10
SGIB = [(137, 416), (136, 440), (134.5, 458), (134, 470), (134, 490), (133.5, 530), (133.5, 566), (133, 580), (130, 596)]   # где бронза начинает уходить в выемку
DNO_V = [(GUBA[i][0], GUBA[i][1], Z_VYEM[i]) for i in range(1, 11)]
stenka_guby = [[GUBA[i], GUBA[i + 1], DNO_V[i], DNO_V[i - 1]] for i in range(1, 9)]
list3("крыло с губой: под губой выемка с подсветкой", lenta3(GUBA, KR_L) + stenka_guby, GRAF(), root, 4.0, 30.0)
if not CH: list3("подсветка под губой", [[(GUBA[i][0] + 0.15, GUBA[i][1], Z_VYEM[i] + 4.6), (GUBA[i + 1][0] + 0.15, GUBA[i + 1][1], Z_VYEM[i + 1] + 4.6),
                               (GUBA[i + 1][0] + 2.3, GUBA[i + 1][1], Z_VYEM[i + 1] + 0.6), (GUBA[i][0] + 2.3, GUBA[i][1], Z_VYEM[i] + 0.6)] for i in (3, 4, 5, 6)], SVET(), root, 0.0)
# ---- крыло вровень со вставкой (на виде спереди справа): плоская грань, фаска к кромке, от середины — скос вниз к хвосту
J_R = [(207, 398), (207, 472), (214, 482), (220, 489.5), (223.5, 495), (224, 520)]
C1 = (224, 588, ZC)
D_L = [(208.5, 401.5), (239, 431), (263.5, 455), (268.5, 464), (270.5, 475), (271, 492), (269, 512), (267, 530), (269.5, 546)]
KR_R = [(210, 399, 18.5), (241, 428, 18.0), (266, 452, 18.0), (272, 462, 18.0), (274.5, 474, 18.0), (275, 492, 18.0), (273, 512, 17.5), (271, 530, 17.0), (274, 548, 15.5)]
B14, J10 = (300.5, 653, 6.5), (216, 680.5, 18.5)
pa, pb = ploskost(C1, KR_R[-1], B14), ploskost(C1, J10, B14)
KR_RN = [(px, py, pa(px, py)) for px, py in ((280, 566), (286, 584), (291, 602), (297, 620), (300.5, 640))]
J_RN = [(px, py, pb(px, py)) for px, py in ((224, 602), (222, 626), (220, 644), (218, 662))]
zc = lambda pts: [(p[0], p[1], ZC) for p in pts]
krylo_r = [zc(J_R) + [C1] + zc(D_L[::-1])] + [[zc(D_L)[i], zc(D_L)[i + 1], KR_R[i + 1], KR_R[i]] for i in range(8)] + [[C1, zc(D_L)[-1], KR_R[-1]]]
krylo_r += [[C1, KR_R[-1]] + KR_RN + [B14], [C1, B14, J10] + J_RN[::-1]]
list3("крыло вровень со вставкой: плоская грань и скос к хвосту", krylo_r, GRAF(), root, 4.0, 5.0)
# ---- тёмные углы хвоста: отделены от крыльев швом, у каждого две грани
E0, A21, M1, S0 = (144.5, 681.3, 17.7), (137.5, 722.0, 13.0), (106.0, 668.8, 15.3), (59.8, 653.8, 5.7)
pi_ = ploskost(E0, A21, M1); M2_ = (100.5, 726.9, pi_(100.5, 726.9)); po_ = ploskost(M1, M2_, S0)
UG_VN = [E0, M1, M2_, (121, 737, pi_(121, 737)), (131, 737, pi_(131, 737)), A21]
UG_NAR = [M1, S0] + [(px, py, po_(px, py)) for px, py in ((62, 668), (68, 692), (75, 710), (79.5, 716.5))] + [M2_]
for nm, f in (("угол хвоста со стороны губы", lambda p: p), ("угол хвоста со стороны кнопок", zer)):
    list3(nm + ": две грани", [[f(p) for p in UG_VN], [f(p) for p in UG_NAR]], SATIN(), root, 4.0, 5.0)
# ---- бронзовая вставка: плоская плита + плавная выемка под губой
BRZ = ([(144, 394.5), (207, 394.5)] + J_R[1:] + [(224, 588), (224, 602), (222, 626), (220, 644), (218, 662), (216, 680.5), (212.5, 681.5), (208.5, 676.5), (202.5, 674.6),
       (157.5, 674.6), (151.5, 676.5), (147.5, 681.5), (144, 680.5), (141, 660), (138, 640), (136.5, 620), (134, 608), (130, 596)] + SGIB[-2::-1] + [(144, 398)])
list3("вставка: бронза (под ней ходит толкатель), с выемкой под губой", [zc(BRZ)] + lenta3(zc(SGIB), DNO_V), BRONZA(), root, 6.5, 30.0)
# ---- бронзовый «язык» у хвоста: ниже вставки, спадает к торцу
TNG = [(138.6, 719.5), (146.2, 688), (147.5, 681.5), (151.5, 676.5), (157.5, 674.6), (202.5, 674.6), (208.5, 676.5), (212.5, 681.5), (213.8, 688), (221.4, 719.5)]
zt = lambda py: 19.5 - max(0.0, py - 688.5) * (4.5 / 31.0)
nT = len(TNG); cxT, cyT = sum(M2(p)[0] for p in TNG) / nT, sum(M2(p)[1] for p in TNG) / nT
vT = [(M2(p)[0], M2(p)[1], zt(p[1])) for p in TNG] + [(M2(p)[0], M2(p)[1], zt(p[1]) - 5.5) for p in TNG] + [(cxT + (M2(p)[0] - cxT) * 0.8, cyT + (M2(p)[1] - cyT) * 0.84, -11.0) for p in TNG]
fT = [tuple(range(nT)), tuple(range(3 * nT - 1, 2 * nT - 1, -1))] + [(k * nT + i, k * nT + (i + 1) % nT, (k + 1) * nT + (i + 1) % nT, (k + 1) * nT + i) for k in (0, 1) for i in range(nT)]
mesh_obj("«язык»: бронза в рамке", vT, fT, BRONZA(), root, 12.0)
# ---- светлая рамка-«вилка»: дуга вокруг «языка» и торцы углов хвоста
RAMA = [(138, 722, 14.2), (146.2, 688, 18.9), (147.5, 681.5, 21.2), (151.5, 676.5, 23.4), (157.5, 674.6, 23.8), (202.5, 674.6, 23.8), (208.5, 676.5, 23.4), (212.5, 681.5, 21.2), (213.8, 688, 18.9), (222, 722, 14.2)]
polosa3("рамка «вилки»: дуга вокруг «языка»", [M(p) for p in RAMA], 3.8, -14.0, KANT(), root)
TOREC = [(79.2, 716.0, po_(79.5, 716.5) + 0.8), (100.5, 726.9, M2_[2] + 0.8), (121, 736.6, pi_(121, 737) + 0.8), (131.2, 736.6, pi_(131, 737) + 0.8), (138, 722, 14.2)]
polosa3("торец угла хвоста: металл", [M(p) for p in TOREC], 4.4, -19.0, KANT(), root)
polosa3("торец угла хвоста: металл, с гнездом", [M(zer(p)) for p in TOREC][::-1], 4.4, -19.0, KANT(), root)
polosa3("светлый кант по губе", [(X(p[0] + 0.5), Y(p[1]), p[2] + 0.35) for p in GUBA[:10]], 1.5, 22.0, KANT(), root)
polosa3("шов между вставкой и крылом", [(X(p[0]), Y(p[1]), ZC + 0.05) for p in J_R + [C1]], 0.7, ZC - 0.6, SHCHEL(), root)
# ---- стенка и дно корпуса: по кромкам крыльев и углов (чуть ниже их), вырез под «языком» по рамке
niz = lambda p, d=1.5: (p[0], p[1], p[2] - d)
ug_kr = [niz(p) for p in UG_NAR[2:]] + [niz(p) for p in UG_VN[3:]]                      # кромка угла хвоста: наружная, торец, до рамки
vyrez = [(145.5, 689, 10.0), (150, 679.5, 10.0), (158, 676, 10.0), (202, 676, 10.0), (210, 679.5, 10.0), (214.5, 689, 10.0)]
RING = ([(144, 394.5, ZC - 1.5)] + [niz(p) for p in KR_L] + ug_kr + vyrez + [zer(p) for p in ug_kr][::-1] + [niz(B14)] + [niz(p) for p in KR_RN[::-1]] + [niz(p) for p in KR_R[::-1]] + [(207, 394.5, ZC - 1.5)])
xy = vnutr([M2(p) for p in RING], 0.15); nR = len(xy); xyb = vnutr(xy, 4.0)
vS = [(x, y, p[2]) for (x, y), p in zip(xy, RING)] + [(x, y, Z_MID) for x, y in xy] + [(x, y, Z_DNO) for x, y in xyb] + [(x, y, 3.0) for x, y in xy]
fS = [(k * nR + i, k * nR + (i + 1) % nR, (k + 1) * nR + (i + 1) % nR, (k + 1) * nR + i) for k in (0, 1) for i in range(nR)] + [tuple(range(3 * nR - 1, 2 * nR - 1, -1)), tuple(range(3 * nR, 4 * nR))]
mesh_obj("корпус: стенка и дно", vS, fS, GRAF(), root, 22.0)
# ---- струны правой руки на вставке (вики «Т. Струны»): тёмные пластины между двумя опорами; от грифа к ним — тонкие линии струн
YS0, YS1 = Y(527), Y(612)
for y0, y1 in ((YS0, YS0 + 12.0), (YS1 - 12.0, YS1)): gran("опора струн: внутри пружины и датчики", rrect(-35.5, 35.5, y0, y1, 2.0), ZC - 0.3, ZC - 0.3, ZC + 9.0, 1.6, 0.0, CHERN(), root)
for sx in (-1, 1): box("рамка струн", *sorted((sx * 33.3, sx * 35.5)), YS0 + 10, YS1 - 10, ZC, ZC + 4.5, CHERN(), root)
for i in range(6):
    xs = -26.5 + 10.6 * i; box("струна %d правой руки: щипать" % (6 - i), xs - 1.8, xs + 1.8, YS0 + 11.5, YS1 - 11.5, ZC + 1.5, ZC + 8.0, PLAST(), root)
    polosa3("линия струны %d на вставке" % (6 - i), [(-21.0 + 8.4 * i, Y0 + 1.0, ZC + 0.3), (xs, YS0 + 0.5, ZC + 0.3)], 0.5, ZC - 0.2, STAL(), root)
# ---- кнопки на боку, гнездо и пуговица ремня на торцах
for nm, y0 in (("кнопка на боку: питание", Y(480)), ("кнопка на боку: режим", Y(502))): gran(nm, rrect(-116.8, -112.5, y0, y0 + 21.0, 1.4), -3.5, -3.5, 3.5, 0.0, 0.0, CHERN(), root)
t0, t1 = M(zer(TOREC[0])), M(zer(TOREC[2])); dT = mathutils.Vector((t1[0] - t0[0], t1[1] - t0[1], 0)).normalized(); nT_ = mathutils.Vector((-dT.y, dT.x, 0)); nT_ = nT_ if nT_.y > 0 else -nT_; cT = mathutils.Vector(((t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2, -6.0))
cil("гнездо наушников", cT + nT_ * 2.0, nT_, 5.2, 1.3, STAL(), root); cil("гнездо наушников: отверстие", cT + nT_ * 2.0, nT_, 3.0, 1.5, SHCHEL(), root)
for s in (-1, 1): cil("винт торца", cT + nT_ * 2.0 + dT * (13.0 * s), nT_, 1.4, 0.5, SHCHEL(), root)
cL = mathutils.Vector((-cT.x, cT.y, cT.z)); nL = mathutils.Vector((-nT_.x, nT_.y, 0))
cil("пуговица ремня", cL + nL * 2.0, nL, 3.4, 5.0, KANT(), root); cil("пуговица ремня: шляпка", cL + nL * 6.5, nL, 5.6, 2.2, KANT(), root)
# ---- тыл: бронзовая полоса и лючки
POL_T = [(-27, 398), (-29, 440), (-30.6, 520), (-39.6, 554), (-49.8, 586), (-54, 618), (-57.6, 650), (-58.8, 670)]
ploskie("тыл: бронзовая полоса", [[(x, Y(py)) for x, py in POL_T] + [(-x if py > 440 else 29.4, Y(py)) for x, py in POL_T[::-1]]], Z_DNO - 0.25, BRONZA(), root)
XT = lambda px: (px - 446.5) * K
LUK1 = [(374, 462), (404, 439), (410, 441), (412, 446), (412, 518), (388, 549), (378, 549), (373, 543)]
LUK2 = [(366, 563), (391, 563), (396, 568), (396, 575), (391, 660), (385, 665), (378, 664), (349, 650), (345, 643), (346, 636), (360, 570)]
for nm, lk, vin in (("тыл: лючок платы", LUK1, ((404, 446), (380, 541))), ("тыл: лючок привода толкателя", LUK2, ((389, 569), (381, 657)))):
    ploskie(nm, [[(XT(px), Y(py)) for px, py in lk]], Z_DNO - 0.5, SATIN(), root)
    ploskie(nm + ": винты", [krug(XT(px), Y(py), 1.8, 16) for px, py in vin], Z_DNO - 0.7, STAL(), root)
# =====================================================================  ГРИФ И ГОЛОВКА
box("гриф: сплошная плита 48 × 3", -WG, WG, 0, Y_HR + 14, -T_GR, 0.0, CHERN(), root)
yl = [0.0] + [MENZURA * (1 - 2 ** (-i / 12.0)) for i in range(1, 19)]
for i in range(1, 19): box("лад %d" % i, -WG, WG, yl[i] - 0.4, yl[i] + 0.4, 0.0, 0.2, STAL(), root)
ploskie("светящиеся метки ладов", [rect(-8.5, 8.5, (yl[i - 1] + yl[i]) / 2 - 1.3, (yl[i - 1] + yl[i]) / 2 + 1.3) for i in (3, 5, 7, 9, 12, 15, 17)], 0.12, SVET(), root)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на грифе)" % (6 - i), x - 0.15, x + 0.15, 2, Y_HR, 0.0, 0.1, STAL(), root)
box("порожек", -WG, WG, -1.5, 1.5, 0.0, 2.0, STAL(), root)
gran("головка: металлический блок (как на образце)", rrect(-25.0, 25.0, -37.0, -1.5, 3.0), -8.0, -5.0, 5.0, 1.6, 1.6, KANT(), root)
for i in range(6): box("зажим струны %d" % (6 - i), -21.0 + 8.4 * i - 1.6, -21.0 + 8.4 * i + 1.6, -27.0, -18.0, 4.9, 5.8, CHERN(), root)
# =====================================================================  ПОЕЗД: моторы сверху вдоль грифа, электроника в толкателе, снизу выемка под руку
pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
for name, y0, y1 in (("крышка моторов у порожка: два мотора лежат вдоль грифа", -1.0, 38.0), ("крышка моторов у деки", 89.0, 128.0)):
    gran(name, [(-33, y0 + 6), (-27, y0), (27, y0), (33, y0 + 6), (33, y1 - 6), (27, y1), (-27, y1), (-33, y1 - 6)], 0.0, 15.0, 27.0, 5.5, 2.5, GRAF(), pl)
box("площадка под пальцы: на 3 мм ниже крышек", -WP, WP, 34.0, 93.0, 0.0, 24.0, GRAF(), pl)
for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), 3, 124, -T_GR - 1.2, 0.5, GRAF(), pl)
for i, (x, y) in enumerate(((-15.0, 44.0), (8.0, 57.0), (-4.0, 70.0), (18.0, 83.0))):
    box("щель под тележку %d" % (i + 1), -21.5, 21.5, y - 1.3, y + 1.3, 23.7, 24.05, SHCHEL(), pl)
    gran("ТЕЛЕЖКА %d под палец: бронза" % (i + 1), rect(x - 4.25, x + 4.25, y - 6.0, y + 6.0), 24.25, 24.25, 26.4, 1.0, 0.0, BRONZA(), pl)
box("накладка снизу под грифом: выемка под руку между двумя выступами", -WP, WP, 0.0, 127.0, -T_GR - 3.2, -T_GR - 0.3, GRAF(), pl)
for name, y0, y1 in (("выступ снизу у порожка: край выемки под руку", 0.0, 24.0), ("выступ снизу у деки: край выемки под руку", 103.0, 127.0)):
    gran(name, rect(-WP, WP, y0, y1), -T_GR - 14.0, -T_GR - 3.0, -T_GR - 3.0, 0.0, 6.0, GRAF(), pl)
gran("ТОЛКАТЕЛЬ: чёрное от грифа, уходит в корпус под вставку; внутри — платы", rect(-WP, WP, 124.0, 128.0 + L_TOLK), 1.0, 15.0, Z_T, 2.6, 0.0, CHERN(), pl)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на толкателе)" % (6 - i), x - 0.15, x + 0.15, 132, 128.0 + L_TOLK - 4, Z_T - 0.05, Z_T + 0.1, STAL(), pl)
ploskie("светящиеся метки на толкателе", [rect(-8.5, 8.5, y - 1.3, y + 1.3) for y in range(150, 128 + int(L_TOLK) - 10, 27)], Z_T + 0.12, SVET(), pl)
for fr in range(1, FR + 2, 6):
    pl.location.y = Y_START + HOD * 0.5 * (1 - math.cos(2 * math.pi * (fr - 1) / FR)); pl.keyframe_insert("location", index=1, frame=fr)
pl.lock_location = (True, False, True); pl.lock_rotation = (True, True, True); sc.frame_set(1)
# =====================================================================  СТУДИЯ: тёмный фон, мягкий верхний свет
pol = box("студия: пол", -4000, 4000, -3000, 4000, Z_DNO - 2.6, Z_DNO - 0.6, POL(), None)
w = bpy.data.worlds.new("мир"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; bg = nt.nodes.get("Background"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx_.inputs[0]); nt.links.new(sx_.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
cr.color_ramp.elements[0].position = 0.50; cr.color_ramp.elements[0].color = (0.045, 0.045, 0.05, 1); cr.color_ramp.elements[1].position = 0.95; cr.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1)
bg.inputs["Strength"].default_value = 0.5
for name, rot, st, ang, col in (("ключевой свет: сверху с дальней стороны", (45, 0, 45), 1.0, 25, (1.0, 0.97, 0.93)), ("заполняющий: со стороны камеры", (60, 0, 208), 0.8, 40, (0.92, 0.95, 1.0)),
                                ("верхний", (18, 0, 0), 0.25, 30, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)
def softboks(name, loc, cel, razmer, moshch, col=(1.0, 1.0, 1.0)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = razmer; ld.energy = moshch; ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = (mathutils.Vector(cel) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return lo
softboks("софтбокс: сверху с дальней стороны", (480, 120, 780), (0, 660, 0), (1100, 700), 0.6e7, (1.0, 0.97, 0.93))
softboks("софтбокс: верхний", (-80, 760, 950), (0, 680, 0), (900, 900), 0.3e7)
for sx in (-1, 1): softboks("софтбокс: низкий у хвоста", (700 * sx, 1500, 160), (0, 850, 0), (600, 400), 0.45e7)      # чтобы торцы и бока не были чёрными
ld = bpy.data.lights.new("свет из-под губы", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 3.0; ld.size_y = 84.0; ld.energy = 0.0 if CH else 30000.0; ld.color = (1.0, 0.45, 0.08)
lo = bpy.data.objects.new("свет из-под губы", ld); sc.collection.objects.link(lo); lo.parent = root; lo.location = (X(123.5), Y(530), 21.5)
lo.rotation_euler = mathutils.Matrix(((0.66, 0.0, 0.75), (0.0, 1.0, 0.0), (-0.75, 0.0, 0.66))).to_euler()      # ось Y — вдоль корпуса, светит в сторону вставки и вниз
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 620, 0); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-420, 1180, 560); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 50
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
try: sc.eevee.taa_render_samples = 96; sc.eevee.use_raytracing = True
except Exception as e: print("eevee:", e)
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1300, 1400
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'MATERIAL'; sp.clip_start, sp.clip_end = 5.0, 30000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 640, 0); r3.view_distance = 900; r3.view_rotation = mathutils.Euler((math.radians(50), 0, math.radians(200))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "gitara_bronza" + SUF + ".blend"), compress=True); print("saved; движок:", sc.render.engine)

if "render" in ARGS:
    KADR = 61; only = [a for a in ARGS if a.startswith("b_")]; sc.frame_set(KADR); G90 = math.pi / 2
    # имя, место камеры, цель (None — смотреть сверху), объектив, размер, орто-масштаб, поворот гитары, пол
    shots = (("b_1_kak_na_kartinke", (-320, 1230, 620), (5, 690, 0), 78, (1300, 1400), None, (0, 0, 0), True),
             ("b_2_kak_na_kartinke", (-620, 1200, 400), (-15, 700, 0), 54, (1600, 1000), None, (0, 0, 0), True),
             ("b_3_speredi", (0, 420, 1500), None, 50, (700, 1700), 1010.0, (0, 0, 0), False),
             ("b_4_szadi", (0, 420, 1500), None, 50, (700, 1700), 1010.0, (0, math.pi, 0), False),
             ("b_5_sboku_guba", (0, 420, 1500), None, 50, (300, 1700), 1010.0, (0, -G90, 0), False),
             ("b_6_sboku_knopki", (0, 420, 1500), None, 50, (300, 1700), 1010.0, (0, G90, 0), False),
             ("b_7_hvost", (0, 2400, 0), (0, 800, 0), 50, (900, 330), 330.0, (0, 0, 0), False),
             ("b_8_korpus_sverhu", (X(185), Y(561.5), 1500), None, 50, (1160, 1532), 290 * K * 1532 / 1160, (0, 0, 0), False))
    for name, loc, tl, lens, res, orto, povorot, s_polom in shots:
        if only and name not in only: continue
        sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO' if orto else 'PERSP'; root.rotation_euler = povorot
        pol.hide_render = not s_polom; sc.render.film_transparent = not s_polom
        if orto: cam.data.ortho_scale = orto
        cc.mute = tl is None
        if tl is None: cam.rotation_euler = (0, 0, math.pi)
        else: tg.location = tl
        cam.location = loc; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + SUF + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
