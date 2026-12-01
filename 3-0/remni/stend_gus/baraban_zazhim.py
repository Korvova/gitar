# -*- coding: utf-8 -*-
r"""Демо: крепление троса к барабану винтом (01.12.2026, идея владельца). Барабан Ø9 (klepka4), наружная юбка толще — 2.5;
трос из канавки посередине уходит в наклонную дырочку Ø0.8 и выходит на наружный торец юбки, там обматывается вокруг винта М1.4 × 3
под шайбой Ø3 (М2 не влезает: головка с шайбой вылезла бы за гриф 52, а резьба — в квадратный штык). Винт — напротив плоской грани штыка.
Фиксатор шестерни на торце штыка — меньше (Ø6), чтобы не мешал винту. Ось барабана — z (для показа). → asm_zazhim/*.stl"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_zazhim"); os.makedirs(A, exist_ok=True)
R, CORE_W, T_IN, T_OUT, R_FL = 4.5, 3.4, 0.6, 2.5, 5.3
SQ = 4.6 + 0.3
R_SCR, PHI_SCR, PHI_HOLE = 4.0, 0.0, -32.0   # винт на r 4.0 напротив грани; выход дырочки — рядом


def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rod(p0, p1, r):
    v = Vector(*p1) - Vector(*p0)
    return Pos(*p0) * Solid.make_cylinder(r, v.length, Plane(origin=(0, 0, 0), z_dir=v.normalized()))


def pol(r, phi, z):
    return (r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi)), z)


z_core0, z_core1 = 0.0, CORE_W
baraban = CZ(R, z_core0, z_core1)
for i in range(5):
    z = 0.3 + 0.7 * i
    baraban -= CZ(R + 1, z - 0.22, z + 0.22) - CZ(R - 0.25, z - 1, z + 1)
baraban += CZ(R_FL, -T_IN, 0.01) + CZ(R_FL, z_core1 - 0.01, z_core1 + T_OUT)          # тонкая юбка у мотора, толстая снаружи
baraban -= Box(SQ, SQ, 30)                                                              # квадратный паз под штык
z_face = z_core1 + T_OUT
hole = rod(pol(R - 0.25, PHI_HOLE + 25, CORE_W / 2), pol(R_SCR, PHI_HOLE, z_face + 0.5), 0.4)   # из канавки посередине — на торец юбки
baraban -= hole
baraban -= CZ(0.55, z_face - 2.4, z_face + 1, *pol(R_SCR, PHI_SCR, 0)[:2])             # резьба М1.4 (саморезом)
vint = CZ(1.5, z_face, z_face + 0.3, *pol(R_SCR, PHI_SCR, 0)[:2]) + CZ(1.25, z_face + 0.3, z_face + 1.2, *pol(R_SCR, PHI_SCR, 0)[:2])
vint += CZ(0.7, z_face - 2.4, z_face, *pol(R_SCR, PHI_SCR, 0)[:2])
vint -= Pos(*pol(R_SCR, PHI_SCR, z_face + 1.2)) * Box(0.4, 2.0, 0.8)
shtyk = Box(4.6, 4.6, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -8)))
fiks = CZ(3.0, z_face, z_face + 1.0) - CZ(1.1, z_face - 1, z_face + 2)                  # фиксатор Ø6 (был Ø8)
# трос: виток в канавке посередине → в дырочку → на торец → вокруг винта под шайбой
tros = Part()
n = 30
zc = 0.3 + 0.7 * 2
for i in range(n):
    a0, a1 = 200 + 340 * i / n, 200 + 340 * (i + 1) / n
    tros += rod(pol(R - 0.1, a0, zc), pol(R - 0.1, a1, zc), 0.2)
tros += rod(pol(R - 0.1, 200 + 340, zc), pol(R - 0.25, PHI_HOLE + 25, CORE_W / 2), 0.2)
tros += rod(pol(R - 0.25, PHI_HOLE + 25, CORE_W / 2), pol(R_SCR, PHI_HOLE, z_face + 0.15), 0.2)
cx, cy, _ = pol(R_SCR, PHI_SCR, 0)
prev = pol(R_SCR, PHI_HOLE, z_face + 0.15)
for i in range(13):
    a = math.radians(-150 + 300 * i / 12)
    p = (cx + 1.0 * math.cos(a), cy + 1.0 * math.sin(a), z_face + 0.15)
    tros += rod(prev, p, 0.2); prev = p
for n_, p in (("baraban", baraban), ("vint", vint), ("shtyk", shtyk), ("fiks", fiks), ("tros", tros)):
    export_stl(p, os.path.join(A, n_ + ".stl"), tolerance=0.005, angular_tolerance=0.05)
print("ок: юбка %.1f, винт М1.4 на r %.1f, шайба до r %.1f (у барабана на оси ±20.4 → x до %.1f, гриф 52 = ±26)" % (T_OUT, R_SCR, R_SCR + 1.5, 20.4 + R_SCR + 1.5))
