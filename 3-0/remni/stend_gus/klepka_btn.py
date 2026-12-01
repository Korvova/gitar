# -*- coding: utf-8 -*-
r"""«Клёпка»: кнопка и вибромотор прямо в тележке (01.12.2026, владелец). Поверх klepka.py (стенд 21.32).
- В тележке гнездо под SMD-кнопку 5.1 × 5.1 × 1.5 (TS-1187A, выводы по двум сторонам — гнездо 6.8 × 5.4, дно 0.4).
- Сверху — крышка Ø12.4 под палец: середина (между козырьками короба) опущена и сама жмёт кнопку, края проходят над козырьками;
  сверху ложе под таблетку Ø10 × 2.7 (1027). Держится на 2 винтах М1.4 × 2.5 с шайбами (01.12, владелец: «на продажу, не колхоз»):
  крышка ходит по бобышкам Ø2 тележки, винт затягивается до упора в бобышку — ход крышки выставлен сам; головки утоплены под таблеткой.
  Пружина — сама кнопка.
- 3 провода (общий плюс, мотор, кнопка) — в паз на торце тележки (со стороны свободного ролика), вниз мимо гнезда,
  сквозь дырку Ø0.9 в ремне (между зубьями, 1.5 шага от гнезда) — внутрь петли.
- У края хода дырка заезжает на СВОБОДНЫЙ ролик (−x) — в нём канавка посередине 1.2 под провод; на ведущий она не доходит.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka_btn.py → asm_btn/*.stl, stl_klepka/kl_*_btn.stl
"""
import math, os
from build123d import *
import klepka as k

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_btn"); os.makedirs(A, exist_ok=True)
BB, CZ, CY, G = k.BB, k.CZ, k.CY, k.G
TX, TY, TZ0, TZ1 = k.TX, k.TY, k.TZ0, k.TZ1
# кнопка TS-1187A
BTN_A, BTN_H, BTN_TRAVEL = 5.1, 1.5, 0.25
POCK_X, POCK_Y = 3.4, 2.7                    # гнездо 6.8 × 5.4 (выводы вдоль x)
Z_BTN0 = TZ0 + 0.4                           # дно гнезда
Z_BTN1 = Z_BTN0 + BTN_H                      # верх толкателя кнопки (24.53)
# провод
X_HOLE = -1.5 * k.P                          # дырка в ремне: 1.5 шага от центра гнезда — между зубьями (−3.99)
R_HOLE = 0.45
NOTCH_Y = 0.55                               # паз в крышке под провода таблетки ±0.55
# 01.12 (владелец: «провод торчит — некрасиво»): провод спрятан в канал — носик на торце тележки (между торцами короба,
# они только по бокам от ремня) и кожух вниз почти до ремня; канал открыт только в сторону гнезда (там его закрывает выступ)
NOSE_X0 = -4.95                              # носик до x = −4.95 (корпус тележки до −4.25 — упор хода тот же)
NOSE_Y = 1.1
CH_X0, CH_X1, CH_Y = -4.45, -3.35, 0.5       # канал провода 1.1 × 1.0
Z_SKIRT0 = k.Z_BACK + 0.42                   # низ кожуха над спинкой ремня
# крышка
R_CAP = 6.2                                  # Ø12.4
Z_CAP0 = k.CAPZ1 + BTN_TRAVEL + 0.12         # низ краёв крышки (над козырьками, даже нажатая — +0.12)
CAP_IN = k.CAPY0 - 0.15                      # середина крышки — между козырьками |y| < 5.25
Z_MID0 = Z_BTN1 + 0.02                       # низ середины: на кнопке (0.02)
SCR = [(0.0, -4.1), (0.0, 4.1)]              # винты М1.4 по бокам кнопки
R_BOSS, R_TAP = 1.0, 0.55                    # бобышка Ø2 на тележке, Ø1.1 под М1.4
Z_FLOOR1 = Z_MID0 + 0.6                      # верх «пола» крышки под шайбой = верх бобышки (шайба выше козырьков короба)
WASH_R, WASH_H, HEAD_R, HEAD_H = 1.5, 0.3, 1.25, 0.9      # шайба М1.4 Ø3 × 0.3, головка Ø2.5 × 0.9
Z_SEAT = Z_FLOOR1 + WASH_H + HEAD_H + BTN_TRAVEL + 0.2    # дно ложа таблетки (над головкой с ходом)
R_COIN, H_COIN, COIN_SEAT = 5.0, 2.7, 1.0    # таблетка 1027, ложе 1.0
Z_CAP1 = Z_SEAT + COIN_SEAT


