# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 18 (11.12.2026, 14.12 — нажатие): разрезы корпуса платформы — кожухи моторов и их низ под грифом — и нажатия тележки.
# Слова владельца: «давай в корпус двигатели, чтобы было эстетично и красиво, чтобы только тележки были видны».
# Вход: stl_shema2/ (cad_14), stl_nakladki/ (cad_4), stl_platforma/blok_lenta_x2_korpus.npz (platforma_6_ugly.py). Платформа у деки (толкатель вдвинут).
# Выход: img/korpus_razrezy.png.   Запуск: python cad_18_korpus_kartinki.py  (venv .venv-b123d)
import os, sys, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S; IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
VYD = " — выдвинут"; SD = S.PLAT_SD
CV = (("Бок", (0.42, 0.47, 0.56)), ("Бут", (0.78, 0.62, 0.38)), ("Дно", (0.20, 0.21, 0.24)), ("Короб", (0.80, 0.81, 0.84)), ("Толкатель 1", (0.20, 0.47, 0.85)), ("Толкатель 2", (0.33, 0.62, 0.93)), ("Крышка", (0.72, 0.85, 0.98)),
      ("Гриф", (0.13, 0.13, 0.15)), ("Кожух", (0.45, 0.50, 0.60)), ("Низ кожуха", (0.33, 0.62, 0.93)), ("Стенка", (0.85, 0.35, 0.30)))
CVP = (("klavisha", (0.25, 0.60, 0.35)), ("knopka", (0.25, 0.35, 0.90)), ("shtok", (0.92, 0.92, 0.95)), ("derzhatel", (0.95, 0.70, 0.30)), ("bokovina", (0.62, 0.65, 0.72)), ("zhgut", (0.85, 0.25, 0.25)), ("provod", (0.95, 0.55, 0.10)), ("vtulka", (0.95, 0.90, 0.35)), ("bolt_doski", (0.55, 0.56, 0.60)),
       ("vint_telezhki", (0.55, 0.56, 0.60)), ("telezhka", (0.80, 0.60, 0.25)), ("flazhok", (0.85, 0.30, 0.30)), ("lenta", (0.93, 0.45, 0.15)), ("vint_motora", (0.55, 0.56, 0.60)), ("motor", (0.62, 0.63, 0.66)), ("perehodnik", (0.75, 0.80, 0.90)),
       ("shtyk", (0.75, 0.88, 0.80)), ("platforma", (0.75, 0.88, 0.80)), ("salazki", (0.72, 0.62, 0.85)), ("dno", (0.93, 0.70, 0.35)), ("doska", (0.35, 0.45, 0.80)), ("ugolok", (0.86, 0.74, 0.55)), ("stolbik", (0.86, 0.74, 0.55)),
       ("zvezdochka", (0.70, 0.80, 0.45)), ("rolik", (0.82, 0.83, 0.86)))


def cvet(nm, tab, zap): return next((c for k, c in tab if k in nm), zap) if tab is CVP else next((c for k, c in tab if nm.startswith(k)), zap)


nab = []
for k, pref in (("nakladki", "detal"), ("shema2", "shema2")):
    for st in open(os.path.join(H, "stl_" + k, "SPISOK.txt"), encoding="utf-8").read().splitlines():
        if not st.startswith(pref + "_"): continue
        f, nm = [x.strip() for x in st.split(" — ", 1)]
        if nm.endswith(VYD) or nm.startswith(("Место", "Мотор", "Салазки", "Шестерня")): continue
        nab.append((nm, trimesh.load(os.path.join(H, "stl_" + k, f)), cvet(nm, CV, (0.7, 0.7, 0.7))))
PL = np.load(os.path.join(H, "stl_platforma", S.PLAT_FAJL), allow_pickle=False)
for i, nm in enumerate(str(x) for x in PL["imena"]): nab.append(("платформа: " + nm, trimesh.Trimesh(PL["v%d" % i] + np.array([0.0, SD, 0.0]), PL["f%d" % i], process=True), cvet(nm, CVP, (0.80, 0.80, 0.82))))


def sech(ax, origin, normal, osi, okno, filtr=None, spisok=None):
    """сечение всех деталей плоскостью; okno = (a0, a1, b0, b1) — рисуются только детали, попадающие в окно; filtr(имя) — какие детали брать; spisok — свой набор вместо общего"""
    for nm, m, c in (nab if spisok is None else spisok):
        if filtr is not None and not filtr(nm): continue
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


