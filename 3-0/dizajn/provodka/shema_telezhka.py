# -*- coding: utf-8 -*-
r"""Разрез тележки на ленте через ось винта (12.12.2026): как тележка крепится к ушкам ленты. Размеры — из blok.py и klavisha_proba.py.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python shema_telezhka.py → blok/img/b5_telezhka.png
"""
import os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import klavisha_proba as kp, blok as bl

H = os.path.dirname(os.path.abspath(__file__))
zs = kp.Z1 + kp.ZAZ_T; zr = zs + kp.ST_H; zt = zs + kp.T_KR; yw = kp.Y_Z - kp.RAIL_Z; ztz = kp.Z_PZ1 - kp.ZB_UP
def pov(p, a=kp.A0):                                                                                     # доска в покое повёрнута передним краем вверх
    y, z = p[0] - kp.Y_OS, p[1] - kp.Z0; return (kp.Y_OS + y * math.cos(a) - z * math.sin(a), kp.Z0 + y * math.sin(a) + z * math.cos(a))
fig, a = plt.subplots(figsize=(16, 9)); fig.patch.set_facecolor("#edf0f5")
TEL = dict(fc="#b08d57", ec="k", lw=1.0)
a.add_patch(Rectangle((-2.5, bl.Z_LN), 5.0, 0.4, fc="#8e6bb0", ec="none"))                               # лента
a.add_patch(Rectangle((2.5, bl.Z_LN), 3.8, 0.4, fc="#6d4a93", ec="k", lw=0.6)); a.add_patch(Rectangle((2.5, bl.Z_LN + 0.4), 3.8, 0.8, fc="#a585c4", ec="k", lw=0.6))   # ушки А и Б
a.add_patch(Rectangle((bl.Y_B0, bl.Z_LN + 1.2), bl.Y_B1 - bl.Y_B0, bl.Z_BOB - bl.Z_LN - 1.2, fc="#a585c4", ec="k", lw=0.6))                                            # бобышка
dos = [(kp.Y_Z, kp.Z0), (kp.Y_SKN, kp.Z0), (kp.Y_P, kp.Z0 + kp.SK_N), (kp.Y_P, kp.Z1), (kp.Y_Z, kp.Z1), (kp.Y_Z, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZ1), (kp.Y_Z + kp.PZ_GL, kp.Z_PZD), (kp.Y_Z, kp.Z_PZ0)]
a.add_patch(Polygon([pov(p) for p in dos], fc="#1f8a3c", ec="k"))                                        # доска-клавиша
zc = bl.Z_BOB + 0.06
kor = [(kp.TY0, zt), (bl.Y_V - 1.95, zt), (bl.Y_V - 1.95, bl.Z_VG), (bl.Y_V - 1.1, bl.Z_VG - bl.V_KON), (bl.Y_V - 1.1, zc), (bl.Y_B0 - 0.1, zc), (bl.Y_B0 - 0.1, kp.Z0),
       (kp.Y_P + kp.RAIL_P, kp.Z0), (kp.Y_P + kp.RAIL_P, zr), (kp.ST_Y1, zr), (kp.ST_Y1, zs), (kp.ST_Y0, zs), (kp.ST_Y0, zr), (yw, zr),
       (yw, ztz), (yw + kp.ZB_L, ztz), (yw + kp.ZB_L, ztz - 0.2), (yw, ztz - 0.68), (yw, kp.Z0), (kp.TY0, kp.Z0)]
