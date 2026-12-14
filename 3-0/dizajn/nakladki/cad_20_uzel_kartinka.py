# -*- coding: utf-8 -*-
# КАРТИНКА УЗЛА «ДОСКА С РЕБРОМ + ЦЕЛЬНАЯ ПЛАВАЮЩАЯ ТЕЛЕЖКА С ПЛАНКОЙ ВНУТРИ» (14.12.2026): два разреза тележки — вдоль грифа по оси винта
# и поперёк грифа через уступы. Детали берутся из stl_platforma/kreplenie (их делает platforma_10_kreplenie.py), в осях первого узла, в покое.
# Запуск: python cad_20_uzel_kartinka.py → img/telezhka_planka.png
import os, json, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch, Rectangle
H = os.path.dirname(os.path.abspath(__file__)); KR = os.path.join(H, "stl_platforma", "kreplenie"); P = json.load(open(os.path.join(KR, "param.json"), encoding="utf-8"))
plt.rcParams["font.family"] = "DejaVu Sans"; ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")
M = {n: trimesh.load(os.path.join(KR, n + ".stl"), process=True) for n in ("klavisha", "telezhka", "planka", "vint", "bokovina_P")}
Y_V, Z_LN, Z_BOB, Y_S = 4.6, 17.44, 20.24, 5.3                                                           # ось винта; низ ушек ленты; верх бобышки ушка; где режем поперёк (через уступы)


def sech(n, org, nrm, osi):
    s = M[n].section(plane_origin=org, plane_normal=nrm); return [] if s is None else [np.asarray(d)[:, osi] for d in s.discrete if len(d) > 2]


def zal(ax, n, org, nrm, osi, col, z=2, al=1.0, okno=None, ec="k"):
    for p in sech(n, org, nrm, osi):
        pa = Polygon(p, closed=True, fc=col, ec=ec, lw=0.9, alpha=al, zorder=z); ax.add_patch(pa)
        if okno: pa.set_clip_path(Rectangle((okno[0], okno[2]), okno[1] - okno[0], okno[3] - okno[2], transform=ax.transData))


def pryam(ax, a0, a1, z0, z1, col, z=3): ax.add_patch(Rectangle((a0, z0), a1 - a0, z1 - z0, fc=col, ec="k", lw=0.9, zorder=z))
def strelka(ax, a, b, col, lw=3.0): ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=20, color=col, lw=lw, zorder=8))
def tekst(ax, s_, xy, col="#333333", fs=12.0, k=None):
    ax.text(xy[0], xy[1], s_, color=col, fontsize=fs, ha="center", va="center", zorder=10, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.8, alpha=0.96))
    if k: ax.plot([k[0][0], k[1][0]], [k[0][1], k[1][1]], color=col, lw=1.0, zorder=9)


