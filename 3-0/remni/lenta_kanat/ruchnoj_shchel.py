# -*- coding: utf-8 -*-
r"""ВАРИАНТ «БОЛТИК В ЩЕЛИ» — в доске узкая сквозная щель, штырь ленты проходит сквозь неё до самого винта (08.12.2026), на ручном стенде.
Идеи владельца: «прям сквозную дырку, мини-щель под болтик, а в шестерне там, где наезжает тележка, убрать пару зубцов — останется только
правильно сконфигурировать при сборке»; затем по сцене: «штырёк можно сделать больше, чтобы он прям в щель заходил».
Мерка — серийное изделие: не колхозно и легко собирается; перепечатка деталей стенда не ограничение.
- ДОСКА 57.8 × 10 × 2 со сквозной щелью 3.4 мм по центру (две полосы по 3.3 мм, жёсткость на прогиб 66 % сплошной).
- ЛЕНТА. Конец А (уходит к звёздочке): хвостик по центру шириной 3.0 мм, на нём ШТЫРЬ 3.2 × 3.0 высотой 5.1 — сквозь пол рамки и щель доски
  до верха рамки; в штыре отверстие Ø1.8 под резьбу М2. Конец Б (уходит к ролику) — ПЕТЛЯ: две дорожки по бокам штыря и перемычка 1.5 × 0.8
  перед ним; петля надевается на штырь сверху и тянет за его переднюю грань. Над петлёй — пол рамки, соскочить ей некуда.
  Под лентой ничего нет (стенка ролика всего 1 мм — гайку или пластину снизу поставить некуда).
- ТЕЛЕЖКА — РАМКА на доске, как у самого первого стенда (верх под палец, стенки по краям доски, пол под доской), одной деталью. В полу окно
  под штырь (штырь сидит в нём с зазором 0.1 — тяга ленты приходит в рамку у самого пола), в верхе — отверстие под винт; по торцам верха
  бортики под палец. Торцы пола — упоры хода (±21.1, в те же упоры основы). Башмака и отдельной площадки нет.
- ВИНТ М2 × 6 с потайной головкой — сверху сквозь верх рамки в штырь: резьбы 4.4 мм (при короткой бобышке было 1.55). Кончик винта — в штыре,
  0.7 мм до нижней грани ленты.
- ЗВЁЗДОЧКА — та же, но без двух соседних зубьев из восьми и с РИСКОЙ на торце ручки между ними. Узел по центру ленты сплошной: двух дырок
  у стыка в ленте нет, и два зуба, которые в них вошли бы, убраны. За ход звёздочка делает 1.3 оборота; в зацеплении всегда не меньше двух зубьев.
  Фаза ставится при сборке: штырь кладут на место без зубьев (тележка у упора со стороны звёздочки — риска смотрит вверх).
- Жёсткая зона (штырь) сдвинута от середины тележки: −2.7…+0.5. По расчёту путь ленты у края хода растёт на 0.06 мм у звёздочки и на 0.13 мм
  у ролика (там петля сходит с высоты 0.4 мм — с хвостика А). В самом узком месте — дорожки петли, 1.1·F МПа.
Чем платим за высокий штырь: вставить его в щель снизу можно только при свободной ленте — поэтому РОЛИК НАДЕВАЮТ ПОСЛЕДНИМ.
Запуск (после lenta_kanat.py и ruchnoj_stend.py): python ruchnoj_shchel.py → asm/s_*.stl, params_s.json (сцена), stl/sch_*.stl (на стол);
сцена — blender_lenta_kanat.py -- shchel check render → lenta_kanat_shchel.blend (+ img/s_*.png); столы 160 и 161 — make_3mf_lk.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build123d import *
import lenta_kanat as lk
import ruchnoj_stend as rs

k, k4 = lk.k, lk.k4
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
T, W_L, L0, P = lk.T, lk.W_L, lk.L0, lk.P
XB, TX, TY = lk.XB, k4.TX, k4.TY                 # пол рамки ±3.4 (упор на ±21.1), верх и стенки ±4.25, полуширина 6.2
Y_IN = k4.RAIL_Y + k4.RAIL_G                     # стенки рамки с |y| 5.25 (доска ±5.0)
Z0 = lk.Z_IN                                     # нижняя грань ленты
Z_RT0, Z_RT1 = k4.Z_RT0, k4.Z_RT1                # верх рамки 24.05…25.65 — как у рамки первого стенда (над доской 0.25)
Z_FL0, Z_FL1 = 20.4, k4.Z_RL0 - 0.3              # пол рамки 20.4…21.5: над перемычкой петли 0.26, над зубьями 0.6, под доской 0.3
V_L, V_HK = 6.0, 1.2                             # винт М2 × 6 потай: длина с головкой, высота головки (Ø3.8)
X_V = -1.1                                       # винт и штырь сдвинуты от середины тележки к ролику на 1.1
B_S0, B_S1, B_W = -2.7, 0.5, 1.5                 # штырь конца А: вдоль ленты −2.7…+0.5 от стыка, |y| ≤ 1.5
T_B = Z_RT0 - Z0                                 # высота штыря от нижней грани ленты — до низа верха рамки (5.11)
R_PIL = 0.9                                      # отверстие под резьбу М2 — Ø1.8 (стенки штыря 0.6 и 0.7; резьба длинная, натяг можно меньше)
ST_L, ST_T = 1.5, 0.8                            # перемычка петли конца Б: 1.5 вдоль ленты, толщина 0.8 (4 слоя)
Y_LN0, Y_LN1 = 1.6, 2.7                          # дорожки петли по бокам штыря: |y| 1.6…2.7 (лента здесь на 0.2 шире с каждой стороны)
S_A1 = B_S1 + ST_L + 0.3                         # полная ширина конца А — за перемычкой петли (2.3 от стыка)
U_B1 = -B_S0 + 0.3                               # полная ширина конца Б — за штырём (3.0 от стыка)
SL_W, X_SL = 1.7, 24.5                           # щель в доске: 3.4 мм, по x ±24.5 (концы доски в вилках — сплошные)
WIN = 0.1                                        # окно в полу рамки больше штыря на 0.1 с каждой стороны
BR_H = 1.0                                       # бортики под палец по торцам верха: высота 1.0, к площадке — скос 45° (печать рамки на торце)
J_NET = (0, 1)                                   # зубья звёздочки, которых нет: при тележке в центре они на 112.5° и 157.5° от верха (в сторону +x),
                                                 # у упора со стороны звёздочки (+21) — на −13.6° и +31.4°, то есть под штырём и под хвостиком А
A_MARK = 45.0                                    # риска на торце ручки — посередине между убранными зубьями (локальный угол звёздочки)


def doska_s():
    """доска в те же вилки, со сквозной щелью 3.4 мм по центру"""
    return rs.doska_ruch() - BB(-X_SL, X_SL, -SL_W, SL_W, rs.DZ0 - 1, k4.Z_RL1 + 1)


def zvezdochka_s_lok():
    """звёздочка с ручкой ручного стенда без двух зубьев J_NET и с риской на торце ручки; в координатах венца (ось z, зубья внизу) — так и печатается"""
    zc = lambda y: y - k.Y_ROT
    z1 = zc(W_L / 2)
    v = CZ(lk.R, zc(lk.Y_SH), z1)
    prof = [(lk.R - 0.4, -lk.TOOTH_T / 2), (lk.R + lk.TOOTH_H, -lk.TOOTH_T / 2), (lk.R + lk.TOOTH_H, lk.TOOTH_T / 2), (lk.R - 0.4, lk.TOOTH_T / 2)]
    zub = Pos(0, 0, zc(lk.Y_SH)) * extrude(make_face(Polyline(*prof, close=True)), lk.TOOTH_Y)
    for j in range(lk.N):
        if j not in J_NET: v += Rot(0, 0, 22.5 + 360.0 / lk.N * j) * zub
    v = v & CZ(lk.R + lk.TOOTH_H, zc(lk.Y_SH) - 1, z1 + 1)
    v += CZ(rs.KN_R, z1 - 0.01, z1 + rs.KN_H)
    for j in range(6):
        v += Rot(0, 0, 60 * j) * Pos(rs.KN_R + 0.15, 0, z1 + rs.KN_H / 2) * Box(0.7, 0.8, rs.KN_H + 0.02)
    v -= CZ(rs.BORE_R, zc(lk.Y_SH) - 1, z1 + rs.KN_H + 1)
    return v - Rot(0, 0, A_MARK) * BB(rs.BORE_R - 0.5, rs.KN_R + 1, -0.4, 0.4, z1 + rs.KN_H - 0.5, z1 + rs.KN_H + 1)   # риска на торце ручки


def ramka(xc=0.0):
    """тележка-рамка на доске: верх под палец с бортиками, стенки по краям доски, пол под доской с окном под штырь ленты; печать на торце"""
    r = BB(xc - TX, xc + TX, -TY, TY, Z_RT0, Z_RT1)
    for sy in (1, -1):
        r += BB(xc - TX, xc + TX, *sorted((sy * Y_IN, sy * TY)), Z_FL0, Z_RT0 + 0.01)                   # стенки
    r += BB(xc - XB, xc + XB, -Y_IN - 0.01, Y_IN + 0.01, Z_FL0, Z_FL1)                                  # пол; его торцы — упоры хода
    r -= BB(xc + B_S0 - WIN, xc + B_S1 + WIN, -B_W - WIN, B_W + WIN, Z_FL0 - 1, Z_FL1 + 1)              # окно под штырь
    for sx in (1, -1):                                                                                  # бортики: снаружи отвесные, к площадке — скос 45°
        prof = [(sx * TX, Z_RT1 - 0.01), (sx * TX, Z_RT1 + BR_H), (sx * (TX - BR_H), Z_RT1 - 0.01)]
        r += Pos(xc, TY, 0) * Rot(90, 0, 0) * extrude(make_face(Polyline(*prof, close=True)), 2 * TY)
    r -= CZ(1.1, Z_RT0 - 1, Z_RT1 + 1, xc + X_V, 0)
    return r - Pos(xc + X_V, 0, Z_RT1 - 1.07) * Cone(1.1, 1.95, 1.08, align=(Align.CENTER, Align.CENTER, Align.MIN))   # потай Ø3.9


def shtyr(xc=0.0):
    """штырь конца А отдельно — для сцены и проверок (на печати он заодно с лентой)"""
    return BB(xc + B_S0, xc + B_S1, -B_W, B_W, Z0, Z0 + T_B) - CZ(R_PIL, Z_RT1 - V_L - 0.2, Z0 + T_B + 1, xc + X_V, 0)


def vint(xc=0.0):
    x = xc + X_V
    q = Pos(x, 0, Z_RT1 - V_HK) * Cone(1.0, 1.9, V_HK, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, Z_RT1 - V_L, Z_RT1 - V_HK + 0.01, x, 0)
    return q - Pos(x, 0, Z_RT1) * Box(0.5, 2.6, 1.0)


def lenta_s(dl=0.0, marks=0, scene=False):
    """развёртка ленты (конец А — у s = 0, конец Б — у s = L0). scene=True — для сцены: без штыря (он там отдельной деталью),
    хвостик А — от его передней грани, перемычка петли поднята на толщину ленты (в сборке она лежит на хвостике А)."""
    t = BB(S_A1, L0 - U_B1, -W_L / 2, W_L / 2, 0, T)
    for i in range(1, lk.N_LOOP - 1):
        t -= BB((i + 0.5) * P - lk.HOLE_S / 2, (i + 0.5) * P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, -1, T + 1)
    t += BB(B_S1 if scene else B_S0, S_A1 + 0.01, -B_W, B_W, 0, T)                                      # хвостик А по центру
    if not scene:
        t += BB(B_S0, B_S1, -B_W, B_W, 0, T_B) - CZ(R_PIL, Z_RT1 - V_L - 0.2 - Z0, T_B + 1, X_V, 0)     # штырь с отверстием под резьбу
    zs = T if scene else 0.0
    e = BB(-B_S1 - ST_L, -B_S1, -Y_LN1, Y_LN1, zs, zs + ST_T)                                           # конец Б (u — от стыка в сторону ролика): перемычка
    for sy in (1, -1):
        e += BB(-B_S1 - (0.2 if scene else 0.0), U_B1 + 0.01, *sorted((sy * Y_LN0, sy * Y_LN1)), 0, T)   # дорожки по бокам штыря
        if scene: e += BB(-B_S1 - 0.2, -B_S1, *sorted((sy * Y_LN0, sy * Y_LN1)), T - 0.01, T + ST_T)    # (в сцене — ступенька к поднятой перемычке)
    t += Pos(L0, 0, 0) * Rot(0, 0, 180) * e
    for m in range(marks):
        x = L0 / 2 + 2.0 * (m - (marks - 1) / 2)
        t -= BB(x - 0.4, x + 0.4, W_L / 2 - 0.6, W_L / 2 + 1, -1, T + 1)
    return scale(t, (1 + dl / L0, 1, 1)) if dl else t


def prirost(d, h=0.0):
    """на сколько длиннее путь ленты, если она сходит с жёсткого узла за d мм после касательной барабана и на h выше плоскости ленты"""
    r = lk.R
    if d <= 0 and h <= 0: return 0.0
    pl = math.hypot(d, r + h); tl = math.sqrt(pl * pl - r * r)
    return tl + d - r * (math.atan2(d, r + h) + math.acos(r / pl))


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    zl = zvezdochka_s_lok()
    o, zv, d, rl = rs.osnova_ruch(), k.na_os(zl), doska_s(), lk.rolik()
    stat = {"основа": o, "звёздочка": zv, "доска со щелью": d, "ролик": rl}
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    for xc in (-lk.TRAVEL - 0.1, -lk.TRAVEL, -15.0, 0.0, 15.0, lk.TRAVEL, lk.TRAVEL + 0.1):
        st = dict(stat); st["звёздочка"] = k.na_os(Rot(0, 0, math.degrees(xc / lk.RN)) * zl)           # звёздочка повёрнута вслед за тележкой
        for nh, h in (("рамка", ramka(xc)), ("штырь", shtyr(xc)), ("винт", vint(xc))):
            for n, q in st.items():
                v = iv(h, q)
                if v > 0.005: bad += 1; print("  x=%+.1f %s × %s %.3f" % (xc, nh, n, v))
    rm, sh, vt = ramka(0), shtyr(0), vint(0)
    lt_sc = lenta_s(scene=True); lt_as = Pos(0, 0, Z0) * lt_sc
    vv = {"лента × рамка": iv(lt_as, rm), "лента × штырь": iv(lt_as, sh), "рамка × штырь": iv(rm, sh)}
    for n, v in vv.items():
        if v > 0.005: bad += 1; print("  %s %.3f" % (n, v))
    lt = lenta_s(); lb = lt.bounding_box(); rb = rm.bounding_box()
    ang = [(22.5 + 45 * j + 90) % 360 for j in J_NET]
    print("ВАРИАНТ «БОЛТИК В ЩЕЛИ», штырь до винта: %s | рамка %.1f × %.1f × %.2f, тел %d; верх %.2f…%.2f (над доской %.2f), бортики до %.2f; пол %.2f…%.2f "
          "(под доской %.2f, над перемычкой петли %.2f, над зубьями %.2f); штырь %.1f × %.1f × %.2f; винт М2 × %.0f: кончик %.2f (низ ленты %.2f), резьбы в штыре %.2f; "
          "щель %.1f, штырь в щели %.1f; до упора у края хода %.2f; рамка до доски %.2f, штырь до доски %.2f" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, rb.size.X, rb.size.Y, rb.size.Z, len(rm.solids()), Z_RT0, Z_RT1, Z_RT0 - k4.Z_RL1, Z_RT1 + BR_H, Z_FL0, Z_FL1,
              rs.DZ0 - Z_FL1, Z_FL0 - (Z0 + T + ST_T), Z_FL0 - (lk.Z_M + lk.R + lk.TOOTH_H), B_S1 - B_S0, 2 * B_W, T_B, V_L, Z_RT1 - V_L, Z0, Z0 + T_B - (Z_RT1 - V_L),
              2 * SL_W, 2 * B_W, ramka(lk.TRAVEL).distance_to(o), rm.distance_to(d), sh.distance_to(d)))
    print("звёздочка: нет зубьев %s (при тележке в центре они на %s° от верха, у упора +21 — на %s°); риска на торце ручки у упора +21 — на %+.1f° от верха" % (
        J_NET, ", ".join("%.1f" % a for a in ang), ", ".join("%+.1f" % (((a + math.degrees(lk.TRAVEL / lk.RN) + 180) % 360) - 180) for a in ang),
        ((A_MARK + 90 + math.degrees(lk.TRAVEL / lk.RN) + 180) % 360) - 180))
    print("путь ленты у края хода длиннее: у звёздочки на %.3f мм (штырь за касательной на %.1f), у ролика на %.3f мм (петля сходит с высоты %.1f за %.1f после касательной)" % (
        prirost(lk.TRAVEL - lk.X_R + B_S1), lk.TRAVEL - lk.X_R + B_S1, prirost(lk.TRAVEL - lk.X_R - B_S1, T), T, lk.TRAVEL - lk.X_R - B_S1))
    ib = 2 * B_W * (B_S1 - B_S0) ** 3 / 12                                                              # штырь на изгиб вдоль хода: от ленты до окна пола
    print("сечения: хвостик А %.2f мм² (%.2f·F МПа), дорожки петли %.2f мм² (%.2f·F), смятие перемычки о штырь %.2f мм²; изгиб штыря между лентой и полом рамки %.2f·F МПа; "
          "доска: %.0f %% жёсткости сплошной" % (2 * B_W * T, 1 / (2 * B_W * T), 2 * (Y_LN1 - Y_LN0) * T, 1 / (2 * (Y_LN1 - Y_LN0) * T), 2 * B_W * ST_T,
                                                 (Z_FL0 - Z0 - T / 2) * (B_S1 - B_S0) / 2 / ib, 100 * (rs.RY - SL_W) / rs.RY))
    print("лента: %.2f × %.2f × %.2f мм, одним телом: %s" % (lb.size.X, lb.size.Y, lb.size.Z, len(lt.solids()) == 1))
    for d_ in (lk.OUT, lk.PRN):                                                      # детали прежней версии этого варианта (площадка с башмаком) больше не нужны
        for f in ("s_ploshchadka.stl", "s_bashmak.stl", "s_bobyshka.stl", "sch_ploshchadka.stl", "sch_bashmak.stl"):
            if os.path.exists(os.path.join(d_, f)): os.remove(os.path.join(d_, f))
    for n, q in (("s_doska", d), ("s_zvezdochka", zv), ("s_ramka", rm), ("s_shtyr", sh), ("s_vint", vt), ("s_lenta_razvertka", lt_sc)):
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prm = json.load(open(os.path.join(HERE, "params.json"))); prm["A_X"] = B_S1; prm["A_XA"] = -B_S1; prm["A_XB"] = B_S1
    json.dump(prm, open(os.path.join(HERE, "params_s.json"), "w"), indent=1)
    prn = {"sch_doska": d,                                                           # плашмя
           "sch_zvezdochka": zl,                                                     # зубьями на стол, ручкой вверх
           "sch_ramka": Rot(0, 90, 0) * rm}                                          # на торце: тоннель под доску вертикально, мостиков почти нет
    for dl, mk, nm_ in lk.VAR: prn["sch_lenta_" + nm_] = lenta_s(dl, mk)             # плашмя, штырём вверх
    for n, q in prn.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q; bb = q.bounding_box()
        export_stl(q, os.path.join(lk.PRN, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
        print("  на печать %-16s %6.2f × %5.2f × %5.2f  объём %7.1f мм³, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume, len(q.solids())))
    print("готово")
