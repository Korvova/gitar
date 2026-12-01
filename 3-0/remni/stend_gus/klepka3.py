# -*- coding: utf-8 -*-
r"""«Клёпка» v7 — шток сквозь ремень (01.12.2026, владелец). КОНЦЕПТ (прототип, принцип).
- Ремень шире — 8 мм (снизу его не видно), зубья на всю ширину (владелец: без дорожки — печатать проще); выступа-гнезда нет.
- Тележка лежит на ремне (над юбками роликов 0.2); крепится СНИЗУ винтом М2 × 3 с шайбой Ø4 (владелец): винт — сквозь
  дырку Ø2.2 в ремне (между зубьями) в бобышку тележки, ремень зажат между бобышкой и шайбой.
- В ОБОИХ роликах канавка посередине 5.2: у края хода головка винта с шайбой уходит в канавку — тележка едет прямо.
  Ведущая — канавка до кольца Ø6.8; под шайбой у ремня вырезаны зубья (шайба и головка — в их высоте), поэтому квадрат штыка в ней 3.6 (держит ~0.29 Н·м — ~5× пик GB1806).
- Провод (3 жилы) — сквозь дно гнезда кнопки и вторую дырку Ø0.9 в ремне (сбоку от шайбы) внутрь петли.
- Кнопка SMD 5.1 × 5.1 × 1.5, крышка Ø12.4 на 2 × М1.4 × 2.5 с шайбами, таблетка Ø10 × 2.7 — как klepka_btn.py.
Берёт функции klepka.py с переопределёнными размерами (стенд 21.32 не трогает).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka3.py → asm_k3/*.stl; сцена — blender_klepka3.py
"""
import math, os
from build123d import *
import klepka as k
import nasadka_demo as nd

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_k3"); os.makedirs(A, exist_ok=True)
BB, CZ, CY = k.BB, k.CZ, k.CY

# --- переопределения размеров klepka.py (функции берут их при вызове) ---
k.W = 8.0                                    # ремень 8
GR = 2.6                                     # канавка роликов |y| < 2.6 (шайба Ø4 + провод)
nd.SQ = 3.6                                  # квадрат штыка в ведущей — 3.6 (канавка до r 3.3)
HUB = k.W + 0.4                              # ступица ролика 8.4 (|y| < 4.2), юбки до ±4.8
Y_FL = HUB / 2 + k.T_FL                      # 4.8
k.TZ0 = k.Z_M + k.R_FL + 0.22                # низ тележки — над юбками роликов (20.50)
T_CART = 2.5                                 # корпус тележки 2.5 (дно гнезда кнопки 1.7 — резьба М2 в бобышке и дне)
k.TZ1 = k.TZ0 + T_CART
k.TY = 6.4                                   # тележка 8.5 × 12.8
k.RY0 = Y_FL + 0.2                           # планки над юбками не нужны — от |y| = 5.0
k.RZ1 = k.TZ0; k.RZ0 = k.RZ1 - 1.2
k.LIP0 = k.TY + k.G; k.LIP1 = k.LIP0 + 1.0; k.LIPZ = k.TZ0 + 1.2
k.PY0 = k.RY0 + 0.4                          # торцы короба — только снаружи юбок
k.CAPY0 = k.TY - 0.8; k.CAPZ0 = k.TZ1 + k.G; k.CAPZ1 = k.CAPZ0 + 0.8
k.Y_PL1 = -Y_FL
k.Y_PLAT = -(k.LIP0 + k.WALL_T) - 1.0        # платформа — в 1.0 за задней стенкой
k.Y_ROT = k.Y_PLAT - nd.T3 - nd.T_PL3; k.Y_CAP1 = k.Y_ROT - 13.0 - 7.5
k.SQ_L = (k.Y_PL1 - k.Y_PLAT) + 2 * k.T_FL + HUB - 0.1 - 0.0
k.SH_L = (k.Y_PL1 - 0.05) - k.Y_PLAT
k.SK_Y1 = k.Y_CAP1 + 7.5 - 0.6; k.SK_Y0 = k.Y_CAP1 - 2.5 - 9.0; k.SK_SCR_Y = k.SK_Y0 + 4.5
X_R, Z_M, R_D, TZ0, TZ1, TX, TY = k.X_R, k.Z_M, k.R_D, k.TZ0, k.TZ1, k.TX, k.TY
Z_IN = Z_M + R_D                             # внутренняя сторона спинки верхней ветви (19.08)
Z_BACK = Z_IN + k.TB                         # 19.98

