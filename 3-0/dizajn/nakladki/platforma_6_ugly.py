# -*- coding: utf-8 -*-
# Платформа под корпус (11.12.2026): у стенок-кронштейнов моторов срезаются верхние углы и наружная верхняя кромка, чтобы кронштейны уходили под
# гранёные кожухи (cad_14_shema2.py, размеры KOZH_* в cad_shema2_param.py). Моторы Ø22 остаются целиком на несрезанной части стенки.
# Вход: stl_platforma/blok_lenta_x2.npz (platforma_5_pol1.py) — НЕ меняется. Выход: stl_platforma/blok_lenta_x2_korpus.npz — его берут сцена и картинки.
# Запуск: python platforma_6_ugly.py
import os, sys, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S
Z = dict(np.load(os.path.join(H, "stl_platforma", "blok_lenta_x2.npz"), allow_pickle=False)); IM = [str(x) for x in Z["imena"]]
d = S.KOZH_T * 2 ** 0.5; cb = (S.KOZH_X + S.KOZH_Z - S.KOZH_FAS) - d - S.KOZH_ZAZ                  # боковые скосы: остаётся |x| + z <= cb
ct = S.KOZH_FT + d + S.KOZH_ZAZ                                                                    # скос наружного торца: остаётся (расстояние от торца кожуха) + (KOZH_Z - z) >= ct
mx, mz, mr = S.MOT_PL; assert mx + mz + mr * 2 ** 0.5 < cb, "срез угла задел бы мотор"
for i, nm in enumerate(IM):
    if not nm.startswith("dno_i_kronshtejn"): continue
    m = trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=True); v0 = abs(m.volume); zerk = nm.endswith("_zerk")
    pl = [([-1.0, 0, -1.0], [cb / 2, 0, cb / 2]), ([1.0, 0, -1.0], [-cb / 2, 0, cb / 2])]
    pl.append(([0, -1.0, -1.0], [0, S.Y_K_NPZ[1] - ct, S.KOZH_Z]) if zerk else ([0, 1.0, -1.0], [0, S.Y_K_NPZ[0] + ct, S.KOZH_Z]))
    for n, o in pl: m = trimesh.intersections.slice_mesh_plane(m, plane_normal=n, plane_origin=o, cap=True)
    Z["v%d" % i] = np.asarray(m.vertices, float); Z["f%d" % i] = np.asarray(m.faces, int)
    print("%s: срезано %.1f мм3; замкнута: %s; наибольшее |x| + z = %.2f (скос кожуха изнутри %.2f); верх стенки z = %.2f" % (nm, v0 - abs(m.volume), m.is_watertight, (np.abs(m.vertices[:, 0]) + m.vertices[:, 2]).max(), cb + S.KOZH_ZAZ, m.vertices[:, 2].max()))
np.savez_compressed(os.path.join(H, "stl_platforma", "blok_lenta_x2_korpus.npz"), **Z); print("готово: stl_platforma/blok_lenta_x2_korpus.npz")
