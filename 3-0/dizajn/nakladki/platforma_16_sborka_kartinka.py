# -*- coding: utf-8 -*-
# КАРТИНКА К ПРОВЕРКЕ СБОРКИ (platforma_13_sborka.py): блок, срезанный на высоте болтов досок (z = 10,6), вид сверху. Красным — стержень отвёртки
# Ø3,2 от головки каждого болта: сколько места до первой детали на пути. Рядом — щель между тележками, куда вставляется планка.
# Вход: stl_platforma/blok_klavishi_x2.npz. Выход: img/sborka_otvertka.png.   Запуск: python platforma_16_sborka_kartinka.py
import os, sys, numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; import platforma_13_sborka as SB
Z = np.load(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]
T = {n: trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=False) for i, n in enumerate(IM)}
CV = [("motor", "#8a8f98"), ("perehodnik", "#a9a08a"), ("shtyk", "#b9a56b"), ("platforma", "#b9a56b"), ("salazki", "#9c93b8"), ("derzhatel", "#d9b44a"), ("bokovina", "#7f8a96"), ("stolbik", "#aab4bf"), ("rolik", "#cfd6dd"),
      ("zvezdochka", "#c8a24a"), ("lenta", "#d98a4a"), ("klavisha", "#2f8a57"), ("vtulka", "#e8d9a0"), ("bolt_doski", "#30343a"), ("knopka", "#3a5fa8"), ("shtok", "#3a5fa8"), ("zhgut", "#b85a50"), ("vint", "#555b63"), ("telezhka", "#b79d78"), ("planka", "#e3dcc8")]
def cvet(n): return next((c for p, c in CV if n.startswith(p)), "#999999")
def srez(ax, z, imena, yx=True):
    for n in imena:
        s = T[n].section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        vs, cs = [], []
        for e in s.discrete:
            p = e[:, [1, 0]] if yx else e[:, :2]; vs += list(p); cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(np.array(vs), cs), facecolor=cvet(n), edgecolor="#22262b", lw=0.4, alpha=0.95))
fig = plt.figure(figsize=(17, 8.2), dpi=120); ax = fig.add_axes([0.035, 0.07, 0.60, 0.84]); ZB = 10.6
srez(ax, ZB, [n for n in IM if not n.startswith(("dno", "provod"))])
for u, zn in (("1", 1), ("2", -1), ("2_zerk", 1), ("1_zerk", -1)):
    lo, hi = SB.G["bolt_doski" + u]; xc = (lo[0] + hi[0]) / 2; y0 = hi[1] if zn > 0 else lo[1]; o = SB.otvertka("bolt_doski" + u, (0, zn, 0)); d = min(o.values()) if o else 70.0; kto = min(o, key=o.get) if o else ""
    ax.add_patch(Rectangle((y0 if zn > 0 else y0 - d, xc - 1.6), d, 3.2, facecolor="#e03a2f", edgecolor="#8a1c15", lw=0.8, alpha=0.85, zorder=5))
    ax.annotate("болт доски %s:\nотвёртке %.0f мм,\nдальше — %s" % ({"1": "1", "2": "2", "2_zerk": "3", "1_zerk": "4"}[u], d, {"derzhatel_para": "держатель кнопок", "shtyk_platforma_A": "мотор", "platforma_B_zerk": "мотор"}.get(kto, kto)),
                xy=(y0 + zn * d / 2, xc), xytext=(y0 + zn * d / 2 + (-14 if u in ("1", "2_zerk") else 2), xc + (17 if xc > 0 else -17) * (1.0 if u in ("2", "1_zerk") else 1.0)), fontsize=9.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", color="#8a1c15", lw=0.9), bbox=dict(boxstyle="round,pad=0.3", fc="#fff4f2", ec="#e03a2f", lw=0.9), zorder=6)
ax.set_xlim(-52, 94); ax.set_ylim(-35.5, 35.5); ax.set_aspect("equal"); ax.set_xlabel("вдоль грифа, мм  (слева — к порожку, справа — к деке)"); ax.set_ylabel("поперёк грифа, мм"); ax.grid(alpha=0.2)
ax.set_title("Блок срезан на высоте болтов досок (z = 10,6 мм), вид сверху. Красное — стержень отвёртки Ø3,2 от головки болта", fontsize=11)
for y, t_ in ((0, "доска 1"), (14, "доска 2"), (28, "доска 3"), (42, "доска 4")): ax.text(y, 33.3, t_, ha="center", va="center", fontsize=9, color="#1f5c3a")
ax.text(-29, 0, "моторы\n1 и 2", ha="center", va="center", fontsize=9, color="#222"); ax.text(71, 0, "моторы\n3 и 4", ha="center", va="center", fontsize=9, color="#222")
ax2 = fig.add_axes([0.675, 0.07, 0.31, 0.84]); ZP = 20.9                                         # планки: срез на высоте планки, крупно
srez(ax2, ZP, [n for n in IM if n.startswith(("telezhka", "planka", "klavisha", "vint_telezhki", "lenta_flazhok")) and n.endswith(("1", "2"))], yx=True)
ax2.set_xlim(-8, 22); ax2.set_ylim(-13, 13); ax2.set_aspect("equal"); ax2.grid(alpha=0.2); ax2.set_xlabel("вдоль грифа, мм"); ax2.set_title("Срез на высоте планки (z = 20,9): тележки 1 и 2 напротив", fontsize=11)
l1, h1 = SB.G["planka1"]; l2, h2 = SB.G["planka2"]; t1 = SB.G["telezhka1"][1][1]; t2 = SB.G["telezhka2"][0][1]
ax2.annotate("планка 5,7 × 3,6 × 1,2 мм\nвдвигается в карман отсюда →\nмежду тележками %.1f мм,\nмежду планками %.1f мм" % (t2 - t1, l2[1] - h1[1]), xy=((h1[1] + l2[1]) / 2, 0.0), xytext=(7.0, -9.2), fontsize=9.5, ha="center",
             arrowprops=dict(arrowstyle="->", color="#8a1c15", lw=1.1), bbox=dict(boxstyle="round,pad=0.3", fc="#fff4f2", ec="#e03a2f", lw=0.9))
ax2.text((l1[1] + h1[1]) / 2, 5.6, "планка 1", ha="center", fontsize=8.5); ax2.text((l2[1] + h2[1]) / 2, 5.6, "планка 2", ha="center", fontsize=8.5); ax2.text(-1.5, 10.5, "доска 1", ha="center", fontsize=9, color="white"); ax2.text(15.5, 10.5, "доска 2", ha="center", fontsize=9, color="white"); ax2.text(7.0, 7.6, "стенки тележек 1 и 2", ha="center", fontsize=8.5, color="#5c4a2a")
fig.savefig(os.path.join(H, "img", "sborka_otvertka.png")); print("картинка: img/sborka_otvertka.png")