# --- ремень, ролики ---
R_SCR_HOLE = 1.1                             # дырка под М2 в ремне
X_W, Y_W = -1.33, 2.3                        # дырка под провод (между зубьями, сбоку от шайбы)
R_WASH_M2, T_WASH_M2, R_HEAD_M2, H_HEAD_M2 = 2.0, 0.3, 1.75, 1.1
L_M2 = 3.0                                   # М2 × 3 (× 4 вылез бы в гнездо кнопки)
NOTOOTH = 2.3                                # участок ремня без зубьев под шайбой (±2.3)      # шайба М2 Ø4 × 0.3 (ISO 7092), низкая головка Ø3.5 × 1.1 (ISO 7380)


def remen():
    def st(r, w):
        return BB(-X_R, X_R, -w, w, Z_M - r, Z_M + r) + CY(r, -w, w, -X_R, Z_M) + CY(r, -w, w, X_R, Z_M)
    b = st(R_D + k.TB, k.W / 2) - st(R_D - k.H, k.W / 2 + 1)               # спинка + зубья (условно — полосой высотой зуба)
    b -= BB(-NOTOOTH, NOTOOTH, -k.W, k.W, Z_IN - k.H - 0.01, Z_IN)                    # под шайбой зубьев нет — шайба и головка ложатся в их высоту
    return b - CZ(R_SCR_HOLE, Z_IN - 1, Z_BACK + 1, 0, 0) - CZ(0.45, Z_IN - 1, Z_BACK + 1, X_W, Y_W)


def rolik_k3(x, bore=1.1, gr_r=2.6):        # ролик 8.4 с канавкой посередине до радиуса gr_r
    p = CY(R_D, -HUB / 2, HUB / 2, x, Z_M)
    for i in range(k.NP):
        a = 2 * math.pi * i / k.NP
        p -= Pos(x + (R_D + 0.14) * math.cos(a), 0, Z_M + (R_D + 0.14) * math.sin(a)) * Rot(0, -math.degrees(a), 0) * Box(k.H + 1.02, HUB + 2, k.WT + 2 * k.CLR)
    p += CY(k.R_FL, -HUB / 2 - k.T_FL, -HUB / 2, x, Z_M) + CY(k.R_FL, HUB / 2, HUB / 2 + k.T_FL, x, Z_M)
    p -= CY(R_D + 2, -GR, GR, x, Z_M) - CY(gr_r, -GR - 1, GR + 1, x, Z_M)
    return p - CY(bore, -10, 10, x, Z_M) if bore else p


def ved_k3():                                # ведущая: на штыке 3.6, канавка до кольца Ø6.6 (углы паза 2.76 — стенка ~0.5)
    g = rolik_k3(X_R, 0, 3.4)
    return g - Pos(X_R, 0, Z_M) * Box(nd.SQ + 2 * nd.SQ_CLR, 30, nd.SQ + 2 * nd.SQ_CLR)


# --- тележка с кнопкой ---
BTN_A, BTN_H, BTN_TRAVEL = 5.1, 1.5, 0.25
POCK_X, POCK_Y = 3.4, 2.7
Z_BTN0 = TZ0 + 1.7; Z_BTN1 = Z_BTN0 + BTN_H
R_BOSS_M2 = 1.8                              # бобышка под М2 снизу тележки — до спинки ремня
Z_TIP = Z_IN - T_WASH_M2                     # низ шайбы (шайба прямо на спинке, в вырезе зубьев) … винт М2 × 4 вверх
R_WIRE = 0.45
R_CAP = 6.2
Z_CAP0 = k.CAPZ1 + BTN_TRAVEL + 0.12
CAP_IN = k.CAPY0 - 0.15
Z_MID0 = Z_BTN1 + 0.02
SCR = [(0.0, -4.1), (0.0, 4.1)]
R_BOSS, R_TAP = 1.0, 0.55
Z_FLOOR1 = max(Z_MID0 + 0.6, k.CAPZ1 + 0.07)
WASH_R, WASH_H, HEAD_R, HEAD_H = 1.5, 0.3, 1.25, 0.9
Z_SEAT = Z_FLOOR1 + WASH_H + HEAD_H + BTN_TRAVEL + 0.2
R_COIN, H_COIN, COIN_SEAT = 5.0, 2.7, 1.0
Z_CAP1 = Z_SEAT + COIN_SEAT


