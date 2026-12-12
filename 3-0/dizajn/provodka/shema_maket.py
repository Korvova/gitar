# -*- coding: utf-8 -*-
r"""Разрезы двух тележек макета через ось винта (12.12.2026): А — на болте, Б — плавающая. Размеры — из blok.py и klavisha_proba.py.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python -B shema_maket.py → maket/img/m3_dve_telezhki.png
"""
import os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import klavisha_proba as kp, blok as bl

H = os.path.dirname(os.path.abspath(__file__))
zs = kp.Z1 + kp.ZAZ_T; zr = zs + kp.ST_H; zt = zs + kp.T_KR; yw = kp.Y_Z - kp.RAIL_Z; ztz = kp.Z_PZ1 - kp.ZB_UP; yi = kp.Y_P + kp.RAIL_P
TEL, BG, USH = dict(fc="#b08d57", ec="k", lw=1.0), dict(fc="white", ec="k", lw=0.8), dict(fc="#a585c4", ec="k", lw=0.6)


def pov(p, a):                                                                                           # поворот вокруг оси качания доски: a > 0 — передний край вверх
    y, z = p[0] - kp.Y_OS, p[1] - kp.Z0; return (kp.Y_OS + y * math.cos(a) - z * math.sin(a), kp.Z0 + y * math.sin(a) + z * math.cos(a))


def obshchee(a):
    a.add_patch(Rectangle((-2.5, bl.Z_LN), 5.0, 0.4, fc="#8e6bb0", ec="none"))                           # лента
    a.add_patch(Rectangle((2.5, bl.Z_LN), 3.8, 0.4, fc="#6d4a93", ec="k", lw=0.6)); a.add_patch(Rectangle((2.5, bl.Z_LN + 0.4), 3.8, 0.8, **USH))   # ушки А и Б
    a.add_patch(Rectangle((bl.Y_B0, bl.Z_LN + 1.2), bl.Y_B1 - bl.Y_B0, bl.Z_BOB - bl.Z_LN - 1.2, **USH))                                           # бобышка
    dos = [(kp.Y_Z, kp.Z0), (kp.Y_SKN, kp.Z0), (kp.Y_P, kp.Z0 + kp.SK_N), (kp.Y_P, kp.Z1), (kp.Y_Z, kp.Z1), (kp.Y_Z, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZD), (kp.Y_Z, kp.Z_PZ0)]
    a.add_patch(Polygon([pov(q, kp.A0) for q in dos], fc="#1f8a3c", ec="k"))                              # доска в покое
    a.add_patch(Rectangle((2.95, 12.6), 3.1, bl.Z_STOLB - 12.6, fc="#5b6270", ec="k"))                    # передний столбик ролика
    a.set_xlim(-18.5, 22.5); a.set_ylim(12.6, 26.2); a.set_aspect("equal"); a.grid(alpha=0.25); a.set_xlabel("вдоль грифа, мм (0 — ось ленты)")


def vint(a, zg, gol):
    zk = zg - bl.V_L
    a.add_patch(Polygon([(bl.Y_V - 1.0, zk), (bl.Y_V + 1.0, zk), (bl.Y_V + 1.0, zg - gol), (bl.Y_V + 1.9, zg - gol + bl.V_KON), (bl.Y_V + 1.9, zg), (bl.Y_V - 1.9, zg), (bl.Y_V - 1.9, zg - gol + bl.V_KON),
                         (bl.Y_V - 1.0, zg - gol)], fc="#c3c7cc", ec="k"))


def zad(dz):                                                                                             # задняя часть сечения тележки: от ступеньки до задней стенки с зубом
    return [(kp.ST_Y1, zr + dz), (kp.ST_Y1, zs + dz), (kp.ST_Y0, zs + dz), (kp.ST_Y0, zr + dz), (yw, zr + dz), (yw, ztz + dz), (yw + kp.ZB_L, ztz + dz), (yw + kp.ZB_L, ztz - 0.2 + dz), (yw, ztz - 0.68 + dz),
            (yw, kp.Z0 + dz), (kp.TY0, kp.Z0 + dz), (kp.TY0, zt + dz)]