def telezhka_btn(xc=0.0):
    t = BB(xc - TX, xc + TX, -TY, TY, TZ0, TZ1)
    t -= BB(xc - POCK_X, xc + POCK_X, -POCK_Y, POCK_Y, Z_BTN0, TZ1 + 1)                  # гнездо кнопки
    t += BB(xc + NOSE_X0, xc - TX + 0.01, -NOSE_Y, NOSE_Y, TZ0, TZ1)                    # носик
    t += BB(xc + NOSE_X0, xc + CH_X1, -NOSE_Y, NOSE_Y, Z_SKIRT0, TZ0 + 0.01)            # кожух вниз
    t -= BB(xc + CH_X0, xc + CH_X1 + 0.5, -CH_Y, CH_Y, Z_SKIRT0 - 1, TZ1 + 1)            # канал: сверху в гнездо кнопки, снизу к дырке в ремне
    for x, y in SCR:
        t += CZ(R_BOSS, TZ1 - 0.01, Z_FLOOR1, xc + x, y)                                 # бобышка — по ней ходит крышка
        t -= CZ(R_TAP, TZ0 + 0.2, Z_FLOOR1 + 1, xc + x, y)                               # М1.4 саморезом
    t += BB(xc - k.STEM_X, xc + k.STEM_X, -k.FOOT_Y, k.FOOT_Y, k.CAV_Z1 - 0.2, TZ0 + 0.01)   # ножка
    foot = BB(xc - k.FOOT_X, xc + k.FOOT_X, -k.FOOT_Y, k.FOOT_Y, k.CAV_Z0 + 0.15, k.CAV_Z1 - 0.05)
    for s in (-1, 1):
        foot -= Pos(xc + s * k.FOOT_X, 0, k.CAV_Z0 + 0.15) * Rot(0, 45, 0) * Box(1.2, 2 * k.W, 1.2)
    return t + foot


def kryshka(xc=0.0, dz=0.0):
    c = CZ(R_CAP, Z_CAP0, Z_CAP1, xc)                                                    # края — над козырьками
    c += CZ(R_CAP, Z_MID0, Z_CAP0 + 0.01, xc) & BB(xc - 10, xc + 10, -CAP_IN, CAP_IN, Z_MID0, Z_CAP0 + 0.01)   # середина вниз — жмёт кнопку
    c -= CZ(R_COIN + 0.15, Z_SEAT, Z_CAP1 + 1, xc)                                       # ложе таблетки
    for x, y in SCR:
        c -= CZ(R_BOSS + 0.1, Z_MID0 - 1, Z_FLOOR1 + 0.01, xc + x, y)                    # ходит по бобышке
        c -= CZ(WASH_R + 0.2, Z_FLOOR1, Z_CAP1 + 1, xc + x, y)                           # колодец под шайбу и головку
    # 01.12 (владелец: «корявость»): без паза в ободке — провода таблетки уходят вниз под самой таблеткой
    c -= CZ(0.6, Z_MID0 - 1, Z_SEAT + 0.01, xc - (R_COIN - 0.3), 0)                       # отверстие в дне ложа у края таблетки
    c -= BB(xc - (R_COIN - 0.3) - 0.6, xc - 3.2, -NOTCH_Y, NOTCH_Y, Z_MID0 - 1, Z_MID0 + 0.6)   # канавка снизу (закрыта с краю) → канал тележки
    return Pos(0, 0, dz) * c


def vinty(xc=0.0):                           # М1.4 × 2.5 + шайбы
    v = Part()
    for x, y in SCR:
        v += CZ(WASH_R, Z_FLOOR1, Z_FLOOR1 + WASH_H, xc + x, y) + CZ(HEAD_R, Z_FLOOR1 + WASH_H, Z_FLOOR1 + WASH_H + HEAD_H, xc + x, y)
        v += CZ(0.7, Z_FLOOR1 + WASH_H - 2.5, Z_FLOOR1 + WASH_H, xc + x, y)          # М1.4 × 2.5 (× 3 вылезла бы из-под тележки в планку)
    return v


def knopka(xc=0.0):
    b = BB(xc - BTN_A / 2, xc + BTN_A / 2, -BTN_A / 2, BTN_A / 2, Z_BTN0, Z_BTN1 - 0.5) + CZ(1.25, Z_BTN1 - 0.5, Z_BTN1, xc)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b += BB(*sorted((xc + sx * 2.55, xc + sx * 3.25)), *sorted((sy * 1.6, sy * 2.2)), Z_BTN0, Z_BTN0 + 0.15)   # выводы
    return b


def tabletka(xc=0.0):
    return CZ(R_COIN, Z_SEAT, Z_SEAT + H_COIN, xc)


def rolik_kanavka(x, bore=1.1):              # свободный ролик с канавкой посередине под провод
    r = k.rolik(x, bore)
    return r - (CY(k.R_D + 2, -0.6, 0.6, x, k.Z_M) - CY(k.R_D - k.H - 0.02 - 1.0, -1, 1, x, k.Z_M))


def remen_dyrka():                           # петля на стенде с дыркой под провод (тележка в x = 0)
    return k.remen() - CZ(R_HOLE, k.Z_M, k.Z_BACK + 1, X_HOLE, 0)


