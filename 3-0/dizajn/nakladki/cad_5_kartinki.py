# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 5: картинки деталей вокруг короба — сборка, разнесённый вид, сечения, соединения.
# Вход: stl_nakladki/detali.npz и stl_nakladki/detal_NN.stl (их пишет cad_4_nakladki.py). Выход: img/korob_*.png.
# Запуск: python cad_5_kartinki.py   (нужны numpy, pyvista, trimesh, matplotlib, shapely)
import os, numpy as np, pyvista as pv, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); A = np.load(os.path.join(H, "stl_nakladki", "detali.npz"), allow_pickle=False); IM = [str(x) for x in A["imena"]]; KS, Y0k, Y1k, Z0, Z1 = [float(x) for x in A["korob"]]


def cvet(nm):
    if nm.startswith("Бок"): return (0.42, 0.47, 0.56) if "у грифа" in nm else (0.30, 0.34, 0.42)
    if nm.startswith("Бут"): return (0.78, 0.62, 0.38)
    if nm.startswith("Дно"): return (0.20, 0.21, 0.24)
    return (0.86, 0.87, 0.89)


def sdvig(nm, k):
    """куда уезжает деталь в разнесённом виде (k — доля)"""
    d = np.zeros(3)
    if nm.startswith("Бок"): d += [(-1 if "левый" in nm else 1) * 75.0, (-28.0 if "у грифа" in nm else 28.0), 0.0]
    elif nm.startswith("Бут"): n = int(nm.split()[-1]) if nm[-1].isdigit() else 2; d += [0.0, (n - 2) * 22.0, 78.0]
    elif nm.startswith("Дно"): n = int(nm.split()[-1]) if nm[-1].isdigit() else 1; d += [0.0, (n - 1.5) * 44.0, -62.0]
    return d * k


def setka(i): return pv.PolyData(A["v%d" % i], np.column_stack([np.full(len(A["f%d" % i]), 3), A["f%d" % i]]).ravel()).compute_normals(cell_normals=False, point_normals=True, split_vertices=False, consistent_normals=False, auto_orient_normals=False)


def rebra(i):
    n = A["rn%d" % i]; r = A["r%d" % i]; out, j = [], 0
    for m in n: out.append(r[j:j + m]); j += m
    return out


SET = [setka(i) for i in range(len(IM))]; REB = [rebra(i) for i in range(len(IM))]


def kadr(name, pos, foc, up, massh, size, k=0.0, bez=(), tolko=None):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="three lights"); p.set_background((0.97, 0.97, 0.97))
    for i, nm in enumerate(IM):
        if any(nm.startswith(b) for b in bez) or (tolko and not any(nm.startswith(t) for t in tolko)): continue
        d = sdvig(nm, k); m = SET[i].copy(); m.translate(d, inplace=True); p.add_mesh(m, color=cvet(nm), smooth_shading=True, specular=0.4, specular_power=24, ambient=0.28, diffuse=0.82)
        for r in REB[i]:
            if len(r) > 1: p.add_mesh(pv.lines_from_points(r + d), color=(0.05, 0.05, 0.06), line_width=1.6)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); p.show(screenshot=os.path.join(IMG, name)); p.close()


kadr("korob_sborka_verh.png", (-520, 1500, 560), (0, 675, -8), (0, 0, 1), 200.0, (1900, 1300))
kadr("korob_sborka_niz.png", (-520, 1500, -560), (0, 675, -8), (0, 0, -1), 200.0, (1900, 1300))
kadr("korob_razneseno.png", (-640, 1560, 660), (0, 675, 0), (0, 0, 1), 285.0, (2100, 1700), k=1.0)
kadr("korob_razneseno_niz.png", (-640, 1560, -660), (0, 675, 0), (0, 0, -1), 285.0, (2100, 1700), k=1.0)
kadr("korob_bez_butylki.png", (-420, 1420, 700), (0, 675, 0), (0, 0, 1), 200.0, (1900, 1300), bez=("Бут",))
kadr("korob_sverhu.png", (0, 675, 1500), (0, 675, 0), (0, -1, 0), 215.0, (1300, 1750))
kadr("korob_snizu.png", (0, 675, -1500), (0, 675, 0), (0, -1, 0), 215.0, (1300, 1750))
# ---------------------------------------------------------------- сечения поперёк деки
ST = []
for i, nm in enumerate(IM):
    f = os.path.join(H, "stl_nakladki", "detal_%02d.stl" % i)
    ST.append(trimesh.load(f) if os.path.exists(f) else trimesh.creation.box(extents=(2 * KS, Y1k - Y0k, Z1 - Z0), transform=trimesh.transformations.translation_matrix([0, 0.5 * (Y0k + Y1k), 0.5 * (Z0 + Z1)])))
YS = [(540.0, "y = 540 — у грифа: горлышко «бутылки» шириной с короб, боковые блоки стоят вплотную к его стенкам"), (690.0, "y = 690 — середина: «бутылка» шире короба и лежит на полках боковых блоков"), (800.0, "y = 800 — у хвоста: язык вставки, «клык», снизу начинается тоннель")]
fig, ax = plt.subplots(len(YS), 1, figsize=(15, 5.2 * len(YS)))
for a, (y0, ttl) in zip(ax, YS):
    for i, nm in enumerate(IM):
        sec = ST[i].section(plane_origin=[0, y0, 0], plane_normal=[0, 1, 0])
        if sec is None: continue
        pl, T = sec.to_planar()
        for pg in pl.polygons_full:
            xy = np.array(pg.exterior.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); a.add_patch(MPoly(q[:, [0, 2]], closed=True, facecolor=cvet(nm), edgecolor="k", lw=0.8))
            for hole in pg.interiors:
                xy = np.array(hole.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); a.add_patch(MPoly(q[:, [0, 2]], closed=True, facecolor="white", edgecolor="k", lw=0.6))
    a.set_xlim(-152, 152); a.set_ylim(-50, 32); a.set_aspect("equal"); a.set_title(ttl, fontsize=13); a.set_xlabel("поперёк деки, мм"); a.set_ylabel("высота, мм"); a.grid(alpha=0.25)
    a.annotate("короб 80 мм", (0, 0.5 * (Z0 + Z1)), ha="center", va="center", fontsize=12, color="0.25")
plt.tight_layout(); plt.savefig(os.path.join(IMG, "korob_secheniya.png"), dpi=110); plt.close()
# ---------------------------------------------------------------- таблица деталей
print("детали:");
for i, nm in enumerate(IM):
    m = ST[i]; e = m.extents; print("  %-22s %6.0f см³, %5.1f × %5.1f × %4.1f мм" % (nm, abs(m.volume) / 1000, e[0], e[1], e[2]))
print("картинки: img/korob_*.png")
