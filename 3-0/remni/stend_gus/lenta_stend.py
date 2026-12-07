# -*- coding: utf-8 -*-
r"""Стенд-проба ЛЕНТЫ вместо нити: строго 52 мм, ход ±21 (07.12.2026, идея и эскизы владельца). Вид сверху: всё на плите, ось звёздочки вертикальная.
- ОДНА лента, только со стороны звёздочки: хвост вниз в канале → четверть оборота по звёздочке → верхняя прямая → конец ленты зацеплен за ЗУБ ТЕЛЕЖКИ
  у её правого края (x = центр + 3.3). Второго ролика и второго хвоста нет — у края хода тележка заезжает туда, где он был.
- К звёздочке тележку лента ТЯНЕТ, от звёздочки ТОЛКАЕТ (на сжатие) — это и проверяем. Сзади ленту на верхней прямой подпирает планка,
  снаружи — стенка тележки и рельс.
- Звёздочка Ø10 с подкладкой Ø12.6 внизу (8 зубьев стоят на подкладке — печать подкладкой на стол без поддержки) и ручкой на x = −18.8;
  наружная направляющая 45° — до −26.0. Упоры тележки на ±21.4. Нижний край ленты — гребёнка (вырезы под зубья), верхний ряд — дырки под зуб тележки.
- Стенд — PLA (стол 148); ленты — PETG (стол 149): ширина 8 / 10 / 12, толщина 0.2 / 0.4 (+ 12 × 0.6); растяжение на Ø10 ≈ 2 / 4 / 6 %. Печать плашмя.
  Нижний край — гребёнка под зубья звёздочки, ряд дырок под зуб тележки — 5 от нижнего края; первая дырка — у самого конца.
Что смотрим: толкает ли лента тележку до правого упора, не выгибается ли; не проскакивает ли по звёздочке; держит ли один зуб; белеет ли лента.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python lenta_stend.py → stl_lenta/ls_*.stl (стол 148 в 2-0/make_3mf.py)
"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl_lenta"); os.makedirs(OUT, exist_ok=True)
R, N = 5.0, 8                                 # звёздочка Ø10, 8 зубьев
W_L, T_B, Z0 = 12.0, 2.4, 2.4                 # лента на ребре, плита, пол
TOOTH_T, TOOTH_Z, TOOTH_H = 1.5, 1.6, 0.9     # зуб звёздочки: по окружности, по высоте, радиально (дырка 2 × 2)
HOLE_Z = 5.0                                  # ряд дырок под зуб тележки — 5 от нижнего края ленты (есть и в ленте шириной 8)
NOTCH = 1.9                                   # нижний ряд — открытые вырезы снизу 2 × 1.9 (гребёнка) под зубья звёздочки
PAD_R, PAD_T = 6.3, 0.9                       # 07.12 (владелец): подкладка-диск внизу звёздочки — зубья стоят на ней, печать без поддержки;
                                              # лежит в углублении плиты вровень с полом, лента едет по ней ребром
PIN_R, BORE_R = 2.0, 2.2
GW = 1.0                                      # толщина направляющих
RG = R + TOOTH_H + 0.3                        # внутренняя грань направляющей вокруг звёздочки
XS = -(26.0 - RG - GW)                        # ось звёздочки: направляющая ровно до −26
TRAVEL, STOP = 21.0, 21.4                     # ход и упоры
CAR_L, CAR_W = 8.5, 4.0
T_MAIN = 0.2


def geom(t):
    rn = R + t / 2; p = 2 * math.pi * rn / N
    return rn, p


RN, P = geom(T_MAIN)
Y_IN = R                                      # внутренняя грань ленты на верхней прямой
Y_PL = R + TOOTH_H + 0.35                     # стенка тележки — за зубьями звёздочки
Y_RAIL = Y_PL + CAR_W + 0.25
TOOTH_DX = round(TRAVEL + XS + 0.3 + TOOTH_T / 2 + 0.05, 2)                     # зуб тележки правее центра: при −21 ещё на прямой
BAR_X = math.sqrt((R + TOOTH_H + 0.4) ** 2 - (R - 2.0) ** 2) + 0.3
TAIL = 2 * TRAVEL + 50.0                      # канал хвоста вниз


def kr(x, y, r):
    return Pos(x, y) * Circle(r)


def pr(x0, x1, y0, y1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)


def ext(face, z0, h):
    return Pos(0, 0, z0) * extrude(face, h)


def osnova():
    y_lo = -TAIL - 3
    b = Pos(0, (Y_RAIL + 1.6 + y_lo) / 2, T_B / 2) * Box(52.0, Y_RAIL + 1.6 - y_lo, T_B)          # плита ровно 52
    H = W_L + 0.01
    b += ext(pr(-26, 26, Y_RAIL, Y_RAIL + 1.6), Z0 - 0.01, W_L + 2.0)                             # рельс тележки
    for s in (-1, 1):                                                                              # упоры тележки
        x0 = s * (STOP + CAR_L / 2)
        b += ext(pr(*sorted((x0, s * 26.0)), Y_PL + 0.5, Y_RAIL + 0.01), Z0 - 0.01, W_L + 2.0)
    b += ext(pr(XS + BAR_X, 25.0, Y_IN - 2.0, Y_IN - 0.25), Z0 - 0.01, H)                        # подпор верхней прямой
    arc = (kr(XS, 0, RG + GW) - kr(XS, 0, RG)) & pr(XS - (RG + GW + 1), XS - 0.707 * RG, 0, RG + GW + 1)   # наружная дуга 45° (верх свободен)
    b += ext(arc, Z0 - 0.01, H)
    xo = XS - RG                                                                                  # наружная стенка хвоста
    b += ext(pr(xo - GW, xo, y_lo + 1, 0.01), Z0 - 0.01, H)
    xi = XS - (RN - T_MAIN / 2 - 0.3)                                                             # внутренняя стенка хвоста — ниже звёздочки
    b += ext(pr(xi, xi + GW, y_lo + 1, -(R + 1.0)), Z0 - 0.01, H)
    b -= Pos(XS, 0, Z0 - PAD_T - 0.25) * Cylinder(PAD_R + 0.3, PAD_T + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))   # углубление под подкладку
    b += Pos(XS, 0, Z0 - PAD_T - 0.26) * Cylinder(PIN_R, W_L + PAD_T - 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


def zvezdochka(x=0.0):
    z_p0 = Z0 - PAD_T - 0.05; z_r0 = Z0 - 0.05                    # подкладка (верх на 0.05 ниже пола), над ней тело Ø10
    r = Pos(0, 0, z_p0) * Cylinder(PAD_R, PAD_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    r += Pos(0, 0, z_r0 - 0.01) * Cylinder(R, W_L + 0.25, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_r0 = Z0 + 0.2
    for i in range(N):                                           # зубья стоят на подкладке: от неё до 1.6 над полом
        r += Rot(0, 0, 360.0 * i / N) * Pos(R + TOOTH_H / 2 - 0.01, 0, Z0 - 0.06 + (TOOTH_Z + 0.06) / 2) * (Box(TOOTH_H + 0.02, TOOTH_T, TOOTH_Z + 0.06)
             - Pos(TOOTH_H / 2, 0, TOOTH_Z / 2) * Rot(0, 45, 0) * Box(0.6, TOOTH_T + 1, 0.6))
    r += Pos(0, 0, z_r0 + W_L - 0.01) * Cylinder(4.5, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))     # диск-ручка
    r += Pos(3.4, 0, z_r0 + W_L + 3.0 - 0.01) * Cylinder(1.1, 7.0, align=(Align.CENTER, Align.CENTER, Align.MIN))   # кривошип (мимо сквозного отверстия)
    r -= Pos(0, 0, z_p0 - 1) * Cylinder(BORE_R, PAD_T + W_L + 20, align=(Align.CENTER, Align.CENTER, Align.MIN))   # 07.12 (владелец): сквозное — без потолка, печать без поддержки
    return Pos(x, 0, 0) * r


def telezhka(xc=0.0):
    zc = Z0 + HOLE_Z
    k = Pos(xc, Y_PL + CAR_W / 2, Z0 + 0.2 + (W_L + 2.4) / 2) * Box(CAR_L, CAR_W, W_L + 2.4)
    k += Pos(xc, Y_PL + CAR_W / 2 - 0.6, Z0 + W_L + 3.4) * Box(CAR_L, CAR_W + 1.2, 1.6)            # флажок — толкать пальцем; только в сторону ленты (наружный бок ровный — печать на нём без поддержки)
    k += Pos(xc + TOOTH_DX, (Y_PL + Y_IN + 0.05) / 2, zc) * Box(TOOTH_T, Y_PL - Y_IN - 0.05 + 0.02, TOOTH_Z)   # зуб — в первую дырку ленты
    return k


def lenta(t, w=W_L):                           # печать плашмя: x — вдоль (x = 0 — конец у тележки), y — ширина w (нижний край y = −w/2), z — толщина
    rn, p = geom(t)
    L = (TOOTH_DX + 1.5) + (TRAVEL + TOOTH_DX - XS) + math.pi / 2 * rn + 8.0    # от зуба при +21 до звёздочки + четверть + хвост 8 (при +21)
    L += 2 * TRAVEL                                                                       # запас на ход
    s = Pos(L / 2, 0, t / 2) * Box(L, w, t)
    x = 1.5
    while x < L - 1.5:
        if x < 1.5 + 1.5 * p: s -= Pos(x, -w / 2 + HOLE_Z, t / 2) * Box(2.0, 2.0, t + 2)   # 07.12 (владелец): под зуб тележки — только 2 дырки у конца (рабочая + запасная)
        s -= Pos(x, -w / 2 + NOTCH / 2 - 0.5, t / 2) * Box(2.0, NOTCH + 1.0, t + 2)        # нижний край — вырезы под зубья звёздочки
        x += p
    return s, L, p


if __name__ == "__main__":
    o, z = osnova(), zvezdochka(XS)
    bad = 0
    v = (o & z).volume if (o & z) else 0
    if v > 0.01: bad += 1; print("  основа × звёздочка %.3f" % v)
    for xc in (-TRAVEL, 0.0, TRAVEL):
        k = telezhka(xc)
        for b_, bn in ((o, "основа"), (z, "звёздочка")):
            v = (k & b_).volume if (k & b_) else 0
            if v > 0.01: bad += 1; print("  тележка x=%+.0f × %s %.3f" % (xc, bn, v))
    if -TRAVEL + TOOTH_DX - TOOTH_T / 2 < XS + 0.3: bad += 1; print("  при −21 зуб тележки сходит с прямой")
    if telezhka(STOP + 0.05).distance_to(o) > 0.001 or telezhka(-STOP - 0.05).distance_to(o) > 0.001: bad += 1; print("  упоры не держат")
    ob, kb = o.bounding_box(), telezhka(TRAVEL).bounding_box()
    print("СТЕНД ЛЕНТЫ 52 (одна лента): %s | ширина %.1f, звёздочка на %.1f, ход ±%.0f (упоры ±%.1f), тележка до %.2f, зуб тележки на +%.2f от центра" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, ob.size.X, XS, TRAVEL, STOP, kb.max.X, TOOTH_DX))
    parts = {"ls_osnova": o, "ls_zvezdochka": zvezdochka(), "ls_telezhka": Rot(-90, 0, 0) * telezhka(0)}   # звёздочка — подкладкой на стол
    for w, t in ((8, 0.2), (8, 0.4), (10, 0.2), (10, 0.4), (12, 0.2), (12, 0.4), (12, 0.6)):   # 07.12 (владелец): ленты разной ширины и толщины — PETG
        s, L, p = lenta(t, w); parts["ls_lenta_w%02d_t%02d" % (w, round(t * 10))] = s
        print("лента %2d × %.1f: длина %.1f, шаг дырок %.3f, растяжение на Ø10 %.0f %%" % (w, t, L, p, 100 * t / (2 * R)))
    for f in os.listdir(OUT):
        if f.startswith("ls_"): os.remove(os.path.join(OUT, f))
    for n, q in parts.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
        export_stl(q, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    asm = os.path.join(OUT, "_sborka")
    os.makedirs(asm, exist_ok=True)
    for f in os.listdir(asm): os.remove(os.path.join(asm, f))
    for n, q in (("osnova", o), ("zvezdochka", z), ("karetka", telezhka(0))):
        export_stl(q, os.path.join(asm, n + ".stl"))
    t, rn = T_MAIN, RN; L = lenta(t)[1]; x_end = TOOTH_DX + 1.5         # лента при тележке в середине: от конца у тележки влево
    pts = [(x_end, rn)] + [(XS + rn * math.cos(math.radians(a)), rn * math.sin(math.radians(a))) for a in range(90, 181, 6)]
    used = (x_end - XS) + math.pi / 2 * rn
    pts.append((XS - rn, -(L - used)))
    band = None
    for p0, p1 in zip(pts[:-1], pts[1:]):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; l = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
        seg = Pos((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, Z0 + W_L / 2) * Rot(0, 0, a) * Box(l + 0.05, t, W_L)
        band = seg if band is None else band + seg
    export_stl(band, os.path.join(asm, "lenta.stl"))
    print("готово")