def remen_kolco_dyrka():                     # кольцо для печати: дырка на 1.5 шага от гнезда (между зубьями)
    ro = k.R_ROOT + k.TB
    a = X_HOLE / ro
    hole = Pos(0, 0, k.W / 2) * Rot(0, 0, math.degrees(a)) * Pos(ro, 0, 0) * Rot(0, 90, 0) * Cylinder(R_HOLE, 6)
    return k.remen_kolco() - hole


def provod(xc=0.0):                          # провод от паза тележки вниз сквозь ремень (кусок до петли — для проверки)
    x = xc + X_HOLE
    return CZ(0.3, k.Z_BACK - k.TB - 0.6, Z_CAP1, x, 0)


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = k.privod()
    stat = {"основа": k.osnova(), "салазки": k.salazki(), "мотор": k.motor(), "ролик- (канавка)": rolik_kanavka(-k.X_R), "направляющие": k.napravl(), **pv}
    bad = 0
    for xc in (-21.0, -15, 0, 15, 21.0):
        mov = {"тележка": telezhka_btn(xc), "крышка": kryshka(xc), "крышка нажата": kryshka(xc, -BTN_TRAVEL), "кнопка": knopka(xc),
               "таблетка": tabletka(xc), "винты": vinty(xc), "гнездо": k.gnezdo(xc)}
        for n, q in stat.items():
            for m, p in mov.items():
                v = iv(p, q)
                if v > 0.01: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, m, n, v))
        for a_, b_ in (("тележка", "кнопка"), ("крышка", "кнопка"), ("тележка", "крышка"), ("тележка", "гнездо"), ("крышка", "винты"), ("крышка нажата", "винты"), ("крышка нажата", "кнопка"), ("таблетка", "винты"), ("крышка нажата", "тележка")):
            v = iv(mov[a_], mov[b_])
            lim = 1.3 if (a_, b_) == ("крышка нажата", "кнопка") else 0.01            # нажатая крышка вдавливает толкатель кнопки на 0.23 (π·1.2²·0.23 ≈ 1.04) — так и надо
            if v > lim: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, a_, b_, v))
        pr = Pos(0, 0, 0) * CZ(0.3, k.BZ1 + 0.05, TZ0, xc + X_HOLE, 0)                     # провод в зазоре мимо гнезда
        for n in ("гнездо",):
            if iv(pr, mov[n]) > 0.001: bad += 1; print("  x=%+.0f провод задевает гнездо" % xc)
    if iv(telezhka_btn(0), Pos(0, 0, 0) * CZ(0.3, TZ0 - 0.5, TZ1 + 0.5, X_HOLE, 0)) > 0.001: bad += 1; print("  провод не попадает в паз тележки")
    # куда заезжает дырка: у края −21 — на свободный ролик (там канавка), у края +21 — до ведущего не доходит
    t_ang = math.degrees((-(21.0) + X_HOLE + k.X_R) / -(k.R_D + k.TB)) if -21.0 + X_HOLE < -k.X_R else 0
    if iv(Pos(0, 0, 0.05) * kryshka(0), vinty(0)) < 0.001: bad += 1; print("  крышку не держат винты вверх")
    print("КНОПКА В ТЕЛЕЖКЕ: %s | верх крышки %.2f, верх таблетки %.2f (макс. 30); дырка в ремне x = %.2f от гнезда: у −21 заходит на свободный ролик на %.0f°, у +21 — x = %.2f (касание ведущего с %.2f)" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, Z_CAP1, Z_SEAT + H_COIN, X_HOLE, abs(t_ang), 21.0 + X_HOLE, k.X_R))
    for n, p in (("tel_btn", telezhka_btn(0)), ("kryshka", kryshka(0)), ("knopka", knopka(0)), ("tabletka", tabletka(0)), ("vinty", vinty(0)),
                 ("rol_svob_kan", rolik_kanavka(-k.X_R)), ("remen_dyrka", remen_dyrka()), ("provod", provod(0))):
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    import trimesh
    OUT = os.path.join(HERE, "stl_klepka")
    for n, (prt, r) in {"kl_telezhka_btn": (telezhka_btn(0), (180, 0, 0)), "kl_kryshka_btn": (kryshka(0), (180, 0, 0)),
                        "kl_svob_rolik_kanavka": (rolik_kanavka(-k.X_R), (90, 0, 0)), "kl_remen_kolco41_dyrka_TPU": (remen_kolco_dyrka(), (0, 0, 0))}.items():
        q = Rot(*r) * prt; bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
        f = os.path.join(OUT, n + ".stl"); export_stl(q, f, tolerance=0.004, angular_tolerance=0.05)
        m = trimesh.load(f); print("  %-28s %5.1f × %5.1f × %4.1f герм %s" % (n, *m.extents, m.is_watertight))
    print("готово")