a.add_patch(Polygon(kor, **TEL))                                                                          # тележка: часть сечения позади винта
a.add_patch(Polygon([(bl.Y_V + 1.1, zc), (bl.TY1_N, zc), (bl.TY1_N, bl.Z_VG), (bl.Y_V + 1.95, bl.Z_VG), (bl.Y_V + 1.1, bl.Z_VG - bl.V_KON)], **TEL))   # и перемычка перед винтом; гнездо и выемка головки спереди открыты
a.add_patch(Rectangle((bl.Y_B0, bl.Z_LN + 1.2), bl.Y_B1 - bl.Y_B0, bl.Z_BOB - bl.Z_LN - 1.2, fc="#a585c4", ec="k", lw=0.6))
a.add_patch(Polygon([(bl.Y_V - 1.0, bl.Z_VK), (bl.Y_V + 1.0, bl.Z_VK), (bl.Y_V + 1.0, bl.Z_VG - bl.V_KON), (bl.Y_V + 1.9, bl.Z_VG), (bl.Y_V - 1.9, bl.Z_VG), (bl.Y_V - 1.0, bl.Z_VG - bl.V_KON)], fc="#c3c7cc", ec="k"))   # винт
a.add_patch(Rectangle((2.95, 12.0), 3.1, bl.Z_STOLB - 12.0, fc="#5b6270", ec="k")); a.add_patch(Rectangle((2.95, bl.Z_STOLB), 3.1, 16.7 - bl.Z_STOLB, fc="none", ec="#c0392b", ls="--", lw=1.3))   # столбик ролика
a.axhline(-2.0, color="#555", lw=0.8)
P = dict(fontsize=12, arrowprops=dict(arrowstyle="-", lw=0.9, color="#333")); XL, XR = -8.0, 8.4
a.annotate("винт М2 × 5 с потайной головкой:\nголовка утоплена в крышу на %.1f мм" % (zt - bl.Z_VG), xy=(bl.Y_V + 1.2, bl.Z_VG - 0.3), xytext=(XR, 23.4), **P)
a.annotate("гнездо в толстой стенке тележки,\nв нём бобышка ушка Б: винт режет в ней резьбу,\nрезьбы %.1f мм — гайка не нужна" % (bl.Z_BOB - bl.Z_LN), xy=(bl.Y_B1 - 0.4, bl.Z_BOB - 0.8), xytext=(XR, 20.6), **P)
a.annotate("ушки ленты А и Б внахлёст, сбоку от ленты;\nтележка стоит на ушке Б", xy=(bl.Y_B1 - 0.2, bl.Z_LN + 0.7), xytext=(XR, 18.3), **P)
a.annotate("кончик винта %.2f; при нажатии до упора кнопки %.2f" % (bl.Z_VK, bl.Z_VK - bl.opuskanie(bl.Y_V, kp.TH_M)), xy=(bl.Y_V, bl.Z_VK), xytext=(XR, 16.9), **P)
a.annotate("передний столбик ролика: надо %.1f\n(красный пунктир — сейчас 16,7)" % bl.Z_STOLB, xy=(6.0, bl.Z_STOLB - 0.6), xytext=(XR, 14.6), color="#c0392b", **P)
a.annotate("крыша 1,2 мм + ступенька 0,4 мм:\nступенькой тележка давит на доску", xy=(0.3, zs + 0.2), xytext=(XL + 3.0, 24.6), ha="right", **P)
a.annotate("зуб в пазу доски:\nтележка не снимается вверх", xy=(yw + 0.4, ztz - 0.2), xytext=(XL, 21.6), ha="right", **P)
a.annotate("доска-клавиша (в покое передний\nкрай приподнят на 0,26 мм)", xy=(-1.5, 20.0), xytext=(XL, 19.4), ha="right", **P)
a.annotate("лента", xy=(-1.0, bl.Z_LN + 0.2), xytext=(XL, 17.3), ha="right", **P)
a.text(-6.6, zt + 0.12, "верх тележки %.2f над плитой грифа — %.2f от её низа" % (zt, zt + 2.0), fontsize=12, color="#1a1d24", ha="right")
a.plot([-21, 7.2], [zt, zt], color="#1a1d24", lw=0.8, ls=":")
a.set_title("Тележка на ленте, разрез через винт: крепление к ушкам ленты как в узле ленты, без гайки", fontsize=16, fontweight="bold")
a.set_xlim(-21, 25); a.set_ylim(11.5, 26.2); a.set_aspect("equal"); a.set_xlabel("вдоль грифа, мм (0 — ось ленты)"); a.set_ylabel("высота над плитой грифа, мм"); a.grid(alpha=0.25)
os.makedirs(os.path.join(H, "blok", "img"), exist_ok=True); fig.tight_layout(); fig.savefig(os.path.join(H, "blok", "img", "b5_telezhka.png"), dpi=110, facecolor=fig.get_facecolor()); print("нарисовано")
