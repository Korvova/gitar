# -*- coding: utf-8 -*-
r"""РУЧНОЙ СТЕНД «лента-канат» — без винтов и без мотора (07.12.2026, владелец: «на работе распечатать такой вариант, болтиков тут нет,
собрать и проверить без двигателя — вручную крутить и двигать тележкой, может что выскочит»).
Та же геометрия, что у ленты-каната на стенде троса (lenta_kanat.py), только всё стоит на одной ПЛИТЕ позади механизма (y = −8.8…−6.8),
оси идут от плиты вверх. Печатается плитой на стол, без поддержек; детали надеваются сверху, стенд лежит на столе плитой вниз.
- ОСНОВА: плита + подставка Ø7 с осью Ø5 под звёздочку + блок ролика (как задний столбик стенда: верх 18.2, срезанный угол, ось Ø7.3 — как трубка)
  + две вилки под доску с упорами хода (упор там же, где стойки доски: x = ±24.5, тележка останавливается на ±21.1).
- ЗВЁЗДОЧКА С РУЧКОЙ: тот же барабан с 8 зубьями, что у венца (lenta_kanat.venec_telo_lok), сверху ручка Ø7.4 с рёбрами, сквозное отверстие Ø5.3;
  стоит на подставке, печать зубьями на стол. Низ ленты (1.7 мм) огибает узкую подставку — как в пробе владельца на «ленте-кольце».
- ДОСКА 57.8 × 10 × 2: вдавливается сверху в вилки (тележку надеть на неё заранее).
Ролик, тележка и ленты — ТЕ ЖЕ детали, что у настоящего стенда (stl/kanat_rolik, kanat_telezhka, kanat_lenta_*).
Чем отличается от настоящего: стенд длиннее 52 мм (вилки доски — за упорами); нет переднего столбика ролика и стоек доски ниже 18.4;
под зубьями звёздочки нет вращающейся части барабана (0.9 мм); ось звёздочки — неподвижный штырь с зазором 0.15.
Оси, барабан, зубья, тележка, упоры и столбик у ролика — как в настоящем.
Запуск (после lenta_kanat.py): python ruchnoj_stend.py → asm/r_*.stl (для сцены), stl/ruch_*.stl (на стол);
сцена — blender_lenta_kanat.py -- ruchnoj check render → lenta_kanat_ruchnoj.blend; стол 154 — make_3mf_lk.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build123d import *
import lenta_kanat as lk

k, k4 = lk.k, lk.k4
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
X_R, Z_M, R, W_L = lk.X_R, lk.Z_M, lk.R, lk.W_L
PL_Y1 = -(k4.TY + 0.6); PL_Y0 = PL_Y1 - 2.0     # плита 2 мм; до стенки тележки (y −6.2) — 0.6: стенд лежит плитой вниз, тележка провисает на 0.25
PL_Z0, PL_Z1 = 7.0, 25.4                        # плита закрывает всю петлю ленты
XE = 30.0                                       # полудлина основы: вилки доски стоят за упорами, поэтому стенд длиннее 52
PED_R, PIN_R, BORE_R = 3.5, 2.5, 2.65           # подставка звёздочки Ø7 (уже барабана — лента её не касается), ось Ø5, отверстие Ø5.3
KN_R, KN_H = 3.7, 9.0                           # ручка Ø7.4 с рёбрами до Ø8.4 (у края хода мимо неё на радиусе 4.94 проходит ушко ленты — остаётся 0.7), высота 9
BUR_R = 4.2                                     # буртик под роликом — держит его на высоте настоящего (лента идёт по R 4.94, буртика не касается)
ST_X = lk.TRAVEL + 0.1 + lk.XB                  # упор хода: дно тележки (±3.4) упирается на ±21.1 — как в стойки доски (x = 24.5)
ST_Z0, ST_Z1 = 18.4, k4.TZ0 - 0.1               # упор от 18.4 (выше зубьев звёздочки и ленты на барабане); до 20.2 — во всю высоту от плиты,
                                                # выше — только там, где не проходит стенка тележки (скос 45° от y = −5.0)
DZ0, RY = k4.Z_RL0, k4.RAIL_Y                   # доска: низ 21.8, по y ±5.0 — как в стенде
SLOT, PR_T, FK_X = 2.1, 1.45, 26.6              # паз вилки под доску 2.1; зубцы вилки 1.45; верхний зубец — с x = 26.6 (верх тележки у упора доходит до 25.35)


def osnova_osi():
    """плита, подставка и ось звёздочки, блок ролика с осью — без вилок под доску (общее для ручного стенда и варианта с винтами, ruchnoj_vint.py)"""
    b = BB(-XE, XE, PL_Y0, PL_Y1, PL_Z0, PL_Z1)
    b += CY(PED_R, PL_Y1 - 0.01, lk.Y_SH, X_R, Z_M) + CY(PIN_R, lk.Y_SH - 0.01, W_L / 2 + KN_H - 1.0, X_R, Z_M)   # подставка и ось звёздочки
    xl, zt = -X_R - k4.POST_HX, k4.POST_Z1                                          # блок ролика = задний столбик стенда со срезанным углом
    blk = BB(xl, -X_R + k4.POST_HX, PL_Y1 - 0.01, k4.POST_Y1, Z_M - k4.TB_RO - 0.6, zt)
    prof = [(xl - 0.5, zt - lk.KOS_SREZ - 0.5), (xl - 0.5, zt + 0.5), (xl + lk.KOS_SREZ + 0.5, zt + 0.5)]
    blk -= Pos(0, k4.POST_Y1 + 0.01, 0) * Rot(90, 0, 0) * extrude(make_face(Polyline(*prof, close=True)), k4.POST_Y1 - PL_Y1)
    return b + blk + CY(k4.TB_RO, k4.POST_Y1 - 0.01, W_L / 2, -X_R, Z_M) + CY(BUR_R, k4.POST_Y1 - 0.01, -W_L / 2 - 0.05, -X_R, Z_M)


def osnova_ruch():
    b = osnova_osi()
    zp = DZ0 + SLOT
    ramp = [(-RY, ST_Z1 - 0.01), (RY, ST_Z1 - 0.01), (RY, DZ0), (-RY + (DZ0 - ST_Z1), DZ0)]   # профиль в (y, z): опора доски над упором
    for sx in (1, -1):
        X = lambda a, c: sorted((sx * a, sx * c))
        b += BB(*X(ST_X, XE), PL_Y1 - 0.01, RY, ST_Z0, ST_Z1)                        # упор хода — от плиты
        pl = Plane(origin=(ST_X if sx > 0 else -XE, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        b += extrude(pl * make_face(Polyline(*ramp, close=True)), XE - ST_X)         # опора доски (со скосом — мимо стенки тележки)
        b += BB(*X(FK_X, XE), PL_Y1 - 0.01, RY, zp, zp + PR_T)                       # верхний зубец вилки
        b += BB(*X(XE - 1.0, XE), PL_Y1 - 0.01, RY, ST_Z0, zp + PR_T)                # перемычка: в неё упирается торец доски
        b += BB(*X(FK_X, XE - 1.0), PL_Y1 - 0.01, -RY, DZ0 - 0.01, zp + 0.01)        # дно паза: доска ложится на него нижней кромкой
    return b


def doska_ruch():
    return BB(-(XE - 1.1), XE - 1.1, -RY, RY, DZ0, k4.Z_RL1)


def zvezdochka_ruch_lok():
    """в координатах венца (ось z, зубья внизу) — так и печатается"""
    zc = lambda y: y - k.Y_ROT
    z1 = zc(W_L / 2)
    v = lk.venec_telo_lok() + CZ(KN_R, z1 - 0.01, z1 + KN_H)
    for j in range(6):
        v += Rot(0, 0, 60 * j) * Pos(KN_R + 0.15, 0, z1 + KN_H / 2) * Box(0.7, 0.8, KN_H + 0.02)   # рёбра под пальцы — от торца барабана
    return v - CZ(BORE_R, zc(lk.Y_SH) - 1, z1 + KN_H + 1)


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    o, zv, d, rl = osnova_ruch(), k.na_os(zvezdochka_ruch_lok()), doska_ruch(), lk.rolik()
    stat = {"основа": o, "звёздочка с ручкой": zv, "доска": d, "ролик": rl}
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    for xc in (-lk.TRAVEL, -15.0, 0.0, 15.0, lk.TRAVEL):
        t = lk.telezhka(xc)
        for n, q in stat.items():
            v = iv(t, q)
            if v > 0.005: bad += 1; print("  x=%+.0f тележка × %s %.3f" % (xc, n, v))
    ob = o.bounding_box()
    print("РУЧНОЙ СТЕНД: %s | основа %.1f × %.1f × %.1f, тел %d; упоры хода ±%.1f; до упора у края хода: тележка %.2f, звёздочка %.2f, ролик %.2f" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, ob.size.X, ob.size.Z, ob.size.Y, len(o.solids()), ST_X - lk.XB,
        lk.telezhka(lk.TRAVEL).distance_to(o), zv.distance_to(o), rl.distance_to(o)))
    for n, q in (("r_osnova", o), ("r_zvezdochka", zv), ("r_doska", d)):
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prn = {"ruch_osnova": Rot(90, 0, 0) * o,                                         # плитой на стол, оси вверх
           "ruch_zvezdochka": zvezdochka_ruch_lok(),                                 # зубьями на стол, ручкой вверх
           "ruch_doska": d}                                                          # плашмя
    for n, q in prn.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q; bb = q.bounding_box()
        export_stl(q, os.path.join(lk.PRN, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
        print("  на печать %-16s %6.2f × %5.2f × %5.2f  объём %7.1f мм³, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume, len(q.solids())))
    print("готово")
