# -*- coding: utf-8 -*-
# СХЕМА «БОЛЬШОЙ ПАЛЕЦ: КАК НАЗВАТЬ СТРУНУ» (раздумье владельца, 16.12.2026: «может быть, сделать один на кончике, просто разная интенсивность или тип вибрации»).
# Три способа рядом: разная сила; один моторчик, короткие «тик» и длинное «дррр»; два моторчика. Высота всплеска — сила, ширина — время, пунктир — момент щипка.
# Запуск из корня репозитория: python tools/perchatka_signaly.py      → wiki/img/perchatka_signaly.png
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wiki", "img", "perchatka_signaly.png")
TEMN, SERT, KR, SIN, ZEL = "#16181e", "#5b616d", "#d6342c", "#2a6fc9", "#2f9a58"
fig = plt.figure(figsize=(18, 10.4), dpi=100, facecolor="#fbfbfd"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 104); ax.axis("off")
def txt(x, y, t, r=17, b=False, c=TEMN, ha="left", va="center", **k): ax.text(x, y, t, fontsize=r, fontweight="bold" if b else "normal", color=c, ha=ha, va=va, **k)
MS = 15.0 / 250                                                        # единиц рисунка на миллисекунду: до щипка 250 мс
TIK, PAUZA, DRR = 60, 65, 200                                          # короткий всплеск, пауза, длинный всплеск, мс (расчётные, на пальце не проверены)
def vsplesk(x, y, ms, h, c, nad=""):                                   # всплеск вибрации: подложка и дрожь внутри
    w = ms * MS; ax.add_patch(FancyBboxPatch((x, y - h), w, 2 * h, boxstyle="round,pad=0,rounding_size=%.2f" % min(0.9, h * 0.6), facecolor=c, alpha=0.16, edgecolor="none", zorder=4))
    q = np.linspace(0, 1, 900); ax.plot(x + q * w, y + np.sin(q * 2 * np.pi * max(3, round(ms / 17))) * h * 0.86 * np.clip(np.minimum(q, 1 - q) * ms / 14, 0, 1), color=c, lw=2.1, zorder=5)
    if nad: txt(x + w / 2, y + h + 1.9, nad, 14.5, True, c, "center")
txt(6, 98, "Большой палец: как дрожью назвать струну", 27, True)
KART = (("Разная сила", "один моторчик на кончике", KR, "Легко спутать: перчатка сядет", "свободнее — и сила уже другая."),
        ("Короткие и длинное", "один моторчик на кончике", ZEL, "Сколько «тик» — на столько струн", "ниже верхней. «Дррр» — щипни."),
        ("Два моторчика", "у основания и на кончике", SIN, "Различить легче: «тик» в другом месте.", "Но лишний моторчик и провода."))
for n, (z, pz, c, i1, i2) in enumerate(KART):
    x0 = 6 + 58 * n; ax.add_patch(FancyBboxPatch((x0, 7), 52, 84, boxstyle="round,pad=0,rounding_size=2.4", facecolor="white", edgecolor=c, lw=2.8 if n == 1 else 1.8, alpha=1)); txt(x0 + 4, 85.6, z, 22, True, c); (txt(x0 + 4, 80.6, pz, 15, False, SERT) if n < 2 else [txt(x0 + 4, 80.6, "у основания", 15, True, SIN), txt(x0 + 17.6, 80.6, "и", 15, False, SERT), txt(x0 + 20.2, 80.6, "на кончике", 15, True, KR)])
    X = x0 + 31.5; ax.plot([X, X], [22.5, 74.5], color="#9aa0ac", lw=1.8, ls=(0, (4, 4)), zorder=2); txt(X, 76.4, "щипок", 13, False, SERT, "center")
    for k, s in enumerate(("6-я", "5-я", "4-я")):
        y = 66 - 17 * k; txt(x0 + 4, y, s, 20, True)
        if n == 0: vsplesk(X, y, DRR, (1.1, 2.7, 4.6)[k], KR, ("слабо", "средне", "сильно")[k])
        else:
            for j in range(k): vsplesk(X - (k - j) * (TIK + PAUZA) * MS, y + (3.1 if n == 2 else 0), TIK, 2.3 if n == 2 else 3.0, SIN if n == 2 else ZEL, "тик")
            vsplesk(X, y - (2.6 if n == 2 else 0), DRR, 2.3 if n == 2 else 3.0, KR if n == 2 else ZEL, "дррр")
    if n: ax.annotate("", (X - 15, 25.6), (X, 25.6), arrowprops=dict(arrowstyle="<->", color=SERT, lw=1.6, shrinkA=0, shrinkB=0)); txt(X - 7.5, 23.5, "четверть секунды", 12, False, SERT, "center")
    txt(x0 + 4, 16.6, i1, 15.5); txt(x0 + 4, 12.0, i2, 15.5)
fig.savefig(F, facecolor=fig.get_facecolor()); print("готово", os.path.normpath(F))
