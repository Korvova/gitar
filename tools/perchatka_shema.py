# -*- coding: utf-8 -*-
# СХЕМА «ПЕРЧАТКА ПРАВОЙ РУКИ» (идея владельца, 16.12.2026): где сидят вибромоторчики; большой палец — два моторчика на три струны: кончик дрожит всегда,
# основание — ни разу, один раз или два раза, «дж-дж» (слова владельца, вторая поправка); режимы учителя и ученика.
# Запуск из корня репозитория: python tools/perchatka_shema.py      → wiki/img/perchatka_shema.png
import os, math, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon as MP, Arc
from shapely.geometry import LineString, Polygon; from shapely.ops import unary_union
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wiki", "img", "perchatka_shema.png")
KOZHA, KONT, TEMN, SER = "#f6d9c4", "#8a5a44", "#16181e", "#b9bec8"; CV = {"b": "#d6342c", "u": "#2a6fc9", "s": "#2f9a58", "z": "#e08a1e"}
fig = plt.figure(figsize=(18, 12), dpi=100, facecolor="#fbfbfd"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 120); ax.axis("off")
def txt(x, y, t, r=17, b=False, c=TEMN, ha="left", va="center", **k): ax.text(x, y, t, fontsize=r, fontweight="bold" if b else "normal", color=c, ha=ha, va=va, **k)
def kaps(a, b, r): return LineString([a, b]).buffer(r, 24)
def telo(g, z=3, **k): ax.add_patch(MP(np.array(g.exterior.coords), closed=True, facecolor=KOZHA, edgecolor=KONT, lw=2.6, zorder=z, joinstyle="round", **k))
def motor(x, y, c, gorit=True, n="", r=2.5, volny=True):
    if gorit and volny:
        for q in (3.6, 4.7): [ax.add_patch(Arc((x, y), 2 * q, 2 * q, theta1=s - 32, theta2=s + 32, color=c, lw=2.6, zorder=8)) for s in (0, 180)]
    ax.add_patch(Circle((x, y), r, facecolor=c if gorit else "#dfe2e8", edgecolor="white" if gorit else SER, lw=2.4, zorder=9))
    if n: txt(x, y - 0.1, n, 15, True, "white" if gorit else "#8b919d", "center", zorder=10)
txt(6, 114, "Перчатка правой руки: дрогнул моторчик — щипни этим пальцем", 27, True)
# рука: правая, тыльной стороной к нам, пальцы вверх, большой слева
ladon = Polygon([(33, 40), (31, 60), (33, 67), (62, 66), (64, 58), (61, 40)]).buffer(3.5, 16); P = {"u": ((36.8, 62), (31.5, 91)), "s": ((46.5, 64), (46.5, 97)), "z": ((56.2, 62), (61.5, 91)), "m": ((63, 56), (75, 79))}
ruka = unary_union([ladon] + [kaps(a, b, 4.0 if k != "m" else 3.5) for k, (a, b) in P.items()] + [kaps((33, 48), (20, 62), 5.2), kaps((20, 62), (14.5, 76), 4.4)]).buffer(0.7, 24).buffer(-0.7, 24); telo(ruka)
for k, t, st in (("u", "указательный", "3-я струна"), ("s", "средний", "2-я струна"), ("z", "безымянный", "1-я струна")):
    (x0, y0), (x1, y1) = P[k]; motor(x1 + (x0 - x1) * 0.12, y1 + (y0 - y1) * 0.12, CV[k])
txt(29.5, 100, "3-я струна", 16, True, CV["u"], "center"); txt(46.5, 105.5, "2-я струна", 16, True, CV["s"], "center"); txt(63.5, 100, "1-я струна", 16, True, CV["z"], "center"); txt(77, 88, "мизинец\nне щиплет", 13.5, False, "#7b808b", "center", linespacing=1.15)
motor(23.6, 58.0, CV["b"]); motor(15.4, 73.4, CV["b"]); txt(9, 84.5, "6-я, 5-я, 4-я", 16, True, CV["b"], "center"); txt(47.5, 49, "моторчики — со стороны ногтя,\nподушечки свободны для щипка", 13, False, "#6b4a3a", "center", linespacing=1.3, zorder=6)
# большой палец: три случая
ax.add_patch(FancyBboxPatch((86, 42), 89, 66, boxstyle="round,pad=0,rounding_size=2.4", facecolor="white", edgecolor="#d5d9e2", lw=2)); txt(91, 102.6, "Большой палец: два моторчика — три струны", 20, True)
for i, (osn, z, p) in enumerate(((0, "верхняя, 6-я струна", "дрожит только кончик"), (1, "вторая сверху, 5-я струна", "основание один раз и кончик"), (2, "третья сверху, 4-я струна", "основание два раза, «дж-дж», и кончик"))):
    y = 88.3 - 15.6 * i; telo(unary_union([kaps((95.5, y - 2.5), (107, y), 4.9), kaps((107, y), (121, y), 4.2)])); motor(99.5, y - 1.7, CV["b"], osn > 0); motor(119.2, y, CV["b"], True)
    txt(119.2, y + 6.4, "дж", 15, True, CV["b"], "center"); txt(99.5, y + 6.4, {0: "", 1: "дж", 2: "дж-дж"}[osn], 15, True, CV["b"], "center"); txt(129, y + 2.6, z, 19, True, CV["b"]); txt(129, y - 2.9, p, 15)
txt(91, 46.2, "Кончик говорит «щипни», основание — на сколько струн ниже верхней.", 15.5, False, "#4a505c")
# режимы
for x, c, t, st in ((6, "#2a6fc9", "Режим учителя", ("Левая рука: моторы сами везут тележки на аккорд.", "Правая рука: перчатка дрожью говорит,", "каким пальцем и какую струну щипнуть.")), (92.5, "#2f9a58", "Режим ученика", ("Подсказок нет, ученик играет сам.", "Датчики видят, где пальцы левой руки", "и какую струну щипнула правая. Программа сверяет."))):
    ax.add_patch(FancyBboxPatch((x, 5), 82.5, 29, boxstyle="round,pad=0,rounding_size=2.4", facecolor="white", edgecolor=c, lw=2.6)); txt(x + 5, 28.4, t, 21, True, c); [txt(x + 5, 21.4 - 4.7 * j, s, 16) for j, s in enumerate(st)]
fig.savefig(F, facecolor=fig.get_facecolor()); print("готово", os.path.normpath(F))
