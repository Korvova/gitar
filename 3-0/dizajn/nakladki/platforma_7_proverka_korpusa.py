# -*- coding: utf-8 -*-
# Проверка корпуса платформы (11.12.2026): кожухи моторов, низ кожуха и передний конец толкателя (stl_shema2, cad_14_shema2.py) против сеток
# платформы (stl_platforma/blok_lenta_x2_korpus.npz, platforma_6_ugly.py), платформа у деки. Для каждой детали платформы рядом с деталью корпуса:
# сколько точек её поверхности оказалось ВНУТРИ тела корпуса (врезание) и наименьший просвет. Точки — вершины и равномерная выборка по поверхности.
# Запуск: python platforma_7_proverka_korpusa.py      (после cad_14 и platforma_6)
import os, sys, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S
sp = {}
for st in open(os.path.join(H, "stl_shema2", "SPISOK.txt"), encoding="utf-8").read().splitlines()[1:]:
    if " — " in st: f, nm = st.split(" — ", 1); sp[nm.strip()] = f.strip()
PL = np.load(os.path.join(H, "stl_platforma", S.PLAT_FAJL), allow_pickle=False); IM = [str(x) for x in PL["imena"]]; sd = np.array([0.0, S.PLAT_SD, 0.0])
rng = np.random.default_rng(1); plat = []
for i, nm in enumerate(IM):
    m = trimesh.Trimesh(PL["v%d" % i] + sd, PL["f%d" % i], process=False); n = int(min(6000, max(600, m.area / 0.4)))
    plat.append((nm, np.vstack([m.vertices, trimesh.sample.sample_surface(m, n, seed=1)[0]])))
vsego_ploho = 0
for nm in ("Кожух моторов у порожка", "Кожух моторов у деки", "Низ кожуха у порожка (выступ под руку)", "Толкатель 2 (к платформе)", "Стенка у тележек левая", "Стенка у тележек правая"):
    K = trimesh.load(os.path.join(H, "stl_shema2", sp[nm])); b0, b1 = K.bounds[0] - 3.0, K.bounds[1] + 3.0
    print("%s: сетка замкнута %s, объём %.1f см3, габариты %.1f x %.1f x %.1f мм" % (nm, K.is_watertight, abs(K.volume) / 1000, *(K.bounds[1] - K.bounds[0]))); stroki = []
    for pn, pts in plat:
        q = pts[np.all((pts > b0) & (pts < b1), axis=1)]
        if not len(q): continue
        vn = K.contains(q); dist = trimesh.proximity.closest_point(K, q)[1]; gl = float(dist[vn].max()) if vn.any() else 0.0
        stroki.append((float(dist[~vn].min()) if (~vn).any() else 0.0, pn, int(vn.sum()), gl)); vsego_ploho += int(gl > 0.05)
    for prosv, pn, kol, gl in sorted(stroki)[:8]: print("    %-34s просвет %5.2f мм%s" % (pn, prosv, "" if gl <= 0.05 else "   ВРЕЗАНИЕ: точек внутри %d, глубина до %.2f мм" % (kol, gl)))
    ploh = [s_ for s_ in stroki if s_[3] > 0.05]
    for prosv, pn, kol, gl in ploh:
        if (prosv, pn, kol, gl) not in sorted(stroki)[:8]: print("    %-34s ВРЕЗАНИЕ: точек внутри %d, глубина до %.2f мм" % (pn, kol, gl))
    print("    деталей платформы рядом %d, врезаний %d" % (len(stroki), len(ploh)))
print("ИТОГ: врезаний %d" % vsego_ploho)
