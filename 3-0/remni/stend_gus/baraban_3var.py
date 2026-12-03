# -*- coding: utf-8 -*-
r"""03.12: три варианта крепления середины троса на барабане Ø10 (с перегородкой) — демо для владельца.
1 — тоннель под перегородкой (2 радиальные дырки Ø0.8 в отсеки + канал под перегородкой), без винтов;
2 — тоннель + установочный М2 × 2 (плоский торец, DIN 913) сверху в тоннель — прижимает нить ко дну тоннеля;
3 — как сейчас (21.36): нить в радиальную дырку Ø1.7, винт М2 × 2 прижимает её к грани штыка.
Верхний ряд — целиком, нижний — разрез по плоскости дырок. → baraban_var/*.stl; сцена blender_baraban_3var.py → baraban_3var.blend
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python baraban_3var.py
"""
import math, os
from build123d import *
import klepka4 as k4
import nasadka_demo as nd

OUT = os.path.join(k4.HERE, "baraban_var"); os.makedirs(OUT, exist_ok=True)
CY, BB = k4.CY, k4.BB
R, Z, RF, RD = k4.R_DR, k4.Z_M, k4.R_FLD, k4.R_DR + 0.6     # барабан 5, ось 14, юбки 5.8, перегородка 5.6
YA = k4.Y_ANC                                                # отсеки — нить на y = ±1.1
RT = 3.4                                                     # тоннель на радиусе 3.4 (грань штыка 2.4, поверхность 5)
RN = 0.2                                                     # нить Ø0.4
SQ = nd.SQ + 2 * nd.SQ_CLR


def drum_core():
    d = CY(R, -k4.CORE_W / 2, k4.CORE_W / 2, 0, Z) + CY(RF, -k4.Y_FL, -k4.CORE_W / 2, 0, Z) + CY(RF, k4.CORE_W / 2, k4.Y_FL, 0, Z)
    d += CY(RD, -k4.T_DIV / 2, k4.T_DIV / 2, 0, Z)
    return d - Pos(0, 0, Z) * Box(SQ, 30, SQ)


def radial(r, x0, y, L=4.0):                                  # дырка вдоль +x от радиуса x0
    return Pos(x0, y, Z) * Rot(0, 90, 0) * Cylinder(r, L, align=(Align.CENTER, Align.CENTER, Align.MIN))


def v1():
    d = drum_core()
    for y in (-YA, YA): d -= radial(0.4, RT, y)
    return d - Pos(RT, 0, Z) * Rot(90, 0, 0) * Cylinder(0.4, 2 * YA)


def v2():
    return v1() - radial(0.85, RT, 0)                         # резьба М2 (Ø1.7) сверху в тоннель, сквозь перегородку


def v3():
    return k4.baraban(0)


def vint(x0, x1):                                             # установочный М2: Ø2, шлиц сверху
    v = Pos(x0, 0, Z) * Rot(0, 90, 0) * Cylinder(1.0, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return v - Pos(x1, 0, Z) * Box(1.0, 0.4, 2.4)


def tube(pts):
    t = Part()
    for p0, p1 in zip(pts[:-1], pts[1:]):
        t += k4._rod(p0, p1, RN)
    for p in pts: t += Pos(*p) * Sphere(RN)
    return t


def arc(y, a0, a1, r=R + RN, n=24):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, Z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def nit12():                                                  # отсек A: виток к 0°, вниз в дырку, под перегородкой, вверх, отсек B дальше по ходу
    return tube(arc(-YA, 160, 0) + [(RT, -YA, Z), (RT, YA, Z)] + arc(YA, 0, -160))


def nit3():                                                   # в вырез перегородки, в дырку к грани штыка и обратно — под винтом
    g = SQ / 2 + RN
    return tube(arc(-YA, 160, 8) + [(R + RN, -0.35, Z), (g, -0.35, Z), (g, 0.35, Z), (R + RN, 0.35, Z)] + arc(YA, -8, -160))


shaft = Pos(0, 0, Z) * Box(nd.SQ, 2 * k4.Y_FL, nd.SQ)
cut = BB(-20, 20, -20, 20, -5, Z)                             # разрез: оставить низ (z < оси) — видно дырки и нить
parts = {
    "v1_baraban": v1(), "v1_nit": nit12(),
    "v2_baraban": v2(), "v2_nit": nit12(), "v2_vint": vint(RT + RN, RT + RN + 2.0),
    "v3_baraban": v3(), "v3_nit": nit3(), "v3_vint": vint(SQ / 2 + 2 * RN, SQ / 2 + 2 * RN + 2.0),
    "shtyk": shaft,
}
for n, p in parts.items():
    export_stl(p, os.path.join(OUT, n + ".stl"), tolerance=0.005, angular_tolerance=0.1)
    if True:
        export_stl(p & (BB(-20, 20, -20, 20, -5, Z + RN + 0.01) if "nit" in n else cut), os.path.join(OUT, n + "_razrez.stl"), tolerance=0.005, angular_tolerance=0.1)
print("готово", OUT)