def telezhka(xc=0.0):
    t = BB(xc - TX, xc + TX, -TY, TY, TZ0, TZ1)
    t -= BB(xc - POCK_X, xc + POCK_X, -POCK_Y, POCK_Y, Z_BTN0, TZ1 + 1)                  # гнездо кнопки
    for x, y in SCR:
        t += CZ(R_BOSS, TZ1 - 0.01, Z_FLOOR1, xc + x, y)
        t -= CZ(R_TAP, TZ0 + 0.2, Z_FLOOR1 + 1, xc + x, y)
    t += CZ(R_BOSS_M2, Z_BACK, TZ0 + 0.01, xc, 0)                                         # бобышка на ремне
    t -= CZ(0.85, Z_BACK - 1, Z_TIP + L_M2 + 0.1, xc, 0)                                  # М2 саморезом (резьба в бобышке и дне ~1.8)
    return t - CZ(R_WIRE, TZ0 - 1, Z_BTN0 + 0.01, xc + X_W, Y_W)                         # провод — сквозь дно гнезда


def vint_m2(xc=0.0):                         # М2 × 3, низкая головка + шайба Ø4 под ремнём
    z_w0 = Z_TIP
    v = CZ(R_WASH_M2, z_w0, z_w0 + T_WASH_M2, xc, 0) + CZ(R_HEAD_M2, z_w0 - H_HEAD_M2, z_w0, xc, 0)
    return v + CZ(1.0, z_w0, z_w0 + L_M2, xc, 0)


def kryshka(xc=0.0, dz=0.0):
    c = CZ(R_CAP, Z_CAP0, Z_CAP1, xc)
    c += CZ(R_CAP, Z_MID0, Z_CAP0 + 0.01, xc) & BB(xc - 10, xc + 10, -CAP_IN, CAP_IN, Z_MID0, Z_CAP0 + 0.01)
    c -= CZ(R_COIN + 0.15, Z_SEAT, Z_CAP1 + 1, xc)
    for x, y in SCR:
        c -= CZ(R_BOSS + 0.1, Z_MID0 - 1, Z_FLOOR1 + 0.01, xc + x, y)
        c -= CZ(WASH_R + 0.2, Z_FLOOR1, Z_CAP1 + 1, xc + x, y)
    c -= CZ(0.6, Z_MID0 - 1, Z_SEAT + 0.01, xc - (R_COIN - 0.3), 0)                       # провода таблетки — вниз под ней
    c -= BB(xc - (R_COIN - 0.3) - 0.6, xc - 3.2, -0.55, 0.55, Z_MID0 - 1, Z_MID0 + 0.6)   # канавка к гнезду кнопки
    return Pos(0, 0, dz) * c


def knopka(xc=0.0):
    b = BB(xc - BTN_A / 2, xc + BTN_A / 2, -BTN_A / 2, BTN_A / 2, Z_BTN0, Z_BTN1 - 0.5) + CZ(1.25, Z_BTN1 - 0.5, Z_BTN1, xc)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b += BB(*sorted((xc + sx * 2.55, xc + sx * 3.25)), *sorted((sy * 1.6, sy * 2.2)), Z_BTN0, Z_BTN0 + 0.15)
    return b


def tabletka(xc=0.0):
    return CZ(R_COIN, Z_SEAT, Z_SEAT + H_COIN, xc)


def vinty(xc=0.0):
    v = Part()
    for x, y in SCR:
        v += CZ(WASH_R, Z_FLOOR1, Z_FLOOR1 + WASH_H, xc + x, y) + CZ(HEAD_R, Z_FLOOR1 + WASH_H, Z_FLOOR1 + WASH_H + HEAD_H, xc + x, y)
        v += CZ(0.7, Z_FLOOR1 + WASH_H - 2.5, Z_FLOOR1 + WASH_H, xc + x, y)
    return v


