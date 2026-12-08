# -*- coding: utf-8 -*-
r"""БЛОК ИЗ ДВУХ ТЕЛЕЖЕК СО СТОЯЧИМИ МОТОРАМИ, ДВА ЭТАЖА ЛЕНТ (08.12.2026) — модель «посмотреть».
Владелец прислал набросок (два мотора стоят рядом, звёздочки внизу, ленты на ребре): «смоделируй блок из двух тележек, но когда моторы стоят так».
Первая модель была неверной — в ней тележки ехали вдоль лент. Его поправка: «это тележки в грифе для движения пальца по струнам… надо поперёк;
там же будет 4 пальца, то есть один блок и отзеркаленный другой»; «да, придётся делать два этажа, и расстояние между тележками совсем мелкое
должно быть, может быть буквально 3–5 мм».
Оси: x — поперёк грифа (ширина 52, ход тележек ±21), y — вдоль грифа от моторов к пальцам, z — вверх от пола.
- МОТОРЫ стоят рядом поперёк грифа (x = ∓11.75), ротором вниз, под общим кронштейном-навесом; передняя стенка кронштейна — щиток между роторами и пальцами.
- ДВЕ ДОРОЖКИ поперёк грифа: ближняя и дальняя, между тележками 4.1 мм. На каждой лента на ребре идёт между двумя угловыми роликами у краёв грифа
  (x = ±20.2) и от них — к звёздочке своего мотора: петля-треугольник. Тележка стоит снаружи от ленты, флажки ленты смотрят вверх.
- ДВА ЭТАЖА: лента дальней тележки идёт понизу (z 0.7…5.7) под ПАЛУБОЙ (z 6.1…8.1), лента ближней — поверху (z 8.5…13.5), по палубе же едет ближняя тележка.
  В одной плоскости нельзя: лента ближней тележки стоит поперёк всего грифа, и дальней ленте её не обойти.
- Петли: верхняя 31 шаг, нижняя 38 шагов; правый мотор стоит на 2 мм дальше от пальцев, чем левый. Звёздочку лента охватывает на 86° (верхняя) и 122° (нижняя) —
  это 1.9 и 2.7 зуба вместо 4, нужна прижимная дуга (в модели её ещё нет).
- ТЕЛЕЖКА: брусок снаружи от ленты + площадка под палец, нависающая над лентой на 0.8; в бруске гнездо под колышек флажка (открыто вниз) и один винт
  М2 × 6 сбоку — тот же узел, что в лежачем варианте, повёрнутый на ребро. Направляет и ограничивает ход шип в глухом пазу (у ближней — паз в палубе,
  у дальней — в полу). Площадки обеих тележек на одной высоте 19.4 мм.
- У краёв хода флажок заходит на угловой ролик, как в лежачем стенде: путь ленты +0.29 и +0.61 мм.
Запуск (после lenta_kanat.py, ruchnoj_stend.py, ruchnoj_ushki.py): python blok_stoja.py → asm/b_*.stl (блок и зеркальный блок);
сцена — blender -b --factory-startup -P blender_blok_stoja.py -- render → lenta_kanat_blok_stoja.blend (+ img/b_*.png). Печатных файлов пока нет.
Сцена с движением: тележки можно двигать по X, ленты и звёздочки идут за ними (ленты наматывает сам blender_blok_stoja.py из развёрток asm/b_lenta_*_razv.stl).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build123d import *
import lenta_kanat as lk
import ruchnoj_ushki as ru

k, k4, nd = lk.k, lk.k4, lk.nd
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
T, W_L, P, R, RN = lk.T, lk.W_L, lk.P, lk.R, lk.RN
XE = 26.0                                        # гриф 52: x ±26
X_RO = lk.X_R                                    # угловые ролики дорожки — на x = ±20.2 (как оси лежачего стенда: ход ±21)
X_M = 11.75                                      # моторы на x = ∓11.75 (шаг 23.5: мотор Ø22, между роторами 1.5)
N_UP, N_LO = 31, 38                              # шагов в петле: верхняя (ближняя тележка), нижняя (дальняя)
T_PL = 2.5                                       # плита пола
ZL0 = 0.7; ZL1 = ZL0 + W_L; ZCL = (ZL0 + ZL1) / 2   # нижняя лента z 0.7…5.7
ZDK0, ZDK1 = ZL1 + 0.4, ZL1 + 2.4                # палуба 6.1…8.1 (2 мм: по ней едет ближняя тележка)
ZU0 = ZDK1 + 0.4; ZU1 = ZU0 + W_L; ZCU = (ZU0 + ZU1) / 2   # верхняя лента z 8.5…13.5
L_MOT = k.Y_ROT - k.Y_CAP1                       # мотор 20.5
ZC_UP = nd.T3 + nd.T_PL3 + W_L / 2 + 0.85        # от торца ротора до середины верхней ленты 11.85 (платформа сразу над лентой)
Z_ROT = ZCU + ZC_UP                              # торец ротора обоих моторов 22.85
ZC_LO = Z_ROT - ZCL                              # от торца ротора до середины нижней ленты 19.65 — платформа с длинной шейкой
Z_ST = Z_ROT + L_MOT                             # низ навеса кронштейна 43.35
C_IN, C_OUT = 0.8, 11.6                          # тележка вдоль грифа: 0.8 над лентой к роликам и 11.6 наружу (всего 12.4)
Z_P0 = ZCU + ru.Y_F1 + 0.3; Z_P1 = Z_P0 + 1.8    # площадки под палец 17.6…19.4 (над флажками верхней ленты 0.3)
B_IN = ru.Z_FL0 - ru.Z0                          # брусок тележки начинается в 1.356 от внутренней грани ленты (как низ толстой стенки в лежачем варианте)
SH_Y0, SH_Y1, Z_SH0 = k.R_M + 0.3, k.R_M + 1.5, ZU1 + 0.4   # щиток y 11.3…12.5, от z 13.9 (под ним ролики и ленты)
YS = {"up": 0.0, "lo": -2.0}                      # моторы вдоль грифа: правый (нижняя лента) на 2 мм дальше от пальцев — так между тележками выходит 4 мм
Y_BK0, Y_BK1 = min(YS.values()) - (k.R_M + 3.5), min(YS.values()) - (k.R_M + 1.0)   # задняя стенка кронштейна y −16.5…−14
X_SW = 23.5                                      # боковые стенки кронштейна x 23.5…26
SLOT_D, TNG = 1.2, 1.0                           # паз под шип тележки 1.2, шип 1.0
Y_TNG0, Y_TNG1 = 6.0, 8.0                        # шип от внутренней грани ленты: 6…8


def _solve(n):
    """расстояние вдоль грифа от оси мотора до осей угловых роликов, при котором петля-треугольник равна n шагам"""
    f = lambda d: 2 * X_RO + math.hypot(X_RO - X_M, d) + math.hypot(X_RO + X_M, d) + 2 * math.pi * RN - n * P
    a, b = 1.0, 80.0
    for _ in range(60):
        m = (a + b) / 2
        if f(m) > 0: b = m
        else: a = m
    return (a + b) / 2


D_UP, D_LO = YS["up"] + _solve(N_UP), YS["lo"] + _solve(N_LO)   # оси роликов ближней дорожки y 15.0, дальней 31.5
Y0N, Y0F = D_UP + R, D_LO + R                    # внутренние грани лент на дорожках: 22.1 и 38.4
GAP = (Y0F - C_IN) - (Y0N + C_OUT)               # между тележками 4.1
Y_DK0, Y_DK1 = 5.0, Y0N + C_OUT + 0.06           # палуба по y: от моторов до края ближней тележки
Y_FL0, Y_MIR = Y_BK0 - 0.5, Y0F + C_OUT + GAP / 2   # пол блока: от −15 до плоскости зеркала (там начинается второй блок)
LOOPS = {"up": (-X_M, D_UP, ZU0, ZU1, N_UP), "lo": (X_M, D_LO, ZL0, ZL1, N_LO)}   # звёздочка x, ролики y, z ленты, шагов


def platforma_lok(zc):
    """платформа со штыком под стоячий мотор; zc — от торца ротора до середины ленты (координаты насадки: z от ротора к венцу).
    Короткая (верхняя лента) — барабан сразу на платформе; длинная (нижняя лента) — шейка Ø7.6 и скос 45°, как в lenta_kanat.py"""
    zp = nd.T3 + nd.T_PL3
    p = nd.platforma(zc + lk.Y_SHT - zp, 0.0, k.SH, 0.0) - CZ(nd.R3 + 1, nd.T3 - 2, nd.T3)
    rc = 3.8
    if zc - 2.85 - zp > 1.0:
        p += CZ(rc, zp - 0.01, zc - 2.85 + 0.01) + Pos(0, 0, zc - 2.85) * Cone(rc, R, R - rc, align=(Align.CENTER, Align.CENTER, Align.MIN))
        p += CZ(R, zc - 2.85 + (R - rc), zc + lk.Y_SH)
    else:
        p += CZ(R, zp - 0.01, zc + lk.Y_SH)
    return p - CZ(0.85, zc + lk.Y_SHT - 5.5, zc + lk.Y_SHT + 1)


def privod(kto, fi):
    """стоячий привод: kto = "up" (мотор слева, венец на верхней ленте) или "lo" (мотор справа, венец на нижней)"""
    xs = LOOPS[kto][0]; zc = ZC_UP if kto == "up" else ZC_LO
    w = lambda p: Pos(xs, YS[kto], Z_ROT) * Rot(0, 0, fi) * Rot(180, 0, 0) * p
    vint = Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3]
    dz = zc + k.Y_ROT                                                                                   # венец lk построен под zc = 18.45
    return {"мотор": w(CZ(k.R_M, -L_MOT, 0)), "переходник": w(nd.perehodnik()), "платформа": w(platforma_lok(zc)),
            "венец": w(Pos(0, 0, dz) * lk.venec_lok(memb=False)), "винты привода": w(vint + Pos(0, 0, dz) * lk.vint_venca_lok())}


def _geo(kto):
    xs, d = LOOPS[kto][0], LOOPS[kto][1]
    pts = [(xs, YS[kto]), (X_RO, d), (-X_RO, d)]                                                            # звёздочка, правый ролик, левый ролик — против часовой
    runs = []
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]; ln = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        runs.append((ln, u, (u[1], -u[0])))                                                             # длина, направление, наружная нормаль
    return pts, runs


def _seg(kto, xc):
    """путь петли от середины стыка (стык на рабочей ветви y = d + RN, конец А идёт к левому ролику): список отрезков и дуг"""
    pts, runs = _geo(kto); d = LOOPS[kto][1]
    ang = lambda n: math.atan2(n[1], n[0])
    def arc(i):                                                                                         # дуга на вершине i: от нормали входящей ветви к нормали выходящей
        a0 = ang(runs[(i - 1) % 3][2]); return ("arc", pts[i], a0, (ang(runs[i][2]) - a0) % (2 * math.pi))
    line = lambda i: ("line", (pts[i][0] + runs[i][2][0] * RN, pts[i][1] + runs[i][2][1] * RN), runs[i][1], runs[i][0])
    return [("line", (xc, d + RN), (-1.0, 0.0), xc + X_RO), arc(2), line(2), arc(0), line(0), arc(1), ("line", (X_RO, d + RN), (-1.0, 0.0), X_RO - xc)]


def _put(segs, u):
    for s in segs:
        ln = s[3] if s[0] == "line" else s[3] * RN
        if u <= ln:
            if s[0] == "line": return s[1][0] + s[2][0] * u, s[1][1] + s[2][1] * u, math.degrees(math.atan2(s[2][1], s[2][0])), s
            a = s[2] + u / RN; return s[1][0] + RN * math.cos(a), s[1][1] + RN * math.sin(a), math.degrees(a) + 90, s
        u -= ln
    return None


def faza(kto, xc):
    """поворот звёздочки, при котором зуб попадает в дырку ленты на её дуге"""
    segs = _seg(kto, xc); n = LOOPS[kto][4]; pts, _ = _geo(kto)
    for i in range(n):
        x, y, a, s = _put(segs, (i + 0.5) * P)
        if s[0] == "arc" and s[1] == pts[0]: return (a - 90 - 22.5) % 45.0
    return 0.0


def lenta(kto, xc):
    """гибкая часть ленты: петля-треугольник на ребре с дырками, без жёсткой зоны у флажков, плюс косынки"""
    xs, d, z0, z1, n = LOOPS[kto]; zc = (z0 + z1) / 2; pts, runs = _geo(kto)
    t = Part()
    for i in range(3):
        ln, u, nr = runs[i]; a, b = pts[i], pts[(i + 1) % 3]
        t += Pos((a[0] + b[0]) / 2 + nr[0] * RN, (a[1] + b[1]) / 2 + nr[1] * RN, zc) * Rot(0, 0, math.degrees(math.atan2(u[1], u[0]))) * Box(ln + 0.02, T, W_L)
        a0 = math.atan2(runs[(i - 1) % 3][2][1], runs[(i - 1) % 3][2][0]); sw = (math.atan2(nr[1], nr[0]) - a0) % (2 * math.pi)
        kl = [(0.0, 0.0)] + [(3 * RN * math.cos(a0 + sw * j / 2), 3 * RN * math.sin(a0 + sw * j / 2)) for j in range(3)]
        klin = Pos(a[0], a[1], z0) * extrude(make_face(Polyline(*kl, close=True)), W_L)
        t += (CZ(RN + T / 2, z0, z1, a[0], a[1]) - CZ(RN - T / 2, z0 - 1, z1 + 1, a[0], a[1])) & klin
    t -= BB(xc - ru.X_F, xc + ru.X_F, d + RN - 1, d + RN + 1, z0 - 1, z1 + 1)                             # эта часть — в жёстких деталях флажков
    segs = _seg(kto, xc)
    for i in range(n):
        x, y, a, s = _put(segs, (i + 0.5) * P)
        t -= Pos(x, y, zc) * Rot(0, 0, a) * Box(lk.HOLE_S, T + 1.2, lk.HOLE_Y)
    te = _na_rebro(kto, xc)
    kos = te * ru._kosynka() + te * mirror(ru._kosynka(), about=Plane.YZ)
    return t + (kos & BB(-X_RO, X_RO, 0, 80, 0, 40))                                                    # косынку за осями роликов (там она легла бы на ролик) не рисуем


def razvertka(n):
    """плоская развёртка гибкой части ленты на n шагов (как ru.lenta_u(scene=True), но своей длины) — её наматывает сцена"""
    l0 = n * P
    t = BB(ru.X_F, l0 - ru.X_F, -W_L / 2, W_L / 2, 0, T)
    for i in range(-1, n + 1):
        t -= BB((i + 0.5) * P - lk.HOLE_S / 2, (i + 0.5) * P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, -1, T + 1)
    return t + ru._kosynka() + Pos(l0, 0, 0) * mirror(ru._kosynka(), about=Plane.YZ)


def _na_rebro(kto, xc):
    """плоская деталь ленты (s вдоль, y_f поперёк, z_f — толщина от ролика наружу) → на ребро, на рабочую ветвь: флажки вверх, колышек наружу (к +y)"""
    _, d, z0, z1, _ = LOOPS[kto]
    return Pos(xc, d + R, (z0 + z1) / 2) * Rot(0, 0, 180) * Rot(90, 0, 0)


def uzly(kto, xc):
    te = _na_rebro(kto, xc)
    return te * ru._uzel(False), te * Pos(0, 0, T) * ru._uzel(True)


def telezhka(kto, xc):
    """тележка: брусок снаружи от ленты (у ближней стоит на палубе, у дальней — на полу), сверху площадка под палец, нависающая над лентой;
    в бруске гнездо под колышек (открыто вниз и к ленте), винт М2 × 6 сбоку, снизу шип в паз. Печать площадкой на стол."""
    _, d, z0, z1, _ = LOOPS[kto]; y0 = d + R; zc = (z0 + z1) / 2; zd = ZDK1 if kto == "up" else 0.0
    t = BB(xc - k4.TX, xc + k4.TX, y0 - C_IN, y0 + C_OUT, Z_P0, Z_P1)                                    # площадка под палец
    t += BB(xc - k4.TX, xc + k4.TX, y0 + B_IN, y0 + C_OUT, zd, Z_P0 + 0.01)                              # брусок
    t += BB(xc - 1.5, xc + 1.5, y0 + Y_TNG0, y0 + Y_TNG1, zd - TNG, zd + 0.01)                           # шип в паз
    ys = y0 + T + ru.H_BL + 0.06                                                                        # дно гнезда: за колышком 0.06
    t -= BB(xc - ru.X_F - 0.1, xc + ru.X_F + 0.1, y0 + B_IN - 0.01, ys, zd - 1, zc + ru.Y_F1 + 0.1)      # гнездо под колышек
    yh = y0 + (ru.Z_VT - ru.Z0); zv = zc + ru.Y_V                                                       # торец головки винта, ось винта
    t -= CY(1.1, ys - 0.01, yh, xc, zv)                                                                 # Ø2.2 — винт проходит свободно
    t -= Pos(xc, yh - 1.07, zv) * Rot(-90, 0, 0) * Cone(1.1, 1.95, 1.08, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t -= CY(1.95, yh - 0.01, y0 + C_OUT + 1, xc, zv)                                                    # проход под головку и отвёртку — с наружного торца
    return t


def vint(kto, xc):
    _, d, z0, z1, _ = LOOPS[kto]; yh = d + R + (ru.Z_VT - ru.Z0); zv = (z0 + z1) / 2 + ru.Y_V
    v = Pos(xc, yh, zv) * Rot(90, 0, 0) * (Cone(1.9, 1.0, 1.2, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, 1.19, ru.V_L))
    return v - Pos(xc, yh, zv) * Box(2.6, 1.0, 0.5)


def roliki(kto):
    _, d, z0, z1, _ = LOOPS[kto]
    r = Part()
    for sx in (-1, 1): r += CZ(R, z0, z1, sx * X_RO, d) - CZ(k4.R_SV, z0 - 1, z1 + 1, sx * X_RO, d)
    return r


def _paz(y0, z):
    xa = lk.TRAVEL + 0.1 + 1.5
    return BB(-xa, xa, y0 + Y_TNG0 - 0.1, y0 + Y_TNG1 + 0.1, z - SLOT_D, z + 1)


def paluba():
    """палуба над нижней лентой: по ней едет ближняя тележка, на ней стоят штыри верхних роликов; в ней глухой паз под шип тележки"""
    p = BB(-XE, XE, Y_DK0, Y_DK1, ZDK0, ZDK1) - _paz(Y0N, ZDK1)
    for sx in (-1, 1): p += CZ(4.2, ZDK1 - 0.01, ZU0, sx * X_RO, D_UP) + CZ(k4.TB_RO, ZDK1 - 0.01, ZU1 - 0.2, sx * X_RO, D_UP)
    return p


def pol():
    """пол блока: штыри нижних роликов, опоры палубы (внутри нижней петли и у стенок), паз под шип дальней тележки"""
    b = BB(-XE, XE, Y_FL0, Y_MIR, -T_PL, 0) - _paz(Y0F, 0.0)
    for sx in (-1, 1):
        b += CZ(4.2, -0.01, ZL0, sx * X_RO, D_LO) + CZ(k4.TB_RO, -0.01, ZL1 - 0.2, sx * X_RO, D_LO) + CZ(2.0, ZL1 - 0.21, ZDK0, sx * X_RO, D_LO)
        b += BB(*sorted((sx * 23.0, sx * XE)), 5.2, 9.0, -0.01, ZDK0)                                    # опоры палубы у краёв
    b += BB(-4, 13, 14, 24.01, -0.01, ZDK0) + BB(-13, 13, 24, D_LO - 0.5, -0.01, ZDK0)                   # опоры палубы внутри нижней петли
    return b


def kronshtejn():
    """навес-кронштейн на оба мотора: задняя и боковые стенки от пола, навес (к нему сверху привинчены статоры, 6 × М2 на Ø18) и щиток спереди"""
    b = BB(-XE, XE, Y_BK0, Y_BK1, 0, Z_ST + 0.01) + BB(-XE, XE, Y_BK0, SH_Y1, Z_ST, Z_ST + 2.5)
    b += BB(-XE, XE, SH_Y0, SH_Y1, Z_SH0, Z_ST + 0.01)                                                  # щиток между роторами и пальцами
    for sx, ym in ((-1, YS["up"]), (1, YS["lo"])):
        b += BB(*sorted((sx * X_SW, sx * XE)), Y_BK0, 3.0, 0, Z_ST + 0.01) + BB(*sorted((sx * X_SW, sx * XE)), 2.99, SH_Y1, Z_SH0, Z_ST + 0.01)
        for a in range(0, 360, 60):
            x, y = sx * X_M + 9 * math.cos(math.radians(a + 30)), ym + 9 * math.sin(math.radians(a + 30))
            b -= CZ(1.1, Z_ST - 1, Z_ST + 4, x, y) + CZ(2.0, Z_ST + 2.5 - 1.2, Z_ST + 4, x, y)
        b -= CZ(3.0, Z_ST - 1, Z_ST + 4, sx * X_M, ym)                                                  # провода статора
    return b


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    o, dk, kr = pol(), paluba(), kronshtejn()
    rl = {q: roliki(q) for q in LOOPS}
    bad = 0
    stat = {"пол": o, "палуба": dk, "кронштейн": kr}
    for a_, b_ in (("пол", "палуба"), ("пол", "кронштейн"), ("палуба", "кронштейн")):
        v = iv(stat[a_], stat[b_])
        if v > 0.01: bad += 1; print("  %s × %s %.3f" % (a_, b_, v))
    for xn, xf in ((-lk.TRAVEL, lk.TRAVEL), (0.0, 0.0), (lk.TRAVEL, -lk.TRAVEL), (lk.TRAVEL + 0.1, -lk.TRAVEL - 0.1), (-lk.TRAVEL, -lk.TRAVEL)):
        d = {}
        for q, xc in (("up", xn), ("lo", xf)):
            pv = privod(q, faza(q, xc)); ua, ub = uzly(q, xc)
            d[q] = dict(pv, лента=lenta(q, xc), тележка=telezhka(q, xc), флажокА=ua, флажокБ=ub, винт=vint(q, xc), ролики=rl[q])
        for q in LOOPS:
            w = d["lo" if q == "up" else "up"]
            for nh in ("тележка", "флажокА", "флажокБ", "винт", "лента"):
                for n, part in list(stat.items()) + [("ролики", d[q]["ролики"]), ("мотор", d[q]["мотор"]), ("платформа", d[q]["платформа"]), ("переходник", d[q]["переходник"]),
                                                     ("венец", d[q]["венец"]), ("чужие ролики", w["ролики"]), ("чужая лента", w["лента"]), ("чужая тележка", w["тележка"]),
                                                     ("чужой мотор", w["мотор"]), ("чужая платформа", w["платформа"]), ("чужой венец", w["венец"]), ("чужой флажок Б", w["флажокБ"])]:
                    if nh == "лента" and n in ("ролики", "венец"): continue                             # лента лежит на своих роликах и звёздочке
                    v = iv(d[q][nh], part)
                    if v > 0.005: bad += 1; print("  %s x=%+.1f/%+.1f %s × %s %.3f" % (q, xn, xf, nh, n, v))
            for n in ("платформа", "венец", "ролики"):
                for m, part in stat.items():
                    v = iv(d[q][n], part)
                    if v > 0.005 and not (n == "ролики" and m in ("пол", "палуба")): bad += 1; print("  %s %s × %s %.3f" % (q, n, m, v))
            v = iv(d[q]["тележка"], d[q]["лента"]) + iv(d[q]["тележка"], d[q]["флажокА"]) + iv(d[q]["тележка"], d[q]["флажокБ"])
            if v > 0.005: bad += 1; print("  %s тележка × своя лента/флажки %.3f" % (q, v))
    def ohvat(q):                                                                                       # дуга ленты на звёздочке, градусы
        rr = _geo(q)[1]; a0 = math.atan2(rr[2][2][1], rr[2][2][0]); a1 = math.atan2(rr[0][2][1], rr[0][2][0])
        return math.degrees((a1 - a0) % (2 * math.pi))
    tb = telezhka("up", 0).bounding_box(); tf = telezhka("lo", 0).bounding_box()
    print("БЛОК: ДВА ЭТАЖА, ТЕЛЕЖКИ ПОПЕРЁК ГРИФА: %s | гриф %.0f, блок вдоль грифа %.1f (от %.1f до плоскости зеркала %.1f), четыре пальца — %.1f; "
          "петли %d и %d шагов; оси роликов y %.2f и %.2f, ленты на y %.2f и %.2f; тележки вдоль грифа %.1f, между ними %.2f; "
          "охват звёздочки %.0f° и %.0f°; нижняя лента z %.1f…%.1f, палуба %.1f…%.1f, верхняя лента %.1f…%.1f; площадки под палец z %.1f…%.1f; "
          "тележка ближняя %.1f × %.1f × %.1f, дальняя %.1f × %.1f × %.1f; верх мотора %.2f, верх кронштейна %.2f" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, 2 * XE, Y_MIR - Y_FL0, Y_FL0, Y_MIR, 2 * (Y_MIR - Y_FL0), N_UP, N_LO, D_UP, D_LO, Y0N, Y0F,
              C_IN + C_OUT, GAP, ohvat("up"), ohvat("lo"), ZL0, ZL1, ZDK0, ZDK1, ZU0, ZU1, Z_P0, Z_P1,
              tb.size.X, tb.size.Y, tb.size.Z, tf.size.X, tf.size.Y, tf.size.Z, Z_ST, Z_ST + 2.5))
    zer = lambda p: mirror(p, about=Plane(origin=(0, Y_MIR, 0), z_dir=(0, 1, 0)))
    parts = {}
    for blok, f in (("1", lambda p: p), ("2", zer)):                                                    # блок и зеркальный блок; всё — при тележках в середине хода
        parts.update({"b%s_pol" % blok: f(o), "b%s_paluba" % blok: f(dk), "b%s_kronshtejn" % blok: f(kr)})
        for q in LOOPS:
            pv = privod(q, faza(q, 0.0)); ua, ub = uzly(q, 0.0); s_ = "b%s_%s_" % (blok, q)
            parts.update({s_ + "motor": f(pv["мотор"]), s_ + "perehodnik": f(pv["переходник"]), s_ + "platforma": f(pv["платформа"]), s_ + "venec": f(pv["венец"]),
                          s_ + "vinty": f(pv["винты привода"]), s_ + "roliki": f(rl[q]), s_ + "flagA": f(ua), s_ + "flagB": f(ub),
                          s_ + "tel": f(telezhka(q, 0.0)), s_ + "vint": f(vint(q, 0.0))})
    for q in LOOPS: parts["b_lenta_%s_razv" % q] = razvertka(LOOPS[q][4])
    for fn in os.listdir(lk.OUT):
        if fn.startswith("b_") or fn.startswith("b1_") or fn.startswith("b2_"): os.remove(os.path.join(lk.OUT, fn))
    for n, q in parts.items():
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prm = dict(RN=RN, R=R, T=T, P=P, TRAVEL=lk.TRAVEL, X_RO=X_RO, Y_MIR=Y_MIR, X_F=ru.X_F, HOLE_S=lk.HOLE_S, HOLE_Y=lk.HOLE_Y,
               loops={q: dict(xs=LOOPS[q][0], ys=YS[q], yr=LOOPS[q][1], z0=LOOPS[q][2], z1=LOOPS[q][3], n=LOOPS[q][4]) for q in LOOPS})
    json.dump(prm, open(os.path.join(HERE, "params_b.json"), "w"), indent=1)
    print("готово: %d деталей сборки → asm/b1_*.stl, asm/b2_*.stl, развёртки лент asm/b_lenta_*_razv.stl, params_b.json" % len(parts))
