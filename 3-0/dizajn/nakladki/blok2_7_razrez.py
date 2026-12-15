# -*- coding: utf-8 -*-
# РАЗРЕЗ ПО БОЛТУ ДОСКИ (15.12.2026): головка болта сидит внутри щёчки боковины и служит втулкой; снаружи ничего не торчит. Из сеток stl_blok2/blok2.npz.
# Выход: img/blok2_razrez_bolta.png.   Запуск: python blok2_7_razrez.py
import os, json, numpy as np, manifold3d as m3
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
plt.rcParams["font.family"] = "Segoe UI"
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
IM = [str(x) for x in Z["imena"]]; M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
CV = {"doska1": "#2f8a55", "bokovina_L": "#8790a0", "bolt1L": "#4a4f57", "telezhka1": "#b09468", "stolbik_zad1": "#d9a25f", "vinty_bok_L": "#4a4f57", "osnovanie": "#b9bcc2", "lenta1": "#e0762f"}
def ris(ax, m, cv, os_, c):
    if os_ == "x": m = m.transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]])
    if os_ == "y": m = m.transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]])
    vs, cs = [], []
    for p in m.slice(c).to_polygons(): p = np.asarray(p); vs += list(p) + [p[0]]; cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    if vs: ax.add_patch(PathPatch(Path(vs, cs), facecolor=cv, edgecolor="#1c1c1c", lw=1.0))
def podpis(ax, t, kuda, otkuda, **kw): ax.annotate(t, xy=kuda, xytext=otkuda, ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color="#222", lw=1.3), **kw)
fig, ax = plt.subplots(1, 2, figsize=(17, 7.6), dpi=100, gridspec_kw=dict(width_ratios=[1.45, 1]))
a = ax[0]; y0, z0 = P["Y_OS"], P["Z_OS"]                                                                      # вид спереди: разрез вертикальной плоскостью по оси болта
for n in ("osnovanie", "stolbik_zad1", "doska1", "telezhka1", "bokovina_L", "bolt1L"): ris(a, M[n], CV[n], "y", -y0)
a.axvline(-26.0, color="#c0392b", ls="--", lw=1.6); a.text(-26.12, 12.4, "грань грифа (52 мм)", rotation=90, color="#c0392b", fontsize=13, va="center", ha="right")
a.set_xlim(-29.3, -14.6); a.set_ylim(11.4, 23.2); a.set_title("Разрез вдоль болта (левый конец доски 1)", fontsize=15)
podpis(a, "головка болта внутри щёчки:\nкрутится в дырке Ø4, наружу не выходит", (-24.55, 18.9), (-22.6, 22.6), fontsize=14); podpis(a, "щёчка\nбоковины", (-25.6, 15.2), (-27.9, 14.6), fontsize=14); podpis(a, "доска: в торец балки\nвкручен болт М2 × 6", (-19.2, 18.0), (-17.2, 22.6), fontsize=14); podpis(a, "столбик ролика", (-19.0, 15.2), (-17.3, 13.1), fontsize=14)
b = ax[1]
for n in ("stolbik_zad1", "bokovina_L", "lenta1", "bolt1L"): ris(b, M[n], CV[n], "x", -24.8)
b.set_xlim(-9.2, 5.2); b.set_ylim(11.4, 23.2); b.set_title("Разрез поперёк: щёчка и головка в ней", fontsize=15); podpis(b, "головка Ø3,8\nв дырке Ø4,0", (y0 + 0.6, z0 + 0.5), (0.6, 22.0), fontsize=14); podpis(b, "конец ленты", (1.7, 14.3), (3.9, 12.6), fontsize=14)
for q in ax: q.set_aspect("equal"); q.axis("off")
fig.tight_layout(); fig.savefig(os.path.join(H, "img", "blok2_razrez_bolta.png")); print("img/blok2_razrez_bolta.png")
