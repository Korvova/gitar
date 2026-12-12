# -*- coding: utf-8 -*-
r"""Два варианта крепления доски (fiksaciya.py) в разрезе вдоль грифа, С ЛЕНТОЙ: где проходят язычок, башмак, ушко и шпилька относительно ветвей ленты.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python -B shema_fiks.py → maket/fiks/img/f4_s_lentoj.png
"""
import math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
import fiksaciya as f
kp, bl, m = f.kp, f.bl, f.m
H = os.path.dirname(os.path.abspath(__file__)); SER, INK, RED, ZEL, LEN = "#5b6270", "#1a1d24", "#c8201e", "#1f8a3c", "#8e6bb0"
ZV, ZN = m.ZM + m.R, m.ZM - m.R - m.T                                                                    # низ верхней ветви ленты и низ нижней


def pov(p, a=kp.A0):
    y, z = p[0] - kp.Y_OS, p[1] - kp.Z0; return (kp.Y_OS + y * math.cos(a) - z * math.sin(a), kp.Z0 + y * math.sin(a) + z * math.cos(a))


DOS = [(kp.Y_Z, kp.Z0), (kp.Y_SKN, kp.Z0), (kp.Y_P, kp.Z0 + kp.SK_N), (kp.Y_P, kp.Z1), (kp.Y_Z, kp.Z1), (kp.Y_Z, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZD), (kp.Y_Z, kp.Z_PZ0)]


def obshchee(a, polka_nizhe):
    a.add_patch(Rectangle((kp.Y_ST, m.Z_N), m.Y_POL - kp.Y_ST, kp.Z_POL - m.Z_N, fc=SER, ec="k"))                                      # пол
    a.add_patch(Rectangle((kp.Y_ST, kp.Z_POL), kp.T_ST, kp.Z_ST - kp.Z_POL, fc=SER, ec="k"))                                           # спинка
    if polka_nizhe: a.add_patch(Polygon([(kp.Y_K2, kp.Z_POL), (-7.0, kp.Z_POL), (-7.0, 9.5), (kp.Y_POLKA, 9.5), (kp.Y_POLKA, kp.Z_POLKA), (kp.Y_K2, kp.Z_POLKA)], fc=SER, ec="k"))
    else: a.add_patch(Rectangle((kp.Y_K2, kp.Z_POL), kp.Y_POLKA - kp.Y_K2, kp.Z_POLKA - kp.Z_POL, fc=SER, ec="k"))
    a.add_patch(Rectangle((kp.Y_K2, kp.Z_KN - kp.KN_Z / 2), kp.KN_Y, kp.KN_Z, fc="#2a3bb8", ec="k")); a.add_patch(Rectangle((kp.Y_K1, kp.Z_KN - kp.SH_Z / 2), kp.SH_Y, kp.SH_Z, fc="#d5d8de", ec="k"))
    a.add_patch(Polygon([(kp.Y_GR, kp.Z0 - 0.3), (kp.Y_OS + 0.3, kp.Z0 - 0.3), (kp.Y_OS, kp.Z0), (kp.Y_GR, kp.Z0 - 0.1)], fc=SER, ec="k", zorder=5)); a.add_patch(Rectangle((kp.Y_GR, kp.Z0 - 1.1), 0.9, 0.8, fc=SER, ec="k", zorder=4))
    for z in (ZV, ZN): a.add_patch(Rectangle((-2.5, z), 5.0, m.T, fc=LEN, ec="k", lw=0.6, zorder=6))
    a.text(2.8, ZV - 0.15, "верхняя ветвь ленты", fontsize=12, color="#5a3d7a"); a.text(2.8, ZN - 0.15, "нижняя ветвь ленты", fontsize=12, color="#5a3d7a")
    a.add_patch(Polygon([pov(q) for q in DOS], fc=ZEL, ec="k", zorder=5)); a.text(-12.3, 21.6, "доска-клавиша", fontsize=12, color=INK)
    a.text(-12.5, 16.3, "кнопка", fontsize=12, color=INK, zorder=8); a.plot([-10.6, -7.6], [16.2, 14.6], color=INK, lw=0.6, zorder=8); a.text(4.5, -0.9, "пол (низ — низ плиты грифа)", fontsize=12, color="w", zorder=8)
    a.set_xlim(-12.8, 12.5); a.set_ylim(-2.6, 23.4); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])


def razmer(a, p0, p1, txt, dx=0.3, dy=0.0):
    a.annotate("", xy=p0, xytext=p1, arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4), zorder=9); a.text((p0[0] + p1[0]) / 2 + dx, (p0[1] + p1[1]) / 2 + dy, txt, fontsize=12.5, color=RED, fontweight="bold", zorder=9)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(17.0, 9.6)); fig.patch.set_facecolor("#edf0f5")
