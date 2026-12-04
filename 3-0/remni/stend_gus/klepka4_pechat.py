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
    **({"k4_tolkatel": (k4.tolkatel(0), (0, 0, 0))} if k4.KNOPKA else {}),                   # толкатель — только с кнопкой
    "k4_osnova": (k.osnova(), (0, 0, 0)),                                   # дно (с уголками — пазы под лапки; без — стойки заодно)
    **({"k4_ugolok": (k4.ugolok(1), (0, 90, 0))} if k4.UGOL else {}),      # 04.12: уголок-стойка × 2 — наружной гранью на стол, лапка вверх, без поддержки
    "k4_salazki": (k.salazki(), (0, 0, 0)),                                 # кронштейн мотора с ложем под стакан; плоский снизу — без поддержки
    **({"k4_korob": (k.napravl(), (180, 0, 0))} if k4.KOROB else {}),                                  # 03.12 (владелец): короб одной деталью — вверх ногами (пластины со щелью на стол), без поддержки
    "k4_perehodnik": (nd.perehodnik(), (0, 0, 0)),
    **({"k4_platforma": (k4.platforma_bar(), (0, 0, 0))} if k4.SHTYK_BAR else      # 04.12: платформа + штык + барабан одной деталью, штык вверх
       {"k4_platforma": (nd.platforma(k.SQ_L, k.SH_L, k.SH, 5.5), (0, 0, 0)),  # штык 4.6 под барабан
        **({"k4_bar_polovina": (k4.bar_half(0, 1), (-90, 0, 0)), "k4_bar_razdelitel": (k4.bar_razd(0), (90, 0, 0))} if k4.BAR2 else
           {"k4_baraban": (k4.baraban(0), (90, 0, 0))})}),                 # 03.12: барабан из 2 половинок (юбкой на стол) + разделитель
    "k4_rolik": (k4.rolik(0), (90, 0, 0)),                                  # свободный ролик: полый Ø7.6 на трубку столбика (04.12) / на болт М2
    **({"k4_stolbik": (k4.stolbik(), (90, 0, 0)), "k4_stolbik_p": (k4.stolbik_pered(), (90, 0, 0))} if k4.ROLIK_POLY else {}),   # столбик с трубкой — задней гранью на стол, трубка вверх; передний — на боку  # 04.12: трубка — буртиком на стол (стоя), без поддержки
    "k4_telezhka": (k4.telezhka(0), (0, 90, 0)),                            # 03.12: тележка-рамка — на торце (тоннель вертикально), без поддержки
    **({"k4_nakladka": (k4.nakladka(0), (0, 0, 0))} if not k4.NIZ_TEL else {}),                             # накладка с бортиками — как стоит (гнездо снизу — мост 4.7)
    **({"k4_rejka": (k4.rejka(), (180, 0, 0))} if k4.REJKA else {}),
    **({"k4_klavisha": (k4.klavisha(), (180, 0, 0))} if k4.REJKA and k4.KLAVISHA else {}),   # 04.12: клавиша — верхом на стол, ножки и штыри вверх                       # 03.12: доска — верхом на стол (пазы под колонки сверху), стойки — заодно с дном
    **({"k4_shtorka": (k4.shtorka(), (0, 0, 0))} if k4.SHT else {}),                     # шторка под щелью — только с крышкой короба
    **({"k4_korob_kryshka": (k4.kryshka_korob(), (180, 0, 0))} if k4.LID else {}),       # крышка короба со щелью 5 — верхом на стол
}
for n, (prt, r) in PARTS.items():
    q = Rot(*r) * prt; bb = q.bounding_box()
    q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
    bb = q.bounding_box()
    export_stl(q, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("%-16s %5.1f × %5.1f × %5.1f  объём %6.0f мм³" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume))
print("готово")