ZE, KO, OR, SE, SI = "#3f9a55", "#b08a52", "#c8763a", "#d5d7dc", "#1f4fbf"; PLC = "#e3cf8f"; ZV = P["Z_VERH"]; yc = (P["TY0"] + P["TY1"]) / 2
fig, (a, b) = plt.subplots(1, 2, figsize=(17.0, 8.6), gridspec_kw={"width_ratios": [1.45, 1.0]})
# ---------------------------------------------------------------- вдоль грифа, по оси винта (x = 0)
O, N, YZ = [0, 0, 0], [1, 0, 0], [1, 2]; ok = (-9.2, 9.6, 15.0, ZV + 3.6)
zal(a, "bokovina_P", [25.2, 0, 0], N, YZ, "#c9ccd6", z=1, al=0.9, okno=(-7.4, 4.2, 16.2, 19.2), ec="#6b7080")   # гнездо на боковине (на концах доски) — за плоскостью разреза
pryam(a, -2.5, 6.3, Z_LN, Z_LN + 1.2, OR); pryam(a, 3.25, 6.3, Z_LN + 1.2, Z_BOB, OR)                    # концы ленты: ушки и бобышка
zal(a, "telezhka", [2.2, 0, 0], N, YZ, "#dccba6", 3, 0.95, ec="#8a6d3b")                                # тележка сбоку от прорези (x = 2,2): крыша над карманом и уступ под планкой
zal(a, "klavisha", O, N, YZ, ZE, 4); zal(a, "telezhka", O, N, YZ, KO, 4); zal(a, "planka", O, N, YZ, PLC, 5); zal(a, "vint", O, N, YZ, SE, 6)
a.plot([P["Y_OS"]], [P["Z_OS"]], "o", color="k", ms=7, zorder=9)
strelka(a, (yc, ZV + 2.5), (yc, ZV + 0.05), SI); tekst(a, "палец давит на верх тележки — он сплошной", (yc, ZV + 2.95), SI)
tekst(a, "тележка цельная,\nлежит на доске", (-6.6, ZV + 1.2), k=((-5.6, ZV + 0.6), (-3.6, ZV - 1.0)))
tekst(a, "планка с винтом спрятана\nвнутри, в кармане", (6.0, ZV + 1.25), k=((5.6, ZV + 0.6), (5.4, P["Z_PLV"] - 0.5)))
tekst(a, "над винтом прорезь\nпод отвёртку; по бокам\nот неё крыша сплошная", (7.6, ZV - 2.4), k=((6.6, ZV - 1.7), (5.3, ZV - 0.6)))
tekst(a, "уступ под планкой", (7.9, 16.4), k=((7.4, 16.75), (6.1, 19.5)))
tekst(a, "зуб тележки\nв пазу доски", (-7.6, 21.0), k=((-6.7, 20.6), (-4.75, 20.2)))
tekst(a, "ребро доски %s × %s мм\nлежит в угловом гнезде боковины" % (ru(P["Y_OS"] + 5.0), ru(P["H_REB"])), (-5.0, 15.6), k=((-4.6, 16.2), (-4.05, P["Z_OS"] + 0.6)))
tekst(a, "ось качания", (-0.6, 16.4), k=((-1.5, 16.55), (P["Y_OS"] + 0.12, P["Z_OS"] - 0.03)))
tekst(a, "стенка гнезда не пускает\nдоску вперёд", (3.0, 15.55), k=((1.2, 16.0), (P["Y_OS"] + 0.18, P["Z_OS"] + 0.7)))
tekst(a, "конец ленты\nс бобышкой стоит", (8.0, 18.1), k=((7.0, 18.2), (6.2, 18.3)))
a.set_xlim(ok[0], ok[1]); a.set_ylim(ok[2], ok[3]); a.set_aspect("equal"); a.grid(alpha=0.2); a.set_title("Вдоль грифа, по оси винта тележки", fontsize=15)
a.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)", fontsize=11); a.set_ylabel("высота, мм (0 — верх плиты грифа)", fontsize=11)
# ---------------------------------------------------------------- поперёк грифа, через уступы
O, N, XZ = [0, Y_S, 0], [0, 1, 0], [0, 2]
pryam(b, -1.5, 1.5, Z_LN, Z_BOB, OR); zal(b, "telezhka", O, N, XZ, KO, 4); zal(b, "planka", O, N, XZ, PLC, 5); zal(b, "vint", O, N, XZ, SE, 6)
tekst(b, "прорезь под отвёртку", (0.0, ZV + 1.0), k=((0.0, ZV + 0.6), (0.0, ZV - 0.5)))
tekst(b, "крыша", (-5.4, ZV + 0.9), k=((-4.9, ZV + 0.55), (-3.2, ZV - 0.5))); tekst(b, "щека", (5.8, ZV - 2.4), k=((5.2, ZV - 2.4), (3.7, ZV - 2.4)))
tekst(b, "планка %s × %s × %s мм\nв кармане" % (ru(5.7), ru(3.6), ru(1.2)), (-4.3, 16.2), k=((-3.6, 16.8), (-2.2, P["Z_PLN"] + 0.6)))
tekst(b, "уступ под планкой:\nтележка может подняться\nтолько на %s мм" % ru(0.3), (4.0, 16.3), k=((3.4, 17.1), (2.4, P["Z_PLN"] - 0.9)))
tekst(b, "бобышка ушка ленты", (0.0, 15.2), k=((0.0, 15.55), (0.6, 18.4)))
b.set_xlim(-7.0, 7.0); b.set_ylim(14.6, ZV + 1.8); b.set_aspect("equal"); b.grid(alpha=0.2); b.set_title("Поперёк грифа, через уступы (y = %s)" % ru(Y_S), fontsize=15); b.set_xlabel("поперёк грифа, мм", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(H, "img", "telezhka_planka.png"), dpi=105); plt.close(); print("картинка: img/telezhka_planka.png")
