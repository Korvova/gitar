# -*- coding: utf-8 -*-
# ГРАНЁНЫЕ НАКЛАДКИ, шаг 1 (10.12.2026): найти на лепной деке плоские грани.
# Владелец посмотрел гладкий вариант и поправил: нужно «как у Ламборгини» — плоские грани с острыми прямыми рёбрами,
# на углах грани-фаски. Лепная дека так и устроена (плоские панели, только рёбра скруглены), поэтому её грани можно снять:
# жадный подбор плоскостей — раз за разом ищется плоскость, на которую ложится наибольшая площадь сетки (с допуском по
# расстоянию и по направлению нормали), найденный связный кусок вычёркивается, и так пока куски не станут мелкими.
# Вход: deka_polnaya.npz. Выход: granyonye_ploskosti.npz (плоскости и метки граней сетки), img/gr_ploskosti_*.png.
# Запуск: python granyonye_1_ploskosti.py
import os, time, numpy as np, trimesh
from scipy import sparse
from scipy.sparse.csgraph import connected_components
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); t00 = time.time()
DOP = 1.0                      # грань сетки ложится на плоскость, если её центр не дальше DOP мм…
COS = np.cos(np.radians(12.0))  # …и нормаль отклоняется не больше чем на 12°
S_MIN, S_STOP = 150.0, 300.0   # куски мельче S_MIN мм² не берутся; подбор кончается, когда лучшая плоскость держит меньше S_STOP мм²
dd = np.load(os.path.join(H, "deka_polnaya.npz")); m = trimesh.Trimesh(dd["v"], dd["f"], process=False)
fn, fc, fa = m.face_normals, m.triangles_center, m.area_faces
v_tonnele = (np.abs(fc[:, 0]) < 26.75) & (fc[:, 2] > -4.2) & (fc[:, 2] < 13.2) & (fc[:, 1] < 808.5) & (fc[:, 1] > 470.5)       # стенки тоннеля под гриф — не наружная форма
pol = (fc[:, 0] < 0.5) & ~v_tonnele; idx = np.nonzero(pol)[0]; n_f = len(idx); kuda = -np.ones(len(fn), int); kuda[idx] = np.arange(n_f)
N, C, A = fn[idx], fc[idx], fa[idx]; adj = m.face_adjacency; a = kuda[adj]; a = a[(a >= 0).all(1)]
G = sparse.coo_matrix((np.ones(len(a)), (a[:, 0], a[:, 1])), shape=(n_f, n_f)).tocsr(); G = G + G.T
ost = np.ones(n_f, bool); metka = -np.ones(n_f, int); PL = []; rng = np.random.default_rng(7); vyb = rng.choice(n_f, size=min(n_f, 40000), replace=False); kf = A.sum() / A[vyb].sum()
while len(PL) < 120:
    k = np.nonzero(ost)[0]
    if len(k) < 50: break
    cand = rng.choice(k, size=min(250, len(k)), replace=False, p=A[k] / A[k].sum()); best = (0.0, None); v2 = vyb[ost[vyb]]; Nv, Cv, Av = N[v2], C[v2], A[v2]     # оценка — по выборке граней, для скорости
    for i in cand:
        n = N[i]; s = Av[(np.abs(Cv @ n - n @ C[i]) < DOP) & (Nv @ n > COS)].sum() * kf
        if s > best[0]: best = (s, i)
    if best[0] < S_STOP: break
    n = N[best[1]]; d = n @ C[best[1]]
    for _ in range(3):                                                          # уточнить плоскость по своим граням (главные оси, вес — площадь)
        inl = ost & (np.abs(C @ n - d) < DOP) & (N @ n > COS); w = A[inl]; c0 = (C[inl] * w[:, None]).sum(0) / w.sum(); X = (C[inl] - c0) * np.sqrt(w)[:, None]
        ev, evec = np.linalg.eigh(X.T @ X); n2 = evec[:, 0]; n = n2 if n2 @ (N[inl] * w[:, None]).sum(0) > 0 else -n2; d = n @ c0
    inl = ost & (np.abs(C @ n - d) < DOP) & (N @ n > COS); ki = np.nonzero(inl)[0]; nc, lab = connected_components(G[ki][:, ki], directed=False); vzyato = 0
    for c in range(nc):
        kk = ki[lab == c]; s = A[kk].sum()
        if s >= S_MIN:
            metka[kk] = len(PL); c0 = (C[kk] * A[kk][:, None]).sum(0) / s; PL.append(dict(n=n, d=float(d), s=float(s), c=c0, lo=C[kk].min(0), hi=C[kk].max(0), otkl=float(np.sqrt((A[kk] * (C[kk] @ n - d) ** 2).sum() / s)))); vzyato += 1
    ost[ki] = False                                                             # мелкие обрывки тоже вычёркиваются — иначе подбор зациклится на них
