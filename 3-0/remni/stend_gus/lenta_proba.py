# -*- coding: utf-8 -*-
r"""Проба ленты вместо нити (07.12.2026, идея владельца: перфорированная полоса PETG/PLA на звёздочке, как лента рулетки / киноплёнка).
Вопрос пробы: какую толщину лента выдерживает на изгиб вокруг Ø10 / Ø20 / Ø30 без побеления и трещин (растяжение снаружи ≈ t / D).
- 4 полоски 80 × 12, толщина 0.2 / 0.4 / 0.6 / 0.8 (= 1–4 слоя при слое 0.2); квадратные дырки 2 × 2 шагом 4 по середине (трещина начинается у дырок);
  зарубки на конце = число слоёв. Печать плашмя.
- Ступенчатая оправка Ø30 / Ø20 / Ø10 одной деталью (печать стоя).
Как гнуть: полоску обернуть вокруг ступени на пол-оборота и отпустить — 100 раз; смотреть побеление у дырок и остаточный изгиб.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python lenta_proba.py → stl_lenta/*.stl (стол 147 в 2-0/make_3mf.py)
"""
import os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl_lenta"); os.makedirs(OUT, exist_ok=True)
L, W, HOLE, PITCH = 80.0, 12.0, 2.0, 4.0


def poloska(t, n):
    p = Pos(L / 2, 0, t / 2) * Box(L, W, t)
    x = 8.0
    while x <= L - 8.0 + 1e-6:
        p -= Pos(x, 0, t / 2) * Box(HOLE, HOLE, t + 2); x += PITCH
    for i in range(n):                       # зарубки на краю у конца: сколько слоёв
        p -= Pos(1.5 + 2.2 * i, W / 2, t / 2) * Box(1.0, 3.0, t + 2)
    return p


def opravka():
    o = Cylinder(15, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
    o += Pos(0, 0, 10 - 0.01) * Cylinder(10, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    o += Pos(0, 0, 24 - 0.02) * Cylinder(5, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return o


for t, n in ((0.2, 1), (0.4, 2), (0.6, 3), (0.8, 4)):
    export_stl(poloska(t, n), os.path.join(OUT, "lenta_%02d.stl" % round(t * 10)), tolerance=0.01, angular_tolerance=0.1)
    print("полоска %.1f мм: растяжение на Ø10 %.0f %%, Ø20 %.0f %%, Ø30 %.1f %%" % (t, 100 * t / 10, 100 * t / 20, 100 * t / 30))
export_stl(opravka(), os.path.join(OUT, "opravka_10_20_30.stl"), tolerance=0.01, angular_tolerance=0.1)
print("готово")