mx, mz, mr = S.MOT_PL; yp0, yp1 = S.Y_K_NPZ[0] + SD, S.PLAT_KOR_NPZ[0] + SD; yd0, yd1 = S.PLAT_KOR_NPZ[1] + SD, S.Y_K_NPZ[1] + SD; yb = [y_ + SD for y_ in S.KOZH_BOB[2]]; Zk = S.KOZH_Z; xv = S.KOZH_BOB[1]; K = S.KLAV
ztel = max(m.vertices[:, 2].max() for nm, m, _ in nab if "платформа: telezhka" in nm); edet = lambda nm: any(k in nm for k in ("telezhka", "flazhok"))
fig = plt.figure(figsize=(18, 33)); gs = fig.add_gridspec(4, 2, height_ratios=[1.0, 1.25, 1.2, 1.2]); a1 = fig.add_subplot(gs[0, :]); a2 = fig.add_subplot(gs[1, 0]); a3 = fig.add_subplot(gs[1, 1]); a4 = fig.add_subplot(gs[2, 0]); a5 = fig.add_subplot(gs[2, 1])
gs3 = gs[3, :].subgridspec(1, 3, width_ratios=[1.0, 1.0, 0.9]); a6 = fig.add_subplot(gs3[0, 0]); a7 = fig.add_subplot(gs3[0, 1]); a8 = fig.add_subplot(gs3[0, 2])
# --- вдоль грифа через ось мотора: оба кожуха, между ними доски-клавиши и тележки (тележки — в сечении по оси грифа)
sech(a1, [mx, 0, 0], [1, 0, 0], [1, 2], (yp0 - 30, 494, -31, 41), lambda nm: not edet(nm)); sech(a1, [0.0, 0, 0], [1, 0, 0], [1, 2], (yp0 - 30, 494, -31, 41), edet)
ym = 0.5 * (S.PLAT_KR[1] + S.PLAT_FLANEC) + SD
for y_ in (ym, yp1 + yd0 - ym): a1.text(y_, mz, "мотор\nØ%.0f" % (2 * mr), fontsize=12, ha="center", va="center")
podpis(a1, "кожух моторов:\nгранёная крышка, стенка %.1f мм" % S.KOZH_T, (yp0 + 14, Zk - 0.7), (yp0 + 2, 35)); podpis(a1, "на виду только доски-клавиши и тележки\n(между кожухами %.1f мм, шаг тележек 14 мм)" % (yd0 - yp1), (0.5 * (yp1 + yd0), ztel + 0.3), (0.5 * (yp1 + yd0), 35))
podpis(a1, "стенка кожуха у пальцев: под ней столбик\nролика, валы к звёздочкам и стенка кнопки", (yd0 + 0.8, 20.5), (yd0 + 36, 35)); podpis(a1, "салазки мотора", (S.PLAT_KR[0] + SD + 1.2, 16.0), (yp0 - 16, 16))
podpis(a1, "низ кожуха у порожка —\nвыступ под руку", (yp0 + 20, S.Z_TN + 4), (yp0 + 6, -24)); podpis(a1, "рука держит здесь: под тележками\nтолько пол платформы %.0f мм и гриф %.0f мм" % (S.PLAT_POL, S.PL_T), (0.5 * (yp1 + yd0), -2.6), (0.5 * (yp1 + yd0), -18))
podpis(a1, "низ кожуха у деки — широкий конец\nтолкателя (кожух привинчен к нему)", (yd0 + 16, S.Z_TN + 4), (yd0 + 10, -25)); a1.text(482, 6, "дека", fontsize=13, color="white", ha="center", va="center")
razmer(a1, (yp0, 29.5), (yp1, 29.5), "%.1f" % (yp1 - yp0), (0, 0)); a1.set_title(("Вдоль грифа через ось мотора платформы (x = %.1f; тележки — по оси грифа), платформа у деки" % mx).replace(".", ","), fontsize=14); a1.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)"); a1.set_ylabel("высота, мм (0 — верх плиты грифа)")
# --- поперёк грифа через моторы и винты кожуха
sech(a2, [0, yb[0], 0], [0, 1, 0], [0, 2], (-54, 54, -31, 41))
for zx in (-1, 1): a2.text(zx * mx, mz, "мотор\nØ%.0f" % (2 * mr), fontsize=12, ha="center", va="center")
podpis(a2, "кожух: верх %.1f мм над грифом —\nна %.1f мм выше тележек" % (Zk, Zk - ztel), (12, Zk - 0.7), (18, 36.0)); podpis(a2, "плита грифа %.0f × %.0f" % (S.GW, S.PL_T), (-12, -1.0), (-41, -18))
podpis(a2, "низ кожуха: плечи по бокам плиты,\nскосы %.1f мм; в торец упирается рука" % S.KOZH_FN, (-4, -9), (-17, -27)); podpis(a2, "винт M3×10 снизу во втулку:\nпол платформы зажат между\nбобышкой кожуха и плечом низа", (xv, 0.5), (33, -24))
podpis(a2, "широкий пол платформы\nпод моторами", (-30.0, 0.5), (-36, 36.0))
razmer(a2, (-S.KOZH_X, 29.5), (S.KOZH_X, 29.5), "%.1f" % (2 * S.KOZH_X), (-12, 0)); razmer(a2, (47, S.Z_TN), (47, Zk), "%.1f" % (Zk - S.Z_TN), (3.5, 0))
a2.set_title("Поперёк грифа через моторы и винты кожуха", fontsize=14); a2.set_xlabel("поперёк грифа, мм"); a2.set_ylabel("высота, мм")
# --- поперёк грифа по оси ленты узла 1: доска-клавиша, лента, боковины и наружные стенки
sech(a3, [0, SD + 0.0, 0], [0, 1, 0], [0, 2], (-54, 54, -31, 41))
podpis(a3, "тележка: палец лежит на её верхе,\n%.2f мм от низа грифа" % (ztel + S.PL_T), (0, ztel - 0.6), (-6, 36.0)); podpis(a3, "доска-клавиша", (-14, K["Z0"] + 1.2), (-40, 29)); podpis(a3, "лента на звёздочке\nи ролике", (10, 17.6), (38, 28))
podpis(a3, "боковина блока (в габарите 52 мм)\nи наружная стенка %.1f мм: закрывает\nокна под концы лент" % S.ST_T, (S.ST_X[0] + 0.4, 8.0), (30, -12)); podpis(a3, "гриф %.0f × %.0f: под тележками\nтолько он и пол %.0f мм" % (S.GW, S.PL_T, S.PLAT_POL), (-10, -1.0), (-24, -18))
razmer(a3, (-S.ST_X[1], -25.0), (S.ST_X[1], -25.0), "%.1f" % (2 * S.ST_X[1]), (0, 0))
a3.set_title("Поперёк грифа по оси ленты: доска-клавиша, стенки по бокам", fontsize=14); a3.set_xlabel("поперёк грифа, мм")
# --- нажатие: вдоль грифа через кнопку узла 1, в покое и при щелчке
xk = -3.5; yos, zos = SD + K["Y_OS"], K["Z0"]; okn = (SD - 17.0, SD + 10.5, 5.0, 28.5)
def povorot(m, a, dz=0.0):
    q = m.copy(); q.apply_translation([0, 0, -dz]); q.apply_transform(trimesh.transformations.rotation_matrix(-a, [1, 0, 0], point=[0, yos, zos])); return q
