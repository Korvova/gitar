# -*- coding: utf-8 -*-
# ЧТО КРЕПЧЕ: БОЛТ, ВЫСТУП НА БОКОВИНЕ ИЛИ КОНЧИК БАЛКИ ДОСКИ (15.12.2026). Владелец: «можно на боковинах сразу сделать выступ и просто боковину приставлять,
# но болт, наверно, будет более надёжней?» Здесь: 1) сколько места в торце доски под гнездо для выступа боковины; 2) прочность четырёх вариантов по
# формулам изгиба; 3) щёчка вокруг дырки — расчёт на сетке (плоская задача, свой короткий МКЭ). Сетки — из stl_blok2/blok2.npz.
# Допущения: PLA вдоль слоёв держит ~50 МПа, поперёк слоёв ~25 МПа (справочный порядок величин, своих испытаний нет); «сильное нажатие» — 30 Н одним пальцем
# у самого края хода тележки (для щелчка хватает 1,3…4 Н). Запуск: python blok2_8_prochnost.py
import os, json, math, numpy as np, manifold3d as m3
from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve; from shapely.geometry import Polygon; from shapely import contains_xy
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]; P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}; Y0, Z0 = P["Y_OS"], P["Z_OS"]
print("1. МЕСТО ПОД ГНЕЗДО в торце доски (слой x 23,0…24,3), мм от оси качания до ближайшего соседа:")
for u, ya, r in (("1", 0.0, -1), ("2", 14.0, 1)):
    yo = ya + (Y0 if r < 0 else -Y0)
    for s, gde in ((-1, "слева"), (1, "справа")):
        x0, x1 = sorted((s * 23.0, s * 24.3)); sl = m3.Manifold.cube([x1 - x0, 20.0, 20.0]).translate([x0, yo - 10.0, Z0 - 10.0]); os_ = m3.Manifold.cylinder(x1 - x0, 0.02, 0.02, 12).rotate([0, 90, 0]).translate([x0, yo, Z0])
        d = {"своя тележка у края хода": M["telezhka" + u].translate([s * 21.1, 0, 0])}; d.update({n: M[n] for n in IM if n.startswith(("lenta" + u, "rolik" + u, "stolbik_zad" + u, "shtyk", "val_B", "venec", "zvezd"))})
        q = sorted((round((m ^ sl).min_gap(os_, 8.0) + 0.02, 2), n) for n, m in d.items() if (m ^ sl).volume() > 1e-6); print("   доска %s %-6s: %s" % (u, gde, "; ".join("%s %.2f" % (n, g) for g, n in q[:4])))
        if u == "1" and s < 0: best, vt = q[0][0], q[1][0]
print("   на выступ остаётся: от %.2f отнять зазор 0,2, стенку гнезда 0,8 и люфт 0,15 → Ø%.1f; если сузить зуб тележки (тогда ближайший — %.2f) → Ø%.1f" % (best, 2 * (best - 1.15), vt, 2 * (vt - 1.15)))
F, e = 30.0, 0.85; V = F * (24.9 + 21.1) / 49.8; G = F * (0.3 - Y0) / P["PLECHO"] * (24.9 + 5.35) / 49.8; R = math.hypot(V, G)
print("2. ПРОЧНОСТЬ. Сильное нажатие %.0f Н у края хода: на ближний конец доски приходится %.0f Н вниз и %.0f Н вперёд (упёршаяся кнопка), вместе %.0f Н; плечо до корня выступа %.2f мм" % (F, V, G, R, e))
for nm, d, sig in (("выступ на боковине Ø%.1f (сколько влезает, если сузить зуб), печать стоя — поперёк слоёв" % (2 * (vt - 1.15)), 2 * (vt - 1.15), 25.0), ("выступ на боковине Ø3,3 — как нарисован, но гнездо под него не помещается", 3.3, 25.0), ("кончик балки доски Ø3,3, печать лёжа — вдоль слоёв", 2 * P["R_KON"], 50.0)):
    s_ = R * e / (math.pi * d ** 3 / 32); print("   %-92s %3.0f МПа из ~%.0f → запас ×%.1f" % (nm, s_, sig, sig / s_))
