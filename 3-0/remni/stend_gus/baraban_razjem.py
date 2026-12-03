# -*- coding: utf-8 -*-
r"""03.12 (владелец: «попроще, может ролик из двух частей»): барабан из двух половин, разъём по перегородке.
Середина нити лежит между половинками в мелкой канавке (хорда через верх перегородки); половинки на штыке сжимает
фиксатор (шайба + потайной М2 в торец штыка) к уступу — нить зажата по всей хорде. Винта на нити и тоннеля нет.
Каждая половинка печатается плашмя разъёмом на стол (торец ровный). → baraban_razjem/*.stl, сцена blender_baraban_razjem.py
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python baraban_razjem.py
"""
import math, os
from build123d import *
import klepka4 as k4
import nasadka_demo as nd

OUT = os.path.join(k4.HERE, "baraban_razjem"); os.makedirs(OUT, exist_ok=True)
CY, BB = k4.CY, k4.BB
R, Z, RF, RD = k4.R_DR, k4.Z_M, k4.R_FLD, k4.R_DR + 0.6
W2, YF, TD = k4.CORE_W / 2, k4.Y_FL, k4.T_DIV / 2
YA, RN = k4.Y_ANC, 0.2
SQ = nd.SQ + 2 * nd.SQ_CLR
A_IN, A_OUT = 35.0, -35.0                    # нить входит в разъём у 35° и выходит у −35° (хорда ~6.4 мм)
GR = 0.25                                    # канавка 0.25 в каждой половинке — нить Ø0.4 сжата на 0.1


def chord_pts(n=12):                         # хорда по разъёму (y = 0) от края перегородки до края
    p0 = (RD * math.cos(math.radians(A_IN)), RD * math.sin(math.radians(A_IN)))
    p1 = (RD * math.cos(math.radians(A_OUT)), RD * math.sin(math.radians(A_OUT)))
    return [(p0[0] + (p1[0] - p0[0]) * i / n, 0.0, Z + p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]


def half(s):                                 # s = −1 половинка у мотора (к уступу), +1 — у фиксатора
    h = CY(R, *sorted((s * 0.0, s * W2)), 0, Z) + CY(RF, *sorted((s * W2, s * YF)), 0, Z) + CY(RD, *sorted((0.0, s * TD)), 0, Z)
    h -= Pos(0, 0, Z) * Box(SQ, 30, SQ)
    pts = chord_pts()
    for p0, p1 in zip(pts[:-1], pts[1:]):    # канавка под нить по хорде в торце разъёма
        h -= k4._rod((p0[0], 0, p0[2]), (p1[0], 0, p1[2]), RN + 0.05)
    return h


def tube(pts):
    t = Part()
    for p0, p1 in zip(pts[:-1], pts[1:]): t += k4._rod(p0, p1, RN)
    for p in pts: t += Pos(*p) * Sphere(RN)
    return t


def arc(y, a0, a1, r=R + RN, n=30):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, Z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def nit():                                   # отсек A (y −1.1) по часовой к 35°, через край перегородки в разъём, по хорде, наружу у −35°, отсек B дальше
    c = chord_pts()
    a = arc(-YA, 200, A_IN + 2)
    b = arc(YA, A_OUT - 2, -200)
    return tube(a + [(c[0][0] + 0.1, -0.3, c[0][2]), c[0]] + c[1:] + [(c[-1][0] + 0.1, 0.3, c[-1][2])] + b)


shaft = Pos(0, 0, Z) * Box(nd.SQ, 2 * YF + 2, nd.SQ)
parts = {"polovina_motor": half(-1), "polovina_fiks": half(1), "nit": nit(), "shtyk": shaft}
for n, p in parts.items():
    export_stl(p, os.path.join(OUT, n + ".stl"), tolerance=0.005, angular_tolerance=0.1)
print("готово", OUT)
