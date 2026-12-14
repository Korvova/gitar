# -*- coding: utf-8 -*-
# КАРТИНКА УЗЛА «ДОСКА С РЕБРОМ + ПЛАВАЮЩАЯ ТЕЛЕЖКА С ПЛАНКОЙ» (14.12.2026): два разреза по оси винта тележки — вдоль грифа и поперёк.
# Детали берутся из stl_platforma/kreplenie (их делает platforma_10_kreplenie.py), в осях первого узла, в покое.
# Запуск: python cad_20_uzel_kartinka.py → img/telezhka_planka.png
import os, json, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); KR = os.path.join(H, "stl_platforma", "kreplenie"); P = json.load(open(os.path.join(KR, "param.json"), encoding="utf-8"))
plt.rcParams["font.family"] = "DejaVu Sans"; ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")
M = {n: trimesh.load(os.path.join(KR, n + ".stl"), process=True) for n in ("klavisha", "telezhka", "planka", "bobyshka", "vint", "bokovina_P")}
Y_V, Z_LN, Z_BOB = 4.6, 17.44, 20.24                                                                    # ось винта; низ ушек ленты; прежний верх бобышки ушка


def sech(n, org, nrm, osi):
    s = M[n].section(plane_origin=org, plane_normal=nrm); return [] if s is None else [np.asarray(d)[:, osi] for d in s.discrete if len(d) > 2]


def zal(ax, n, org, nrm, osi, col, z=2, al=1.0, okno=None, ec="k", ls="-"):
    for p in sech(n, org, nrm, osi):
        pa = Polygon(p, closed=True, fc=col, ec=ec, lw=0.9, alpha=al, zorder=z, ls=ls); ax.add_patch(pa)
        if okno: pa.set_clip_path(Rectangle((okno[0], okno[2]), okno[1] - okno[0], okno[3] - okno[2], transform=ax.transData))


def pryam(ax, a0, a1, z0, z1, col, z=3): ax.add_patch(Rectangle((a0, z0), a1 - a0, z1 - z0, fc=col, ec="k", lw=0.9, zorder=z))
def strelka(ax, a, b, col, lw=3.0): ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=20, color=col, lw=lw, zorder=8))
def tekst(ax, s_, xy, col="#333333", fs=12.0, k=None):
    ax.text(xy[0], xy[1], s_, color=col, fontsize=fs, ha="center", va="center", zorder=10, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.8, alpha=0.96))
    if k: ax.plot([k[0][0], k[1][0]], [k[0][1], k[1][1]], color=col, lw=1.0, zorder=9)


