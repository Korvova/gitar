# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 18 (11.12.2026): разрезы корпуса платформы — кожухи моторов и их низ под грифом.
# Слова владельца: «давай в корпус двигатели, чтобы было эстетично и красиво, чтобы только тележки были видны».
# Вход: stl_shema2/ (cad_14), stl_nakladki/ (cad_4), stl_platforma/blok_lenta_x2_korpus.npz (platforma_6_ugly.py). Платформа у деки (толкатель вдвинут).
# Выход: img/korpus_razrezy.png.   Запуск: python cad_18_korpus_kartinki.py  (venv .venv-b123d)
import os, sys, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S; IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
VYD = " — выдвинут"; SD = S.PLAT_SD
CV = (("Бок", (0.42, 0.47, 0.56)), ("Бут", (0.78, 0.62, 0.38)), ("Дно", (0.20, 0.21, 0.24)), ("Короб", (0.80, 0.81, 0.84)), ("Толкатель 1", (0.20, 0.47, 0.85)), ("Толкатель 2", (0.33, 0.62, 0.93)), ("Крышка", (0.72, 0.85, 0.98)),
      ("Гриф", (0.13, 0.13, 0.15)), ("Кожух", (0.45, 0.50, 0.60)), ("Низ кожуха", (0.33, 0.62, 0.93)))
CVP = (("telezhka", (0.80, 0.60, 0.25)), ("remen", (0.10, 0.10, 0.12)), ("gnezdo", (0.10, 0.10, 0.12)), ("motor", (0.62, 0.63, 0.66)), ("perehodnik", (0.75, 0.80, 0.90)), ("shtyk", (0.75, 0.88, 0.80)),
       ("dno_i_kronshtejn", (0.93, 0.70, 0.35)), ("korob", (0.90, 0.90, 0.92)), ("balka", (0.93, 0.70, 0.35)))


def cvet(nm, tab, zap): return next((c for k, c in tab if k in nm), zap) if tab is CVP else next((c for k, c in tab if nm.startswith(k)), zap)


nab = []
for k, pref in (("nakladki", "detal"), ("shema2", "shema2")):
    for st in open(os.path.join(H, "stl_" + k, "SPISOK.txt"), encoding="utf-8").read().splitlines():
        if not st.startswith(pref + "_"): continue
        f, nm = [x.strip() for x in st.split(" — ", 1)]
        if nm.endswith(VYD) or nm.startswith(("Место", "Мотор", "Салазки", "Шестерня")): continue
        nab.append((nm, trimesh.load(os.path.join(H, "stl_" + k, f)), cvet(nm, CV, (0.7, 0.7, 0.7))))
PL = np.load(os.path.join(H, "stl_platforma", "blok_lenta_x2_korpus.npz"), allow_pickle=False)
for i, nm in enumerate(str(x) for x in PL["imena"]): nab.append(("платформа: " + nm, trimesh.Trimesh(PL["v%d" % i] + np.array([0.0, SD, 0.0]), PL["f%d" % i], process=True), cvet(nm, CVP, (0.80, 0.80, 0.82))))


def sech(ax, origin, normal, osi, okno):
    """сечение всех деталей плоскостью; okno = (a0, a1, b0, b1) — рисуются только детали, попадающие в окно"""
    for nm, m, c in nab:
        b = m.bounds
        if b[1][osi[0]] < okno[0] or b[0][osi[0]] > okno[1]: continue
        try:
            sec = m.section(plane_origin=origin, plane_normal=normal)
            if sec is None: continue
            pl, T = sec.to_2D()
        except Exception: continue
        for pg in pl.polygons_full:
            for ring, fc in [(pg.exterior, c)] + [(h, "white") for h in pg.interiors]:
                xy = np.array(ring.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(q[:, osi], closed=True, facecolor=fc, edgecolor="k", lw=0.6))
    ax.set_xlim(okno[0], okno[1]); ax.set_ylim(okno[2], okno[3]); ax.set_aspect("equal"); ax.grid(alpha=0.22)


def podpis(ax, txt, t, g, fs=12.5): ax.annotate(txt.replace(".", ","), t, g, fontsize=fs, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.96), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0))


def razmer(ax, a, b, txt, sm=(0, 0)):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color="0.25", lw=1.1)); ax.text(0.5 * (a[0] + b[0]) + sm[0], 0.5 * (a[1] + b[1]) + sm[1], txt.replace(".", ","), fontsize=12, ha="center", va="center", color="0.15", bbox=dict(fc="white", ec="none", alpha=0.9, pad=1.5))