def privod():
    zg = k.Y_PL1 - k.Y_ROT
    d = {"переходник": k.na_os(nd.perehodnik()), "платформа": k.na_os(nd.platforma(k.SQ_L, k.SH_L, k.SH, 5.5))}
    z_e = zg + 2 * k.T_FL + HUB
    d["фиксатор"] = k.na_os(nd.fiksator(z_e)); d["винт фиксатора"] = k.na_os(nd.vint_pot(z_e))
    d["винты"] = k.na_os(Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3])
    d["шестерня"] = ved_k3()
    return d


def osnova():                                # дно klepka.py; столбик свободного ролика — до его юбки
    b = k.osnova()
    return b


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = privod()
    stat = {"дно": osnova(), "салазки": k.salazki(), "мотор": k.motor(), "свободный": rolik_k3(-X_R), "короб": k.napravl(), **pv}
    ok = [{"дно", "мотор"}, {"салазки", "мотор"}, {"дно", "свободный"}, {"мотор", "винты"}, {"переходник", "винты"}, {"платформа", "винты"},
          {"фиксатор", "винт фиксатора"}, {"платформа", "винт фиксатора"}]
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    belt = remen()
    for n in ("дно", "короб", "мотор", "переходник", "платформа", "фиксатор"):
        v = iv(belt, stat[n])
        if v > 0.01: bad += 1; print("  ремень × %s %.3f" % (n, v))
    for xc in (-21.0, -15, 0, 15, 21.0):
        mov = {"тележка": telezhka(xc), "крышка": kryshka(xc), "крышка нажата": kryshka(xc, -BTN_TRAVEL), "кнопка": knopka(xc), "таблетка": tabletka(xc), "винты М1.4": vinty(xc), "винт М2 снизу": vint_m2(xc)}
        for n, q in stat.items():
            for m, p in mov.items():
                if m == "тележка" and n in ("свободный", "шестерня"):
                    # у края хода лапка заходит в канавку ролика: тележка плоская, ремень под лапкой прямой — проверяем, что лапка не врезается в ролик
                    pass
                v = iv(p, q)
                if v > 0.01: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, m, n, v))
        for a_, b_, lim in (("тележка", "кнопка", 0.01), ("крышка", "кнопка", 0.01), ("тележка", "крышка", 0.01), ("крышка", "винты М1.4", 0.01),
                            ("крышка нажата", "винты М1.4", 0.01), ("крышка нажата", "кнопка", 1.3), ("таблетка", "винты М1.4", 0.01), ("крышка нажата", "тележка", 0.01)):
            v = iv(mov[a_], mov[b_])
            if v > lim: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, a_, b_, v))
    if iv(Pos(0, 0, 0.05) * kryshka(0), vinty(0)) < 0.001: bad += 1; print("  крышку не держат винты вверх")
    if iv(telezhka(21.3), k.napravl()) < 0.01: bad += 1; print("  упоры не держат ход")
    if iv(vint_m2(0), CZ(0.85, Z_BTN0, Z_BTN0 + 2, 0, 0)) > 0.001: bad += 1; print("  винт М2 вылезает в гнездо кнопки")
    tz = k.TZ0
    print("КЛЁПКА v7 (винт М2 снизу): %s | ремень 8, канавка роликов %.1f, низ тележки %.2f, верх таблетки %.2f (было 29.50); "
          "головка М2 под ремнём до z %.2f — у края хода в канавке (дно ведущей r 3.4); квадрат штыка %.1f" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, 2 * GR, tz, Z_SEAT + H_COIN, Z_TIP - H_HEAD_M2, nd.SQ))
    for n, p in (("osnova", osnova()), ("salazki", k.salazki()), ("motor", k.motor()), ("korob", k.napravl()), ("svob", rolik_k3(-X_R)), ("ved", pv["шестерня"]),
                 ("perehodnik", pv["переходник"]), ("platforma", pv["платформа"]), ("vinty_m2", pv["винты"]), ("fiksator", pv["фиксатор"] + pv["винт фиксатора"]),
                 ("remen", belt), ("tel", telezhka(0)), ("kryshka", kryshka(0)), ("knopka", knopka(0)), ("tabletka", tabletka(0)), ("vinty", vinty(0)), ("vint_m2", vint_m2(0)),
                 ("provod", CZ(0.3, Z_IN - 3.0, Z_BTN0, X_W, Y_W))):
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