ZE, KO, OR, SE, SI = "#3f9a55", "#b08a52", "#c8763a", "#d5d7dc", "#1f4fbf"; PLC = "#e3cf8f"
fig, (a, b) = plt.subplots(1, 2, figsize=(17.0, 8.4), gridspec_kw={"width_ratios": [1.45, 1.0]})
# ---------------------------------------------------------------- вдоль грифа, по оси винта (x = 0)
O, N, YZ = [0, 0, 0], [1, 0, 0], [1, 2]; ok = (-9.0, 9.0, 15.2, 26.6)
zal(a, "bokovina_P", [25.2, 0, 0], N, YZ, "#c9ccd6", z=1, al=0.9, okno=(-7.2, 4.2, 16.4, 19.2), ec="#6b7080")   # гнездо на боковине (на концах доски) — за плоскостью разреза
pryam(a, -2.5, 6.3, Z_LN, Z_LN + 1.2, OR); pryam(a, 3.25, 6.3, Z_LN + 1.2, Z_BOB, OR)                    # концы ленты: ушки и бобышка
zal(a, "bobyshka", O, N, YZ, OR, 3); zal(a, "klavisha", O, N, YZ, ZE, 4); zal(a, "telezhka", O, N, YZ, KO, 4); zal(a, "planka", O, N, YZ, PLC, 5); zal(a, "vint", O, N, YZ, SE, 6)
a.plot([P["Y_OS"]], [P["Z_OS"]], "o", color="k", ms=7, zorder=9); yl = (P["LUN"][0] + P["LUN"][1]) / 2
strelka(a, (yl, 25.6), (yl, 22.85), SI); tekst(a, "палец давит в лунку", (yl, 26.05), SI)
tekst(a, "тележка лежит на доске;\nверх в покое ровный", (-5.6, 24.6), k=((-4.6, 23.95), (-3.0, 22.6)))
tekst(a, "планка на винте: возит тележку\nи не даёт ей подняться", (5.3, 24.9), k=((5.2, 24.25), (5.0, 22.6)))
tekst(a, "зуб тележки\nв пазу доски", (-7.4, 21.2), k=((-6.5, 20.75), (-4.75, 20.2)))
tekst(a, "ребро доски %s × %s мм\nлежит в угловом гнезде боковины" % (ru(P["Y_OS"] + 5.0), ru(P["H_REB"])), (-5.0, 15.85), k=((-4.6, 16.45), (-4.05, P["Z_OS"] + 0.6)))
tekst(a, "ось качания", (-0.6, 16.55), k=((-1.5, 16.7), (P["Y_OS"] + 0.12, P["Z_OS"] - 0.03)))
tekst(a, "стенка гнезда не пускает\nдоску вперёд", (2.6, 15.75), k=((0.9, 16.2), (P["Y_OS"] + 0.18, P["Z_OS"] + 0.7)))
tekst(a, "конец ленты\nс бобышкой:\nпри нажатии\nстоит", (7.75, 19.6), k=((6.75, 19.4), (6.2, 19.2)))
a.set_xlim(ok[0], ok[1]); a.set_ylim(ok[2], ok[3]); a.set_aspect("equal"); a.grid(alpha=0.2); a.set_title("Вдоль грифа, по оси винта тележки", fontsize=15)
a.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)", fontsize=11); a.set_ylabel("высота, мм (0 — верх плиты грифа)", fontsize=11)
# ---------------------------------------------------------------- поперёк грифа, по оси винта (y = 4,6)
O, N, XZ = [0, Y_V, 0], [0, 1, 0], [0, 2]
pryam(b, -1.5, 1.5, Z_LN, Z_BOB, OR); zal(b, "bobyshka", O, N, XZ, OR, 3); zal(b, "telezhka", O, N, XZ, KO, 4); zal(b, "planka", O, N, XZ, PLC, 5); zal(b, "vint", O, N, XZ, SE, 6)
tekst(b, "планка %s × %s × %s мм" % (ru(5.7), ru(3.6), ru(1.2)), (0.0, 24.35), k=((-0.9, 24.0), (-1.9, 22.6)))
tekst(b, "щека\nтележки", (-5.2, 23.9), k=((-4.6, 23.3), (-3.7, 22.3))); tekst(b, "щека\nтележки", (5.2, 23.9), k=((4.6, 23.3), (3.7, 22.3)))
tekst(b, "уступ под планкой:\nподняться можно на %s мм" % ru(0.3), (-3.6, 17.5), k=((-3.2, 18.1), (-2.3, 21.2)))
tekst(b, "бобышка ушка ленты\n(выше, чем была)", (3.5, 17.5), k=((2.6, 18.1), (0.9, 20.6))); tekst(b, "винт М2 × 6", (4.2, 19.6), k=((3.0, 19.6), (1.0, 19.3)))
b.set_xlim(-6.6, 6.6); b.set_ylim(16.4, 25.0); b.set_aspect("equal"); b.grid(alpha=0.2); b.set_title("Поперёк грифа, по оси винта", fontsize=15); b.set_xlabel("поперёк грифа, мм", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(H, "img", "telezhka_planka.png"), dpi=105); plt.close(); print("картинка: img/telezhka_planka.png")
