# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 5: проверка набора по сеткам тел (stl_gladkie/, их пишет gladkie_4_freecad.py).
# Что проверяется: тела замкнуты; не врезаются ли друг в друга и в короб; какой зазор между соседями; насколько наружная
# поверхность ушла от лепной деки; толщина; влезают ли на стол принтера 256 × 256.
# Запуск: python gladkie_5_proverka.py   (нужны numpy, scipy, trimesh, manifold3d)
import os, itertools, numpy as np, trimesh
from scipy.spatial import cKDTree
from trimesh.proximity import closest_point
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "stl_gladkie")
NAZV = {"Verhnyaya": "Верхняя", "Nizhnyaya": "Нижняя", "Bokovaya": "Боковая", "Zadnyaya_kryshka": "Задняя крышка", "Dno": "Дно", "Vstavka": "Вставка", "Verhnyaya_zerk": "Верхняя (зерк.)", "Nizhnyaya_zerk": "Нижняя (зерк.)", "Bokovaya_zerk": "Боковая (зерк.)"}
T = {NAZV[f[:-4]]: trimesh.load(os.path.join(S, f)) for f in sorted(os.listdir(S)) if f.endswith(".stl")}
dd = np.load(os.path.join(H, "deka_polnaya.npz")); deka = trimesh.Trimesh(dd["v"], dd["f"], process=False)
korob = trimesh.creation.box(extents=(145.0, 349.0, 44.4), transform=trimesh.transformations.translation_matrix((0.0, 516.0 + 174.5, -26.5 + 22.2)))
print("ТЕЛА (объём и масса — по сетке):")
for k, m in T.items(): print("  %-16s замкнуто: %-5s объём %7.0f мм³, %4.0f г PETG" % (k, m.is_watertight, m.volume, m.volume * 1.27e-3))
print("  все девять накладок: %.0f г PETG" % (sum(m.volume for m in T.values()) * 1.27e-3))
print("ПЕРЕСЕЧЕНИЯ (объём общего куска, мм³; пусто — значит, ни одна пара не врезается):")
vse = dict(T); vse["Короб"] = korob; n = 0
for a, b in itertools.combinations(vse, 2):
    if not (vse[a].bounds[0] < vse[b].bounds[1]).all() or not (vse[b].bounds[0] < vse[a].bounds[1]).all(): continue
    try: v = trimesh.boolean.intersection([vse[a], vse[b]], engine="manifold").volume
    except Exception: v = float("nan")
    if not (v < 0.5): print("  %-16s × %-16s %8.1f" % (a, b, v)); n += 1
if not n: print("  нет")
print("ЗАЗОРЫ между соседними накладками (наименьшее расстояние между их сетками, мм):")
der = {k: cKDTree(m.vertices) for k, m in T.items()}
for a, b in itertools.combinations(T, 2):
    if "зерк" in a and "зерк" not in b and b not in ("Задняя крышка", "Дно", "Вставка"): continue
    d = der[a].query(T[b].vertices)[0]
    if d.min() < 3.0:
        bl = d < 1.5; print("  %-16s — %-16s наименьший %.2f; вдоль шва (точки ближе 1,5 мм): в среднем %.2f" % (a, b, d.min(), d[bl].mean() if bl.any() else float("nan")))
print("НАРУЖНАЯ ПОВЕРХНОСТЬ против лепной деки и ТОЛЩИНА (мм):")
for k, m in T.items():
    if "зерк" in k: continue
    C = m.triangles_center; q, d, tid = closest_point(deka, C); cs = (m.face_normals * deka.face_normals[tid]).sum(1); nar = (d < 1.5) & (cs > 0.8); vn = (cs < -0.8) & (d > 1.5) & (d < 4.5)      # наружные грани смотрят туда же, куда дека; внутренние — навстречу
    w = m.area_faces; sr = lambda x, mk: float((x[mk] * w[mk]).sum() / w[mk].sum()); nm = trimesh.Trimesh(m.vertices, m.faces[nar], process=False); tl = closest_point(nm, C[vn][::2])[1]
    print("  %-16s наружная поверхность от деки: в среднем %.2f, 99%% площади ближе %.2f; толщина (от внутренней поверхности до наружной, без кромок): %.2f…%.2f, в среднем %.2f" % (k, sr(d, nar), np.percentile(d[nar], 99), np.percentile(tl, 2), np.percentile(tl, 98), tl.mean()))
print("КОРОБ: на сколько сдвинуть его переднюю стенку к хвосту (сейчас y = 516), чтобы углы не врезались в боковые накладки:")
for dy in (0.0, 2.0, 4.0, 6.0, 8.0):
    kb = trimesh.creation.box(extents=(145.0, 349.0 - dy, 44.4), transform=trimesh.transformations.translation_matrix((0.0, 516.0 + dy + (349.0 - dy) / 2, -26.5 + 22.2)))
    print("  сдвиг %.0f мм: общий кусок с боковой %.1f мм³" % (dy, trimesh.boolean.intersection([T["Боковая"], kb], engine="manifold").volume))
print("СТОЛ ПРИНТЕРА 256 × 256 (в плане; деталь можно повернуть):")
for k, m in T.items():
    if "зерк" in k: continue
    pl = m.vertices[:, :2]; best = None
    for a in np.radians(np.arange(0, 180, 1.0)):
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); q = pl @ R.T; e = q.max(0) - q.min(0)
        if best is None or max(e) < max(best[0]): best = (e, np.degrees(a))
    e = sorted(best[0], reverse=True); ex = m.extents
    print("  %-16s как стоит: %4.0f × %4.0f × %3.0f мм; поворотом в плане на %3.0f° — %4.0f × %4.0f: %s" % (k, ex[0], ex[1], ex[2], best[1], e[0], e[1], "влезает" if e[0] <= 250 else "НЕ ВЛЕЗАЕТ, надо делить"))
