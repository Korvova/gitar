# -*- coding: utf-8 -*-
r"""Демо v2 (01.12, владелец: «а нельзя прямо в ролике дырку?»): трос крепится к барабану БЕЗ винта —
радиальная дырочка Ø0.8 из канавки посередине внутрь квадратного паза, узелок изнутри ложится в кармашек стенки паза,
надетый штык закрывает кармашек — узел не выйдет. Юбки тонкие (0.6), фиксатор прежний. → asm_zazhim/*_uzel.stl"""
import math, os
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "asm_zazhim")
R, CORE_W, T_FL, R_FL, SQ = 4.5, 3.4, 0.6, 5.3, 4.9
def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
b = CZ(R, 0, CORE_W)
for i in range(5):
    z = 0.3 + 0.7 * i
    b -= CZ(R + 1, z - 0.22, z + 0.22) - CZ(R - 0.25, z - 1, z + 1)
b += CZ(R_FL, -T_FL, 0.01) + CZ(R_FL, CORE_W - 0.01, CORE_W + T_FL)
b -= Box(SQ, SQ, 30)
zc = 0.3 + 0.7 * 2                                                      # средний виток
b -= Pos(0, 0, zc) * Rot(0, 90, 0) * Cylinder(0.4, 2 * R + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))  # дырочка по +x (напротив грани)
b -= Pos(SQ / 2 + 0.3, 0, zc) * Box(0.8, 1.6, 1.6)                     # кармашек под узел в стенке паза
shtyk = Box(4.6, 4.6, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -8)))
def rod(p0, p1, r):
    v = Vector(*p1) - Vector(*p0); return Pos(*p0) * Solid.make_cylinder(r, v.length, Plane(origin=(0, 0, 0), z_dir=v.normalized()))
tros = Part(); n = 30
for i in range(n):
    a0, a1 = math.radians(15 + 330 * i / n), math.radians(15 + 330 * (i + 1) / n)
    tros += rod((4.4 * math.cos(a0), 4.4 * math.sin(a0), zc), (4.4 * math.cos(a1), 4.4 * math.sin(a1), zc), 0.2)
tros += rod((4.4 * math.cos(math.radians(15)), 4.4 * math.sin(math.radians(15)), zc), (4.4, 0, zc), 0.2) + rod((4.4, 0, zc), (2.75, 0, zc), 0.2)
tros += Pos(2.75, 0, zc) * Sphere(0.55)                                 # узелок в кармашке
for n_, p in (("baraban_uzel", b), ("shtyk_uzel", shtyk), ("tros_uzel", tros)):
    export_stl(p, os.path.join(A, n_ + ".stl"), tolerance=0.005, angular_tolerance=0.05)
print("ок")
