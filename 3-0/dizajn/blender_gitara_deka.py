# -*- coding: utf-8 -*-
# ГИТАРА С ДЕКОЙ ИЗ MESHY (09.12.2026). Форма деки — сетки владельца («деки как надо»), подготовленные скриптом meshy_podgotovka.py:
#   futur   (по умолчанию) — ref/deka_futur.stl: толстая (71 мм), хвост «как машина сзади» — два «фонаря», середина, снизу два выступа;
#   monolit — ref/deka_monolit.stl: тонкая (50 мм), чище, хвост проще.
# Идея владельца: гитара — это машина, струны — дорога; у современных машин красивые лепные линии и кромки — их и сохраняем, форму не меняем.
# Что делает скрипт с декой: выравнивает плоские панели (у сетки там рябь), гладит рябь на широких поверхностях (канавки и кромки не трогает),
# делит на зоны: вставка / тыльная плита / торцы хвоста («фонари») / корпус. Граница зоны записана в вершины расстоянием до неё,
# материал режет по нулю — линия получается ровной, а не зубцами по треугольникам.
# Остальное — по решениям владельца: чёрное от грифа кончается у края деки; толкатель — рамка из двух рельсов по краям грифа (его идея 09.12):
# между рельсами видны лады, электроника спрятана в деке; гриф и рельсы уходят в вырез деки под вставкой. Гриф — сплошная плита;
# поезд с моторами сверху, снизу выемка под руку; струны правой руки — пластины в рамке на вставке.
# Запуск: blender -b --factory-startup -P blender_gitara_deka.py [-- [monolit] [bronza] [render [имена кадров]]]  →  gitara_deka_<вариант>.blend, img/d_*.png
import bpy, bmesh, os, sys, json, math, mathutils, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); REF = os.path.join(H, "ref"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VD = "futur" if "futur" in ARGS else "monolit"; BR = "bronza" in ARGS; TL = "tolst" in ARGS and VD == "monolit"
KT = 71.0 / 50.3 if TL else 1.0                                           # «tolst»: чистая дека monolit, растянутая по толщине до 71 мм, как у futur, — хвост становится «машиной сзади»
SIM = 2 if "simm2" in ARGS else (1 if "simm" in ARGS else 0)               # «simm»: одну половину деки убрать, другую отзеркалить (идея владельца); simm2 — наоборот
SUF = "_" + VD + ("_tolst" if TL else "") + ("_simm2" if SIM == 2 else "_simm" if SIM else "") + ("_bronza" if BR else "") + "".join("_" + q[2:] for q in ARGS if q.startswith("v="))   # v=метка — сохранить под новым именем: сцену, открытую у владельца в Blender, не перезаписывать
INFO = json.load(open(os.path.join(REF, "deka_%s.json" % VD), encoding="utf-8"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
FR = 240; sc.frame_start, sc.frame_end = 1, FR
WG, WP, T_GR, MENZURA = 24.0, 26.0, 3.0, 650.0
Y_HR, L_TOLK, Y_START, HOD, Z_T = 468.0, 352.0, 15.0, 300.0, 20.0         # Z_T — верх толкателя (вставка деки на 23,85)
ZR = 10.0                                                                 # высота рельсов толкателя-рамки над плитой грифа
Y0 = Y_HR + 2.0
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


GRAF = lambda: mat("поезд: матовый графит", (0.028, 0.029, 0.032), 0.50, 0.35, zerno=0.5)
CHERN = lambda: mat("чёрный сатин (гриф, толкатель, опоры струн)", (0.014, 0.014, 0.016), 0.42, 0.3)
PLAST = lambda: mat("струны правой руки: тёмные пластины", (0.035, 0.035, 0.038), 0.33, 0.4)
BRONZA = lambda: mat("тележки: бронза", (0.45, 0.225, 0.10), 0.40, 0.8)
KANT = lambda: mat("металл: головка, пуговица", (0.30, 0.295, 0.29) if BR else (0.11, 0.10, 0.085), 0.40, 0.8)
REL = lambda: mat("рельсы толкателя: матовый алюминий", (0.42, 0.42, 0.43), 0.38, 0.9)
KOROB = lambda: mat("короб: светлый, чтобы был виден в разрезе", (0.55, 0.55, 0.57), 0.6, 0.0)
SREZ = lambda: mat("срез деки в кадре-разрезе", (0.10, 0.10, 0.11), 0.7, 0.0)
SVET = lambda: mat("свет: оранжевый" if BR else "метки: серые", (1.0, 0.42, 0.07) if BR else (0.20, 0.21, 0.22), 0.4, 0.0, 0.0, 9.0 if BR else 0.0)
STAL = lambda: mat("сталь (лады, струны)", (0.66, 0.66, 0.68), 0.26, 1.0)
SHCHEL = lambda: mat("щель", (0.003, 0.003, 0.003), 0.95)
POL = lambda: mat("студия: тёмная бумага", (0.020, 0.020, 0.021), 1.0, 0.0, 0.0, 0.0, 0.08)


def emp(name, parent=None, loc=(0, 0, 0), size=8.0):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.empty_display_size = size; o.parent = parent; o.location = loc; return o


def mesh_obj(name, verts, faces, m, parent, ang=25.0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002); bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = len(f.verts) <= 8
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(ang)
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o


def vnutr(pts, d):
    n = len(pts); Sq = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1.0 if Sq > 0 else -1.0; out = []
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


def ploskie(name, polys, z, m, parent):
    v, f = [], []
    for pg in polys:
        k = len(v); v += [(x, y, z) for x, y in pg]; f.append(tuple(range(k, k + len(pg))))
    return mesh_obj(name, v, f, m, parent)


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


def na_stenke(name, tochka, normal, profil, tol, m, parent):
    """деталь на стенке деки: profil — контур в плоскости стенки (вдоль стенки, по высоте), tol — насколько выступает"""
    nz = mathutils.Vector(normal).normalized(); ax = mathutils.Vector((0, 0, 1)).cross(nz); ax = ax.normalized() if ax.length > 1e-6 else mathutils.Vector((1, 0, 0)); ay = nz.cross(ax)
    n = len(profil); v = [(x, y, -1.0) for x, y in profil] + [(x, y, tol) for x, y in profil]; f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh_obj(name, v, f, m, parent, ang=40.0); M = mathutils.Matrix((ax, ay, nz)).transposed().to_4x4(); M.translation = mathutils.Vector(tochka); o.matrix_local = M; return o


def krug(r, n=28): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def stadion(dl, sh, n=10):
    r = sh / 2; a = dl / 2 - r
    return [(a + r * math.cos(math.radians(-90 + 180 * i / n)), r * math.sin(math.radians(-90 + 180 * i / n))) for i in range(n + 1)] + [(-a + r * math.cos(math.radians(90 + 180 * i / n)), r * math.sin(math.radians(90 + 180 * i / n))) for i in range(n + 1)]


def rasst_do_kontura(P, pts):
    """расстояние от точек P (n×2) до границы многоугольника pts, мм: внутри плюс, снаружи минус"""
    a = np.asarray(pts, np.float64); b = np.roll(a, -1, axis=0); px, py = P[:, 0][:, None].astype(np.float64), P[:, 1][:, None].astype(np.float64)
    ax, ay, bx, by = a[:, 0][None], a[:, 1][None], b[:, 0][None], b[:, 1][None]; ex, ey = bx - ax, by - ay; wx, wy = px - ax, py - ay
    t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.sqrt(((wx - ex * t) ** 2 + (wy - ey * t) ** 2).min(axis=1))
    vn = ((((ay > py) != (by > py)) & (px < ex * (py - ay) / (ey + 1e-12) + ax)).sum(axis=1) % 2) == 1; return np.where(vn, d, -d)


root = emp("ГИТАРА: дека «%s»" % VD, None, (0, 0, 0), 30.0)
# =====================================================================  ДЕКА: подготовленная сетка владельца (уже в координатах гитары, мм)
bpy.ops.wm.stl_import(filepath=os.path.join(REF, "deka_%s.stl" % VD)); dk = bpy.context.selected_objects[0]; me = dk.data; me.name = "дека"; dk.parent = root
nv = len(me.vertices); V = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); nrv = np.empty(nv * 3, np.float32); me.vertices.foreach_get("normal", nrv); nrv = nrv.reshape(-1, 3)
Z_VST, ZMIN, ZMAX, YMAX = 23.85, float(V[:, 2].min()), float(V[:, 2].max()), float(V[:, 1].max()); ZS = (ZMIN + ZMAX) / 2
dk.name = "ДЕКА «%s»: форма из Meshy, %.0f × %.0f × %.0f" % (VD, V[:, 0].max() - V[:, 0].min(), YMAX - V[:, 1].min(), ZMAX - ZMIN)
if VD == "monolit":
    # ---- зоны по карте плоских панелей (ref/zony_monolit.npz, её делает meshy_zony.py)
    zn = np.load(os.path.join(REF, "zony_monolit.npz")); RZ, X1Z, YAZ = float(zn["R"]), float(zn["X1"]), float(zn["YA"])
    def rasshir(m, k):
        for _ in range(k):
            p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        return m
    zona = lambda lab, por, k=0: ~rasshir(~rasshir(lab == int(por[k]), 5), 3)
    m_vst, m_kr, m_tyl = zona(zn["lab_lico"], zn["por_lico"]), zona(zn["lab_lico"], zn["por_lico"], 2), zona(zn["lab_tyl"], zn["por_tyl"])
    vx = np.clip(((X1Z - V[:, 0]) * RZ).astype(int), 0, m_vst.shape[1] - 1); vy = np.clip(((V[:, 1] - YAZ) * RZ).astype(int), 0, m_vst.shape[0] - 1)
    def rovnyat(maska, lo, hi, vverh, z0=None):
        """плоская панель: вершины с рябью ставятся точно в плоскость; только внутри своей зоны, иначе на лепных крыльях появляются ложные линии"""
        kand = maska[vy, vx] & (V[:, 2] > lo) & (V[:, 2] < hi) & (nrv[:, 2] * vverh > 0.98)
        if z0 is None: z0 = float(np.median(V[kand & (nrv[:, 2] * vverh > 0.995), 2]))
        sel = kand & (np.abs(V[:, 2] - z0) < 0.15); V[sel, 2] = z0; return z0, int(sel.sum())
    (_, k1), (_, k2), (Z_TYL, k3) = rovnyat(m_vst, 23.4, 24.2, 1, Z_VST), rovnyat(m_vst, 21.4, 22.0, 1), rovnyat(m_tyl, ZMIN - 0.3, ZMIN + 0.4, -1); _, k4 = rovnyat(m_kr, 23.4, 24.2, 1, Z_VST)
    def po_karte(sd):
        fx = np.clip((X1Z - V[:, 0]) * RZ - 0.5, 0, sd.shape[1] - 1.001); fy = np.clip((V[:, 1] - YAZ) * RZ - 0.5, 0, sd.shape[0] - 1.001); i0, j0 = fx.astype(int), fy.astype(int); a, b = fx - i0, fy - j0
        return sd[j0, i0] * (1 - a) * (1 - b) + sd[j0, i0 + 1] * a * (1 - b) + sd[j0 + 1, i0] * (1 - a) * b + sd[j0 + 1, i0 + 1] * a * b
    sd_vst, sd_tyl, XC, UG_GL, IT_GL = po_karte(zn["sd_lico"]), po_karte(zn["sd_tyl"]), 50.0, 0.9945, 6
    s5 = (sd_tyl > 2.5) & (nrv[:, 2] < -0.8) & (np.abs(V[:, 2] - Z_TYL) < 0.6); V[s5, 2] = Z_TYL                      # вмятины сетки внутри тыльной плиты — тоже в плоскость
    print("выровнено вершин: вставка %d + крыло %d, «язык» %d, тыльная плита %d" % (k1, k4, k2, k3))
else:
    # ---- у этой сетки поверхность шумнее, плоские панели автоматом не находятся; контур вставки снят по её канавкам (x, y)
    KV = [(31.2, 468), (31.3, 580), (33.6, 586), (40.2, 594), (46.8, 602), (51.4, 610), (53.0, 618), (53.0, 762), (51.9, 778), (50.1, 794), (48.3, 810), (47.2, 826), (47.4, 905)]
    KV += [(-47.4, 905), (-47.2, 826), (-48.5, 810), (-50.3, 794), (-51.9, 778), (-53.0, 762), (-53.0, 618), (-51.0, 610), (-45.2, 602), (-40.2, 594), (-34.5, 586), (-32.7, 580), (-32.6, 468)]
    sd_vst = rasst_do_kontura(V[:, :2], KV); sd_tyl = np.full(nv, -5.0); XC, UG_GL, IT_GL = 60.0, 0.975, 12
    s1 = (sd_vst > 1.2) & (nrv[:, 2] > 0.8) & (V[:, 1] < 752.0) & (np.abs(V[:, 2] - Z_VST) < 0.8); V[s1, 2] = Z_VST                      # вставка до начала спуска к хвосту — в плоскость
    s2 = (nrv[:, 2] < -0.9) & (V[:, 2] < ZMIN + 0.45); Z_TYL = float(np.median(V[s2, 2])); V[s2, 2] = Z_TYL                                 # самая нижняя плоскость тыла
    print("выровнено вершин: вставка %d, тыл %d" % (int(s1.sum()), int(s2.sum())))
if KT != 1.0: V[:, 2] = Z_VST + (V[:, 2] - Z_VST) * KT                      # толщина: растянуть от плоскости вставки (вставка остаётся на месте)
ZMIN, ZMAX = float(V[:, 2].min()), float(V[:, 2].max()); ZS = (ZMIN + ZMAX) / 2
me.vertices.foreach_set("co", V.ravel()); me.update(); me.vertices.foreach_get("normal", nrv.reshape(-1)); nrv = nrv.reshape(-1, 3)
dk.name = "ДЕКА «%s»: форма из Meshy, %.0f × %.0f × %.0f" % (VD + (", толстая" if TL else ""), V[:, 0].max() - V[:, 0].min(), YMAX - V[:, 1].min(), ZMAX - ZMIN)
print("дека «%s»%s, мм: x %.1f…%.1f  y %.1f…%.1f  z %.1f…%.1f  (толщина %.1f)" % (VD, " толстая" if TL else "", V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), ZMIN, ZMAX, ZMAX - ZMIN))
# ---- зоны записаны в вершины числом «расстояние до границы зоны, мм» (плюс — внутри). Торцы хвоста — два прямоугольника по бокам («фонари» машины).
zony = {"zona_vst": np.where(nrv[:, 2] > 0.3, sd_vst, -5.0), "zona_tyl": np.where(nrv[:, 2] < -0.3, sd_tyl, -5.0),
        "zona_tor": np.minimum(np.minimum(np.abs(V[:, 0]) - XC, (nrv[:, 1] - 0.72) * 40.0), V[:, 1] - (YMAX - 45.0))}
for k, a in zony.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set("value", a.astype(np.float32))
print("зоны, вершин: вставка %d, тыльная плита %d, торцы %d из %d" % (*(int((a > 0).sum()) for a in zony.values()), nv))


def mat_deka():
    m = bpy.data.materials.new("дека: корпус / вставка / тыльная плита / торцы"); m.use_nodes = True; nt_ = m.node_tree; nt_.nodes.clear(); vyh = nt_.nodes.new("ShaderNodeOutputMaterial")
    def sloj(base, rough, metal):
        b = nt_.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; return b.outputs[0]
    def smes(a, b, attr):
        at = nt_.nodes.new("ShaderNodeAttribute"); at.attribute_name = attr; gt = nt_.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.0; nt_.links.new(at.outputs["Fac"], gt.inputs[0])
        mx = nt_.nodes.new("ShaderNodeMixShader"); nt_.links.new(gt.outputs[0], mx.inputs[0]); nt_.links.new(a, mx.inputs[1]); nt_.links.new(b, mx.inputs[2]); return mx.outputs[0]
    s = sloj((0.012, 0.012, 0.014), 0.32, 0.2)                                                                       # корпус: чёрный сатин
    s = smes(s, sloj((0.45, 0.225, 0.10), 0.40, 0.8) if BR else sloj((0.008, 0.008, 0.009), 0.66, 0.0), "zona_vst")   # вставка: бронза или чёрная матовая
    s = smes(s, sloj((0.009, 0.009, 0.010), 0.66, 0.0), "zona_tyl")                                                   # тыльная плита: чёрная матовая
    s = smes(s, sloj((0.22, 0.215, 0.21), 0.40, 1.0) if BR else sloj((0.05, 0.044, 0.035), 0.42, 1.0), "zona_tor")    # торцы хвоста: металл
    nt_.links.new(s, vyh.inputs["Surface"]); m.diffuse_color = (0.02, 0.02, 0.022, 1); return m


me.materials.append(mat_deka()); nf = len(me.polygons); me.polygons.foreach_set("use_smooth", np.ones(nf, bool)); me.set_sharp_from_angle(angle=math.radians(42)); me.update()
if SIM:      # владелец: «одну часть можно убрать, а ту отзеркалить» — дека из одной половины и её отражения; simm оставляет сторону с кнопками (x < 0)
    mz = dk.modifiers.new("зеркало: половина деки и её отражение", 'MIRROR'); mz.use_axis = (True, False, False); mz.use_bisect_axis = (True, False, False)
    mz.use_bisect_flip_axis = (SIM == 1, False, False); mz.use_mirror_merge = True; mz.merge_threshold = 0.05      # без переворота модификатор оставляет сторону x > 0
# ---- убрать рябь на широких поверхностях: гладим только вершины, вокруг которых поверхность и так почти ровная; канавки и кромки не трогаем
tri = np.empty(nf * 3, np.int32); me.polygons.foreach_get("vertices", tri); tri = tri.reshape(-1, 3); nrf = np.empty(nf * 3, np.float32); me.polygons.foreach_get("normal", nrf); nrf = nrf.reshape(-1, 3)
sogl = np.ones(nv, np.float32); np.minimum.at(sogl, tri.ravel(), (nrf[:, None, :] * nrv[tri]).sum(-1).ravel())
vg = dk.vertex_groups.new(name="гладить (ровные места)"); vg.add(np.nonzero(sogl > UG_GL)[0].tolist(), 1.0, 'REPLACE')
md = dk.modifiers.new("убрать рябь", 'SMOOTH'); md.factor = 0.5; md.iterations = IT_GL; md.vertex_group = vg.name; print("гладим вершин: %d из %d" % (int((sogl > UG_GL).sum()), nv))
# ---- швы между крыльями и углами хвоста убраны (владелец 10.12: «эти линии убрать»): полоса вдоль шва сглаживается, канавка затягивается, резкость рёбер там снята.
#      Линия шва снята с сетки (сторона x < 0, вторая зеркальна): от конца «клинка» вставки наружу к боку и вниз по стенке.
if VD == "monolit" and "shvy" not in ARGS:                               # ключ shvy — оставить швы, как в сетке
    SH = np.array([(-48.0, 828.7), (-55.0, 826.0), (-65.0, 822.5), (-75.0, 819.0), (-85.0, 815.5), (-95.0, 812.0), (-105.0, 808.5), (-115.0, 805.0), (-125.0, 802.0), (-135.0, 799.5), (-147.0, 796.5)])
    P2 = np.column_stack([-np.abs(V[:, 0]), V[:, 1]]).astype(np.float64); a_, e_ = SH[:-1], SH[1:] - SH[:-1]; w_ = P2[:, None, :] - a_[None]
    t_ = np.clip((w_ * e_[None]).sum(-1) / (e_ * e_).sum(-1)[None], 0, 1); dsh = np.sqrt(((w_ - e_[None] * t_[..., None]) ** 2).sum(-1)).min(axis=1)
    verh = V[:, 2] > ZMIN + 0.25 * (ZMAX - ZMIN); R_SH = 22.0                    # лицо и верх стенки; низ стенки и тыл не трогаем. Полоса широкая: уходит не только канавка, но и перегиб
    ves = np.where(verh, np.clip((R_SH - dsh) / (R_SH - 3.6), 0.0, 1.0), 0.0)
    chuzh = np.nonzero((sogl < 0.955) & (dsh > 3.6) & (dsh < R_SH + 8.0) & verh)[0]; svoi = np.nonzero(ves > 0)[0]      # чужие кромки рядом (контур, грани угла, «клинок» вставки) — их бережём
    if len(chuzh) and len(svoi):
        dch = np.full(len(svoi), 1e9)
        for k0 in range(0, len(chuzh), 400): dch = np.minimum(dch, np.sqrt(((V[svoi][:, None, :] - V[chuzh[k0:k0 + 400]][None]) ** 2).sum(-1)).min(axis=1))
        ves[svoi] *= np.clip(dch / 6.0, 0.0, 1.0)
    vg2 = dk.vertex_groups.new(name="швы у хвоста (сглажены)")
    for k in range(1, 11):
        ii = np.nonzero(np.round(ves * 10) == k)[0]
        if len(ii): vg2.add(ii.tolist(), k / 10.0, 'REPLACE')
    md2 = dk.modifiers.new("убрать швы у хвоста", 'SMOOTH'); md2.factor = 0.5; md2.iterations = 220; md2.vertex_group = vg2.name; shov = ves > 0.05
    rb = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", rb); rb = rb.reshape(-1, 2); at_ = me.attributes.get("sharp_edge")
    if at_ is not None:
        rz_ = np.empty(len(me.edges), bool); at_.data.foreach_get("value", rz_); rz_[shov[rb[:, 0]] & shov[rb[:, 1]]] = False; at_.data.foreach_set("value", rz_)
    print("швы у хвоста: в сглаживании вершин %d, из них с полным весом %d" % (int(shov.sum()), int((ves > 0.95).sum())))
# ---- вырез в деке под гриф и рельсы толкателя: настоящий карман от края деки на длину хода; сам вырез в рендер не идёт
vyr = box("ВЫРЕЗ под гриф и рельсы толкателя (режет деку, в рендер не идёт)", -26.6, 26.6, Y0 - 6.0, Y0 + 338.0, -4.0, ZR + 3.0, SHCHEL(), root); vyr.display_type = 'WIRE'; vyr.hide_render = True
bl = dk.modifiers.new("вырез под гриф и рельсы", 'BOOLEAN'); bl.operation = 'DIFFERENCE'; bl.object = vyr; bl.solver = 'EXACT'
try: bl.material_mode = 'TRANSFER'
except Exception as e: print("вырез, материал:", e)
bpy.context.view_layer.update()


def luch(o, d):
    ok, loc, nr, _ = dk.evaluated_get(bpy.context.evaluated_depsgraph_get()).ray_cast(mathutils.Vector(o), mathutils.Vector(d).normalized()); return (loc, nr) if ok else (None, None)


# ---- КОРОБ (идея владельца 09.12): внутри деки — классический прямоугольный короб с механикой и электроникой, а лепные части — накладки на него.
#      Размер в плане снят с наброска владельца: 145 × 350, от 46 мм за краем деки до 15 мм от хвоста. Высота — сколько влезает между лицом и тылом деки.
KX, KY0, KY1, ST_K = 72.5, Y0 + 46.0, YMAX - 15.0, 3.0; prof = []
for yk in range(int(KY0), int(KY1) + 1, 8):
    vz = [(luch((xk, yk, 300.0), (0, 0, -1))[0], luch((xk, yk, -300.0), (0, 0, 1))[0]) for xk in (-KX, -48.0, -24.0, 0.0, 24.0, 48.0, KX)]
    prof.append((yk, min(a.z for a, b in vz if a), max(b.z for a, b in vz if b)))
ZK1, ZK0 = min(pp[1] for pp in prof) - ST_K, max(pp[2] for pp in prof) + ST_K                    # высота по самому тесному месту: у грифа углы упираются в скосы плеч, у хвоста снизу тоннель
ser = [pp for pp in prof if pp[1] - pp[2] > max(q[1] - q[2] for q in prof) - 1.5]                  # середина деки, где свободная высота наибольшая
print("КОРОБ %.0f × %.0f × %.1f по наброску владельца влезает целиком: z %.1f…%.1f, стенка деки %.0f мм. В середине (y %d…%d, %d мм) свободно %.0f мм по высоте — короб там мог бы быть %.0f"
      % (2 * KX, KY1 - KY0, ZK1 - ZK0, ZK0, ZK1, ST_K, ser[0][0], ser[-1][0], ser[-1][0] - ser[0][0], ser[0][1] - ser[0][2], ser[0][1] - ser[0][2] - 2 * ST_K))
kor = box("КОРОБ: классический прямоугольный, внутри механика и электроника (%.0f × %.0f × %.0f)" % (2 * KX, KY1 - KY0, ZK1 - ZK0), -KX, KX, KY0, KY1, ZK0, ZK1, KOROB(), root)
rzv = box("РАЗРЕЗ: отсекает половину деки только в кадре-разрезе", 0.0, 400.0, Y0 - 50.0, YMAX + 50.0, ZMIN - 20.0, ZMAX + 40.0, SREZ(), root); rzv.display_type = 'BOUNDS'; rzv.hide_render = True; rzv.hide_viewport = True
rz = dk.modifiers.new("разрез (только для кадра)", 'BOOLEAN'); rz.operation = 'DIFFERENCE'; rz.object = rzv; rz.solver = 'EXACT'; rz.show_viewport = False; rz.show_render = False
try: rz.material_mode = 'TRANSFER'
except Exception as e: print("разрез, материал:", e)
# ---- струны правой руки на вставке (вики «Т. Струны») — это «дорога»: тёмные пластины между двумя опорами, от грифа к ним линии струн
rm = INFO.get("ramka_na_setke"); YS0, YS1, ZC = (rm[2] - 1.0, rm[3] + 1.0, Z_VST) if rm else (630.0, 732.0, Z_VST)        # там же, где рамка была на сетке
for y0, y1 in ((YS0, YS0 + 12.0), (YS1 - 12.0, YS1)): gran("опора струн: внутри пружины и датчики", rrect(-35.5, 35.5, y0, y1, 2.0), ZC - 0.3, ZC - 0.3, ZC + 9.0, 1.6, 0.0, CHERN(), root)
for sx in (-1, 1): box("рамка струн", *sorted((sx * 33.3, sx * 35.5)), YS0 + 10, YS1 - 10, ZC - 0.2, ZC + 4.5, CHERN(), root)
for i in range(6):
    xs = -26.5 + 10.6 * i; box("струна %d правой руки: щипать" % (6 - i), xs - 1.8, xs + 1.8, YS0 + 11.5, YS1 - 11.5, ZC + 1.5, ZC + 8.0, PLAST(), root)
    polosa3("линия струны %d на вставке" % (6 - i), [(-21.0 + 8.4 * i, Y0 + 1.0, ZC + 0.3), (xs, YS0 + 0.5, ZC + 0.3)], 0.5, ZC - 0.2, STAL(), root)
# ---- кнопки на боку (у сетки futur они свои), гнездо сбоку у хвоста, пуговица ремня по центру хвоста («фонари» остаются чистыми)
if VD == "monolit":
    for nm, yb in (("кнопка на боку: питание", 584.0), ("кнопка на боку: режим", 608.0)):
        p, n_ = luch((-300, yb, ZS), (1, 0, 0))
        if p: na_stenke(nm, p, n_, stadion(20.0, 6.5), 1.4, CHERN(), root)
p, n_ = luch((-300, YMAX - 95.0, ZS), (1, 0, 0))
if p: na_stenke("гнездо наушников", p, n_, krug(5.0), 0.8, STAL(), root); na_stenke("гнездо наушников: отверстие", p, n_, krug(2.9), 1.0, SHCHEL(), root)
p, n_ = luch((0, YMAX + 200, ZS + 2.0), (0, -1, 0))
if p: na_stenke("пуговица ремня", p, n_, krug(3.4), 5.0, KANT(), root); na_stenke("пуговица ремня: шляпка", p + n_ * 5.0, n_, krug(5.6), 2.2, KANT(), root)
# =====================================================================  ГРИФ И ГОЛОВКА
box("гриф: сплошная плита 48 × 3", -WG, WG, 0, Y_HR + 14, -T_GR, 0.0, CHERN(), root)
yl = [0.0] + [MENZURA * (1 - 2 ** (-i / 12.0)) for i in range(1, 21)]
for i in range(1, 21): box("лад %d" % i, -WG, WG, yl[i] - 0.4, yl[i] + 0.4, 0.0, 0.2, STAL(), root)
ploskie("метки ладов", [rect(-8.5, 8.5, (yl[i - 1] + yl[i]) / 2 - 1.3, (yl[i - 1] + yl[i]) / 2 + 1.3) for i in (3, 5, 7, 9, 12, 15, 17, 19)], 0.12, SVET(), root)
for i in range(6):
    x = -21.0 + 8.4 * i; box("струна %d (нарисована на грифе)" % (6 - i), x - 0.15, x + 0.15, 2, Y_HR, 0.0, 0.1, STAL(), root)
box("порожек", -WG, WG, -1.5, 1.5, 0.0, 2.0, STAL(), root)
gran("головка: металлический блок", rrect(-25.0, 25.0, -37.0, -1.5, 3.0), -8.0, -5.0, 5.0, 1.6, 1.6, KANT(), root)
for i in range(6): box("зажим струны %d" % (6 - i), -21.0 + 8.4 * i - 1.6, -21.0 + 8.4 * i + 1.6, -27.0, -18.0, 4.9, 5.8, CHERN(), root)
# =====================================================================  ПОЕЗД: моторы сверху вдоль грифа, электроника в толкателе, снизу выемка под руку
pl = emp("ПОЕЗД — двигать вдоль грифа (ось Y); пробел — едет сам", root, (0, Y_START, 0), 20.0)
for name, y0, y1 in (("крышка моторов у порожка: два мотора лежат вдоль грифа", -1.0, 38.0), ("крышка моторов у деки", 89.0, 128.0)):
    gran(name, [(-33, y0 + 6), (-27, y0), (27, y0), (33, y0 + 6), (33, y1 - 6), (27, y1), (-27, y1), (-33, y1 - 6)], 0.0, 15.0, 27.0, 5.5, 2.5, GRAF(), pl)
box("площадка под пальцы: на 3 мм ниже крышек", -WP, WP, 34.0, 93.0, 0.0, 24.0, GRAF(), pl)
for sx in (-1, 1): box("губа: охватывает кромку грифа", *sorted((sx * WG, sx * WP)), 3, 124, -T_GR - 1.2, 0.5, GRAF(), pl)
for i, (x, y) in enumerate(((-15.0, 44.0), (8.0, 57.0), (-4.0, 70.0), (18.0, 83.0))):
    box("щель под тележку %d" % (i + 1), -21.5, 21.5, y - 1.3, y + 1.3, 23.7, 24.05, SHCHEL(), pl)
    gran("ТЕЛЕЖКА %d под палец" % (i + 1), rect(x - 4.25, x + 4.25, y - 6.0, y + 6.0), 24.25, 24.25, 26.4, 1.0, 0.0, BRONZA() if BR else PLAST(), pl)
box("накладка снизу под грифом: выемка под руку между двумя выступами", -WP, WP, 0.0, 127.0, -T_GR - 3.2, -T_GR - 0.3, GRAF(), pl)
for name, y0, y1 in (("выступ снизу у порожка: край выемки под руку", 0.0, 24.0), ("выступ снизу у деки: край выемки под руку", 103.0, 127.0)):
    gran(name, rect(-WP, WP, y0, y1), -T_GR - 14.0, -T_GR - 3.0, -T_GR - 3.0, 0.0, 6.0, GRAF(), pl)
# ТОЛКАТЕЛЬ-РАМКА (идея владельца 09.12): два рельса по краям грифа и перемычка на конце; между рельсами видны лады; электроника — в деке
for sx in (-1, 1): gran("ТОЛКАТЕЛЬ-рамка: рельс по краю грифа, уходит в деку", rect(*sorted((sx * 21.8, sx * WP)), 120.0, 128.0 + L_TOLK), 0.4, 0.4, ZR, 1.2, 0.0, REL(), pl)
gran("ТОЛКАТЕЛЬ-рамка: перемычка на конце (ходит внутри деки)", rect(-WP, WP, 128.0 + L_TOLK - 8.0, 128.0 + L_TOLK), 0.4, 0.4, ZR, 1.2, 0.0, REL(), pl)
for fr in range(1, FR + 2, 6):
    pl.location.y = Y_START + HOD * 0.5 * (1 - math.cos(2 * math.pi * (fr - 1) / FR)); pl.keyframe_insert("location", index=1, frame=fr)
pl.lock_location = (True, False, True); pl.lock_rotation = (True, True, True); sc.frame_set(1)
# =====================================================================  СТУДИЯ: тёмный фон, мягкие софтбоксы — чтобы по корпусу шли блики, как по кузову
pol = box("студия: пол", -4000, 4000, -3000, 4000, ZMIN - 2.6, ZMIN - 0.6, POL(), None)
w = bpy.data.worlds.new("мир"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree; bg = nt.nodes.get("Background"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx_.inputs[0]); nt.links.new(sx_.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
cr.color_ramp.elements[0].position = 0.50; cr.color_ramp.elements[0].color = (0.045, 0.045, 0.05, 1); cr.color_ramp.elements[1].position = 0.95; cr.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1)
bg.inputs["Strength"].default_value = 0.3
for name, rot, st, ang, col in (("ключевой свет: сверху с дальней стороны", (45, 0, 45), 1.0, 25, (1.0, 0.97, 0.93)), ("заполняющий: со стороны камеры", (60, 0, 208), 0.8, 40, (0.92, 0.95, 1.0)),
                                ("верхний", (18, 0, 0), 0.25, 30, (1.0, 1.0, 1.0))):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = st; ld.angle = math.radians(ang); ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.rotation_euler = tuple(math.radians(a) for a in rot)


def softboks(name, loc, cel, razmer, moshch, col=(1.0, 1.0, 1.0)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = razmer; ld.energy = moshch; ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = (mathutils.Vector(cel) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return lo


softboks("софтбокс: сверху с дальней стороны", (480, 120, 780), (0, 660, 0), (1100, 700), 0.6e7, (1.0, 0.97, 0.93))
softboks("софтбокс: верхний", (-80, 760, 950), (0, 680, 0), (900, 900), 0.3e7)
for sx in (-1, 1): softboks("софтбокс: низкий у хвоста", (700 * sx, 1500, 160 + ZS), (0, 850, ZS), (600, 400), 0.45e7)
softboks("софтбокс: дальний низкий (блик вдоль корпуса, как в автостудии)", (0, -700, 420), (0, 600, 0), (1600, 500), 0.25e7)
tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (-15, 700, ZS); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (-620, 1200, 400); cam.data.clip_start = 5; cam.data.clip_end = 30000; cam.data.lens = 54
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
try: sc.eevee.taa_render_samples = 96; sc.eevee.use_raytracing = True
except Exception as e: print("eevee:", e)
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.35                                          # чёрное на тёмном: чуть поднять, чтобы читались линии
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'MATERIAL'; sp.clip_start, sp.clip_end = 5.0, 30000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 640, 0); r3.view_distance = 900; r3.view_rotation = mathutils.Euler((math.radians(50), 0, math.radians(200))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "gitara_deka" + SUF + ".blend"), compress=True); print("saved; движок:", sc.render.engine)

if "render" in ARGS:
    KADR = 61; only = [a for a in ARGS if a.startswith("d_")]; sc.frame_set(KADR); G90 = math.pi / 2; cyK = (Y0 + YMAX) / 2
    # имя, место камеры, цель (None — смотреть сверху), объектив, размер, орто-масштаб, поворот гитары, пол
    shots = (("d_1_obshij", (-620, 1200, 400 + ZS), (-15, 700, ZS), 54, (1600, 1000), None, (0, 0, 0), True),
             ("d_2_mashina_na_doroge", (0, YMAX + 250, 150 + ZS * 0.5), (0, 520, 10), 28, (1600, 900), None, (0, 0, 0), True),
             ("d_3_speredi", (0, 420, 1500), None, 50, (700, 1700), 1010.0, (0, 0, 0), False),
             ("d_4_szadi", (0, 420, 1500), None, 50, (700, 1700), 1010.0, (0, math.pi, 0), False),
             ("d_5_sboku_a", (0, 420, 1500), None, 50, (300, 1700), 1010.0, (0, -G90, 0), False),
             ("d_6_sboku_b", (0, 420, 1500), None, 50, (300, 1700), 1010.0, (0, G90, 0), False),
             ("d_7_hvost", (0, 2400, ZS + 8), (0, 800, ZS + 8), 50, (1320, 440), 330.0, (0, 0, 0), False),
             ("d_8_deka_speredi", (0, cyK, 1500), None, 50, (1100, 1467), 440.0, (0, 0, 0), False),
             ("d_9_deka_szadi", (0, cyK, 1500), None, 50, (1100, 1467), 440.0, (0, math.pi, 0), False),
             ("d_10_hvost_3_4", (-330, YMAX + 450, 300 + ZS), (0, 760, ZS), 60, (1600, 1000), None, (0, 0, 0), True),
             ("d_11_mashina_szadi", (0, YMAX + 375, ZS + 46), (0, 800, ZS + 4), 40, (1600, 880), None, (0, 0, 0), True),
             ("d_12_grif_i_ramka", (-310, 560, 300), (0, 225, 0), 35, (1600, 800), None, (0, 0, 0), True),
             ("d_13_razrez_korob", (480, 1200, 340), (0, 690, ZS), 45, (1600, 1000), None, (0, 0, 0), True))
    for name, loc, tl, lens, res, orto, povorot, s_polom in shots:
        if only and name not in only: continue
        rz.show_render = name.startswith("d_13")                              # половина деки отсекается только в кадре-разрезе
        sc.render.resolution_x, sc.render.resolution_y = res; cam.data.type = 'ORTHO' if orto else 'PERSP'; root.rotation_euler = povorot
        pol.hide_render = not s_polom; sc.render.film_transparent = not s_polom
        if orto: cam.data.ortho_scale = orto
        cc.mute = tl is None
        if tl is None: cam.rotation_euler = (0, 0, math.pi)
        else: tg.location = tl
        sc.frame_set(1 if name.startswith("d_12") else KADR); cam.location = loc; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + SUF + ".png"); bpy.ops.render.render(write_still=True)
    print("rendered")