fig, (a1, a2) = plt.subplots(2, 1, figsize=(17.0, 13.6)); fig.patch.set_facecolor("#edf0f5")
PR = dict(fontsize=13, arrowprops=dict(arrowstyle="-", lw=0.9, color="#333"))
# --- А: на болте, висит на ленте ровно ---
obshchee(a1); zc = bl.Z_BOB + 0.06
kor = [(bl.Y_V - 1.95, zt), (bl.Y_V - 1.95, bl.Z_VG), (bl.Y_V - 1.1, bl.Z_VG - bl.V_KON), (bl.Y_V - 1.1, zc), (bl.Y_B0 - 0.1, zc), (bl.Y_B0 - 0.1, kp.Z0), (yi, kp.Z0), (yi, zr)] + zad(0.0)
a1.add_patch(Polygon(kor, **TEL)); a1.add_patch(Polygon([(bl.Y_V + 1.1, zc), (bl.TY1_N, zc), (bl.TY1_N, bl.Z_VG), (bl.Y_V + 1.95, bl.Z_VG), (bl.Y_V + 1.1, bl.Z_VG - bl.V_KON)], **TEL))
a1.add_patch(Rectangle((bl.Y_B0, bl.Z_LN + 1.2), bl.Y_B1 - bl.Y_B0, bl.Z_BOB - bl.Z_LN - 1.2, **USH)); vint(a1, bl.Z_VG, bl.V_KON)
a1.set_title("Тележка А — на болте: винт стягивает тележку с ушками ленты", fontsize=16, fontweight="bold"); a1.set_ylabel("высота над плитой грифа, мм")
a1.annotate("головка винта сидит в тележке,\nрезьба — в бобышке и ушках", xy=(bl.Y_V + 1.3, bl.Z_VG - 0.4), xytext=(9.5, 23.6), **PR)
a1.annotate("тележка стоит на ушке:\nопускается только вместе с лентой", xy=(3.0, kp.Z0), xytext=(9.5, 19.6), **PR)
a1.annotate("кончик винта %.2f,\nнажата до упора — %.2f" % (bl.Z_VK, bl.Z_VK - bl.opuskanie(bl.Y_V, kp.TH_M)), xy=(bl.Y_V, bl.Z_VK), xytext=(9.5, 16.6), **PR)
a1.annotate("над доской 0,02–0,25 мм:\nтележка висит на ленте", xy=(1.5, zs), xytext=(-18.0, 24.4), **PR)
a1.text(-18.0, 13.1, "У краёв хода (дальше ±17,5 мм) лента лежит\nна звёздочке или ролике и вниз не идёт —\nщелчка там не будет (расчёт).", fontsize=13.5, color="#c0392b")
# --- Б: плавающая, лежит на доске и наклонена вместе с ней ---
obshchee(a2); dz = -kp.ZAZ_T; yk = bl.Y_V - bl.R_KAR
korb = [(bl.TY1_N, zt + dz), (bl.TY1_N, bl.Z_KAR + dz), (yk, bl.Z_KAR + dz), (yk, zr + dz)] + zad(dz)
a2.add_patch(Polygon([pov(q, kp.A0) for q in korb], **TEL)); vint(a2, bl.Z_VGF, 1.2)
a2.set_title("Тележка Б — плавающая: к ленте не привинчена, лента при нажатии стоит", fontsize=16, fontweight="bold"); a2.set_ylabel("высота над плитой грифа, мм")
a2.annotate("крыша сплошная, над головкой 0,5 мм;\nдо головки %.2f мм, нажата до упора — %.2f" % (bl.Z_KAR + dz + (bl.Y_V - kp.Y_OS) * kp.A0 - bl.Z_VGF, bl.Z_KAR - bl.opuskanie(bl.Y_V, kp.TH_M) - bl.Z_VGF),
            xy=(bl.Y_V, bl.Z_KAR + dz + 0.3), xytext=(9.5, 24.2), **PR)
a2.annotate("карман Ø4,1 под головку винта:\nголовка возит тележку вбок", xy=(bl.Y_V + 1.9, bl.Z_VGF - 0.2), xytext=(9.5, 21.4), **PR)
a2.annotate("винт закручен до упора головки\nв бобышку и только скрепляет ушки;\nкончик %.2f, не движется" % (bl.Z_VGF - bl.V_L), xy=(bl.Y_V + 1.0, 19.0), xytext=(9.5, 17.6), **PR)
a2.annotate("тележка лежит ступенькой на доске,\nкак в напечатанной пробе", xy=(0.3, zs + dz + 0.25), xytext=(-18.0, 24.4), **PR)
a2.annotate("зуб в пазу доски:\nвверх не снимается", xy=(yw + 0.4, ztz + dz - 0.25), xytext=(-18.0, 17.2), **PR)
a2.text(-18.0, 13.1, "Карман открыт вниз и вперёд: тележка\nнадевается на головку винта сверху,\nвместе с доской.", fontsize=13.5, color="#1a1d24")
for a in (a1, a2):
    a.annotate("доска-клавиша\n(в покое)", xy=(-2.5, 19.9), xytext=(-18.0, 21.0), **PR); a.annotate("лента", xy=(-1.5, bl.Z_LN + 0.2), xytext=(-18.0, 15.4), **PR)
    a.annotate("столбик ролика %.1f" % bl.Z_STOLB, xy=(5.9, 15.0), xytext=(9.5, 14.2), **PR)
os.makedirs(os.path.join(H, "maket", "img"), exist_ok=True); fig.tight_layout(); fig.savefig(os.path.join(H, "maket", "img", "m3_dve_telezhki.png"), dpi=95, facecolor=fig.get_facecolor()); print("нарисовано")