mx, mz, mr = S.MOT_PL; yp0, yp1 = S.Y_K_NPZ[0] + SD, S.PLAT_KOR_NPZ[0] + SD; yd0, yd1 = S.PLAT_KOR_NPZ[1] + SD, S.Y_K_NPZ[1] + SD; yb = [y_ + SD for y_ in S.KOZH_BOB[2]]; Zk = S.KOZH_Z
fig = plt.figure(figsize=(18, 17.5)); gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.25], width_ratios=[1.0, 0.82]); a1 = fig.add_subplot(gs[0, :]); a2 = fig.add_subplot(gs[1, 0]); a3 = fig.add_subplot(gs[1, 1])
# --- вдоль грифа через ось мотора: оба кожуха, между ними тележки
sech(a1, [mx, 0, 0], [1, 0, 0], [1, 2], (yp0 - 26, 492, -31, 41))
for y_ in (0.5 * (yp0 + yp1) - 6, 0.5 * (yd0 + yd1) + 6): a1.text(y_, mz, "мотор\nØ%.0f" % (2 * mr), fontsize=12, ha="center", va="center")
podpis(a1, "кожух моторов:\nгранёная крышка, стенка %.1f мм" % S.KOZH_T, (yp0 + 12, Zk - 0.7), (yp0 + 6, 35)); podpis(a1, "на виду только тележки\n(область пальцев %.1f × %.0f мм)" % (yd0 - yp1, S.GW), (0.5 * (yp1 + yd0), 24.0), (0.5 * (yp1 + yd0), 35))
podpis(a1, "стенка кожуха у пальцев: под ней штыки\nк звёздочкам, сразу за ней короб тележек", (yd0 + 0.8, 20.5), (yd0 + 34, 35)); podpis(a1, "кронштейн моторов:\nего обхватывает кожух", (yp0 + 2.9, 7.0), (yp0 - 14, 14))
podpis(a1, "низ кожуха у порожка —\nвыступ под руку", (yp0 + 16, S.Z_TN + 4), (yp0 + 6, -24)); podpis(a1, "рука держит здесь: под тележками\nтолько пол платформы %.0f мм и гриф %.0f мм" % (1, S.PL_T), (0.5 * (yp1 + yd0), -2.6), (0.5 * (yp1 + yd0), -18))
podpis(a1, "низ кожуха у деки — широкий конец\nтолкателя (кожух привинчен к нему)", (yd0 + 14, S.Z_TN + 4), (yd0 + 12, -25)); a1.text(481, 6, "дека", fontsize=13, color="white", ha="center", va="center")
razmer(a1, (yp0, 29.5), (yp1, 29.5), "%.1f" % (yp1 - yp0), (0, 0)); a1.set_title(("Вдоль грифа через ось мотора платформы (x = %.2f), платформа у деки" % mx).replace(".", ","), fontsize=14); a1.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)"); a1.set_ylabel("высота, мм (0 — верх плиты грифа)")
# --- поперёк грифа через моторы и бобышки
sech(a2, [0, yb[0], 0], [0, 1, 0], [0, 2], (-52, 52, -31, 41))
for zx in (-1, 1): a2.text(zx * mx, mz, "мотор\nØ%.0f" % (2 * mr), fontsize=12, ha="center", va="center")
ztel = max(m.vertices[:, 2].max() for nm, m, _ in nab if "telezhka" in nm)
podpis(a2, "кожух: верх %.1f мм над грифом —\nна %.1f мм выше бортиков тележек" % (Zk, Zk - ztel), (12, Zk - 0.7), (16, 36.0)); podpis(a2, "плита грифа %.0f × %.0f" % (S.GW, S.PL_T), (-14, -1.0), (-30, -21))
podpis(a2, "низ кожуха: скосы %.1f мм,\nв торец упирается рука" % S.KOZH_FN, (6, -9), (10, -24)); podpis(a2, "бобышка с втулкой M3,\nвинт M3×8 снизу", (S.KOZH_BOB[1], -1.0), (40, -25))
podpis(a2, "пазуха: тут провода\nмоторов уходят вниз", (-29.8, 2.0), (-38, 36.0))
razmer(a2, (-S.KOZH_X, 29.5), (S.KOZH_X, 29.5), "%.0f" % (2 * S.KOZH_X), (-14, 0)); razmer(a2, (44, S.Z_TN), (44, Zk), "%.1f" % (Zk - S.Z_TN), (2.5, 0))
a2.set_title("Поперёк грифа через моторы и винты кожуха", fontsize=14); a2.set_xlabel("поперёк грифа, мм"); a2.set_ylabel("высота, мм")
# --- вдоль грифа по боковой пазухе: ребро за кронштейном, бобышки, винты
xs = 31.2; sech(a3, [xs, 0, 0], [1, 0, 0], [1, 2], (yp0 - 8, yp1 + 9, -31, 41))
podpis(a3, "ребро кожуха за кронштейном: кронштейн\nзажат между торцом и ребром — так кожух\nтянет и толкает платформу", (yp0 + S.KOZH_ZA + 3.5, 9.5), (yp0 + 26, 35.0)); podpis(a3, "кронштейн\nмоторов", (yp0 + S.KOZH_ZA + 1.2, 14.0), (yp0 - 2.5, 30))
podpis(a3, "бобышки с втулками M3\n(верх под 45°)", (yb[1] - 1.5, 6.5), (yp0 + 19, 15.5)); podpis(a3, "4 винта M3×8 снизу,\nголовки утоплены", (yb[0], -11), (yp0 + 20, -25))
a3.set_title(("Вдоль грифа по боковой пазухе кожуха (x = %.1f)" % xs).replace(".", ","), fontsize=14); a3.set_xlabel("вдоль грифа, мм")
plt.tight_layout(); plt.savefig(os.path.join(IMG, "korpus_razrezy.png"), dpi=88); plt.close(); print("картинка: img/korpus_razrezy.png")
