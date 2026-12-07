# -*- coding: utf-8 -*-
r"""ВАРИАНТ «ВИНТ СВЕРХУ» — концы ленты прикручены к тележке винтами М2 (07.12.2026), на ручном стенде.
Ручная проба владельца: привод работает, но ушки ленты на печатных зубьях тележки не держатся (приклеил суперклеем). Его решения:
«доску сделать уже — тогда будет место и для М2», затем по сцене: «всё давление на одной штуке — хрупкое… переосмыслить доску: в центре
дырку», «щель — пофиг, пусть будет видно, зато стабильно». Здесь это сделано на ручном стенде (ruchnoj_stend.py); моторный стенд пока
остаётся на старом узле с зубьями.
- ДВЕ РЕЙКИ ПО КРАЯМ вместо доски (|y| 4.45…6.6, 2.15 × 2.55 каждая; по жёсткости на прогиб вместе ≈ доска 10 × 2), между ними щель.
  Тележка опирается широко — вбок не качается (по расчёту до 1.6°).
- ТЕЛЕЖКА: середина проходит в щель между рейками, сверху накладка под палец, по бокам пазы под рейки (нижняя губа паза — под 45°,
  чтобы печаталась без поддержки). Зубьев нет, низ плоский.
- ВИНТЫ М2 × 6 с потайной головкой идут СВЕРХУ сквозь середину тележки, почти над хвостиками ленты (|y| 2.65 при оси хвостика 1.75),
  и вкручиваются в ушко-бобышку ленты (ушко работает как гайка): оно притянуто к низу тележки и соскочить не может, а хвостик тянется
  почти по своей оси — боковой изгиб, из-за которого он был самым слабым местом, уменьшается примерно вдвое.
  Кончик винта остаётся ВНУТРИ бобышки (0.15 мм до нижней грани ленты): под ним барабан. Длина важна — нужен именно М2 × 6.
- ЛЕНТА: на конце хвостика бобышка 1.75 мм (на печати 1.8) с отверстием Ø1.7 под резьбу, по y 1.2…4.1 (от зубьев звёздочки 0.4);
  косынка — от бобышки до кромки ленты, длиной 5.85 (до s = 6.0). Винты разнесены «крестом» на ±1.4: жёсткая прикрученная зона у края хода заходит
  за касательную барабана на 0.95 мм — путь ленты длиннее всего на 0.02 мм.
- ОСНОВА ручного стенда: задняя рейка — ребро прямо на плите, передняя — отдельная планка в пазах торцевых блоков; блоки же — упоры ±21.1.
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
XB = lk.XB                                      # полудлина тележки 3.4: упор на ±21.1
V_L, V_HD, V_HK = 6.0, 3.8, 1.2                 # винт М2 × 6 потай: длина вместе с головкой, Ø головки, высота головки
AX_V, Y_V = 1.4, 2.65                           # винты «крестом»: у +y на x = −1.4, у −y на x = +1.4; по y ±2.65 — почти над хвостиком (1.0…2.5)
RB, R_PIL = 1.55, 0.85                          # бобышка ±1.55 вдоль ленты вокруг оси винта; отверстие под резьбу Ø1.7
Y_B0, Y_B1, T_EAR = 1.2, 4.1, 1.75              # бобышка по y 1.2…4.1 (до зубьев звёздочки 0.4), толщина 1.75 (на печати 9 слоёв = 1.8)
Z_UND = 20.8                                    # низ тележки (над зубьями звёздочки 1.0; бобышка под ним до 20.74)
Z_TOP = lk.Z_IN + 0.15 + V_L                    # верх тележки = верх головки: кончик винта на 0.15 ВЫШЕ нижней грани ленты (под ней барабан)
Y_R0, Y_R1, R_Z0, R_Z1 = 4.45, 6.6, 21.3, 23.85  # рейки: |y| 4.45…6.6, z 21.3…23.85
R_F = 0.3                                       # фаска рейки снизу-изнутри — под губу паза тележки
Y_G, Y_L, Y_P = 4.25, 4.75, 6.4                 # тележка: дно паза |y| 4.25, губа до 4.75, накладка до 6.4
Z_P0 = R_Z1 + 0.1                               # низ накладки — над рейками 0.1
SLOTV = R_Z1 - R_Z0 + 0.1                       # паз торцевого блока под рейку
S_KOS_V, KOS_SREZ_V = 6.0, 3.0                  # 07.12 (владелец по сцене: «усилить, удлинить это место»): косынка до s = 6.0 (в lenta_kanat — до 4.0).
                                                # Там длиннее нельзя: у края хода косынка упирается в стойку доски. С рейками стоек в этой зоне нет
                                                # (опоры реек — под самими рейками, |y| ≥ 4.45). У ролика под длинную косынку срез угла блока больше: 3.0 × 3.0


def telezhka_v(xc=0.0):
    """середина в щели между рейками + накладка сверху + пазы под рейки; печать верхом на стол (губы пазов — под 45°)"""
    zl = Z_P0 - 2.3                                                                    # корень губы; у края губа ниже на 0.5
    prof = [(-Y_L, Z_UND), (Y_L, Z_UND), (Y_L, zl - 0.5), (Y_G, zl), (Y_G, Z_P0), (Y_P, Z_P0), (Y_P, Z_TOP),
            (-Y_P, Z_TOP), (-Y_P, Z_P0), (-Y_G, Z_P0), (-Y_G, zl), (-Y_L, zl - 0.5)]
    pl = Plane(origin=(xc - XB, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    t = extrude(pl * make_face(Polyline(*prof, close=True)), 2 * XB)
    for s in (1, -1):
        x, y = xc - s * AX_V, s * Y_V
        t -= CZ(1.1, Z_UND - 1, Z_TOP + 1, x, y)                                                              # Ø2.2 — винт проходит свободно
        t -= Pos(x, y, Z_TOP - 1.07) * Cone(1.1, 1.95, 1.08, align=(Align.CENTER, Align.CENTER, Align.MIN))  # потай Ø3.9
    return t


def vinty_v(xc=0.0):
    v = Part()
    for s in (1, -1):
        x, y = xc - s * AX_V, s * Y_V
        q = Pos(x, y, Z_TOP - V_HK) * Cone(1.0, V_HD / 2, V_HK, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, Z_TOP - V_L, Z_TOP - V_HK + 0.01, x, y)
        v += q - Pos(x, y, Z_TOP) * Box(0.5, 2.6, 1.0)
    return v


def _rejka(x0, x1, s, y1):
    """рейка вдоль x: по y от s·Y_R0 до s·y1 (s = ±1), с фаской снизу-изнутри"""
    prof = [(Y_R0, R_Z0 + R_F), (Y_R0 + R_F, R_Z0), (y1, R_Z0), (y1, R_Z1), (Y_R0, R_Z1)]
    if s < 0: prof = [(-y, z) for y, z in reversed(prof)]
    pl = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(pl * make_face(Polyline(*prof, close=True)), x1 - x0)


def doska_v():
    """передняя рейка — отдельная планка (вдавливается в пазы торцевых блоков)"""
    return _rejka(-(rs.XE - 1.1), rs.XE - 1.1, 1, Y_R1)


def osnova_v():
    """основа ручного стенда: задняя рейка — ребро на плите; торцевые блоки с пазом под переднюю рейку, они же упоры тележки на ±21.1"""
    b = rs.osnova_osi()
    xl, zt = -lk.X_R - k4.POST_HX, k4.POST_Z1                                          # срез угла блока ролика — больше, под длинную косынку (заодно — буртик)
    prof = [(xl - 0.5, zt - KOS_SREZ_V - 0.5), (xl - 0.5, zt + 0.5), (xl + KOS_SREZ_V + 0.5, zt + 0.5)]
    b -= Pos(0, -W_L / 2 - 0.04, 0) * Rot(90, 0, 0) * extrude(make_face(Polyline(*prof, close=True)), -W_L / 2 - 0.04 - rs.PL_Y1)
    b += _rejka(-rs.XE, rs.XE, -1, -rs.PL_Y1 + 0.01)                                   # задняя рейка: от плиты до y = −4.45
    zs0, zs1 = R_Z0, R_Z0 + SLOTV; zt = rs.PL_Z1
    for sx in (1, -1):
        X = lambda a, c: sorted((sx * a, sx * c))
        b += BB(*X(rs.ST_X, rs.XE), rs.PL_Y1 - 0.01, Y_R0, rs.ST_Z0, zt)                # блок: от плиты до нижней кромки передней рейки
        b += BB(*X(rs.ST_X, rs.XE), Y_R0 - 0.01, Y_R1, rs.ST_Z0, zs0)                   # зубец под рейкой
        b += BB(*X(rs.ST_X, rs.XE), Y_R0 - 0.01, Y_R1, zs1, zt)                         # зубец над рейкой
        b += BB(*X(rs.XE - 1.0, rs.XE), Y_R0 - 0.01, Y_R1, rs.ST_Z0, zt)                # перемычка: в неё упирается торец рейки
    return b


def lenta_v(dl=0.0, marks=0):
    """развёртка ленты под винты: как lk.lenta, но на конце хвостика — бобышка с отверстием под резьбу М2 (конец А — у s = 0, хвостик у +y)"""
    s_tip, s_ear = -AX_V - RB, -AX_V + RB
    s_full = max(AX_V + RB + lk.GAP, 0.5 * P + lk.HOLE_S / 2)
    t = BB(s_full, L0 - s_full, -lk.LANE0, lk.LANE0, 0, T)
    for i in range(1, lk.N_LOOP - 1):
        t -= BB((i + 0.5) * P - lk.HOLE_S / 2, (i + 0.5) * P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, -1, T + 1)
    def konec():
        e = BB(s_tip, L0 / 2, lk.LANE0 - 0.01, W_L / 2, 0, T) + BB(s_full, L0 / 2, -W_L / 2, -lk.LANE0 + 0.01, 0, T)
        e += BB(s_tip, s_ear, Y_B0, Y_B1, 0, T_EAR)                                     # бобышка
        e += extrude(make_face(Polyline((s_ear - 0.01, W_L / 2 - 0.01), (s_ear - 0.01, Y_B1), (S_KOS_V, W_L / 2 - 0.01), close=True)), T)   # косынка — длинная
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
    stat = {"основа": o, "звёздочка с ручкой": zv, "передняя рейка": d, "ролик": rl}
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
    lt = lenta_v(); bb = lt.bounding_box(); t0 = telezhka_v(0); tb = t0.bounding_box()
    print("ВАРИАНТ «ВИНТ СВЕРХУ», две рейки: %s | тележка %.1f × %.1f × %.2f, верх %.2f, тел %d; рейки 2 × %.2f × %.2f, щель %.1f; кончик винта z %.2f "
          "(низ ленты %.2f, верх бобышки %.2f); до упора у края хода %.2f; до реек %.2f; лента × тележка %.3f мм³" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, tb.size.X, tb.size.Y, tb.size.Z, Z_TOP, len(t0.solids()), Y_R1 - Y_R0, R_Z1 - R_Z0, 2 * Y_R0,
              Z_TOP - V_L, lk.Z_IN, lk.Z_IN + T_EAR, telezhka_v(lk.TRAVEL).distance_to(o), min(t0.distance_to(o), t0.distance_to(d)), iv(Pos(0, 0, lk.Z_IN) * lt, t0)))
    print("лента: %.2f × %.2f × %.2f мм, одним телом: %s" % (bb.size.X, bb.size.Y, bb.size.Z, len(lt.solids()) == 1))
    for n, q in (("v_osnova", o), ("v_doska", d), ("v_tel", t0), ("v_vinty", vinty_v(0)), ("v_lenta_razvertka", lt)):
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prm = json.load(open(os.path.join(HERE, "params.json"))); prm["A_X"] = AX_V
    json.dump(prm, open(os.path.join(HERE, "params_v.json"), "w"), indent=1)
    prn = {"vint_osnova": Rot(90, 0, 0) * o,                                         # плитой на стол, оси вверх
           "vint_doska": d,                                                          # передняя рейка плашмя
           "vint_telezhka": Rot(180, 0, 0) * t0}                                     # верхом на стол
    for dl, mk, nm_ in lk.VAR: prn["vint_lenta_" + nm_] = lenta_v(dl, mk)            # плашмя, бобышками вверх
    for n, q in prn.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q; bb = q.bounding_box()
        export_stl(q, os.path.join(lk.PRN, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
        print("  на печать %-16s %6.2f × %5.2f × %5.2f  объём %7.1f мм³, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume, len(q.solids())))
    print("готово")