def sostoyanie(th):
    r = []
    for nm, m, c in nab:
        b = m.bounds
        if b[1][1] < okn[0] or b[0][1] > okn[1]: continue
        if nm == "платформа: klavisha1": m = povorot(m, th)
        elif nm in ("платформа: telezhka1", "платформа: lenta_flazhok_A1", "платформа: lenta_flazhok_B1", "платформа: vint_telezhki1") and th > 0: m = povorot(m, th - K["A0"], K["ZAZ_T"])
        elif nm == "платформа: shtok1": m = m.copy(); m.apply_translation([0, -K["PLECHO"] * th, 0])
        r.append((nm, m, c))
    return r
for a, th, ttl in ((a4, 0.0, "В покое: тележка висит на ленте в %.2f мм над доской" % K["ZAZ_T"]), (a5, K["TH"], "Нажато до щелчка: доска повернулась на %.2f°, шток вдавлен на %.2f мм" % (np.degrees(K["TH"]), K["PLECHO"] * K["TH"]))):
    sech(a, [xk, 0, 0], [1, 0, 0], [1, 2], okn, spisok=sostoyanie(th)); a.plot([yos], [zos], "o", color="k", ms=5); a.set_title(ttl.replace(".", ","), fontsize=14); a.set_xlabel("вдоль грифа, мм (порожек слева)")
