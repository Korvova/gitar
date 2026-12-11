# -*- coding: utf-8 -*-
# Платформа под корпус (11.12.2026): доработки условной платформы, без которых на неё не встают кожухи моторов (cad_14_shema2.py, размеры KOZH_*
# в cad_shema2_param.py):
#   - у салазок-кронштейнов моторов срезаются верхние углы — под скосы гранёного кожуха (моторы Ø22 остаются целиком на несрезанной стенке);
#   - в широком полу под моторами — отверстия под винты M3 кожухов (пол зажат между бобышками кожуха и плечами его низа) и вырез под провода у деки.
# Вход: stl_platforma/<PLAT_ISH> (platforma_8_flazhki.py) — НЕ меняется. Выход: stl_platforma/<PLAT_FAJL> — его берут сцена, картинки и проверки.
# Запуск: python platforma_6_ugly.py
import os, sys, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S
Z = dict(np.load(os.path.join(H, "stl_platforma", S.PLAT_ISH), allow_pickle=False)); IM = [str(x) for x in Z["imena"]]
d = S.KOZH_T * 2 ** 0.5; cb = (S.KOZH_X + S.KOZH_Z - S.KOZH_FAS) - d - S.KOZH_ZAZ                  # боковые скосы: остаётся |x| + z <= cb
ct = S.KOZH_FT + d + S.KOZH_ZAZ                                                                    # скос наружного торца: остаётся (расстояние от торца кожуха) + (KOZH_Z - z) >= ct
mx, mz, mr = S.MOT_PL; assert mx + mz + mr * 2 ** 0.5 < cb, "срез угла задел бы мотор"
zer = S.PLAT_KOR_NPZ[0] + S.PLAT_KOR_NPZ[1]; _, xv, by, _ = S.KOZH_BOB; ys = list(by) + [zer - y_ for y_ in by]; yd = sorted(zer - y_ for y_ in by)
w = (yd[1] - yd[0]) - S.KOZH_VINT[1] - 1.6; yc = 0.5 * (yd[0] + yd[1])                             # вырез под провода — над пазом широкого конца толкателя (paz_provodov в cad_14)
for i, nm in enumerate(IM):
    zerk = nm.endswith("_zerk")
    if nm.startswith(("salazki", "dno_i_kronshtejn")):
        m = trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=True); v0 = abs(m.volume)
        pl = [([-1.0, 0, -1.0], [cb / 2, 0, cb / 2]), ([1.0, 0, -1.0], [-cb / 2, 0, cb / 2])]
        pl.append(([0, -1.0, -1.0], [0, S.Y_K_NPZ[1] - ct, S.KOZH_Z]) if zerk else ([0, 1.0, -1.0], [0, S.Y_K_NPZ[0] + ct, S.KOZH_Z]))
        for n, o in pl: m = trimesh.intersections.slice_mesh_plane(m, plane_normal=n, plane_origin=o, cap=True)
        print("%s: срезано %.1f мм3; замкнута: %s; наибольшее |x| + z = %.2f (скос кожуха изнутри %.2f); верх z = %.2f" % (nm, v0 - abs(m.volume), m.is_watertight, (np.abs(m.vertices[:, 0]) + m.vertices[:, 2]).max(), cb + S.KOZH_ZAZ, m.vertices[:, 2].max()))
    elif nm == "dno":
        m = trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=True); v0 = abs(m.volume); rez = []
        for y_ in ys:
            for zx in (-1, 1): c = trimesh.creation.cylinder(radius=S.KOZH_VINT[0] / 2, height=S.PLAT_POL + 2.0, sections=48); c.apply_translation([zx * xv, y_, S.PLAT_POL / 2]); rez.append(c)
        b = trimesh.creation.box(extents=[S.KOZH_X - S.GW / 2, w, S.PLAT_POL + 2.0]); b.apply_translation([-(S.GW / 2 + (S.KOZH_X - S.GW / 2) / 2), yc, S.PLAT_POL / 2]); rez.append(b)
        m = trimesh.boolean.difference([m] + rez, engine="manifold")
        print("%s: %d отверстий Ø%.1f под винты кожухов (|x| = %.1f; y = %s) и вырез под провода %.1f мм у деки (y %.1f…%.1f, сторона кнопок); убрано %.1f мм3; замкнута: %s"
              % (nm, len(rez) - 1, S.KOZH_VINT[0], xv, ", ".join("%.1f" % y_ for y_ in sorted(ys)), w, yc - w / 2, yc + w / 2, v0 - abs(m.volume), m.is_watertight))
    else: continue
    Z["v%d" % i] = np.asarray(m.vertices, float); Z["f%d" % i] = np.asarray(m.faces, int)
np.savez_compressed(os.path.join(H, "stl_platforma", S.PLAT_FAJL), **Z); print("готово: stl_platforma/" + S.PLAT_FAJL)
