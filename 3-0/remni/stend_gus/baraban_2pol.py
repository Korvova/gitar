# -*- coding: utf-8 -*-
r"""03.12 (идея владельца, рисунок): барабан из двух одинаковых половинок + разделитель-диск между ними.
Половинка = юбка Ø11.6 x 0.6 + втулка Ø10 (отсек 1.6) + дырка вдоль оси во втулке (сверху открыта щелью) сквозь юбку;
на краю юбки - 2 щели. Нить (своя у каждой половинки) с втулки уходит в дырку, по наружной стороне юбки - через 2 щели, узелок на конце.
Разделитель - диск Ø11.2 x 0.6 с квадратом. Сборка на штыке: половинка, разделитель, половинка, фиксатор.
Габарит как у прежнего барабана: |y| <= 2.5. Печать: половинка юбкой на стол, разделитель плашмя - без поддержки.
"""
import math, os
from build123d import *
import klepka4 as k4
import nasadka_demo as nd

OUT = os.path.join(k4.HERE, "baraban_2pol"); os.makedirs(OUT, exist_ok=True)
CY, BB = k4.CY, k4.BB
R, Z, RF, RD = k4.R_DR, k4.Z_M, k4.R_FLD, k4.R_DR + 0.6
TD, W2, YF = k4.T_DIV / 2, k4.CORE_W / 2, k4.Y_FL
SQ = nd.SQ + 2 * nd.SQ_CLR
RH, DH, RP = 4.4, 0.35, 0.8           # 03.12 (владелец, рисунок): выемка Ø1.6 сверху (со стороны разделителя) до середины отсека, открыта сбоку; в её дне дырка Ø0.7 сквозь юбку - печать без поддержки
YM = TD + (W2 - TD) / 2               # середина отсека по оси
A_S1, A_S2, SW, SD = 22.0, 40.0, 0.5, 0.6
RN = 0.2


def P(r, a, y):
    return (r * math.cos(math.radians(a)), y, Z + r * math.sin(math.radians(a)))


def half(s):
    h = CY(R, *sorted((s * TD, s * W2)), 0, Z) + CY(RF, *sorted((s * W2, s * YF)), 0, Z)
    h -= Pos(0, 0, Z) * Box(SQ, 30, SQ)
    h -= CY(RP, *sorted((s * (TD - 0.1), s * YM)), RH, Z)                                                   # выемка: от разделителя до середины, сбоку открыта
    h -= CY(DH, *sorted((s * (YM - 0.01), s * (YF + 1))), RH, Z)                                          # дырка из дна выемки насквозь через юбку
    for a in (A_S1, A_S2):
        h -= Pos(*P(RF, a, s * (W2 + 0.3))) * Rot(0, -a, 0) * Box(2 * SD, 2, SW)
    return h


def razdelitel():
    return CY(RD, -TD, TD, 0, Z) - Pos(0, 0, Z) * Box(SQ, 30, SQ)


def tube(pts):
    t = Part()
    for p0, p1 in zip(pts[:-1], pts[1:]):
        t += k4._rod(p0, p1, RN)
    for p in pts:
        t += Pos(*p) * Sphere(RN)
    return t


def nit(s):
    ym, yo, yi, yc = s * (YM - RN - 0.05), s * (YF + RN), s * (W2 - RN), s * (W2 + 0.3)
    pts = [P(R + RN, 360 - 360 * i / 40, ym) for i in range(37)]
    pts += [P(R + RN, 4, ym), P(R - 0.2, 0, ym), P(RH, 0, ym), P(RH, 0, yo),
            P(RF - SD / 2, A_S1 - 6, yo), P(RF - SD / 2, A_S1, yc), P(RF - SD / 2, A_S1 + 6, yi),
            P(RF - SD / 2, A_S2 - 6, yi), P(RF - SD / 2, A_S2, yc), P(RF - SD / 2, A_S2 + 5, yo)]
    return tube(pts) + Pos(*P(RF - SD / 2, A_S2 + 9, yo)) * Sphere(0.45)


shaft = Pos(0, 0, Z) * Box(nd.SQ, 2 * YF + 2, nd.SQ)
parts = {"polovina_motor": half(-1), "polovina_fiks": half(1), "razdelitel": razdelitel(),
         "nit_motor": nit(-1), "nit_fiks": nit(1), "shtyk": shaft}
for n, p in parts.items():
    export_stl(p, os.path.join(OUT, n + ".stl"), tolerance=0.005, angular_tolerance=0.1)
print("готово", OUT)
