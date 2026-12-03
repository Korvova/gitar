# -*- coding: utf-8 -*-
r"""Стенд с тросом (21.35–21.38) — детали на печать, уложенные на стол → stl_k4/k4_*.stl (стол 146 в 2-0/make_3mf.py).
Размеры — из klepka4.py (дно, короб и платформа НЕ совпадают со столом 144: ось ролика 20.2, планки шире, короб ниже на 2.6, штык 11.35).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka4_pechat.py
"""
import os
from build123d import *
import klepka4 as k4
import klepka as k
import nasadka_demo as nd

OUT = os.path.join(k4.HERE, "stl_k4"); os.makedirs(OUT, exist_ok=True)
PARTS = {
    "k4_osnova": (k.osnova(), (0, 0, 0)),                                   # дно с пазом салазок и пазами под короб
    "k4_salazki": (k.salazki(), (0, 0, 0)),                                 # кронштейн мотора; поддержка под ушки (только от стола)
    "k4_korob_pered": (k.korob_half(1), (-90, 0, 0)),                       # половинки короба плашмя, наружной стенкой на стол
    "k4_korob_zad": (k.korob_half(-1), (90, 0, 0)),
    "k4_perehodnik": (nd.perehodnik(), (0, 0, 0)),
    "k4_platforma": (nd.platforma(k.SQ_L, k.SH_L, k.SH, 5.5), (0, 0, 0)),  # штык 4.6 под барабан
    "k4_baraban": (k4.baraban(0), (90, 0, 0)),                              # осью вверх; перегородка и юбки — нависание 0.6–0.8
    "k4_rolik": (k4.baraban(0, 1.1, False), (90, 0, 0)),                    # свободный ролик на болт М2
    "k4_telezhka": (k4.telezhka(0), (180, 0, 0)),                           # вверх ногами, поддержка от стола (бобышки ~1 мм)
    "k4_kryshka": (k4.kryshka(0), (180, 0, 0)),
    "k4_fiksator": (nd.fiksator(0), (180, 0, 0)),
}
for n, (prt, r) in PARTS.items():
    q = Rot(*r) * prt; bb = q.bounding_box()
    q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
    bb = q.bounding_box()
    export_stl(q, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("%-16s %5.1f × %5.1f × %5.1f  объём %6.0f мм³" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume))
print("готово")
