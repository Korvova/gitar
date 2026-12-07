# -*- coding: utf-8 -*-
r"""ВАРИАНТ «ВИНТ СВЕРХУ» — концы ленты прикручены к тележке винтами М2 (07.12.2026), на ручном стенде.
Ручная проба владельца: привод работает, но ушки ленты на печатных зубьях тележки не держатся (приклеил суперклеем). Его решение:
«доску сделать уже — тогда будет место не только для М1.4, но и для М2». Здесь это сделано на ручном стенде (ruchnoj_stend.py);
моторный стенд пока остаётся на старом узле с зубьями.
- РЕЙКА вместо доски: 4 × 2.7 мм (доска была 10 × 2) — по жёсткости на прогиб под пальцем то же самое.
- ТЕЛЕЖКА — брусок 6.8 × 12.4 × 4.45 с тоннелем под рейку; зубьев и приливов нет, низ плоский. По бокам от рейки, сквозь боковины, — два
  отверстия Ø2.2 с потаем сверху.
- ВИНТ М2 × 6 с потайной головкой идёт СВЕРХУ, свободно сквозь тележку, и вкручивается в утолщённое ушко ленты (ушко работает как гайка):
  ушко притянуто к низу тележки и не может соскочить. Под ушком торчит только кончик винта (0.2 мм), до столбиков ролика 0.55 мм.
  Головка утоплена вровень с верхом тележки. Длина важна: М2 × 8 упёрся бы кончиком в столбики ролика.
- ЛЕНТА: вместо ушка с дыркой под зуб — ушко-бобышка 1.35 мм (на печати 1.4) с отверстием Ø1.7 под резьбу; косынка — как была.
  Винты разнесены «крестом» на ±1.4 (зубья были на ±0.9): жёсткая прикрученная зона у края хода заходит за касательную барабана
  на 0.95 мм — путь ленты длиннее всего на 0.02 мм.
- ОСНОВА ручного стенда — та же, но вилки под рейку 4 × 2.7; упор хода тот же, ±21.1.
Тележка стала ниже: верх 24.74 (был 25.65).
Запуск (после lenta_kanat.py и ruchnoj_stend.py): python ruchnoj_vint.py → asm/v_*.stl, params_v.json (сцена), stl/vint_*.stl (на стол);
сцена — blender_lenta_kanat.py -- vint check render → lenta_kanat_vint.blend; столы 155 и 156 — make_3mf_lk.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build123d import *
import lenta_kanat as lk
import ruchnoj_stend as rs

k, k4 = lk.k, lk.k4
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
T, W_L, L0, P = lk.T, lk.W_L, lk.L0, lk.P
TZ0, TY, XB = k4.TZ0, k4.TY, lk.XB              # низ тележки 20.3 (над зубьями звёздочки 0.5), полуширина 6.2, полудлина 3.4 (упор на ±21.1)
V_L, V_HD, V_HK = 6.0, 3.8, 1.2                 # винт М2 × 6 потай: длина вместе с головкой, Ø головки, высота головки
AX_V, Y_V = 1.4, 3.9                            # винты «крестом»: у +y на x = −1.4, у −y на x = +1.4; по y ±3.9 (мимо барабана, рядом с рейкой)
RB, R_PIL = 1.55, 0.85                          # ушко-бобышка ±1.55 вокруг оси винта (до |y| 5.45); отверстие под резьбу Ø1.7
T_EAR, Y_B0 = 1.35, 2.0                         # бобышка 1.35 (на печати 7 слоёв = 1.4) — до самого низа тележки; заходит на хвостик до |y| 2.0
Z_TOP = lk.Z_IN - 0.2 + V_L                     # верх тележки = верх головки: кончик винта на 0.2 ниже ушка (над столбиками ролика 0.55)
RW, R_Z0, R_Z1 = 4.0, 21.1, 23.8                # рейка 4 × 2.7: I = 6.6 мм⁴ — как у доски 10 × 2 (6.7)
C_Y, C_UP, BAR_T = 0.2, 0.15, 0.6               # тоннель: по бокам от рейки 0.2, над ней 0.15; под рейкой дно-мостик 0.6 (до рейки 0.2)
SLOTV = R_Z1 - R_Z0 + 0.1                       # паз вилки под рейку


def telezhka_v(xc=0.0):
    """брусок с тоннелем под рейку и двумя отверстиями под винты; печать верхом на стол (потаи на столе, дно-мостик 4.4 мм сверху)"""
    t = BB(xc - XB, xc + XB, -TY, TY, TZ0, Z_TOP)
    t -= BB(xc - XB - 1, xc + XB + 1, -(RW / 2 + C_Y), RW / 2 + C_Y, TZ0 + BAR_T, R_Z1 + C_UP)
    for s in (1, -1):
        x, y = xc - s * AX_V, s * Y_V
        t -= CZ(1.1, TZ0 - 1, Z_TOP + 1, x, y)                                                              # Ø2.2 — винт проходит свободно
        t -= Pos(x, y, Z_TOP - 1.07) * Cone(1.1, 1.95, 1.08, align=(Align.CENTER, Align.CENTER, Align.MIN))  # потай Ø3.9
    return t


def vinty_v(xc=0.0):
    v = Part()
    for s in (1, -1):
        x, y = xc - s * AX_V, s * Y_V
        q = Pos(x, y, Z_TOP - V_HK) * Cone(1.0, V_HD / 2, V_HK, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, Z_TOP - V_L, Z_TOP - V_HK + 0.01, x, y)
        v += q - Pos(x, y, Z_TOP) * Box(0.5, 2.6, 1.0)
    return v


def doska_v():
    return BB(-(rs.XE - 1.1), rs.XE - 1.1, -RW / 2, RW / 2, R_Z0, R_Z1)


def osnova_v():
    """основа ручного стенда с вилками под рейку 4 × 2.7: нижний зубец — опора рейки, верхний — прижим; оба — упор тележки на ±21.1"""
    b = rs.osnova_osi()
    zs0, zs1, y1 = R_Z0, R_Z0 + SLOTV, RW / 2
    for sx in (1, -1):
        X = lambda a, c: sorted((sx * a, sx * c))
        b += BB(*X(rs.ST_X, rs.XE), rs.PL_Y1 - 0.01, y1, rs.ST_Z0, zs0)                 # нижний зубец
        b += BB(*X(rs.ST_X, rs.XE), rs.PL_Y1 - 0.01, y1, zs1, zs1 + rs.PR_T)            # верхний зубец
        b += BB(*X(rs.XE - 1.0, rs.XE), rs.PL_Y1 - 0.01, y1, rs.ST_Z0, zs1 + rs.PR_T)   # перемычка: в неё упирается торец рейки
        b += BB(*X(rs.ST_X, rs.XE - 1.0), rs.PL_Y1 - 0.01, -y1, zs0 - 0.01, zs1 + 0.01)  # дно паза: рейка ложится на него нижней кромкой
    return b


def lenta_v(dl=0.0, marks=0):
    """развёртка ленты под винты: как lk.lenta, но на концах — ушко-бобышка с отверстием под резьбу М2 (конец А — у s = 0, хвостик у +y)"""
    s_tip, s_ear = -AX_V - RB, -AX_V + RB
    s_full = max(AX_V + RB + lk.GAP, 0.5 * P + lk.HOLE_S / 2)
    t = BB(s_full, L0 - s_full, -lk.LANE0, lk.LANE0, 0, T)
    for i in range(1, lk.N_LOOP - 1):
        t -= BB((i + 0.5) * P - lk.HOLE_S / 2, (i + 0.5) * P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, -1, T + 1)
    def konec():
        e = BB(s_tip, L0 / 2, lk.LANE0 - 0.01, W_L / 2, 0, T) + BB(s_full, L0 / 2, -W_L / 2, -lk.LANE0 + 0.01, 0, T)
        e += BB(s_tip, s_ear, Y_B0, Y_V + RB, 0, T_EAR)                                 # ушко-бобышка
        e += extrude(make_face(Polyline((s_ear - 0.01, W_L / 2 - 0.01), (s_ear - 0.01, Y_V + RB), (lk.S_KOS, W_L / 2 - 0.01), close=True)), T)   # косынка
        return e - CZ(R_PIL, -1, T_EAR + 1, -AX_V, Y_V)
    t += konec() + Pos(L0, 0, 0) * Rot(0, 0, 180) * konec()
    for m in range(marks):
        x = L0 / 2 + 2.0 * (m - (marks - 1) / 2)
        t -= BB(x - 0.4, x + 0.4, W_L / 2 - 0.6, W_L / 2 + 1, -1, T + 1)
    return scale(t, (1 + dl / L0, 1, 1)) if dl else t


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    o, zv, d, rl = osnova_v(), k.na_os(rs.zvezdochka_ruch_lok()), doska_v(), lk.rolik()
    stat = {"основа": o, "звёздочка с ручкой": zv, "рейка": d, "ролик": rl}
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    for xc in (-lk.TRAVEL, -15.0, 0.0, 15.0, lk.TRAVEL):
        t = telezhka_v(xc) + vinty_v(xc)
        for n, q in stat.items():
            v = iv(t, q)
            if v > 0.005: bad += 1; print("  x=%+.0f тележка с винтами × %s %.3f" % (xc, n, v))
    lt = lenta_v(); bb = lt.bounding_box(); t0 = telezhka_v(0)
    print("ВАРИАНТ «ВИНТ СВЕРХУ»: %s | тележка %.1f × %.1f × %.2f, верх %.2f; рейка %.0f × %.1f; кончик винта z %.2f (ушко с %.2f, столбики ролика до %.1f); "
          "до упора у края хода %.2f; лента × тележка %.3f мм³" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, 2 * XB, 2 * TY, Z_TOP - TZ0, Z_TOP, RW, R_Z1 - R_Z0, Z_TOP - V_L, lk.Z_IN, k4.POST_Z1,
              telezhka_v(lk.TRAVEL).distance_to(o), iv(Pos(0, 0, lk.Z_IN) * lt, t0)))
    print("лента: %.2f × %.2f × %.2f мм, одним телом: %s" % (bb.size.X, bb.size.Y, bb.size.Z, len(lt.solids()) == 1))
    for n, q in (("v_osnova", o), ("v_doska", d), ("v_tel", t0), ("v_vinty", vinty_v(0)), ("v_lenta_razvertka", lt)):
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prm = json.load(open(os.path.join(HERE, "params.json"))); prm["A_X"] = AX_V
    json.dump(prm, open(os.path.join(HERE, "params_v.json"), "w"), indent=1)
    prn = {"vint_osnova": Rot(90, 0, 0) * o,                                         # плитой на стол, оси вверх
           "vint_doska": d,                                                          # рейка плашмя
           "vint_telezhka": Rot(180, 0, 0) * t0}                                     # верхом на стол
    for dl, mk, nm_ in lk.VAR: prn["vint_lenta_" + nm_] = lenta_v(dl, mk)            # плашмя, бобышками вверх
    for n, q in prn.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q; bb = q.bounding_box()
        export_stl(q, os.path.join(lk.PRN, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
        print("  на печать %-16s %6.2f × %5.2f × %5.2f  объём %7.1f мм³, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume, len(q.solids())))
    print("готово")
