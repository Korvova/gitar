# -*- coding: utf-8 -*-
r"""Демо v4 (01.12, владелец: «почему нельзя прямо в центр ролика?»): установочный винт М2 × 2 (DIN 916, без шляпки)
радиально в середину барабана; трос заходит в ту же дырку, винт прижимает его к плоской грани штыка и стопорит барабан.
Барабан Ø10 (а не Ø9): от поверхности до грани штыка 2.55 → трос 0.4 + винт 2.0 — верх винта на 0.1 выше дна канавки (почти вровень).
Юбки тонкие, оси барабана и ролика ±20.2 → юбки до ±26.0 (гриф 52), крепления троса на тележке ±19.5 — ход ±21 сохраняется. → asm_zazhim/*_centr.stl"""
import math, os
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "asm_zazhim")
R, CORE_W, T_FL, R_FL, SQ = 5.0, 3.4, 0.6, 5.8, 4.9
def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
def rod(p0, p1, r):
    v = Vector(*p1) - Vector(*p0); return Pos(*p0) * Solid.make_cylinder(r, v.length, Plane(origin=(0, 0, 0), z_dir=v.normalized()))
b = CZ(R, 0, CORE_W)
for i in range(5):
    z = 0.3 + 0.7 * i
    b -= CZ(R + 1, z - 0.22, z + 0.22) - CZ(R - 0.25, z - 1, z + 1)
b += CZ(R_FL, -T_FL, 0.01) + CZ(R_FL, CORE_W - 0.01, CORE_W + T_FL)
b -= Box(SQ, SQ, 30)
zc = 0.3 + 0.7 * 2                                                       # середина барабана (средний виток)
b -= Pos(0, 0, zc) * Rot(0, 90, 0) * Cylinder(0.85, R + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))   # М2 (Ø1.7 саморезом) по +x, напротив грани
r_tip = SQ / 2 + 0.4                                                     # трос 0.4 на грани штыка (2.45)
grub = Pos(0, 0, zc) * Rot(0, 90, 0) * Pos(0, 0, r_tip) * Cylinder(1.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
grub -= Pos(r_tip + 2.0, 0, zc) * Box(0.6, 0.5, 2.4)
shtyk = Box(4.6, 4.6, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -8)))
tros = Part(); n = 30
for i in range(n):
    a0, a1 = math.radians(14 + 332 * i / n), math.radians(14 + 332 * (i + 1) / n)
    tros += rod((4.9 * math.cos(a0), 4.9 * math.sin(a0), zc), (4.9 * math.cos(a1), 4.9 * math.sin(a1), zc), 0.2)
tros += rod((4.9 * math.cos(math.radians(14)), 4.9 * math.sin(math.radians(14)), zc), (4.6, 0, zc), 0.2) + rod((4.6, 0, zc), (2.55, 0, zc), 0.2) + rod((2.65, 0, zc), (2.65, 1.2, zc), 0.2)
for n_, p in (("baraban_centr", b), ("grub_centr", grub), ("shtyk_centr", shtyk), ("tros_centr", tros)):
    export_stl(p, os.path.join(A, n_ + ".stl"), tolerance=0.005, angular_tolerance=0.05)
print("ок: верх винта r %.2f, дно канавки r %.2f (выше на %.2f)" % (r_tip + 2.0, R - 0.25, r_tip + 2.0 - (R - 0.25)))