podpis(a4, "тележка", (SD + 3.5, ztel - 0.6), (SD + 5.0, 27.0)); podpis(a4, "доска-клавиша: качается\nна заднем нижнем ребре", (yos, zos), (SD - 11.5, 25.5)); podpis(a4, "палка доски", (SD - 4.3, 15.0), (SD + 4.5, 12.0))
podpis(a4, "кнопка 6 × 3 × 4,3\nна стенке держателя", (SD - 7.6, 13.3), (SD - 12.5, 8.0)); podpis(a4, "торец кожуха: стенка\nкнопки проходит под ним", (yp1 - 0.7, 19.0), (SD - 13.0, 20.5)); a4.set_ylabel("высота, мм (0 — верх плиты грифа)")
podpis(a5, "палец давит на тележку:\nона села на доску", (SD + 0.3, ztel - 0.4), (SD + 3.0, 27.0)); podpis(a5, "палка вдавила шток\nкнопки — щелчок", (SD - 5.1, 13.3), (SD + 4.5, 10.0)); podpis(a5, "передний край доски\nопустился на %.2f мм" % ((2.3 - K["Y_OS"]) * K["TH"]), (SD + 2.2, K["Z0"] + 0.4), (SD + 5.0, 16.0))
# --- крепление доски (перенесено из макета 14.12): разрез вдоль грифа по болту и поперёк грифа через язычок
xb = -8.3; sech(a6, [xb, 0, 0], [1, 0, 0], [1, 2], okn); a6.set_title("Крепление доски: вдоль грифа по болту (x = −8,3)", fontsize=14); a6.set_xlabel("вдоль грифа, мм (порожек слева)"); a6.set_ylabel("высота, мм (0 — верх плиты грифа)")
podpis(a6, "болт М2 × 8 спереди,\nмежду ветвями ленты", (SD - 0.6, 10.6), (SD + 5.5, 14.0)); podpis(a6, "втулка с буртиком\nходит в щели язычка", (SD - 2.1, 12.6), (SD + 5.0, 20.5)); podpis(a6, "язычок доски", (SD - 4.2, 15.0), (SD - 10.5, 21.5))
podpis(a6, "бобышка под болт —\nконсоль над жгутом проводов", (SD - 8.0, 8.0), (SD - 10.5, 26.0)); podpis(a6, "жгут проводов", (SD - 3.0, 2.8), (SD + 5.5, 6.5))
sech(a7, [0, SD - 4.0, 0], [0, 1, 0], [0, 2], (-22.0, 8.0, 0.0, 24.0)); a7.set_title("Поперёк грифа через язычок доски", fontsize=14); a7.set_xlabel("поперёк грифа, мм")
podpis(a7, "язычок со щелью:\nвставляется сверху", (-10.6, 14.2), (-15.5, 21.5)); podpis(a7, "левый столбик\nна консоли", (-12.9, 8.0), (-18.5, 12.0)); podpis(a7, "правый столбик\nот пола", (-1.2, 6.0), (4.0, 11.0))
podpis(a7, "втулка на болте", (-8.3, 10.6), (-3.0, 3.0)); podpis(a7, "жгут проводов\nпроходит под консолью", (-12.0, 2.8), (-14.5, 5.8)); podpis(a7, "доска-клавиша", (0.0, 19.8), (3.0, 22.5))
# --- опора доски на боковине (14.12, владелец: «просто один под наклоном, и у балки наклон»; потом: «Да, сделай зацеп»): разрез вдоль грифа сквозь боковину
sech(a8, [25.2, 0, 0], [1, 0, 0], [1, 2], (SD - 8.5, SD + 5.5, 14.5, 24.5)); a8.plot([yos], [zos], "o", color="k", ms=5); a8.set_title("Опора доски на боковине (x = 25,2)", fontsize=14); a8.set_xlabel("вдоль грифа, мм (порожек слева)")
podpis(a8, "доска лежит на кромке опоры;\nзацеп доски упёрт в неё сзади", (yos - 0.15, zos - 0.3), (SD - 4.6, 23.3)); podpis(a8, "опора — одна наклонная\nплощадка, 5°", (SD - 2.5, 18.42), (SD - 4.3, 15.6)); podpis(a8, "мостик к столбу:\nперемычка замкнута", (SD + 2.9, 17.25), (SD + 2.6, 15.4)); podpis(a8, "низ доски со скосом\nк переднему краю", (SD + 0.6, 19.1), (SD + 2.3, 23.0))
plt.tight_layout(); plt.savefig(os.path.join(IMG, "korpus_razrezy.png"), dpi=88); plt.close(); print("картинка: img/korpus_razrezy.png")
