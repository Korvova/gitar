# -*- coding: utf-8 -*-
r"""Стенд «клёпка» с ЛЕНТОЙ PETG вместо ремня TPU (07.12.2026, владелец: «как канатный с ТПУ, только вместо ТПУ лента из педж»).
Вид сверху: всё на плите, оси вертикальные, лента стоит на ребре. Строго 52 мм, ход ±21.
- Лента 0.4 × 5 (на концах ушки до 9 мм с дыркой под зуб тележки), КОЛЬЦОМ через тележку: оба конца надеты верхними дырками на один зуб тележки (нахлёст) — замкнутая петля,
  звёздочка (слева) тянет её в обе стороны; ролик справа гладкий. PETG не тянется — длина по средней линии; 3 ленты: в размер, −0.3, +0.3.
- Звёздочка цепляет дырки ПО ЦЕНТРУ ленты: зубья по её нижнему краю (печать нижним краем на стол — без поддержки), сама стоит
  на подставке Ø7 (владелец) — уже ролика, низ ленты огибает её. Зуб тележки — в свою верхнюю дырку (по одной на концах):
  у края хода стык заезжает на звёздочку, и зубья не сталкиваются.
- Оси на ±20.15 (по зубьям звёздочки — до −25.9). У края хода зуб тележки на 0.85 за касательной: путь ленты длиннее всего на ~0.01 мм.
- Шаг дырок подогнан, чтобы длина петли = целому числу шагов (гребёнка у стыка не сбивается): радиус роликов 4.93.
Что смотрим: нет ли провиса / заклинивания у краёв, не проскакивает ли по звёздочке, держит ли зуб тележки стык, легко ли ходит пальцем.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python lenta_kolco.py → stl_lenta/lk_*.stl (столы 150 PLA, 151 PETG в 2-0/make_3mf.py)
"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl_lenta"); os.makedirs(OUT, exist_ok=True)
T, W_L = 0.4, 5.0                              # 07.12 (владелец): лента 0.4 × 5
W_TAB, TAB_L = 9.0, 3.5                        # на концах — ушко вверх до 9 мм длиной 3.5: в нём дырка под зуб тележки
XA, N, N_LOOP = 20.15, 8, 28                   # оси ±20.15; 8 зубьев; в петле 28 шагов
P = 4 * XA / (N_LOOP - N)                      # шаг: 4·XA + N·P = N_LOOP·P
RN = N * P / (2 * math.pi); R = RN - T / 2     # средняя линия по роликам → радиус роликов
L_LOOP = N_LOOP * P
T_B, Z0 = 2.4, 2.4
TOOTH_T, TOOTH_Z, TOOTH_H = 1.9, 2.2, 0.9      # 07.12 (владелец: мелкие печатались бугорками): зуб звёздочки крупнее — по окружности, по высоте, радиально
CT_T, CT_Z = 1.5, 1.6                          # зуб тележки (как был)
Z_ROT0 = Z0 + 1.7                              # низ звёздочки (подставка основы — как была)
HOLE_ZS, HOLE_ZC = 1.7 + TOOTH_Z / 2, 7.0      # дырки под звёздочку — 2.8 от нижнего края (под зубья по нижнему краю звёздочки); под зуб тележки — 7, в ушках
HOLE_S = (TOOTH_T + 0.4, TOOTH_Z + 0.4)        # дырки под звёздочку 2.3 × 2.6

PED_R = 3.5                                    # подставка под звёздочку (на основе) — уже ролика: низ ленты огибает её
PIN_R, BORE_R = 2.0, 2.2
KN_R = 3.0                                     # ручка звёздочки Ø6 (тоньше — у края хода над ней проходит защёлка) (без кривошипа: у края хода над ней проходит заклёпка)
BARB, BARB_Z = 3.6, 2.4                        # 07.12 (владелец: маленький не держал): защёлка в 1.5 раза больше — 3.6 × 2.4 при дырке 2 × 2 (натянуть)
BARB_D = (BARB - 1.5) / 2 + 0.3                 # глубина ромбика внутрь петли (скосы 45° + площадка 0.3)
CLIP_X = BARB
Y_BOSS = R + 2 * T + 0.05                      # прилив тележки вокруг зуба — вплотную к ушкам (снаружи)
CAR_L, CAR_W = 8.5, 4.0
TRAVEL, STOP = 21.0, 21.2
Y_PL = R + 0.6 + 2 * T + 0.3                  # стенка тележки (как была — рельс основы на месте; зубья звёздочки до R + 0.9 — зазор 0.8)
Y_RAIL = Y_PL + CAR_W + 0.25
END = 1.5                                      # от конца ленты до первой дырки


def ext(face, z0, h):
    return Pos(0, 0, z0) * extrude(face, h)


def pr(x0, x1, y0, y1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)


def osnova():
    y_lo = -(R + 6)
    b = Pos(0, (Y_RAIL + 1.6 + y_lo) / 2, T_B / 2) * Box(52.0, Y_RAIL + 1.6 - y_lo, T_B)          # плита ровно 52
    b += ext(pr(-26, 26, Y_RAIL, Y_RAIL + 1.6), Z0 - 0.01, W_TAB + 2.0)                           # рельс тележки
    for s in (-1, 1):                                                                              # упоры
        x0 = s * (STOP + CAR_L / 2)
        b += ext(pr(*sorted((x0, s * 26.0)), Y_PL + 0.5, Y_RAIL + 0.01), Z0 - 0.01, W_TAB + 2.0)
    b += Pos(-XA, 0, Z0 - 0.01) * Cylinder(PED_R, Z_ROT0 - Z0 + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))   # подставка звёздочки
    for x in (-XA, XA):
        b += Pos(x, 0, Z0 - 0.01) * Cylinder(PIN_R, W_L - 0.2 + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


def zvezdochka(x=0.0):
    z_p0 = Z_ROT0                                                     # стоит на подставке; печать — нижним краем (с зубьями) на стол
    z_top = Z0 + W_L + 0.3
    r = Pos(0, 0, z_p0) * Cylinder(R, z_top - z_p0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for i in range(N):                                                # зубья по нижнему краю — вровень с низом
        r += Rot(0, 0, 360.0 * i / N) * Pos(R + TOOTH_H / 2 - 0.01, 0, z_p0 + TOOTH_Z / 2) * Box(TOOTH_H + 0.02, TOOTH_T, TOOTH_Z)   # без скоса — печатаются чётче

    r += Pos(0, 0, z_top - 0.01) * Cylinder(KN_R, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))          # ручка Ø7 — крутить пальцами
    for i in range(6):                                                                                          # рёбра
        r += Rot(0, 0, 60 * i) * Pos(KN_R + 0.15, 0, z_top + 3.0) * Box(0.7, 0.8, 6.0)
    r -= Pos(0, 0, z_p0 - 1) * Cylinder(BORE_R, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))             # сквозное
    return Pos(x, 0, 0) * r


def rolik(x=0.0):
    r = Pos(0, 0, Z0 + 0.2) * Cylinder(R, W_L + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))   # ниже — под заклёпкой у края хода зазор
    r -= Pos(0, 0, 0) * Cylinder(BORE_R, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Pos(x, 0, 0) * r


def telezhka(xc=0.0):
    k = Pos(xc, Y_PL + CAR_W / 2, Z0 + 0.2 + (W_TAB + 2.4) / 2) * Box(CAR_L, CAR_W, W_TAB + 2.4)
    k += Pos(xc, Y_PL + CAR_W / 2 - 0.6, Z0 + W_TAB + 3.4) * Box(CAR_L, CAR_W + 1.2, 1.6)          # флажок — в сторону ленты (наружный бок ровный)
    k += Pos(xc, (Y_BOSS + Y_PL) / 2, Z0 + (W_L + 0.3 + W_TAB - 0.2) / 2) * Box(4.0, Y_PL - Y_BOSS + 0.02, W_TAB - 0.2 - W_L - 0.3)   # прилив на высоте ушек
    k += Pos(xc, (Y_PL + R) / 2, Z0 + HOLE_ZC) * Box(CT_T, Y_PL - R + 0.02, CT_Z)                          # зуб: сквозь оба ушка
    e = (BARB - CT_T) / 2                                                                     # 07.12 (владелец): защёлка-ромбик без плоского свеса:
    head = make_face(Polyline((xc - CT_T / 2, R + 0.01), (xc + CT_T / 2, R + 0.01), (xc + BARB / 2, R - e), (xc + BARB / 2 - (BARB_D - e), R - BARB_D),
                              (xc - BARB / 2 + (BARB_D - e), R - BARB_D), (xc - BARB / 2, R - e), close=True))   # от зуба расширяется 45° до 2.4, потом сужается 45° —
    k += Pos(0, 0, Z0 + HOLE_ZC - BARB_Z / 2) * extrude(head, BARB_Z)                                         # уступ 2.4 > дырки 2: ушки проскакивают по скосам и цепляются
    return k


def lenta(dl=0.0):                             # печать плашмя: x вдоль, y ширина (нижний край y = −4), z толщина
    L = L_LOOP + 2 * END + dl
    s = Pos(L / 2, 0, T / 2) * Box(L, W_L, T)
    for x0 in (0.0, L - TAB_L):                # ушки на концах
        s += Pos(x0 + TAB_L / 2, W_L / 2 + (W_TAB - W_L) / 2 - 0.01, T / 2) * Box(TAB_L, W_TAB - W_L + 0.02, T)
    for i in range(N_LOOP + 1):                # центральный ряд по всей длине (по сетке от первого конца) — под звёздочку
        x = END + i * P
        if x < L - 1.0: s -= Pos(x, -W_L / 2 + HOLE_ZS, T / 2) * Box(HOLE_S[0], HOLE_S[1], T + 2)
    for x in (END, L - END):                   # верхние дырки — по одной на конце, под зуб тележки
        s -= Pos(x, -W_L / 2 + HOLE_ZC, T / 2) * Box(2.0, 2.0, T + 2)
    return s, L


if __name__ == "__main__":
    o, z, r = osnova(), zvezdochka(-XA), rolik(XA)
    bad = 0
    for a, an, b_, bn in ((o, "основа", z, "звёздочка"), (o, "основа", r, "ролик")):
        v = (a & b_).volume if (a & b_) else 0
        if v > 0.01: bad += 1; print("  %s × %s %.3f" % (an, bn, v))
    for xc in (-TRAVEL, 0.0, TRAVEL):
        k = telezhka(xc)
        for b_, bn in ((o, "основа"), (z, "звёздочка"), (r, "ролик")):
            v = (k & b_).volume if (k & b_) else 0
            if v > 0.01: bad += 1; print("  тележка x=%+.0f × %s %.3f" % (xc, bn, v))
        if xc: print("  x=%+.0f: тележка (с защёлкой) до %s %.2f мм" % (xc, "звёздочки" if xc < 0 else "ролика", k.distance_to(z if xc < 0 else r)))
    d = TRAVEL - XA + CLIP_X / 2               # стык прижат уступом защёлки — лента прямая до её края: насколько это за касательной
    dist = math.hypot(d, RN); a_t = math.atan2(RN, d) - math.acos(RN / dist)
    extra = (math.sqrt(dist ** 2 - RN ** 2) + RN * (a_t + math.pi / 2)) - (math.pi * RN - d)
    ob = o.bounding_box()
    print("СТЕНД ЛЕНТА-КОЛЬЦО 52: %s | ширина %.1f, оси ±%.2f, ролики Ø%.2f, шаг %.3f × %d = петля %.2f, ход ±%.0f (прямой стык за касательной %.2f, путь длиннее на %.3f мм)" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, ob.size.X, XA, 2 * R, P, N_LOOP, L_LOOP, TRAVEL, d, extra))
    parts = {"lk_osnova": o, "lk_zvezdochka": zvezdochka(), "lk_rolik": rolik(), "lk_telezhka": Rot(-90, 0, 0) * telezhka(0)}
    for dl, nm in ((0.0, "0"), (0.3, "p03"), (0.5, "p05")):     # большая защёлка: у края хода путь длиннее на ~0.4 — нужны ленты длиннее
        s, L = lenta(dl); parts["lk_lenta_%s" % nm] = s
        print("лента %s: длина %.2f" % (nm, L))
    for f in os.listdir(OUT):
        if f.startswith("lk_"): os.remove(os.path.join(OUT, f))
    for n, q in parts.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
        export_stl(q, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    asm = os.path.join(OUT, "_sborka_kolco"); os.makedirs(asm, exist_ok=True)
    for f in os.listdir(asm): os.remove(os.path.join(asm, f))
    for n, q in (("osnova", o), ("zvezdochka", z), ("rolik", r), ("telezhka", telezhka(0))):
        export_stl(q, os.path.join(asm, n + ".stl"))
    pts = [(-XA + RN * math.cos(math.radians(a)), RN * math.sin(math.radians(a))) for a in range(90, 271, 6)]   # петля: левая полуокружность
    pts += [(XA + RN * math.cos(math.radians(a)), RN * math.sin(math.radians(a))) for a in range(-90, 91, 6)] + [(-XA, RN)]
    band = None
    for p0, p1 in zip(pts[:-1], pts[1:]):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; l = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
        seg = Pos((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, Z0 + W_L / 2) * Rot(0, 0, a) * Box(l + 0.05, T, W_L)
        band = seg if band is None else band + seg
    band += Pos(0, RN + T, Z0 + W_L / 2) * Box(2 * END, T, W_L)                 # нахлёст концов под тележкой
    band += Pos(0, RN + T / 2, Z0 + (W_L + W_TAB) / 2) * Box(2 * TAB_L, 2 * T, W_TAB - W_L)   # ушки
    export_stl(band, os.path.join(asm, "lenta.stl"))
    print("готово")
