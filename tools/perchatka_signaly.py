# -*- coding: utf-8 -*-
# СХЕМА «БОЛЬШОЙ ПАЛЕЦ: КАК НАЗВАТЬ СТРУНУ» (раздумье владельца, 16.12.2026: «может быть, сделать один на кончике, просто разная интенсивность или тип вибрации»).
# Четыре способа рядом: разная на ощупь и сила с длиной вместе (идеи владельца, 17.12.2026); короткие «тик» и длинное «дррр»; два моторчика. Высота всплеска — сила, ширина — время, пунктир — момент щипка.
# Запуск из корня репозитория: python tools/perchatka_signaly.py      → wiki/img/perchatka_signaly.png
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wiki", "img", "perchatka_signaly.png")
TEMN, SERT, KR, SIN, ZEL, ORAN, FIO = "#16181e", "#5b616d", "#d6342c", "#2a6fc9", "#2f9a58", "#d97a12", "#7a4fc4"
fig = plt.figure(figsize=(18, 10.4), dpi=100, facecolor="#fbfbfd"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 104); ax.axis("off")
def txt(x, y, t, r=17, b=False, c=TEMN, ha="left", va="center", **k): ax.text(x, y, t, fontsize=r, fontweight="bold" if b else "normal", color=c, ha=ha, va=va, **k)
MS = 13.0 / 250                                                        # единиц рисунка на миллисекунду: «тик-тик» занимает 250 мс до щипка
TIK, PAUZA, DRR = 60, 65, 200                                          # короткий всплеск, пауза, длинный всплеск, мс (расчётные, на пальце не проверены)
ROST = (100, 250, 450)                                                 # «сила и длина»: один всплеск для 6-й, 5-й и 4-й струны, мс
def vsplesk(x, y, ms, h, c, nad="", ot=1.0):                                   # всплеск вибрации: подложка и дрожь внутри
    w = ms * MS; q = np.linspace(0, 1, 900); ogib = ot + (1 - ot) * q      # ot — с какой доли силы начинается: 1 ровно, 0.15 нарастает
    if ot < 1: ax.add_patch(Polygon([(x, y - h * ot), (x + w, y - h), (x + w, y + h), (x, y + h * ot)], closed=True, facecolor=c, alpha=0.16, edgecolor="none", zorder=4))
    else: ax.add_patch(FancyBboxPatch((x, y - h), w, 2 * h, boxstyle="round,pad=0,rounding_size=%.2f" % min(0.9, h * 0.6), facecolor=c, alpha=0.16, edgecolor="none", zorder=4))
    ax.plot(x + q * w, y + np.sin(q * 2 * np.pi * max(3, round(ms / 17))) * h * 0.86 * ogib * np.clip(np.minimum(q, 1 - q) * ms / 14, 0, 1), color=c, lw=2.1, zorder=5)
    if nad: txt(x + max(w / 2, 4.8 if len(nad) > 6 else 3.6 if len(nad) > 4 else 0), y + h + 1.9, nad, 14.5, True, c, "center")
txt(6, 98, "Большой палец: как дрожью назвать струну", 27, True)
KART = (("На ощупь", "один моторчик на кончике", FIO, "Одна дрожь, но трёх разных", "видов. Виды подбираем пробой."),
        ("Сила и длина", "один моторчик на кончике", ORAN, "Меняются две вещи сразу,", "различать легче, чем одну силу."),
        ("Тик и дррр", "один моторчик на кончике", ZEL, "Сколько «тик», на столько струн", "ниже верхней. «Дррр» — щипни."),
        ("Два моторчика", "", SIN, "Различить легче: «тик» в другом", "месте. Но лишние провода."))
for n, (z, pz, c, i1, i2) in enumerate(KART):
    x0 = 6 + 42.5 * n; ax.add_patch(FancyBboxPatch((x0, 7), 40, 84, boxstyle="round,pad=0,rounding_size=2.4", facecolor="white", edgecolor=c, lw=2.4, alpha=1)); txt(x0 + 3, 85.6, z, 21, True, c)
    if pz: txt(x0 + 3, 80.6, pz, 14, False, SERT)
    else: txt(x0 + 3, 80.6, "у основания", 14, True, SIN); txt(x0 + 15.6, 80.6, "и", 14, False, SERT); txt(x0 + 18, 80.6, "на кончике", 14, True, KR)
    X = x0 + (25.5 if n > 1 else 13.5); ax.plot([X, X], [22.5, 74.5], color="#9aa0ac", lw=1.8, ls=(0, (4, 4)), zorder=2); txt(X, 76.4, "щипок", 13, False, SERT, "center")
    for k, s in enumerate(("6-я", "5-я", "4-я")):
        y = 66 - 17 * k; txt(x0 + 3, y, s, 20, True)
        if n == 0: vsplesk(X, y, (80, 420, 420)[k], 4.2, FIO, ("коротко", "нарастает", "сильно")[k], (1, 0.15, 1)[k])
        elif n == 1: vsplesk(X, y, ROST[k], (1.1, 2.7, 4.6)[k], ORAN, ("слабо", "сильнее", "сильно")[k])
        else:
            for j in range(k): vsplesk(X - (k - j) * (TIK + PAUZA) * MS, y + (3.1 if n == 3 else 0), TIK, 2.3 if n == 3 else 3.0, SIN if n == 3 else ZEL, "тик")
            vsplesk(X, y - (2.6 if n == 3 else 0), DRR, 2.3 if n == 3 else 3.0, KR if n == 3 else ZEL, "дррр")
    if n > 1: ax.annotate("", (X - 13, 25.6), (X, 25.6), arrowprops=dict(arrowstyle="<->", color=SERT, lw=1.6, shrinkA=0, shrinkB=0)); txt(X - 6.5, 23.5, "четверть секунды", 11, False, SERT, "center")
    if n < 2: ax.annotate("", (X, 25.6), (X + (420, ROST[2])[n] * MS, 25.6), arrowprops=dict(arrowstyle="<->", color=SERT, lw=1.6, shrinkA=0, shrinkB=0)); txt(X + (420, ROST[2])[n] * MS / 2, 23.5, "меньше полсекунды", 11, False, SERT, "center")
    txt(x0 + 3, 16.6, i1, 14); txt(x0 + 3, 12.0, i2, 14)
fig.savefig(F, facecolor=fig.get_facecolor()); print("готово", os.path.normpath(F))
