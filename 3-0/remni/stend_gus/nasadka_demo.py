# -*- coding: utf-8 -*-
r"""Демо насадки на ротор GB1806 (30.11.2026): шайба на 4 × М2 — шляпки винтов работают шпонками, ведущая шестерня надевается сверху
(гнёзда под шляпки в толстой юбке + штырь Ø1.9 в центральное отверстие ротора). Ось по z. → asm_nasadka/*.stl, сцена — blender_nasadka.py"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_nasadka"); os.makedirs(A, exist_ok=True)
P, NP, W = 2.659, 12, 5.0
R_D = NP * P / (2 * math.pi); H, WT, TB, CLR = 0.7, 0.9, 0.9, 0.1
R_FL = R_D + TB + 0.3; T_FL = 0.6
HOLES = [(3 * math.cos(math.radians(a)), 3 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]   # М2 ротора на Ø6
T_D = 1.5                                    # шайба
HEAD_R, HEAD_H = 1.9, 1.3                    # шляпка М2 (DIN 7985) Ø3.8 × 1.3
T_SKIRT = 2.0                                # толстая юбка шестерни со стороны мотора


def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rotor():                                 # торец колокола ротора (верх на z = 0)
    b = CZ(11.0, -5.0, 0)
    for x, y in HOLES: b -= CZ(0.8, -3.0, 0.1, x, y)
    return b - CZ(1.0, -3.0, 0.1)


def shajba():
    d = CZ(6.0, 0, T_D)
    for x, y in HOLES: d -= CZ(1.1, -1, T_D + 1, x, y)
    return d - CZ(1.1, -1, T_D + 1)


def vint(x, y):
    v = CZ(1.0, T_D - 4.0, T_D, x, y) + CZ(HEAD_R, T_D, T_D + HEAD_H, x, y)
    return v - Pos(x, y, T_D + HEAD_H) * Box(0.5, 2.6, 1.2)          # шлиц


def shesternya():
    z0 = T_D                                 # низ юбки лежит на шайбе
    hub = W + 0.4
    g = CZ(R_FL, z0, z0 + T_SKIRT)          # толстая юбка
    zt = z0 + T_SKIRT
    t = CZ(R_D, zt, zt + hub)
    for k in range(NP):
        a = 2 * math.pi * k / NP
        t -= Pos((R_D + 0.14) * math.cos(a), (R_D + 0.14) * math.sin(a), zt + hub / 2) * Rot(0, 0, math.degrees(a)) * Box(H + 1.02, WT + 2 * CLR, hub + 2)
    g += t + CZ(R_FL, zt + hub, zt + hub + 0.6)                      # верхняя юбка
    for x, y in HOLES: g -= CZ(HEAD_R + 0.15, z0 - 1, z0 + HEAD_H + 0.2, x, y)   # гнёзда под шляпки
    g += CZ(0.95, -1.5, z0 + 0.01)           # штырь в центр ротора — сквозь шайбу
    return g


# === v2 (владелец, 30.11): шайба шире, сверху кулачки — шестерня цепляется зубцами (кулачковая муфта); шляпки винтов утоплены в шайбу
R2, T2 = 8.0, 5.0                            # шайба Ø16 × 5 (владелец: длина не ограничивает — под обычные М2 × 6)
REC_R, REC_H = 5.2, 2.0                      # общая выемка под 4 шляпки Ø10.4 × 2.0, дно 3.0: М2 × 6 = 3 в шайбе + 3 в роторе
LUG_R0, LUG_R1, LUG_W, LUG_H = 5.6, 7.8, 2.4, 1.6     # 4 кулачка на r 5.6…7.8, ширина 2.4, высота 1.6
T_FL2 = 2.2                                  # нижняя юбка шестерни Ø16 с 4 пазами под кулачки


def lug(a, z0, grow=0.0):
    c = (LUG_R0 + LUG_R1) / 2
    return Rot(0, 0, a) * Pos(c, 0, z0 + (LUG_H + grow) / 2) * Box(LUG_R1 - LUG_R0 + 2 * grow, LUG_W + 2 * grow, LUG_H + grow)


def shajba2():
    d = CZ(R2, 0, T2)
    d -= CZ(REC_R, T2 - REC_H, T2 + 1)
    for x, y in HOLES: d -= CZ(1.1, -1, T2 + 1, x, y)
    d -= CZ(1.1, -1, T2 + 1)
    for a in (0, 90, 180, 270): d += lug(a, T2 - 0.01)
    return d


def vint2(x, y):
    z = T2 - REC_H                            # шляпка на дне выемки
    v = CZ(1.0, z - 6.0, z, x, y) + CZ(HEAD_R, z, z + HEAD_H, x, y)
    return v - Pos(x, y, z + HEAD_H) * Box(0.5, 2.6, 1.2)


def shesternya2():
    z0 = T2                                   # низ юбки лежит на шайбе
    hub = W + 0.4
    g = CZ(R2, z0, z0 + T_FL2)
    r0 = LUG_R0 - 0.15
    for a in (0, 90, 180, 270):                                        # пазы под кулачки (зазор 0.15), открыты наружу
        g -= Rot(0, 0, a) * Pos((r0 + R2 + 1) / 2, 0, z0 - 0.01 + (LUG_H + 0.15) / 2) * Box(R2 + 1 - r0, LUG_W + 0.3, LUG_H + 0.15)
    zt = z0 + T_FL2
    t = CZ(R_D, zt, zt + hub)
    for k in range(NP):
        a = 2 * math.pi * k / NP
        t -= Pos((R_D + 0.14) * math.cos(a), (R_D + 0.14) * math.sin(a), zt + hub / 2) * Rot(0, 0, math.degrees(a)) * Box(H + 1.02, WT + 2 * CLR, hub + 2)
    g += t + CZ(R_FL, zt + hub, zt + hub + 0.6)
    g += CZ(0.95, -1.5, z0 + 0.01)            # штырь-центровка в центр ротора
    return g


# === v3 (владелец, 30.11): переходник «расширяет дырки» → на нём платформа с квадратным штыком → шестерня с квадратным пазом.
# Квадратный штык — общий стандарт: для других моторов (с длинным валом) меняется только переходник, шестерни те же.
R3, T3 = 11.0, 5.0                           # переходник Ø22 × 5 — во весь ротор (владелец)
REC3_R, REC3_H = 5.1, 2.0                    # выемка под 4 шляпки М2 (на Ø6) Ø10.2 × 2, дно 3 → М2 × 6 в ротор
HOLES3 = [(8.5 * math.cos(math.radians(a)), 8.5 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]   # «расширенные» дырки на Ø12.6, между первыми
T_PL3, CB3 = 3.5, 1.5                        # платформа 3.5, шляпки винтов утоплены на 1.5 (иначе цепляют юбку шестерни)
SQ, SQ_CLR = 4.6, 0.15                       # штык 4.6 × 4.6 (больше нельзя: паз 4.9 в шестерне Ø10 оставляет стенку 0.9 = 2 линии сопла)
SQ_L = W + 0.4 + 2 * T_FL                    # штык на всю шестерню (6.6)


def perehodnik():
    d = CZ(R3, 0, T3) - CZ(REC3_R, T3 - REC3_H, T3 + 1)
    for x, y in HOLES: d -= CZ(1.1, -1, T3 + 1, x, y)
    for x, y in HOLES3: d -= CZ(0.85, 1.0, T3 + 1, x, y)               # Ø1.7 — М2 саморезом в пластик
    return d - CZ(1.1, -1, T3 + 1)


def vint3(x, y, z_head, L=6.0):
    v = CZ(1.0, z_head - L, z_head, x, y) + CZ(HEAD_R, z_head, z_head + HEAD_H, x, y)
    return v - Pos(x, y, z_head + HEAD_H) * Box(0.5, 2.6, 1.2)


SH_CH = 0.0                                  # фаска на рёбрах уступа штыка (у троса 0.8)


def platforma(sq_l=SQ_L, sh_l=0.0, sh=6.0, tip_hole=0.0):   # tip_hole — глубина Ø1.7 в торце штыка под винт фиксатора  # sq_l — длина штыка; sh_l — толстая часть sh × sh у основания: упор, шестерня дальше не идёт (владелец, 30.11)
    z0 = T3
    pl = CZ(R3, z0, z0 + T_PL3) + CZ(REC3_R - 0.15, z0 - 0.6, z0 + 0.01)   # центрирующий поясок в выемку переходника
    for x, y in HOLES3: pl -= CZ(1.1, z0 - 1, z0 + T_PL3 + 1, x, y) + CZ(HEAD_R + 0.2, z0 + T_PL3 - CB3, z0 + T_PL3 + 1, x, y)
    pl += Pos(0, 0, z0 + T_PL3 + sq_l / 2 - 0.01) * Box(SQ, SQ, sq_l)
    if sh_l:
        u = Box(sh, sh, sh_l)
        if SH_CH: u &= Rot(0, 0, 45) * Box(math.sqrt(2) * (sh - SH_CH), math.sqrt(2) * (sh - SH_CH), sh_l)   # фаска на углах уступа (03.12, владелец: углы близко к стенке)
        pl += Pos(0, 0, z0 + T_PL3 + sh_l / 2 - 0.01) * u
    if tip_hole: pl -= CZ(0.85, z0 + T_PL3 + sq_l - tip_hole, z0 + T_PL3 + sq_l + 1)
    return pl


T_FIX, R_FIX = 1.2, 4.0                      # фиксатор с другой стороны (владелец, 30.11): шайба Ø8 × 1.2 + потайной М2 × 6 в торец штыка


def fiksator(z_e):                           # z_e — наружный торец шестерни
    f = CZ(R_FIX, z_e, z_e + T_FIX) - CZ(1.1, z_e - 1, z_e + T_FIX + 1)
    return f - Pos(0, 0, z_e + T_FIX - 0.9) * Cone(1.1, 2.0, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))


def vint_pot(z_e, L=6.0):                    # потайной М2 (DIN 965): головка Ø3.8 × 0.9 вровень с шайбой
    z1 = z_e + T_FIX
    v = Pos(0, 0, z1 - 0.9) * Cone(1.0, 1.9, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, z1 - L, z1 - 0.89)
    return v - Pos(0, 0, z1) * Box(0.5, 2.6, 1.0)


def shesternya3(z0=None, d_hole=None):       # z0 — низ нижней юбки от торца ротора; d_hole=(r, flat) — D-отверстие вместо квадрата
    z0 = T3 + T_PL3 + 0.2 if z0 is None else z0
    hub = W + 0.4
    g = CZ(R_FL, z0, z0 + T_FL)
    t = CZ(R_D, z0 + T_FL, z0 + T_FL + hub)
    for k in range(NP):
        a = 2 * math.pi * k / NP
        t -= Pos((R_D + 0.14) * math.cos(a), (R_D + 0.14) * math.sin(a), z0 + T_FL + hub / 2) * Rot(0, 0, math.degrees(a)) * Box(H + 1.02, WT + 2 * CLR, hub + 2)
    g += t + CZ(R_FL, z0 + T_FL + hub, z0 + 2 * T_FL + hub)
    if d_hole:
        r, fl = d_hole
        return g - (CZ(r, z0 - 1, z0 + 20) - Pos(fl + 5, 0, z0 + 5) * Box(10, 10, 40))
    return g - Pos(0, 0, z0 + 3) * Box(SQ + 2 * SQ_CLR, SQ + 2 * SQ_CLR, 20)


if __name__ == "__main__":
    for n, prt in (("perehodnik", perehodnik()), ("platforma", platforma()), ("shesternya3", shesternya3())):
        export_stl(prt, os.path.join(A, n + ".stl"), tolerance=0.004, angular_tolerance=0.05)
    for i, (x, y) in enumerate(HOLES):
        export_stl(vint3(x, y, T3 - REC3_H), os.path.join(A, "vint3a_%d.stl" % i), tolerance=0.01, angular_tolerance=0.1)
    for i, (x, y) in enumerate(HOLES3):
        export_stl(vint3(x, y, T3 + T_PL3 - CB3), os.path.join(A, "vint3b_%d.stl" % i), tolerance=0.01, angular_tolerance=0.1)
    def iv(p, q):
        r = p & q; return 0 if r is None else round(r.volume, 3)
    va = Part() + [vint3(x, y, T3 - REC3_H) for x, y in HOLES]; vb = Part() + [vint3(x, y, T3 + T_PL3 - CB3) for x, y in HOLES3]
    print("v3: переходник×платформа", iv(perehodnik(), platforma()), "платформа×шестерня", iv(platforma(), shesternya3()),
          "винты(рот.)×платформа", iv(va, platforma()), "винты(плат.)×шестерня", iv(vb, shesternya3()), "винты×винты", iv(va, vb))
    export_stl(shajba2(), os.path.join(A, "shajba2.stl"), tolerance=0.01, angular_tolerance=0.1)
    for i, (x, y) in enumerate(HOLES):
        export_stl(vint2(x, y), os.path.join(A, "vint2_%d.stl" % i), tolerance=0.01, angular_tolerance=0.1)
    export_stl(shesternya2(), os.path.join(A, "shesternya2.stl"), tolerance=0.004, angular_tolerance=0.05)
    i1 = shajba2() & shesternya2(); print("v2: шайба × шестерня", 0 if i1 is None else round(i1.volume, 3))
    export_stl(rotor(), os.path.join(A, "rotor.stl"), tolerance=0.01, angular_tolerance=0.1)
    export_stl(shajba(), os.path.join(A, "shajba.stl"), tolerance=0.01, angular_tolerance=0.1)
    for i, (x, y) in enumerate(HOLES):
        export_stl(vint(x, y), os.path.join(A, "vint%d.stl" % i), tolerance=0.01, angular_tolerance=0.1)
    export_stl(shesternya(), os.path.join(A, "shesternya.stl"), tolerance=0.004, angular_tolerance=0.05)
    print("ок")
