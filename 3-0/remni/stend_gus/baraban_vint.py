# -*- coding: utf-8 -*-
r"""Демо v3 (01.12, владелец): установочный винт М2 × 2.5 (DIN 916, без шляпки) — заодно стопорит барабан на штыке.
Юбка со стороны мотора толще (2.5); винт вкручивается в неё радиально с края (заподлицо) к плоской грани штыка;
трос из крайнего витка канавки уходит в наклонную дырочку Ø0.8 под винт — винт прижимает трос к грани штыка. → asm_zazhim/*_vint.stl"""
import math, os
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "asm_zazhim")
R, CORE_W, T_FL, T_IN, R_FL, SQ = 4.5, 3.4, 0.6, 2.5, 5.3, 4.9
def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
def rod(p0, p1, r):
    v = Vector(*p1) - Vector(*p0); return Pos(*p0) * Solid.make_cylinder(r, v.length, Plane(origin=(0, 0, 0), z_dir=v.normalized()))
b = CZ(R, 0, CORE_W)
for i in range(5):
    z = 0.3 + 0.7 * i
    b -= CZ(R + 1, z - 0.22, z + 0.22) - CZ(R - 0.25, z - 1, z + 1)
b += CZ(R_FL, -T_IN, 0.01) + CZ(R_FL, CORE_W - 0.01, CORE_W + T_FL)     # толстая юбка у мотора (z < 0), тонкая снаружи
b -= Box(SQ, SQ, 30)
zs = -T_IN / 2                                                          # середина толстой юбки
b -= Pos(0, 0, zs) * Rot(0, 90, 0) * Cylinder(0.85, R_FL + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))   # М2 радиально (Ø1.7 саморезом) по +x — напротив грани
p_in = (R - 0.3, 0.9, 0.3)                                              # вход: крайний виток у юбки, чуть в стороне от винта
p_out = (SQ / 2 + 0.2, 0.0, zs)                                         # под винтом у грани штыка
b -= rod(p_in, p_out, 0.4)
grub = Pos(0, 0, zs) * Rot(0, 90, 0) * Pos(0, 0, SQ / 2 + 0.4) * Cylinder(1.0, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
grub -= Pos(SQ / 2 + 0.4 + 2.5, 0, zs) * Box(0.6, 0.5, 2.4)             # шлиц
shtyk = Box(4.6, 4.6, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -8)))
tros = Part(); n = 30
for i in range(n):
    a0, a1 = math.radians(25 + 320 * i / n), math.radians(25 + 320 * (i + 1) / n)
    tros += rod((4.4 * math.cos(a0), 4.4 * math.sin(a0), 0.3), (4.4 * math.cos(a1), 4.4 * math.sin(a1), 0.3), 0.2)
tros += rod((4.4 * math.cos(math.radians(25)), 4.4 * math.sin(math.radians(25)), 0.3), p_in, 0.2) + rod(p_in, (SQ / 2 + 0.2, 0, zs), 0.2)
for n_, p in (("baraban_vint", b), ("grub_vint", grub), ("shtyk_vint", shtyk), ("tros_vint", tros)):
    export_stl(p, os.path.join(A, n_ + ".stl"), tolerance=0.005, angular_tolerance=0.05)
print("ок: винт от r %.2f до %.2f (край юбки %.1f)" % (SQ / 2 + 0.4, SQ / 2 + 0.4 + 2.5, R_FL))
