# -*- coding: utf-8 -*-
# КАРТИНКА «НА ЧЁМ ДЕРЖИТСЯ ДОСКА: ЧТО КРЕПЧЕ» (15.12.2026, вопрос владельца: «можно на боковинах сразу сделать выступ… но болт, наверно, будет более
# надёжней?»): три разреза вдоль оси качания у левого конца доски 1. Первые два — чертёж по размерам, третий — из сеток stl_blok2/blok2.npz (сделано).
# Числа запаса — из blok2_8_prochnost.py. Выход: img/blok2_chto_krepche.png.   Запуск: python blok2_7_razrez.py
import os, json, numpy as np, manifold3d as m3
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
plt.rcParams["font.family"] = "Segoe UI"
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {str(n): mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(Z["imena"])}; z0 = P["Z_OS"]; XR, ZR = (-27.3, -18.8), (13.8, 21.9)
DOSKA, BOK, BOLT, KR = "#2f8a55", "#8790a0", "#4a4f57", "#d0312d"
def fig_(ax, petli, cv, sloi=None):
    """залить контуры; sloi — как легли слои печати: 'v' — поперёк кончика, 'g' — вдоль"""
    vs, cs = [], []
    for p in petli: p = np.asarray(p, float); vs += list(p) + [p[0]]; cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    pt = PathPatch(Path(vs, cs), facecolor=cv, edgecolor="#1c1c1c", lw=1.3); ax.add_patch(pt); lo, hi = np.min(vs, 0), np.max(vs, 0)
    if sloi: [ln.set_clip_path(pt) for q in np.arange(lo[0 if sloi == "v" else 1], hi[0 if sloi == "v" else 1], 0.2) for ln in (ax.plot([q, q], [lo[1], hi[1]], color="#000", lw=0.5, alpha=0.35) if sloi == "v" else ax.plot([lo[0], hi[0]], [q, q], color="#000", lw=0.5, alpha=0.35))]
def kub(x0, x1, a, b): return [(x0, a), (x1, a), (x1, b), (x0, b)]
def razrez(n): return [np.asarray(p) for p in M[n].transform([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]]).slice(-P["Y_OS"]).to_polygons()]
def treshina(ax, x0, zz0, x1, zz1): t = np.linspace(0, 1, 9); d = 0.13 * (-1.0) ** np.arange(9); d[[0, -1]] = 0; v = np.array([x1 - x0, zz1 - zz0]); v = v / np.hypot(*v); ax.plot(x0 + (x1 - x0) * t - v[1] * d, zz0 + (zz1 - zz0) * t + v[0] * d, color=KR, lw=3.2)
fig, ax = plt.subplots(1, 3, figsize=(19, 8.2), dpi=100); fig.suptitle("На чём держится доска: что крепче", fontsize=24, y=0.975)
a = ax[0]; fig_(a, [kub(-26, -24.5, 10, 15.75)], BOK); fig_(a, [kub(-26, -24.5, 19.75, 20.8)], BOK); fig_(a, [kub(-24.0, -15, 16.1, 16.9)], DOSKA); fig_(a, [kub(-24.0, -15, 18.6, 19.65)], DOSKA); fig_(a, [kub(-24.3, -15, 20.55, 21.15)], DOSKA)
fig_(a, [[(-25.3, z0 - 1.9), (-24.0, z0 - 1.9), (-24.0, z0 - 1.0), (-15, z0 - 1.0), (-15, z0 + 1.0), (-24.0, z0 + 1.0), (-24.0, z0 + 1.9), (-25.3, z0 + 1.9)]], BOLT); treshina(a, -22.9, 16.1, -22.7, 16.9); treshina(a, -22.7, 18.6, -22.9, 19.65)
b = ax[1]; fig_(b, [[(-26, 10), (-24.5, 10), (-24.5, z0 - 1.0), (-23.3, z0 - 1.0), (-23.3, z0 + 1.0), (-24.5, z0 + 1.0), (-24.5, 20.8), (-26, 20.8)]], BOK, "v")
fig_(b, [[(-24.3, 16.1), (-15, 16.1), (-15, 19.65), (-24.3, 19.65), (-24.3, z0 + 1.15), (-23.1, z0 + 1.15), (-23.1, z0 - 1.15), (-24.3, z0 - 1.15)]], DOSKA); fig_(b, [kub(-24.3, -15, 20.55, 21.15)], DOSKA); treshina(b, -24.45, z0 - 1.0, -24.45, z0 + 1.0)
c = ax[2]
for q in razrez("bokovina_L"): fig_(c, [q], BOK)
for q in razrez("doska1"): fig_(c, [q], DOSKA, "g")
for q, zag, itog, cv in ((a, "Болт М2", "сам болт крепкий, но рвётся\nтонкий пластик вокруг резьбы\nзапас 1,3 раза", "#9a6a00"), (b, "Выступ на боковине", "в доску влезает только Ø2,\nа напечатанный стоя он\nломается по слоям — не выдержит", KR), (c, "Выступ на доске, дырка в боковине", "толстый, Ø3,3, слои идут вдоль\nзапас 6,5 раза\nтак и сделал", "#1d7a43")):
    q.axvline(-26.0, color=KR, ls="--", lw=1.5); q.set_xlim(*XR); q.set_ylim(*ZR); q.set_aspect("equal"); q.axis("off"); q.set_title(zag, fontsize=20, pad=10); q.text(sum(XR) / 2, ZR[0] - 0.35, itog, ha="center", va="top", fontsize=17, color=cv, linespacing=1.35)
a.text(-26.15, 16.5, "грань грифа", rotation=90, color=KR, fontsize=14, ha="right", va="center"); a.text(-20.6, z0, "болт", color="white", fontsize=15, ha="center", va="center"); b.text(-21.0, z0, "доска", color="white", fontsize=15, ha="center", va="center"); c.text(-21.0, z0, "доска", color="white", fontsize=15, ha="center", va="center", bbox=dict(facecolor=DOSKA, edgecolor="none", pad=2))
fig.text(0.5, 0.018, "Запас — при сильном нажатии одним пальцем (3 кг) у самого края хода тележки. Это расчёт, на железе не проверено.", ha="center", fontsize=14, color="#555")
fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.25, wspace=0.03); fig.savefig(os.path.join(H, "img", "blok2_chto_krepche.png")); print("img/blok2_chto_krepche.png")