L, d, st = 6.0, 2.0, 0.65; pm = R / L * (1 + 6 * (0.9 + L / 2) / L) / d; s_ = pm * d / (2 * st); print("   %-92s %3.0f МПа из ~%.0f → запас ×%.1f" % ("болт М2 × 6: сам болт стальной, рвётся пластик вокруг резьбы (стенка 0,5…0,8, поперёк слоёв)", s_, 25.0, 25.0 / s_))
print("3. ЩЁЧКА ВОКРУГ ДЫРКИ (боковина печатается плашмя, нагрузка в плоскости слоёв):")
h, E, nu, T = 0.1, 2700.0, 0.36, 1.5; pol = [Polygon(np.asarray(q)) for q in M["bokovina_L"].transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).slice(-25.0).to_polygons()]; pol.sort(key=lambda q: -q.area); tel = pol[0]
for q in pol[1:]: tel = tel.difference(q)
b = tel.bounds; ny, nz = int(round((b[2] - b[0]) / h)), int(round((b[3] - b[1]) / h)); yy, zz = b[0] + (np.arange(ny) + 0.5) * h, b[1] + (np.arange(nz) + 0.5) * h; GY, GZ = np.meshgrid(yy, zz, indexing="ij"); V_ = contains_xy(tel, GY, GZ)
uz = lambda i, j: i * (nz + 1) + j; I, J = np.nonzero(V_); el = np.stack([uz(I, J), uz(I + 1, J), uz(I + 1, J + 1), uz(I, J + 1)], 1); C = E / (1 - nu * nu) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]); g = 1 / math.sqrt(3)
def Bm(a, c): dN = np.array([[-(1 - c), (1 - c), (1 + c), -(1 + c)], [-(1 - a), -(1 + a), (1 + a), (1 - a)]]) / 4 * 2 / h; B = np.zeros((3, 8)); B[0, 0::2] = dN[0]; B[1, 1::2] = dN[1]; B[2, 0::2] = dN[1]; B[2, 1::2] = dN[0]; return B
Ke = sum(Bm(a, c).T @ C @ Bm(a, c) for a in (-g, g) for c in (-g, g)) * T * h * h / 4; dof = np.stack([2 * el, 2 * el + 1], 2).reshape(len(el), 8); n = 2 * (ny + 1) * (nz + 1)
K = coo_matrix((np.tile(Ke.ravel(), len(el)), (np.repeat(dof, 8, 1).ravel(), np.tile(dof, (1, 8)).ravel())), shape=(n, n)).tocsr(); NY, NZ = b[0] + np.repeat(np.arange(ny + 1), nz + 1) * h, b[1] + np.tile(np.arange(nz + 1), ny + 1) * h; est = np.zeros(n // 2, bool); est[el.ravel()] = True
zak = np.zeros(n, bool); niz = est & (NZ < b[1] + 1e-6); zak[1::2] |= niz
for y, z in ((-5.8, 6.5), (8.75, 4.0)): k = est & (np.hypot(NY - y, NZ - z) < 1.7); zak[0::2] |= k; zak[1::2] |= k                  # винты боковины
rr = np.hypot(NY - Y0, NZ - Z0); uk = (np.array([G, -V]) / R); cs = ((NY - Y0) * uk[0] + (NZ - Z0) * uk[1]) / np.maximum(rr, 1e-9); kr = est & (rr < P["D_SCH"] / 2 + 0.12) & (rr > P["D_SCH"] / 2 - 0.1) & (cs > 0.5)
f = np.zeros(n); f[0::2][kr] = ((NY - Y0) / rr * cs)[kr]; f[1::2][kr] = ((NZ - Z0) / rr * cs)[kr]; f *= R / abs(f[0::2].sum() * uk[0] + f[1::2].sum() * uk[1]); sv = ~zak & np.repeat(est, 2); U = np.zeros(n); U[sv] = spsolve(K[sv][:, sv].tocsc(), f[sv])
S = (C @ Bm(0, 0) @ U[dof].T).T; vm = np.sqrt(S[:, 0] ** 2 - S[:, 0] * S[:, 1] + S[:, 1] ** 2 + 3 * S[:, 2] ** 2); A = np.zeros((ny, nz)); A[I, J] = vm; W = V_.astype(float); c = np.ones((3, 3))
from scipy.ndimage import convolve; sr = np.where(V_, convolve(A, c) / np.maximum(convolve(W, c), 1), 0); i, j = np.unravel_index(sr.argmax(), sr.shape); du = np.hypot(U[0::2], U[1::2]); print("   клеток %d; наибольшее напряжение %.0f МПа из ~50 (у y %.1f, z %.1f) → запас ×%.1f; край дырки уходит на %.3f мм" % (len(el), sr.max(), yy[i], zz[j], 50.0 / sr.max(), du[kr].max()))
print("4. ПАЛКА И СТЕНКА КНОПКИ (обе печатаются стоя, изгиб рвёт их поперёк слоёв): палец %.0f Н посередине тележки, кнопка нажата до упора" % F)
Fk = F * (0.3 - Y0) / P["PLECHO"]; f1, f2 = P["X_ST1"] - P["X_ST0"], 2 * P["REB_X"] * P["REB_Y"]; c_ = (f1 * 0.5 + f2 * (1 + P["REB_Y"] / 2)) / (f1 + f2)                                  # стенка 1 мм с ребром: центр и момент инерции тавра
Wt = (f1 / 12 + f1 * (c_ - 0.5) ** 2 + 2 * P["REB_X"] * P["REB_Y"] ** 3 / 12 + f2 * (1 + P["REB_Y"] / 2 - c_) ** 2) / c_; sh = P["PAL_X1"] - P["PAL_X0"]; tk = -3.1 - P["PAL_Y"]; W = lambda b_, h_: b_ * h_ * h_ / 6
for nm, mom, w in (("палка у корня, как было: 6,3 × 1,9 мм", F * (0.3 - Y0), W(6.3, 1.9)), ("палка у корня: %.1f × %.2f мм с косынкой" % (sh, tk), F * (0.3 - Y0), W(sh, tk)), ("палка над кнопкой, где косынка кончилась: %.1f × 1,9 мм" % sh, Fk * (P["PAL_Z0"] - P["Z_KN"]), W(sh, 1.9)),
                   ("стенка кнопки 1 мм без рёбер", Fk * (P["Z_KN"] - P["Z_POLKA"]), W(P["X_ST1"] - P["X_ST0"], 1.0)), ("стенка кнопки с ребром сзади", Fk * (P["Z_KN"] - P["Z_POLKA"]), Wt)):
    print("   %-62s %3.0f МПа из ~25 → запас ×%.1f" % (nm, mom / w, 25.0 / (mom / w)))
print("5. ВАЛ МОТОРА Б: лента тянет его конец вбок, 10 Н (лента натянута сильно), от платформы %.0f мм" % 23); m_ = 10.0 * 23.0
for nm, w, sig in (("было: заодно с платформой, печать стоя — поперёк слоёв", math.pi * 5.4 ** 3 / 32, 25.0), ("стало: отдельный вал, печать лёжа — вдоль слоёв", 13.6, 50.0)): print("   %-62s %3.0f МПа из ~%.0f → запас ×%.1f" % (nm, m_ / w, sig, sig / (m_ / w)))
