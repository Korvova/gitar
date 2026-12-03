# -*- coding: utf-8 -*-
r"""Гусеница v6 «клёпка» (30.11.2026, владелец: «всё максимально просто — как автомат Калашникова»). КОНЦЕПТ для просмотра.
Ремень 5 мм (стабильнее), на спинке — выступ-гнездо с Т-пазом поперёк ремня (TPU, стенки пружинят);
тележка снизу — ножка с Т-лапкой: ставится сверху и защёлкивается в гнездо, как клёпка. Тележка лежит на двух направляющих
(планки по бокам, выступ проходит между ними), кромки направляющих не дают ей проворачиваться; концевые стойки направляющих — упоры хода.
У края хода выступ держит ремень прямым — ремень чуть отходит от ролика (ролик ниже линии, ничего не цепляет).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka.py  → asm_klepka/*.stl, потом blender -b -P blender_klepka.py
"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_klepka"); os.makedirs(A, exist_ok=True)

P, N, NP = 2.659, 41, 12                     # 30.11: 41 зуб — оси ±19.27, юбки роликов до 25.55: всё в гриф 52 (21.1–21.2: струны 42 + края)
R_D = NP * P / (2 * math.pi)                 # ролик Ø10.16
X_R = (N * P - 2 * math.pi * R_D) / 4        # оси роликов ±20.6
H, WT, TB, CLR = 0.7, 0.9, 0.9, 0.1
T_FL = 0.6; R_FL = R_D + TB + 0.3
W = 5.0                                      # ремень 5 мм (владелец)
T_B = 2.5; R_M = 11.0; Z_M = T_B + R_M + 0.5 # ось мотора и роликов 14.0
import nasadka_demo as nd                    # насадка на ротор: переходник → платформа со штыком 4.6 → шестерня с квадратным пазом (21.30)
Y_PL1 = -(W / 2 + 0.4 / 2 + T_FL) - 0.0      # низ нижней юбки ведущей шестерни (−3.3)
Y_PLAT = -8.95                               # верх платформы — снаружи задней стенки (её наружная грань −6.95); 30.11 (владелец): было −7.15 — зазор 0.2, закусывало; теперь 1.0, штык и уступ длиннее на 0.8
Y_ROT = Y_PLAT - nd.T3 - nd.T_PL3; Y_CAP1 = Y_ROT - 13.0 - 7.5    # торец ротора (−15.65), конец стакана
Z_BACK = Z_M + R_D + TB                      # спинка верхней ветви 19.98

# выступ-гнездо на ремне (TPU)
BX = 3.2                                     # вдоль ремня ±3.2 (6.4)
CAV_X, CAV_Z0, CAV_Z1 = 2.0, Z_BACK + 0.55, Z_BACK + 1.65    # полость под лапку
NECK_X = 0.8                                 # горло ±0.8
BZ1 = Z_BACK + 2.45                          # верх выступа 22.43
# тележка
G = 0.15
TX, TY = 4.25, 6.2                           # корпус 8.5 вдоль хода (21.4) × ±6.2 (01.12, владелец: шире — кнопка, таблетка и штыри с нормальными стенками; было ±5.2)
TZ0 = BZ1 + 0.2; TZ1 = TZ0 + 1.5             # низ корпуса над выступом, толщина 1.5
FOOT_X, FOOT_Y = CAV_X - G, 2.0              # Т-лапка
STEM_X = NECK_X - G
# направляющие
RY0, RY1 = 2.9, 5.5                          # планка |y| 2.9…5.5 (юбки роликов до 3.3, но они ниже — до z 20.3)
RZ1 = TZ0; RZ0 = RZ1 - 1.2                   # планка 1.2, верх = низ тележки
LIP0, LIP1, LIPZ = TY + G, TY + G + 1.0, TZ0 + 1.2      # кромка снаружи корпуса тележки
PX0, PX1 = 25.3, 26.0                        # торцы 0.7: снаружи ±26.0 = гриф 52; упор тележки 8.5 → ход ±21.05
PY0 = 3.6


def BB(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def CY(r, y0, y1, x, z):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(r, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rolik(x, bore=1.1):
    hub = W + 0.4
    p = CY(R_D, -hub / 2, hub / 2, x, Z_M)
    for k in range(NP):                      # пазы под зубья ремня
        a = 2 * math.pi * k / NP
        p -= Pos(x + (R_D + 0.14) * math.cos(a), 0, Z_M + (R_D + 0.14) * math.sin(a)) * Rot(0, -math.degrees(a), 0) * Box(H + 1.02, hub + 2, WT + 2 * CLR)
    p += CY(R_FL, -hub / 2 - T_FL, -hub / 2, x, Z_M) + CY(R_FL, hub / 2, hub / 2 + T_FL, x, Z_M)
    return p - CY(bore, -10, 10, x, Z_M)


def remen():
    def st(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    return st(R_D + TB) - st(R_D)


def gnezdo(xc=0.0):
    b = BB(xc - BX, xc + BX, -W / 2, W / 2, Z_BACK - 0.01, BZ1)
    b -= BB(xc - CAV_X, xc + CAV_X, -W, W, CAV_Z0, CAV_Z1)
    b -= BB(xc - NECK_X, xc + NECK_X, -W, W, CAV_Z1 - 0.01, BZ1 + 1)
    for s in (-1, 1):                        # фаска на входе горла — лапка раздвигает стенки
        b -= Pos(xc + s * NECK_X, 0, BZ1) * Rot(0, 45, 0) * Box(0.7, 2 * W, 0.7)
    return b


def telezhka(xc=0.0):
    t = BB(xc - TX, xc + TX, -TY, TY, TZ0, TZ1)
    for s in (-1, 1):                        # бортики для пальца на концах
        t += BB(*sorted((xc + s * (TX - 1.0), xc + s * TX)), -(CAPY0 - G), CAPY0 - G, TZ1 - 0.01, TZ1 + 2.5)   # 30.11: уже — проходят между козырьками
    t += BB(xc - STEM_X, xc + STEM_X, -FOOT_Y, FOOT_Y, CAV_Z1 - 0.2, TZ0 + 0.01)        # ножка сквозь горло
    foot = BB(xc - FOOT_X, xc + FOOT_X, -FOOT_Y, FOOT_Y, CAV_Z0 + 0.15, CAV_Z1 - 0.05)  # Т-лапка
    for s in (-1, 1):                        # скосы снизу — защёлкивается сверху
        foot -= Pos(xc + s * FOOT_X, 0, CAV_Z0 + 0.15) * Rot(0, 45, 0) * Box(1.2, 2 * W, 1.2)
    return t + foot


WEDGE = True                                 # скос 45° под планками (klepka4 выключает)
TONG, G_PAZ = 1.4, 0.1                       # 30.11 (владелец): стенки короба уходят выступом 1.4 в пазы дна (глубина 1.5, зазор 0.1) — ставится только как надо
WALL_T = 1.6                                 # 30.11 (владелец): «чтобы не хлюпало» — стенки вместо тонких стоек
# 30.11 (владелец): тележку качало вокруг лапки — козырьки сверху стенок над краями корпуса тележки (зазор 0.15).
# Ставить: тележку защёлкнуть в гнездо, потом половинки короба в пазы дна — козырьки ложатся над краями.
CAPY0 = TY - 0.8                             # козырёк внутрь до |y| = 4.4
CAPZ0 = TZ1 + G; CAPZ1 = CAPZ0 + 0.8
SLOT_W = 4.6                                 # пазы снизу в задней стенке: проставка ведущего (r 3.9) и столбик свободного


def napravl():
    """Короб одной деталью: две планки с кромками + 4 стенки до дна. Передняя (+y) и торцевые — сплошные,
    задняя (−y) — с двумя пазами, открытыми снизу (проставка ведущего, столбик свободного): короб опускают сверху на собранный узел."""
    YW = LIP0 + WALL_T                       # наружная грань стенок
    r = Part()
    for s in (-1, 1):
        r += BB(-PX1, PX1, *sorted((s * RY0, s * LIP0)), RZ0, RZ1)                        # планка
        r += BB(-PX1, PX1, *sorted((s * LIP0, s * YW)), T_B - TONG, CAPZ1)                # боковая стенка до дна + выступ в паз (сверху — кромка и козырёк)
        r += BB(-PX1, PX1, *sorted((s * CAPY0, s * (LIP0 + 0.01))), CAPZ0, CAPZ1)        # козырёк над краем тележки
        dy = LIP0 - RY0                                                                   # скос 45° под планкой (печать без поддержек; юбки роликов ниже)
        wedge = extrude(Pos(0, 0, 0) * make_face(Polyline((RY0, RZ0), (LIP0 + 0.01, RZ0), (LIP0 + 0.01, RZ0 - dy), (RY0, RZ0))), 2 * PX1)
        wedge = Pos(-PX1, 0, 0) * Rot(0, 0, 90) * Rot(90, 0, 0) * wedge                   # профиль (y, z) → вдоль x
        if WEDGE: r += wedge if s > 0 else Rot(0, 0, 180) * wedge                  # (половинки печатаются плашмя — скос можно выключить)
        for sy in (-1, 1):                                                                # торцы — только по бокам от ремня (юбки роликов |y| ≤ 3.3 проходят между)
            r += BB(*sorted((s * PX0, s * PX1)), *sorted((sy * PY0, sy * YW)), T_B - TONG, LIPZ)
            r += BB(*sorted((s * PX0, s * PX1)), *sorted((sy * RY0, sy * PY0)), RZ0, LIPZ)   # над юбками (они до z 20.3) — упор тележки
    for x, w in ((X_R, SH * math.sqrt(2) + 0.9), (-X_R, 5.0 + 0.8)):     # паз под вращающийся уступ 6 × 6 (диагональ 8.5)                                # пазы снизу в задней стенке
        r -= BB(x - w / 2, x + w / 2, -YW - 1, -LIP0 + 0.01, T_B - TONG - 1, Z_M + 4.6)
    return r


def korob_half(s):
    """30.11 (владелец): короб на две детали — печать плашмя (наружной стенкой на стол). Половины и так не связаны
    (между ними проходит ремень с юбками роликов) — каждая стоит в своих пазах дна. s = +1 передняя, −1 задняя (с пазами)"""
    YW = LIP0 + WALL_T
    return napravl() & BB(-40, 40, *sorted((0, s * (YW + 1))), -5, 40)


# 30.11 (владелец): кронштейн мотора — на салазках: ездит по пазу дна вперёд-назад (±3), ушки с прорезями на 2 × М2 × 6;
# под неподвижным стаканом — подкладка (едет вместе с салазками). Подбирать зазор платформа — задняя стенка короба.
SK_X = 8.0                                   # нога салазок в пазу: x ±8 от оси мотора
SK_D = 1.5                                   # паз в дне глубиной 1.5 (под ним 1.0)
SK_G = 0.15                                  # зазор в пазу
SK_TR = 3.0                                  # ход салазок ±3
SK_Y1 = Y_CAP1 + 7.5 - 0.6                   # нога до конца стакана (дальше крутится корпус)
SK_Y0 = Y_CAP1 - 2.5 - 9.0                   # нога назад за кронштейн (там ушки)
SK_EX = 10.25                                # ушки: прорези на x = ±10.25 от оси
SK_SCR_Y = SK_Y0 + 4.5                       # винты в дне (середина прорезей)


LOZHE = True                                 # ложе под стакан мотора (03.12)
SK_PAZ = True                                # паз в дне под ногу салазок (03.12: у троса — без паза, салазки плоские на дне)


def salazki(dy=0.0):
    zb = T_B - SK_D if SK_PAZ else T_B
    s_ = BB(X_R - SK_X, X_R + SK_X, SK_Y0, SK_Y1, zb, Z_M - R_M)                         # нога в пазу; сверху — подкладка под стакан (касается)
    pl = BB(X_R - 13.5, X_R + 13.5, Y_CAP1 - 2.5, Y_CAP1, T_B, Z_M + 12.0)                # кронштейн за стаканом (вне паза — на дне)
    for a in range(0, 360, 60):                                                            # 6 × М2 на Ø18, потай под головку снаружи
        x, z = X_R + 9 * math.cos(math.radians(a + 30)), Z_M + 9 * math.sin(math.radians(a + 30))
        pl -= CY(1.1, Y_CAP1 - 3.5, Y_CAP1 + 1, x, z) + CY(2.0, Y_CAP1 - 3.5, Y_CAP1 - 2.5 + 1.2, x, z)
    pl -= CY(3.0, Y_CAP1 - 3.5, Y_CAP1 + 1, X_R, Z_M)                                      # провода стакана
    s_ += pl
    if LOZHE:                                                                              # 03.12 (владелец): полукруглое ложе под стакан — от кронштейна до конца стакана (дальше корпус крутится)
        lz = BB(X_R - 13.5, X_R + 13.5, Y_CAP1 - 0.01, SK_Y1, T_B, Z_M)
        s_ += lz - CY(R_M + 0.1, Y_CAP1 - 1, SK_Y1 + 1, X_R, Z_M)
    for sx in (-1, 1):                                                                     # ушки на дне по бокам паза, с прорезями
        ear = BB(*sorted((X_R + sx * (SK_X - 0.01), X_R + sx * (SK_EX + 2.25))), SK_Y0, Y_CAP1 - 2.5 + 0.01, T_B, T_B + 3.5)   # ушки лежат на дне
        ear -= BB(X_R + sx * SK_EX - 1.15, X_R + sx * SK_EX + 1.15, SK_SCR_Y - SK_TR - 1.15, SK_SCR_Y + SK_TR + 1.15, zb - 1, T_B + 5)
        s_ += ear
        s_ += BB(*sorted((X_R + sx * 4.0, X_R + sx * 6.0)), SK_Y0 + 0.5, Y_CAP1 - 2.5 + 0.01, zb, T_B + 7.0)   # косынки
    return Pos(0, dy, 0) * s_


def osnova():
    b = BB(-31.0, 34.5, SK_Y0 - SK_TR - 3.0, LIP0 + WALL_T + 1.5, 0, T_B)
    if SK_PAZ: b -= BB(X_R - SK_X - SK_G, X_R + SK_X + SK_G, SK_Y0 - SK_TR - SK_G, SK_Y1 + SK_TR + SK_G, T_B - SK_D, T_B + 1)   # паз под салазки мотора
    for sx in (-1, 1):
        b -= CZ(0.85, -1, T_B + 1, X_R + sx * SK_EX, SK_SCR_Y)                               # М2 × 6 саморезом (сквозь ушки салазок)
    YW = LIP0 + WALL_T; g, zp = G_PAZ, T_B - TONG - 0.1                                   # пазы под выступы стенок короба
    slots = [(X_R, SH * math.sqrt(2) + 0.9), (-X_R, 5.0 + 0.8)]
    b -= BB(-PX1 - g, PX1 + g, LIP0 - g, YW + g, zp, T_B + 1)                                 # передняя стенка — во всю длину
    xs = sorted([-PX1 - g, PX1 + g] + [x + d * (w / 2 - g) for x, w in slots for d in (-1, 1)])
    for x0, x1 in zip(xs[0::2], xs[1::2]):                                                   # задняя — между её пазами
        b -= BB(x0, x1, -YW - g, -LIP0 + g, zp, T_B + 1)
    for sx in (-1, 1):
        for sy in (-1, 1):                                                                   # торцы
            b -= BB(*sorted((sx * (PX0 - g), sx * (PX1 + g))), *sorted((sy * (PY0 - g), sy * (YW + g))), zp, T_B + 1)
    post = BB(-X_R - 2.5, -X_R + 2.5, -8.6, -W / 2 - 0.4 - T_FL - 0.3, T_B - 0.01, Z_M + 3.0)   # столбик свободного ролика
    b += post - CY(0.85, -9.6, 0, -X_R, Z_M)                                               # М2 × 12 саморезом
    return b


L_RING = N * P * (1 - 0.005); R_ROOT = L_RING / (2 * math.pi)       # ремень-кольцо 41 зуб, на 0.5 % короче петли


def remen_kolco():
    """ремень TPU для печати: кольцо (ось z = ширина 5), 41 зуб внутрь (0.9 × 0.7, спинка 0.9), снаружи — выступ-гнездо"""
    ro = R_ROOT + TB
    b = Cylinder(ro, W, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Pos(0, 0, -1) * Cylinder(R_ROOT, W + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    u, c = WT / 2, 0.1
    tooth = make_face(Polyline((-u, 0.05), (-u, -(H - c)), (-u + c, -H), (u - c, -H), (u, -(H - c)), (u, 0.05), (-u, 0.05)))
    for kk in range(N):
        a = 360.0 * kk / N
        b += Rot(0, 0, a) * Pos(R_ROOT, 0, 0) * Rot(0, 0, -90) * extrude(tooth, W)          # зуб внутрь
    g = Pos(0, 0, -Z_BACK) * (gnezdo(0) + BB(-BX, BX, -W / 2, W / 2, Z_BACK - 0.5, Z_BACK))          # выступ + подложка под кривизну кольца
    g = Pos(ro, 0, W / 2) * Rot(0, 0, 90) * Rot(90, 0, 0) * g
    return b + (g - Pos(0, 0, -1) * Cylinder(R_ROOT + 0.3, W + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def motor():
    return CY(R_M, Y_CAP1, Y_ROT, X_R, Z_M)


def na_os(p):                                # деталь насадки (ось z от торца ротора) → ось мотора в стенде (вдоль +y)
    return Pos(X_R, Y_ROT, Z_M) * Rot(-90, 0, 0) * p


SQ_L = (Y_PL1 - Y_PLAT) + 2 * T_FL + W + 0.4 - 0.1           # штык от платформы сквозь стенку; торец на 0.1 короче шестерни — фиксатор прижимает её к уступу


SH = 6.0                                     # уступ штыка 6 × 6: шестерня упирается в него (зазор 0.05)
SH_L = (Y_PL1 - 0.05) - Y_PLAT


def privod():
    """ведущий узел: переходник, платформа со штыком, 8 винтов М2 × 6, шестерня с квадратным пазом"""
    zg = Y_PL1 - Y_ROT
    d = {"переходник": na_os(nd.perehodnik()), "платформа": na_os(nd.platforma(SQ_L, SH_L, SH, 5.5)), "шестерня": na_os(nd.shesternya3(zg))}
    z_e = zg + 2 * T_FL + W + 0.4                                     # наружный торец шестерни (y = +3.3)
    d["фиксатор"] = na_os(nd.fiksator(z_e)); d["винт фиксатора"] = na_os(nd.vint_pot(z_e))
    d["винты"] = na_os(Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3])
    return d


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = privod()
    stat = {"основа": osnova(), "салазки": salazki(), "мотор": motor(), "ролик-": rolik(-X_R), "направляющие": napravl(), **pv}
    bad = 0
    ok = [{"основа", "мотор"}, {"салазки", "мотор"}, {"основа", "ролик-"}, {"мотор", "винты"}, {"переходник", "винты"}, {"платформа", "винты"}, {"фиксатор", "винт фиксатора"}, {"платформа", "винт фиксатора"}]
    nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    for xc in (-21.0, -15, 0, 15, 21.0):
        t, g = telezhka(xc), gnezdo(xc)
        for n, q in stat.items():
            for k, part in (("тележка", t), ("гнездо", g)):
                v = iv(part, q)
                if v > 0.01: bad += 1; print("  x=%+.1f %s × %s %.3f" % (xc, k, n, v))
        v = iv(t, g)
        if v > 0.01: bad += 1; print("  x=%+.1f тележка × гнездо %.3f" % (xc, v))
    if iv(Pos(0, 0, 0.5) * telezhka(0), gnezdo(0)) < 0.01: bad += 1; print("  лапка не держит вверх")
    import math as _m
    for xc in (0, 15):                                                                       # качание: поднять один конец — упрётся в козырёк?
        tilt = Pos(xc, 0, TZ0) * Rot(0, -3, 0) * Pos(-xc, 0, -TZ0) * telezhka(xc)
        if iv(tilt, napravl()) < 0.01: bad += 1; print("  x=%+d: тележку качает на 3° — козырьки не держат" % xc)
    if iv(telezhka(21.3), napravl()) < 0.01: bad += 1; print("  упоры не держат ход")
    for dy in (-SK_TR, SK_TR):
        v = iv(salazki(dy), osnova())
        if v > 0.01: bad += 1; print("  салазки dy=%+.0f × дно %.3f" % (dy, v))
    if iv(salazki(0), motor()) > 0.05: bad += 1; print("  подкладка врезается в мотор %.3f" % iv(salazki(0), motor()))
    if iv(Pos(0.3, 0, 0) * napravl(), osnova()) < 0.01 or iv(Pos(0, 0.3, 0) * napravl(), osnova()) < 0.01: bad += 1; print("  короб не держится в пазах")
    print("КЛЁПКА: %s | ремень %g мм, верх выступа %.2f, низ тележки %.2f, верх корпуса %.2f, верх бортиков %.2f; ход до упоров ±%.1f" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, W, BZ1, TZ0, TZ1, TZ1 + 2.5, PX0 - TX))
    print("  привод: торец ротора y = %.2f, платформа до %.2f (наружная грань задней стенки −7.95), штык %.1f × %.1f длиной %.2f" % (Y_ROT, Y_PLAT, nd.SQ, nd.SQ, SQ_L))
    for n, p in (("osnova", osnova()), ("motor", motor()), ("rol_svob", rolik(-X_R)), ("rol_ved", pv["шестерня"]), ("remen", remen()),
                 ("perehodnik", pv["переходник"]), ("platforma", pv["платформа"]), ("vinty", pv["винты"]), ("fiksator", pv["фиксатор"] + pv["винт фиксатора"]),
                 ("gnezdo", gnezdo(0)), ("tel", telezhka(0)), ("napravl", napravl()), ("salazki", salazki())):
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    OUT = os.path.join(HERE, "stl_klepka"); os.makedirs(OUT, exist_ok=True)
    import trimesh
    pz = {"kl_osnova": (osnova(), (0, 0, 0)), "kl_salazki": (salazki(), (0, 0, 0)), "kl_korob": (napravl(), (0, 0, 0)),                   # короб — стенками на стол
          "kl_korob_pered": (korob_half(1), (-90, 0, 0)), "kl_korob_zad": (korob_half(-1), (90, 0, 0)),   # 30.11: половинки плашмя, наружной стенкой на стол
          "kl_telezhka": (telezhka(0), (180, 0, 0)),                                                # бортиками на стол, лапка вверх
          "kl_svob_rolik": (rolik(-X_R, 1.1), (90, 0, 0)), "kl_ved_shesternya": (nd.shesternya3(), (0, 0, 0)),
          "kl_perehodnik": (nd.perehodnik(), (0, 0, 0)), "kl_platforma": (nd.platforma(SQ_L, SH_L, SH, 5.5), (0, 0, 0)),
          "kl_fiksator": (nd.fiksator(0), (180, 0, 0)), "kl_remen_kolco41_TPU": (remen_kolco(), (0, 0, 0))}
    for n, (prt, r) in pz.items():
        q = Rot(*r) * prt; bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
        f = os.path.join(OUT, n + ".stl"); export_stl(q, f, tolerance=0.004, angular_tolerance=0.05)
        m = trimesh.load(f); print("  %-22s %5.1f × %5.1f × %4.1f герм %s" % (n, *m.extents, m.is_watertight))
    print("готово")