print("плоскостей найдено %d, на них %.0f %% площади половины деки (%.0f из %.0f мм²); %.0f с" % (len(PL), 100 * A[metka >= 0].sum() / A.sum(), A[metka >= 0].sum(), A.sum(), time.time() - t00))
print("  №   площадь   нормаль (x, y, z)         центр (x, y, z)            x от…до        y от…до        z от…до     разброс")
for i, p in enumerate(PL):
    if p["s"] > 250: print("%3d %8.0f   (%+.3f, %+.3f, %+.3f)   (%7.1f, %6.1f, %6.1f)   %6.1f…%6.1f  %6.1f…%6.1f  %6.1f…%6.1f   %.2f" % (i, p["s"], *p["n"], *p["c"], p["lo"][0], p["hi"][0], p["lo"][1], p["hi"][1], p["lo"][2], p["hi"][2], p["otkl"]))
np.savez_compressed(os.path.join(H, "granyonye_ploskosti.npz"), n=np.array([p["n"] for p in PL]), d=np.array([p["d"] for p in PL]), s=np.array([p["s"] for p in PL]), c=np.array([p["c"] for p in PL]), lo=np.array([p["lo"] for p in PL]), hi=np.array([p["hi"] for p in PL]), metka=metka, idx=idx)
# ---- картинки: грани сетки цветом по номеру плоскости
cm = plt.get_cmap("tab20"); col = np.array([cm(i % 20) for i in range(len(PL))] + [(0.15, 0.15, 0.15, 1.0)]); T3 = m.triangles[idx]


def vid(ax, mask, o1, o2, ttl, inv_x=False, inv_y=False):
    ax.add_collection(PolyCollection(T3[mask][:, :, [o1, o2]], facecolors=col[metka[mask]], edgecolors="none"))
    for i, p in enumerate(PL):
        if p["s"] > 180 and mask[metka == i].any(): ax.text(p["c"][o1], p["c"][o2], str(i), fontsize=8, ha="center", va="center", color="k", bbox=dict(boxstyle="round,pad=0.1", fc="w", ec="none", alpha=0.7))
    ax.autoscale(); ax.set_aspect("equal"); ax.set_title(ttl)
    if inv_x: ax.invert_xaxis()
    if inv_y: ax.invert_yaxis()


fig, ax = plt.subplots(1, 2, figsize=(26, 19)); vid(ax[0], N[:, 2] > 0.25, 0, 1, "верх (вид сверху): номера плоскостей", inv_y=True); vid(ax[1], N[:, 2] < -0.25, 0, 1, "низ (вид снизу, зеркально)", inv_x=True, inv_y=True)
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gr_ploskosti_verh_niz.png"), dpi=60); plt.close()
fig, ax = plt.subplots(2, 1, figsize=(26, 11)); bok = np.abs(N[:, 2]) <= 0.6
vid(ax[0], bok & (N[:, 0] < -0.3), 1, 2, "бок (вид со стороны кнопок): y → вправо, z ↑"); vid(ax[1], bok & (N[:, 1] > 0.3), 0, 2, "хвост (вид сзади): x →, z ↑")
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gr_ploskosti_bok.png"), dpi=60); plt.close()
print("готово: granyonye_ploskosti.npz, %.0f с" % (time.time() - t00))