fig.suptitle("Оба варианта крепления доски с лентой на месте (разрез вдоль грифа, доска в покое)", fontsize=17, fontweight="bold", color=INK, y=0.98)
# --- В1 ---
obshchee(a1, True); zb = f.Z_H0 + f.H_BSH
a1.add_patch(Rectangle((f.PR_Y0, f.KAR_Z), f.PR_Y1 - f.PR_Y0, kp.Z_POL - f.KAR_Z + 0.02, fc="white", ec="k", lw=0.6)); a1.add_patch(Rectangle((f.PR_Y0 - 1.1, m.Z_N - 0.02), f.PR_Y1 - f.PR_Y0 + 2.2, f.KAR_Z - m.Z_N + 0.02, fc="white", ec="k", lw=0.6))
YAZ = [(kp.Y_Z, kp.Z0 + 0.02), (kp.Y_Z, f.Z_H0), (f.Y_BSH, f.Z_H0), (f.Y_BSH, zb), (f.Y_UT, zb), (f.Y_UT, f.Z_UT), (kp.Y_Z + kp.PL_T, f.Z_UT), (kp.Y_Z + kp.PL_T, kp.Z0 + 0.02)]
a1.add_patch(Polygon([pov(q) for q in YAZ], fc=ZEL, ec="k", zorder=5))
a1.add_patch(Polygon([pov(q, kp.A0 - kp.TH_M) for q in YAZ], fc="none", ec=ZEL, ls="--", lw=1.2, zorder=7))
VN = [(f.Y_S - 1.9, f.GOL_Z - f.GOL_H), (f.Y_S + 1.9, f.GOL_Z - f.GOL_H), (f.Y_S + 1.9, f.GOL_Z), (f.Y_S + 1.0, f.GOL_Z), (f.Y_S + 1.0, f.GOL_Z + f.V1_L), (f.Y_S - 1.0, f.GOL_Z + f.V1_L), (f.Y_S - 1.0, f.GOL_Z), (f.Y_S - 1.9, f.GOL_Z)]
a1.add_patch(Polygon([pov(q) for q in VN], fc="#e8872a", ec="k", zorder=8, alpha=0.9))
a1.set_title("Вариант 1: язычок до пола, винт снизу", fontsize=15, fontweight="bold", color=INK)
ypk = pov((f.Y_UT, ZN + 0.2))[0]; razmer(a1, (ypk, ZN + 0.2), (-2.5, ZN + 0.2), "%.2f" % (-2.5 - ypk), dx=-0.9, dy=0.45)
razmer(a1, (0.6, zb + 0.05), (0.6, ZN), "%.2f" % (ZN - zb), dx=0.25, dy=-0.15)
a1.text(1.6, 11.6, "язычок идёт мимо кромки нижней\nветви ленты: в покое %.2f мм" % (-2.5 - ypk), fontsize=12, color=INK); a1.plot([1.5, -3.2], [12.0, 11.0], color=INK, lw=0.6)
a1.text(1.6, 4.4, "башмак под нижней\nветвью ленты", fontsize=12, color=INK); a1.plot([1.5, -0.3], [4.8, 4.6], color=INK, lw=0.6)
a1.text(1.6, 1.6, "винт М2 × 6 в прорези пола", fontsize=12, color=INK); a1.plot([1.5, -0.7], [1.9, 2.4], color=INK, lw=0.6)
a1.text(1.6, 9.0, "пунктир — нажато до упора кнопки", fontsize=11.5, color=ZEL)
# --- В2 ---
obshchee(a2, False)
a2.add_patch(Polygon([pov(q) for q in [(kp.Y_Z, kp.Z0 + 0.02), (kp.Y_Z, kp.Z_PLN), (kp.Y_Z + kp.PL_T, kp.Z_PLN), (kp.Y_Z + kp.PL_T, kp.Z0 + 0.02)]], fc=ZEL, ec="k", zorder=5))   # палка как сейчас
USH = [(kp.Y_Z, kp.Z0 + 0.02), (kp.Y_Z, f.Z_P - 1.1), (-2.8, f.Z_P - 1.1), (-2.8, f.Z_P + 1.1), (-3.1, f.Z_P + 1.1), (-3.1, kp.Z0 + 0.02)]
a2.add_patch(Polygon([pov(q) for q in USH], fc="#4cae6a", ec="k", zorder=7)); yo, zo = pov((f.Y_H, f.Z_P)); a2.add_patch(Circle((yo, zo), f.R_OTV, fc="white", ec="k", zorder=8))
a2.add_patch(Circle((f.Y_P, f.Z_P), f.R_P, fc="#e8872a", ec="k", zorder=9))
a2.set_title("Вариант 2: шпильки с боков грифа", fontsize=15, fontweight="bold", color=INK)
yu, zu = pov((-2.8, f.Z_P + 1.1)); razmer(a2, (yu, zu), (yu, ZV), "%.2f" % (ZV - zu), dx=0.25, dy=-0.1)
razmer(a2, (f.Y_P + f.R_P, f.Z_P - 1.9), (-2.5, f.Z_P - 1.9), "%.2f" % (-2.5 - f.Y_P - f.R_P), dx=-0.9, dy=-0.9); a2.plot([-2.5, -2.5], [f.Z_P - 2.3, ZV], color=RED, lw=0.7, ls=":")
a2.text(1.6, 15.3, "ушко под доской (их два, у концов);\nшпилька Ø0,8 в отверстии Ø1,4", fontsize=12, color=INK); a2.plot([1.5, -2.7], [15.9, 15.6], color=INK, lw=0.6)
a2.text(1.6, 11.2, "шпилька идёт за кромкой ленты,\nниже верхней ветви на %.1f мм" % (ZV - f.Z_P - f.R_P), fontsize=12, color=INK)
a2.text(-12.3, 19.3, "палка и кнопка —\nкак сейчас", fontsize=12, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.955)); os.makedirs(os.path.join(H, "maket", "fiks", "img"), exist_ok=True)
fig.savefig(os.path.join(H, "maket", "fiks", "img", "f4_s_lentoj.png"), dpi=100, facecolor=fig.get_facecolor()); print("нарисовано: язычок — кромка ленты %.2f, башмак — лента %.2f, ушко — лента %.2f, шпилька — кромка ленты %.2f" % (-2.5 - ypk, ZN - zb, ZV - zu, -2.5 - f.Y_P - f.R_P))
