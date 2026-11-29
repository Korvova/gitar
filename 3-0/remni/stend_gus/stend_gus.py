# -*- coding: utf-8 -*-
r"""Стенд «гусеницы» на один мотор (28.11.2026, владелец: «проверим, как вообще всё пойдёт»).
Одна вертикальная петля ремня поперёк хода, как в remni_gusenica_v5: ролики Ø10 (12 зубьев, шаг 2.66) на концах (x = ±20.6),
ведущий — на роторе GB1806 (мотор лёжа, ось вдоль y), свободный — на болте М2 в столбике. Сверху крышка-клавиша с прорезью:
качается на гибком язычке вдоль длинного края (язычок на стенке), под серединой другого длинного края — круглая кнопка Ø6 в стакане («ваза»).
Тележка: площадка 8.5 × 10, стойка через прорезь, зуб между ушками-пилами ремня, лапки под крышкой; вставляется через
расширение прорези на конце (за ходом).
Детали (PLA/PETG, сопло 0.4, кроме ремня — TPU):
  gus_osnova        — дно + стойка-кронштейн мотора (6 отверстий М2 на Ø18 под стакан, центр Ø6 под провода) + столбик свободного ролика
                       (резьба М2 Ø1.7) + стакан кнопки Ø6 (гнездо Ø6.7, прорезь выводов) + паз под стенку
  gus_klavisha      — стенка + язычок + крышка-клавиша одной деталью (печать вверх ногами, крышкой на стол)
  gus_ved_rolik     — ведущий Ø10: проставка до ротора 6.7 + 4 штыря Ø1.6 в М2 ротора (на Ø6)
  gus_svob_rolik    — свободный Ø10, отверстие Ø2.2 под болт М2
  gus_telezhka      — тележка
  gus_remen_3mm     — ремень TPU 43 зуба, ушки-пилы (и gus_remen_3mm_bez_ushek)
Крепёж: мотор — 4–6 × М2 через кронштейн в стакан (длиннее штатных на 3, как на стенде 21.22); свободный ролик — М2 × 10 (не дотягивать).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python stend_gus.py
"""
import math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl"); os.makedirs(OUT, exist_ok=True)
for _f in os.listdir(OUT):
    if _f.endswith(".stl"): os.remove(os.path.join(OUT, _f))

# --- ремень и ролики (профиль как remen_04: зуб 0.9 × 0.7, спинка 0.9, пазы прямоугольные) ---
P = 2.659                                    # шаг на роликах
N = 43                                       # зубьев ремня
NP = 12                                      # зубьев ролика
R_D = NP * P / (2 * math.pi)                 # Ø10.16
LOOP = N * P
X_R = (LOOP - 2 * math.pi * R_D) / 4         # оси роликов ±20.6
L = LOOP * (1 - 0.005); R_ROOT = L / (2 * math.pi)
H, WT, TB = 0.7, 0.9, 0.9
CLR, CLR_DNO = 0.10, 0.02
T_FL = 0.6; R_FL = R_D + TB + 0.3
W = 3.0                                      # ремень 3 мм
T_W, G_T, LL, HP = 1.5, 0.10, 3.0, 1.5       # зуб тележки, зазор, ушко-пила


def BB(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def CY(r, y0, y1, x, z):                     # цилиндр с осью вдоль y
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(r, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def CZ(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def ring_teeth(r, n, pts, height, z0=0.0):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a)
        q = [((r - nn) * c - t * s, (r - nn) * s + t * c) for t, nn in pts]
        out.append(Pos(0, 0, z0) * extrude(make_face(Polyline(*(q + [q[0]]))), height))
    return out


def pulley(w, bore=None):                    # ось по z, низ нижней юбки на z = 0
    hub = w + 0.4
    p = Cylinder(R_D, hub, align=(Align.CENTER, Align.CENTER, Align.MIN))
    g, d = WT / 2 + CLR, H + CLR_DNO
    p -= Part() + ring_teeth(R_D, NP, [(-g, -0.3), (-g, d), (g, d), (g, -0.3)], hub + 2, -1)
    p += Pos(0, 0, -T_FL) * Cylinder(R_FL, T_FL, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p += Pos(0, 0, hub) * Cylinder(R_FL, T_FL, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if bore: p -= Cylinder(bore, 100)
    return Pos(0, 0, T_FL) * p


def belt_ring(w, ushki=True):
    u, c = WT / 2, 0.1
    tooth = [(-u, -0.05), (-u, H - c), (-u + c, H), (u - c, H), (u, H - c), (u, -0.05)]
    ring = Cylinder(R_ROOT + TB, w, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Pos(0, 0, -1) * Cylinder(R_ROOT, w + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = ring + Part() + ring_teeth(R_ROOT, N, tooth, w)
    if ushki:
        rb = R_ROOT + TB
        for sd in (-1, 1):
            g0 = T_W / 2 + G_T + 0.1          # зазор зуб–ушко 0.2 (сопло 0.4)
            pts = [(g0, -0.1), (g0, HP), (g0 + LL, 0.5), (g0 + LL, -0.1)]   # конец ската — ступенька 0.5 (печатается)
            q = [((rb + n) * math.cos(math.pi / 2 + sd * t / rb), (rb + n) * math.sin(math.pi / 2 + sd * t / rb)) for t, n in pts]
            if sd < 0: q = q[::-1]
            b += extrude(make_face(Polyline(*(q + [q[0]]))), w)
    return b


# --- стенд: петля в плоскости x-z на y = 0 (ремень y ±1.5), мотор со стороны −y ---
T_B = 2.5                                    # дно
R_M, L_ROT, L_CAP = 11.0, 13.0, 7.5          # GB1806: ротор-корпус 13 (крутится!), стакан 7.5 (неподвижен)
Z_M = T_B + R_M + 0.5                        # ось мотора и роликов 14.0
Y_ROT = -9.0                                 # торец ротора (проставка ведущего 6.7)
Y_CAP0 = Y_ROT - L_ROT; Y_CAP1 = Y_CAP0 - L_CAP          # стакан −22 … −29.5
T_BR = 2.5                                   # кронштейн мотора
Z_TOP = Z_M + R_D; Z_BACK = Z_TOP + TB       # верхняя ветвь
Z_PL0 = Z_BACK + HP + 0.22; Z_PL1 = Z_PL0 + 1.2          # крышка-клавиша
Z_C0 = Z_PL1 + 0.2; Z_C1 = Z_C0 + 1.2        # площадка тележки
SLOT = 0.9                                   # прорезь ±0.9
PW0 = -8.4                                   # свободный край крышки (кнопка под ним)
HG0, HG1 = 3.6, 5.0                          # язычок
WL0, WL1 = 5.0, 7.0                          # стенка 2.0 (29.11, владелец: была 0.8 — толще наружу)
XP = 25.7                                    # крышка по x
X_KEY0, X_KEY1, KEY_W = 23.0, 25.0, 2.2      # расширение прорези для лапок (за ходом ±21)
BTN_D, BTN_H, BTN_HP = 6.4, 3.5, 1.5          # 28.11 (владелец): круглая кнопка Ø6 в стакане («ваза», как в модулях 19.x): корпус Ø6.4 × 3.5, шток 1.5
R_SOCK, CUP_W = 3.35, 0.8                      # гнездо Ø6.7, стенка стакана
Y_BTN = -6.0                                  # центр кнопки: стакан не задевает ремень и ушки (до y = −1.5 зазор 0.35)
FREE_POST = (-X_R, -6.6, -2.6)               # столбик свободного ролика: x, y0, y1
# натяжной ролик (29.11, владелец): подпирает нижнюю ветвь снаружи (по спинке); болт М2 × 12 в вертикальной прорези стойки + гайка
X_T = -10.0                                  # между свободным роликом и кнопкой
Z_BELT_BOT = Z_M - R_D - TB                  # низ нижней ветви (спинка) 8.02
R_T, R_TF = 3.0, 4.0                         # ролик Ø6, бортики Ø8
Z_T0 = Z_BELT_BOT - R_T                      # центр, когда ролик только касается ремня; поднимать на 2–5 мм
SLOT_Z0, SLOT_Z1 = Z_T0 - 0.2, Z_T0 + 5.5    # прорезь в стойке под болт
T_POST = (X_T, -6.6, -2.6)


def osnova():
    b = BB(-28.0, 34.5, Y_CAP1 - T_BR, 9.0, 0, T_B)
    br = BB(X_R - 13.5, X_R + 13.5, Y_CAP1 - T_BR, Y_CAP1, 0, Z_M + 12.0)           # кронштейн за стаканом
    for a in range(0, 360, 60):
        x, z = X_R + 9 * math.cos(math.radians(a + 30)), Z_M + 9 * math.sin(math.radians(a + 30))
        br -= CY(1.1, Y_CAP1 - T_BR - 1, Y_CAP1 + 1, x, z) + CY(2.0, Y_CAP1 - T_BR - 1, Y_CAP1 - T_BR + 1.2, x, z)
    br -= CY(3.0, Y_CAP1 - T_BR - 1, Y_CAP1 + 1, X_R, Z_M)                           # провода стакана
    b += br
    for xg in (X_R - 13.5, X_R + 13.5 - 2.0):                                          # косынки за кронштейном
        b += BB(xg, xg + 2.0, Y_CAP1 - T_BR - 5.0, Y_CAP1 - T_BR + 0.01, T_B - 0.01, T_B + 6.0)
    x, y0, y1 = FREE_POST
    post = BB(x - 2.5, x + 2.5, y0, y1, T_B - 0.01, Z_M + 3.0)
    post -= CY(0.85, y0 - 1, y1 + 1, x, Z_M)                                           # М2 как саморез
    b += post
    z_body = Z_PL0 - 0.05 - BTN_HP                                                     # верх корпуса кнопки (шток касается низа крышки)
    z_floor = z_body - BTN_H                                                           # дно стакана
    b += CZ(R_SOCK + CUP_W, T_B - 0.01, z_body, 0, Y_BTN)                              # «ваза»: столбик-стакан
    b -= CZ(R_SOCK, z_floor, z_body + 1, 0, Y_BTN)                                     # гнездо Ø6.7
    b -= BB(-0.6, 0.6, Y_BTN - R_SOCK - CUP_W - 1, Y_BTN + R_SOCK + CUP_W + 1, z_floor - 2.0, z_body + 1)   # прорезь выводов (насквозь поперёк, вниз на 2)
    b -= BB(-27.2, 27.2, WL0 - 0.05, WL1 + 0.05, 1.0, T_B + 1)                         # паз под стенку
    x, y0, y1 = T_POST                                                                 # стойка натяжного ролика с вертикальной прорезью
    tp = BB(x - 3.0, x + 3.0, y0, y1, T_B - 0.01, SLOT_Z1 + 2.5)
    tp -= BB(x - 1.15, x + 1.15, y0 - 1, y1 + 1, SLOT_Z0 - 1.15, SLOT_Z1 + 1.15)       # прорезь 2.3 под болт М2
    b += tp
    return b


def klavisha():
    k = BB(-27.0, 27.0, WL0, WL1, 1.0, Z_PL1)                                          # стенка (низ в пазу дна)
    k += BB(-XP, XP, PW0, HG0, Z_PL0, Z_PL1)                                           # крышка
    k += BB(-XP, XP, HG0 - 0.01, WL0 + 0.01, Z_PL1 - 1.0, Z_PL1)                       # язычок 1.0 (29.11: был 0.5 — кнопке хватает поворота 1.4°)
    k -= BB(-24.2, X_KEY1, -SLOT, SLOT, Z_PL0 - 1, Z_PL1 + 1)                          # прорезь
    k -= BB(X_KEY0, X_KEY1, -KEY_W, KEY_W, Z_PL0 - 1, Z_PL1 + 1)                       # расширение — вставить тележку
    return k


def ved_rolik(pin=1.6, marks=0):            # 29.11 (владелец, домашний принтер): штыри 1.6 вошли слишком легко — варианты 1.7 / 1.75 с насечками
    p = Pos(X_R, 0, Z_M) * Rot(90, 0, 0) * Pos(0, 0, -(T_FL * 2 + W + 0.4) / 2) * pulley(W)   # ролик по оси y, центр на y = 0
    p += CY(4.0, Y_ROT, -(W + 0.4) / 2 - T_FL + 0.01, X_R, Z_M)                        # проставка до ротора
    for a in (0, 90, 180, 270):
        p += CY(pin / 2, Y_ROT - 1.5, Y_ROT + 0.01, X_R + 3 * math.cos(math.radians(a)), Z_M + 3 * math.sin(math.radians(a)))
    for k in range(marks):                                                             # насечки-метки на проставке (между штырями)
        a_ = math.radians(45 + 25 * k)
        p -= Pos(X_R + 4.0 * math.cos(a_), (Y_ROT - (W + 0.4) / 2 - T_FL) / 2, Z_M + 4.0 * math.sin(a_)) * Rot(0, -math.degrees(a_), 0) * Box(0.9, 3.0, 0.6)
    return p


def trubka_nat(lift=0.0):                    # неподвижная трубка-распорка на болте: от стойки до гайки
    return CY(1.7, T_POST[2], (W + 0.4) / 2 + 0.6, X_T, Z_T0 + lift) - CY(1.1, T_POST[2] - 1, 5, X_T, Z_T0 + lift)


def rolik_nat(lift=0.0):                     # полый ролик Ø6 с бортиками Ø8 — крутится на трубке
    z = Z_T0 + lift
    r = CY(R_T, -1.7, 1.7, X_T, z) + CY(R_TF, -2.1, -1.7 + 0.01, X_T, z) + CY(R_TF, 1.7 - 0.01, 2.1, X_T, z)
    return r - CY(1.8, -3, 3, X_T, z)


def svob_rolik():
    return Pos(-X_R, 0, Z_M) * Rot(90, 0, 0) * Pos(0, 0, -(T_FL * 2 + W + 0.4) / 2) * pulley(W, 1.1)


def telezhka(xc=0.0):
    t = BB(xc - 4.25, xc + 4.25, -5.0, 5.0, Z_C0, Z_C1)                                # площадка
    t += BB(xc - T_W / 2, xc + T_W / 2, -0.7, 0.7, Z_PL0 - 0.1, Z_C0 + 0.01)           # стойка в прорези
    t += BB(xc - T_W / 2, xc + T_W / 2, -1.9, 1.9, Z_PL0 - 0.45, Z_PL0 - 0.1)          # лапки
    t += BB(xc - T_W / 2, xc + T_W / 2, -W / 2, W / 2, Z_BACK + 0.1, Z_PL0 - 0.44)     # зуб между ушками
    return t


# === 29.11 (владелец): разомкнутый ремень — оба конца крепятся к тележке винтами М2 (как на 3D-принтере) ===
SLOT2 = 1.9                                  # прорезь ±1.9 — сквозь неё проходят концы ремня (ширина 3)
T_PL2 = 3.0                                  # площадка тележки толще — резьба под винты М2
Z_C2 = Z_C0 + T_PL2                          # верх площадки
CH0, CH1 = 0.5, 2.3                          # каналы под концы ремня: x от ±0.5 до ±2.3 (ремень 1.6 + 0.2)
FIN = 3.1                                    # наружные рёбра до ±3.1
FIN_Y = 1.6                                  # рёбра по y ±1.6 (прорезь ±1.9)
Z_FIN0 = Z_BACK + 0.3                        # низ рёбер — над ремнём
Y_SCR = 3.6                                  # винты М2 прижима: (0, ±3.6)
T_PR = 2.0                                   # прижимная пластина
G_BELT = 1.4                                 # зажатый ремень (1.6 с зубом, обжат)


def klavisha2():
    k = BB(-27.0, 27.0, WL0, WL1, 1.0, Z_PL1)
    k += BB(-XP, XP, PW0, HG0, Z_PL0, Z_PL1)
    k += BB(-XP, XP, HG0 - 0.01, WL0 + 0.01, Z_PL1 - 1.0, Z_PL1)
    k -= BB(-(21.0 + FIN + 0.2), 21.0 + FIN + 0.2, -SLOT2, SLOT2, Z_PL0 - 1, Z_PL1 + 1)   # прорезь под рёбра тележки и концы ремня
    return k


def telezhka2(xc=0.0):
    t = BB(xc - 4.25, xc + 4.25, -5.0, 5.0, Z_C0, Z_C2)                                # площадка 3.0
    for x0, x1 in ((-FIN, -CH1), (-CH0, CH0), (CH1, FIN)):                              # три ребра, между ними каналы
        t += BB(xc + x0, xc + x1, -FIN_Y, FIN_Y, Z_FIN0, Z_C0 + 0.01)
    for sd in (-1, 1):
        t -= BB(*sorted((xc + sd * CH0, xc + sd * CH1)), -FIN_Y - 0.1, FIN_Y + 0.1, Z_C0 - 1, Z_C2 + 1)   # каналы насквозь через площадку
        t -= CZ(0.85, Z_C0 - 1, Z_C2 + 1, xc, sd * Y_SCR)                              # резьба М2 (Ø1.7)
    return t


def prizhim(xc=0.0):
    z0 = Z_C2 + G_BELT
    pr = BB(xc - 4.25, xc + 4.25, -5.0, 5.0, z0, z0 + T_PR)
    for sd in (-1, 1):
        pr -= CZ(1.15, z0 - 1, z0 + T_PR + 1, xc, sd * Y_SCR)                          # под винт М2 свободно
        for k in range(2):                                                             # пазы под зубья загнутых концов
            xg = xc + sd * (CH1 + 0.3 + 0.55 + k * P)
            if abs(xg - xc) + 0.55 < 4.25:
                pr -= BB(xg - 0.55, xg + 0.55, -1.7, 1.7, z0 - 1, z0 + 0.8)
    return pr


L_STRIP = 145.0                              # полоска с запасом: петля + подъём в каналы + загибы; лишнее отрезать


def remen_polosa(w=W):
    """прямая полоска, зубья с одной стороны; печать на ребро (ширина ремня — высота печати)"""
    b = BB(0, L_STRIP, 0, TB, 0, w)
    n = int((L_STRIP - 1.0) / P)
    for k in range(n):
        x = 0.5 + (k + 0.5) * P
        b += BB(x - WT / 2, x + WT / 2, -H, 0.01, 0, w)
    return b


def belt_open_vis(xc=0.0):
    """для показа и проверки: петля без верхней ветви под тележкой + концы вверх в каналы и загибы на площадке"""
    def stadium(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    b = stadium(R_D + TB) - stadium(R_D)
    b -= BB(xc - CH1, xc + CH1, -5, 5, Z_TOP - 1, Z_BACK + 1)                         # разрыв под тележкой
    for sd in (-1, 1):
        xa, xb = sorted((xc + sd * CH0 + sd * 0.1, xc + sd * CH1 - sd * 0.1))
        b += BB(xa, xb, -W / 2, W / 2, Z_TOP, Z_C2 + 0.01)                              # конец вверх по каналу
        xf0, xf1 = sorted((xc + sd * CH0 + sd * 0.1, xc + sd * 4.2))
        b += BB(xf0, xf1, -W / 2, W / 2, Z_C2, Z_C2 + G_BELT)                           # загиб на площадке
        xg0, xg1 = sorted((xc + sd * CH1 - sd * 0.1, xc + sd * (CH1 + 0.6)))
        b -= BB(xg0, xg1, -5, 5, Z_TOP - 1, Z_BACK + 0.25)                              # (ремень заходит снизу в канал)
    return b


# === 29.11 v3 (владелец): «нормальная тележка» — кнопку пока не делаем ===
# Неподвижные направляющие (вместо крышки-клавиши): стенка в пазу дна, сверху планка-губа внутрь, на концах перемычки (они же упоры хода),
# вторая планка — уголок с ребром. Тележка: корпус над ремнём с каналами под концы ремня, по бокам С-пазы на планки;
# сверху прижимная пластина, 2 болта М2 проходят через дырки в ремне.
RL0, RL1 = 3.2, 5.0                          # губы направляющих по y (внутренний край 3.2)
RZ0, RZ1 = 22.0, 24.0                        # направляющие по z
XB0, XB1 = 26.2, 27.15                       # перемычки-упоры по x
CY3 = 4.6                                    # корпус тележки по y ±4.6
CX3 = 5.0                                    # корпус по x ±5
GZ = 0.15                                    # зазор в пазах
ZB0 = Z_BACK + 0.3                           # низ корпуса — над ремнём
ZB1 = 25.5                                   # верх корпуса
CH3_0, CH3_1 = 0.4, 2.2                      # каналы под концы ремня
XS3 = 3.6                                    # винты прижима (±3.6, 0) — через дырки в ремне; 29.11: очковые М1.4 × 6 (дырки в ремне Ø1.6 чаще, чем под М2)
T_PR3 = 2.0


def relsy():
    r = BB(-XB1, XB1, WL0, WL1, 1.0, RZ1)                                              # стенка (в пазу дна)
    r += BB(-XB1, XB1, RL0, WL0 + 0.01, RZ0, RZ1)                                      # губа +y
    r += BB(-XB1, XB1, -RL1, -RL0, RZ0, RZ1)                                           # губа −y
    r += BB(-XB1, XB1, -WL1, -RL1 + 0.01, ZB0 + 0.1, RZ1)                              # ребро жёсткости губы −y
    for sx in (-1, 1):
        r += BB(*sorted((sx * XB0, sx * XB1)), -WL1, WL0 + 0.01, RZ0, RZ1)             # перемычки-упоры на концах
    return r


def telezhka3(xc=0.0):
    t = BB(xc - CX3, xc + CX3, -CY3, CY3, ZB0, ZB1)
    for sy in (-1, 1):
        t -= BB(xc - CX3 - 1, xc + CX3 + 1, *sorted((sy * (RL0 - GZ), sy * (CY3 + 1))), RZ0 - GZ, RZ1 + GZ)   # С-паз под направляющую
    for sd in (-1, 1):
        t -= BB(*sorted((xc + sd * CH3_0, xc + sd * CH3_1)), -1.7, 1.7, ZB0 - 1, ZB1 + 1)   # каналы под концы ремня
        t -= CZ(0.55, ZB1 - 4.0, ZB1 + 1, xc + sd * XS3, 0)                            # под очковый М1.4 как саморез (Ø1.1), глубина 4
    return t


def prizhim3(xc=0.0):
    z0 = ZB1 + G_BELT
    pr = BB(xc - CX3, xc + CX3, -CY3, CY3, z0, z0 + T_PR3)
    for sd in (-1, 1):
        pr -= CZ(0.85, z0 - 1, z0 + T_PR3 + 1, xc + sd * XS3, 0)                      # М1.4 свободно (Ø1.7), головка Ø2.5
    return pr


def remen_polosa2(w=W):
    """полоска с дырками Ø2.2 на обоих концах (8 штук через 2 зуба) — болт М2 проходит сквозь ремень; лишнее отрезать"""
    b = remen_polosa(w)
    n = int((L_STRIP - 1.0) / P)
    for k in list(range(1, 17, 2)) + list(range(n - 16, n - 1, 2)):
        x = 0.5 + (k + 1.0) * P                                                        # между зубьями
        b -= Pos(x, TB / 2, w / 2) * Rot(90, 0, 0) * Cylinder(1.1, 5)
    return b


L_STRIP3 = 146.0                             # 29.11: длина под путь (между рабочими дырками ~132 + дырки в 3–11 мм от краёв)
FLAT3 = 14.0                                 # ровный хвост без зубьев на концах (идёт вверх по каналу и под прижим)
T_FLAT3 = 1.4                                # хвост толще спинки — крепче вокруг дырок


def remen_polosa3(w=W):
    """полоска: зубья только в рабочей части; на концах ровные хвосты 14 мм толщиной 1.4 с 4 дырками Ø1.6 (очковый винт М1.4) через шаг зуба"""
    b = BB(0, L_STRIP3, 0, TB, 0, w)
    for x0, x1 in ((0, FLAT3), (L_STRIP3 - FLAT3, L_STRIP3)):
        b += BB(x0, x1, TB - T_FLAT3, TB, 0, w)                                         # хвост 1.4 (утолщение в сторону зубьев)
    n0 = int(math.ceil((FLAT3 + 0.3) / P)); n1 = int((L_STRIP3 - FLAT3 - 0.3) / P)
    for k in range(n0, n1):
        x = (k + 0.5) * P
        b += BB(x - WT / 2, x + WT / 2, -H, 0.01, 0, w)
    for k in range(4):                                                                 # дырки Ø1.6 под М1.4 через шаг зуба; на правом конце сдвиг на полшага —
        for x in (3.0 + k * P, L_STRIP3 - 3.0 - P / 2 - k * P):                        # натяг выбирается шагом 1.33, остальное — натяжным роликом
            b -= Pos(x, TB / 2, w / 2) * Rot(90, 0, 0) * Cylinder(0.8, 5)
    return b


# 29.11 (владелец): одна дырка на каждом конце, натяг — только натяжным роликом. Путь ремня по внутренней стороне между дырками:
# петля N·P − участок под тележкой (между внешними стенками каналов) + 2 × (вверх по каналу + по верху до винта)
PATH4 = LOOP - 2 * CH3_1 + 2 * ((ZB1 - Z_TOP) + (XS3 - CH3_1))
HOLE4 = PATH4 * (1 - 0.005) - 0.9            # между дырками: натяг 0.5 % и ещё 0.9 — их выбирает натяжной ролик (подъём ~4 мм из 5.5)
TIP4 = 4.0                                   # дырка в 4 мм от края
L_STRIP4 = HOLE4 + 2 * TIP4
FLAT4 = TIP4 + (XS3 - CH3_1) + (ZB1 - Z_TOP) + 0.3   # ровный хвост: до низа канала


def remen_polosa4(w=W):
    """полоска с одной дыркой Ø1.6 (очковый М1.4) на каждом конце; хвосты без зубьев 1.4 толщиной; натяг — натяжным роликом"""
    b = BB(0, L_STRIP4, 0, TB, 0, w)
    for x0, x1 in ((0, FLAT4), (L_STRIP4 - FLAT4, L_STRIP4)):
        b += BB(x0, x1, TB - T_FLAT3, TB, 0, w)
    n0 = int(math.ceil((FLAT4 + 0.3) / P)); n1 = int((L_STRIP4 - FLAT4 - 0.3) / P)
    for k in range(n0, n1):
        x = (k + 0.5) * P
        b += BB(x - WT / 2, x + WT / 2, -H, 0.01, 0, w)
    for x in (TIP4, L_STRIP4 - TIP4):
        b -= Pos(x, TB / 2, w / 2) * Rot(90, 0, 0) * Cylinder(0.8, 5)
    return b


def belt_open_vis3(xc=0.0):
    def stadium(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    b = stadium(R_D + TB) - stadium(R_D)
    b -= BB(xc - CH3_1, xc + CH3_1, -5, 5, Z_TOP - 1, Z_BACK + 1)
    for sd in (-1, 1):
        xa, xb = sorted((xc + sd * (CH3_0 + 0.1), xc + sd * (CH3_1 - 0.1)))
        b += BB(xa, xb, -W / 2, W / 2, Z_TOP, ZB1 + 0.01)
        xf0, xf1 = sorted((xc + sd * (CH3_0 + 0.1), xc + sd * (CX3 - 0.2)))
        b += BB(xf0, xf1, -W / 2, W / 2, ZB1, ZB1 + G_BELT)
        b -= CZ(0.8, ZB1 - 1, ZB1 + G_BELT + 1, xc + sd * XS3, 0)                      # дырка в ремне под винт
    return b


# === 29.11 v4 (владелец): тележка-«пряжка» — кольцо ремня проходит через тележку: вверх по каналу, через верх центральной
# перемычки, вниз по другому; зубья всё время смотрят на перемычку; крепление — накладка + один очковый винт М1.4 × 6 сквозь
# дырку в кольце в центр перемычки. Каналы открыты на сторону −y (кольцо заводится сбоку), перемычку держит задняя стенка (+y).
# Направляющие v4: на конце +x перемычка-упор — отдельная заглушка (тележку надевают с этого конца, потом ставят заглушку).
FX4 = 1.6                                    # центральная перемычка x ±1.6
CHX4 = 3.5                                   # каналы x 1.6…3.5 (ремень 1.6 + 0.3)
CX4 = 5.0                                    # корпус x ±5
YBW4 = 1.8                                   # задняя стенка с y = 1.8 (ремень y ±1.5)
ZF4 = 24.0                                   # верх перемычки
ZT4 = ZF4 + G_BELT                           # верх наружных блоков = верх ремня над перемычкой (25.4)
T_PAD4 = 1.5
N4 = 47                                      # кольцо: 47 зубьев
L4 = N4 * P                                  # 124.97 по внутренней стороне (путь 125.6 — натяг 0.5 %, дальше натяжной ролик)
R_ROOT4 = L4 / (2 * math.pi)
PATH_IN4 = LOOP - 2 * (FX4 + H) + 2 * ((ZF4 + H) - Z_TOP) + 2 * (FX4 + H)      # путь по внутренней стороне через пряжку


def telezhka4(xc=0.0):
    t = BB(xc - CX4, xc + CX4, -CY3, CY3, ZB0, ZT4)
    for sy in (-1, 1):
        t -= BB(xc - CX4 - 1, xc + CX4 + 1, *sorted((sy * (RL0 - GZ), sy * (CY3 + 1))), RZ0 - GZ, RZ1 + GZ)     # С-пазы на направляющие
    for sd in (-1, 1):
        t -= BB(*sorted((xc + sd * FX4, xc + sd * CHX4)), -CY3 - 1, YBW4, ZB0 - 1, ZT4 + 1)   # каналы, открыты на −y
    t -= BB(xc - FX4 - 0.01, xc + FX4 + 0.01, -CY3 - 1, -YBW4, ZB0 - 1, ZT4 + 1)         # перемычка не доходит до −y края (только −1.8…)
    t -= BB(xc - FX4 - 0.01, xc + FX4 + 0.01, -YBW4, YBW4, ZF4, ZT4 + 1)                 # над перемычкой — место под ремень
    t -= CZ(0.55, ZF4 - 3.5, ZF4 + 0.01, xc, 0)                                         # под винт М1.4 (саморез)
    return t


def nakladka4(xc=0.0):
    pd = BB(xc - CX4, xc + CX4, -CY3, CY3, ZT4, ZT4 + T_PAD4)
    return pd - CZ(0.85, ZT4 - 1, ZT4 + T_PAD4 + 1, xc, 0)


def remen_kolco4(w=W):
    u, c = WT / 2, 0.1
    tooth = [(-u, -0.05), (-u, H - c), (-u + c, H), (u - c, H), (u, H - c), (u, -0.05)]
    ring = Cylinder(R_ROOT4 + TB, w, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Pos(0, 0, -1) * Cylinder(R_ROOT4, w + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = ring + Part() + ring_teeth(R_ROOT4, N4, tooth, w)
    a = math.pi / N4                                                                    # дырка Ø1.6 между зубьями
    b -= Pos((R_ROOT4 + TB / 2) * math.cos(a), (R_ROOT4 + TB / 2) * math.sin(a), w / 2) * Rot(0, 90, math.degrees(a)) * Cylinder(0.8, 4)
    return b


def relsy4():
    r = relsy()
    r -= BB(XB0 - 0.01, XB1 + 1, -WL1 - 1, WL0 + 0.02, RZ0 - 0.01, RZ1 + 1)            # убрать перемычку на конце +x
    return r


def relsy4_uzkij():
    """29.11 (владелец): под первое напечатанное дно — паз в нём узкий (0.9, под стенку 0.8): внизу стенки шип 0.8,
    выше дна стенка 2.0 и опирается плечиком на дно"""
    return relsy4() - BB(-XB1 - 1, XB1 + 1, WL0 + 0.8, WL1 + 0.1, 0.9, T_B)


def zaglushka4():
    z = BB(XB0, XB0 + 1.2, -RL0 + 0.05, RL0 - 0.05, ZB0 + 0.6, RZ1)                     # язык-упор между губами (плотно)
    z += BB(XB0, XB0 + 1.2, -RL1, RL1, RZ1, RZ1 + 1.0)                                  # полка поверх губ — не провалится
    return z


def belt_vis4(xc=0.0):
    def stadium(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    b = stadium(R_D + TB) - stadium(R_D)
    b -= BB(xc - CHX4, xc + CHX4, -5, 5, Z_TOP - 1, Z_BACK + 1)
    for sd in (-1, 1):
        b += BB(*sorted((xc + sd * (FX4 + 0.05), xc + sd * (FX4 + 0.05 + 1.6))), -W / 2, W / 2, Z_TOP, ZT4)
    b += BB(xc - FX4 - 1.65, xc + FX4 + 1.65, -W / 2, W / 2, ZF4 + 0.02, ZT4)
    return b


# === 29.11 v5 (владелец): тележка — плоская пластина-«вилка» 1.5 мм: ремень снизу через канал, поверх язычка, обратно вниз
# (как ремешок через пряжку); пластина лежит на низких полках направляющих, сверху края держат козырьки; прижимает её сам ремень.
# Стакан кнопки на первом дне владелец срезает (кнопку отложили).
ZP0 = Z_BACK + 0.3                           # низ пластины (20.28) = верх полок
TP5 = 1.5                                    # пластина
ZP1 = ZP0 + TP5                              # верх пластины = верх язычка (21.78)
PY5 = 4.6                                    # пластина по y ±4.6
LEDGE0 = 2.6                                 # полки от |y| = 2.6 (бортики роликов до 2.3)
LZ0 = ZP0 - 1.0                              # полка толщиной 1.0
CAP0, CAPZ = 4.0, ZP1 + 0.15                 # козырёк над краем пластины: |y| от 4.0, низ над пластиной 0.15
CAPZ1 = CAPZ + 0.7
N5 = 45                                      # кольцо 45 зубьев (путь 121.1 — натяг ~1.2 % без натяжного)
PATH_IN5 = LOOP + 2 * ((ZP1 + H) - Z_TOP)


def relsy5(uzkij=True):
    r = BB(-XB1, XB1, WL0, WL1, 1.0, CAPZ1)                                            # стенка
    r += BB(-XB1, XB1, LEDGE0, WL0 + 0.01, LZ0, ZP0)                                   # полка +y
    r += BB(-XB1, XB1, CAP0, WL0 + 0.01, CAPZ, CAPZ1)                                  # козырёк +y
    r += BB(-XB1, XB1, -WL1, -WL0, LZ0, CAPZ1)                                         # бортик −y
    r += BB(-XB1, XB1, -WL0 - 0.01, -LEDGE0, LZ0, ZP0)                                 # полка −y
    r += BB(-XB1, XB1, -WL0 - 0.01, -CAP0, CAPZ, CAPZ1)                                # козырёк −y
    r += BB(-XB1, -XB0, -WL1, WL0 + 0.01, LZ0, CAPZ1)                                  # перемычка-упор −x (заодно)
    if uzkij:
        r -= BB(-XB1 - 1, XB1 + 1, WL0 + 0.8, WL1 + 0.1, 0.9, T_B)                     # шип 0.8 в узкий паз первого дна
    return r


WIN6 = CX4 + 0.25                            # окно в козырьках посередине — вилку опускают сверху


def relsy6(uzkij=True):
    """29.11 (владелец): упоры на обоих концах заодно (заглушка не нужна); вилку ставят сверху в окно козырьков посередине,
    дальше её прижимает ремень; на остальном ходу края держат козырьки"""
    r = relsy5(uzkij)
    r += BB(XB0, XB1, -WL1, WL0 + 0.01, LZ0, CAPZ1)                                    # упор +x
    r -= BB(-WIN6, WIN6, -WL0 + 0.01, WL0 - 0.01, CAPZ - 0.01, CAPZ1 + 0.01)            # окно в обоих козырьках
    return r


def relsy7(uzkij=True):
    """29.11 (владелец): «не усложняй» — без козырьков и окон: полки под краями вилки, стенка и бортик ведут вбок,
    упоры на обоих концах; тележку прижимает ремень"""
    r = BB(-XB1, XB1, WL0, WL1, 1.0, CAPZ1)                                            # стенка
    r += BB(-XB1, XB1, LEDGE0, WL0 + 0.01, LZ0, ZP0)                                   # полка +y
    r += BB(-XB1, XB1, -WL1, -WL0, LZ0, CAPZ1)                                         # бортик −y
    r += BB(-XB1, XB1, -WL0 - 0.01, -LEDGE0, LZ0, ZP0)                                 # полка −y
    for sx in (-1, 1):
        r += BB(*sorted((sx * XB0, sx * XB1)), -WL1, WL0 + 0.01, LZ0, CAPZ1)           # упоры на концах
    if uzkij:
        r -= BB(-XB1 - 1, XB1 + 1, WL0 + 0.8, WL1 + 0.1, 0.9, T_B)
    return r


def zaglushka5():
    z = BB(XB0, XB0 + 1.2, -LEDGE0 + 0.05, LEDGE0 - 0.05, LZ0, ZP0 + 0.01)               # язык между полками
    z += BB(XB0, XB0 + 1.2, -CAP0 + 0.05, CAP0 - 0.05, ZP0, CAPZ1 + 0.01)               # упор пластины, между козырьками
    z += BB(XB0, XB0 + 1.2, -WL0, WL0, CAPZ1, CAPZ1 + 1.0)                              # полка поверх козырьков — не провалится
    return z


WALL5_H, WALL5_T, WALL5_Y = 4.0, 1.0, 3.8      # 29.11 (владелец): стенки для пальца по краям хода — палец толкает тележку, сгибаясь и разгибаясь


def vilka5(xc=0.0, steny=True):
    v = BB(xc - CX4, xc + CX4, -PY5, PY5, ZP0, ZP1)
    if steny:
        for sd in (-1, 1):
            v += BB(*sorted((xc + sd * (CX4 - WALL5_T), xc + sd * CX4)), -WALL5_Y, WALL5_Y, ZP1 - 0.01, ZP1 + WALL5_H)   # не заходят под козырьки (|y| от 4.0)
    for sd in (-1, 1):
        v -= BB(*sorted((xc + sd * FX4, xc + sd * CHX4)), -PY5 - 1, YBW4, ZP0 - 1, ZP1 + 1)   # каналы, открыты на −y
    return v


# 29.11 (владелец): «края тележки могут заходить за гриф» — площадка для пальца шире вилки: накладка 16 вдоль хода на 4 столбиках,
# выше всех упоров и козырьков (может нависать за гриф на краях хода), по её концам стенки 4 мм — палец толкает, сгибаясь и разгибаясь.
PAD6_X, PAD6_Y = 8.0, 5.5                    # накладка ±8 × ±5.5
ZPAD6 = CAPZ1 + 1.0 + 0.2                    # низ накладки — над полкой заглушки (+0.2)
T_PAD6 = 1.0
WALL6_H, WALL6_T = 4.0, 1.2


def vilka6(xc=0.0):
    v = vilka5(xc, steny=False)
    for sx in (-1, 1):
        for sy in (-1, 1):                                                              # столбики на наружных зубцах вилки, вне каналов и под козырьками не заходят
            v += BB(*sorted((xc + sx * (CHX4 + 0.3), xc + sx * CX4)), *sorted((sy * 2.0, sy * 3.8)), ZP1 - 0.01, ZPAD6 + 0.01)
    v += BB(xc - PAD6_X, xc + PAD6_X, -PAD6_Y, PAD6_Y, ZPAD6, ZPAD6 + T_PAD6)           # накладка под палец
    for sx in (-1, 1):
        v += BB(*sorted((xc + sx * (PAD6_X - WALL6_T), xc + sx * PAD6_X)), -PAD6_Y, PAD6_Y, ZPAD6 + T_PAD6 - 0.01, ZPAD6 + T_PAD6 + WALL6_H)
    return v


ZPAD7 = max(ZP1 + G_BELT + 0.22, CAPZ1 + 0.2)  # накладка: над ремнём поверх язычка и над упорами


def vilka7(xc=0.0):
    v = vilka5(xc, steny=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            v += BB(*sorted((xc + sx * (CHX4 + 0.3), xc + sx * CX4)), *sorted((sy * 2.0, sy * 3.8)), ZP1 - 0.01, ZPAD7 + 0.01)
    v += BB(xc - PAD6_X, xc + PAD6_X, -PAD6_Y, PAD6_Y, ZPAD7, ZPAD7 + T_PAD6)
    for sx in (-1, 1):
        v += BB(*sorted((xc + sx * (PAD6_X - WALL6_T), xc + sx * PAD6_X)), -PAD6_Y, PAD6_Y, ZPAD7 + T_PAD6 - 0.01, ZPAD7 + T_PAD6 + WALL6_H)
    return v


def kolco5(w=W):
    L5 = N5 * P; r5 = L5 / (2 * math.pi)
    u, c = WT / 2, 0.1
    tooth = [(-u, -0.05), (-u, H - c), (-u + c, H), (u - c, H), (u, H - c), (u, -0.05)]
    ring = Cylinder(r5 + TB, w, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Pos(0, 0, -1) * Cylinder(r5, w + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return ring + Part() + ring_teeth(r5, N5, tooth, w)


def belt_vis5(xc=0.0):
    def stadium(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    b = stadium(R_D + TB) - stadium(R_D)
    b -= BB(xc - CHX4, xc + CHX4, -5, 5, Z_TOP - 1, Z_BACK + 1)
    for sd in (-1, 1):
        b += BB(*sorted((xc + sd * (FX4 + 0.05), xc + sd * (FX4 + 0.05 + 1.6))), -W / 2, W / 2, Z_TOP, ZP1 + G_BELT)
    b += BB(xc - FX4 - 1.65, xc + FX4 + 1.65, -W / 2, W / 2, ZP1 + 0.02, ZP1 + G_BELT)
    return b


def belt_loop(xc=0.0):
    """ремень на роликах для проверки: петля (спинка) + ушки-пилы на верхней ветви у тележки xc"""
    def stadium(r):
        return BB(-X_R, X_R, -W / 2, W / 2, Z_M - r, Z_M + r) + CY(r, -W / 2, W / 2, -X_R, Z_M) + CY(r, -W / 2, W / 2, X_R, Z_M)
    b = stadium(R_D + TB) - stadium(R_D)
    for sd in (-1, 1):
        g0 = T_W / 2 + G_T + 0.1
        x0, x1 = xc + sd * g0, xc + sd * (g0 + LL)
        if abs(x1) > X_R: x1 = sd * X_R                                                # на ролике ушко гнётся — проверяем прямой кусок
        if (x1 - x0) * sd > 0.2:
            b += BB(*sorted((x0, x1)), -W / 2, W / 2, Z_BACK - 0.01, Z_BACK + HP)
    return b


if __name__ == "__main__":
    import trimesh
    mot = CY(R_M, Y_CAP1, Y_ROT, X_R, Z_M)
    stat = {"основа": osnova(), "клавиша": klavisha(), "мотор": mot, "свободный": svob_rolik(), "трубка": trubka_nat(2.0), "натяжной": rolik_nat(2.0)}
    rot = {"ведущий": ved_rolik()}
    bad = 0
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    allp = {**stat, **rot}
    ok_pairs = [{"основа", "клавиша"}, {"основа", "мотор"}, {"мотор", "ведущий"}, {"основа", "трубка"}]
    names = list(allp)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if {names[i], names[j]} in ok_pairs: continue
            v = iv(allp[names[i]], allp[names[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (names[i], names[j], v))
    for xc in (-21, -15, -8, 0, 8, 15, 21):
        t, bl = telezhka(xc), belt_loop(xc)
        for n, q in allp.items():
            for nm, part in (("тележка", t), ("ремень", bl)):
                if nm == "ремень" and n in ("ведущий", "свободный", "натяжной", "трубка"): continue      # натяжной подпирает ремень — так и надо
                v = iv(part, q)
                if v > 0.01: bad += 1; print("  x=%+d %s × %s %.3f" % (xc, nm, n, v))
        if iv(t, bl) > 0.01: bad += 1; print("  x=%+d тележка × ремень/ушки %.3f" % (xc, iv(t, bl)))
    t0 = telezhka(0)
    if iv(Pos(0, 0, 0.3) * t0, klavisha()) < 0.01: bad += 1; print("  тележка поднимается выше 0.3 — лапки не держат")
    # разомкнутый ремень: тележка 2 + прижим на всём ходу
    k2 = klavisha2(); st2 = {**{k: v for k, v in allp.items() if k != "клавиша"}, "клавиша2": k2}
    for xc in (-21, -15, -8, 0, 8, 15, 21):
        t2, pr2, bo = telezhka2(xc), prizhim(xc), belt_open_vis(xc)
        for n, q in st2.items():
            for nm, part in (("тележка2", t2), ("прижим", pr2)):
                v = iv(part, q)
                if v > 0.01: bad += 1; print("  x=%+d %s × %s %.3f" % (xc, nm, n, v))
            if n not in ("ведущий", "свободный", "натяжной", "трубка"):
                v = iv(bo, q)
                if v > 0.01: bad += 1; print("  x=%+d ремень(разомкн.) × %s %.3f" % (xc, n, v))
        for nm, part in (("тележка2", t2), ("прижим", pr2)):
            v = iv(part, bo)
            if v > 0.05: bad += 1; print("  x=%+d %s × ремень(разомкн.) %.3f" % (xc, nm, v))
    print("  разомкнутый ремень: прорезь ±%.1f, верх площадки %.1f, верх прижима %.1f (было %.1f); полоска %.0f мм" % (SLOT2, Z_C2, Z_C2 + G_BELT + T_PR, Z_C1, L_STRIP))
    # v3: неподвижные направляющие + тележка-бутерброд
    r3 = relsy(); st3 = {**{k: v for k, v in allp.items() if k != "клавиша"}, "направляющие": r3}
    for xc in (-21.2, -15, -8, 0, 8, 15, 21.2):
        t3, p3, b3 = telezhka3(xc), prizhim3(xc), belt_open_vis3(xc)
        for n, q in st3.items():
            for nm, part in (("тележка3", t3), ("прижим3", p3)):
                v = iv(part, q)
                if v > 0.01: bad += 1; print("  x=%+.1f %s × %s %.3f" % (xc, nm, n, v))
            if n not in ("ведущий", "свободный", "натяжной", "трубка"):
                v = iv(b3, q)
                if v > 0.01: bad += 1; print("  x=%+.1f ремень3 × %s %.3f" % (xc, n, v))
        for nm, part in (("тележка3", t3), ("прижим3", p3)):
            v = iv(part, b3)
            if v > 0.05: bad += 1; print("  x=%+.1f %s × ремень3 %.3f" % (xc, nm, v))
    t0 = telezhka3(0)
    if iv(Pos(0, 0, 0.3) * t0, r3) < 0.01: bad += 1; print("  тележка3 поднимается — пазы не держат")
    if iv(Pos(21.5, 0, 0) * t0, r3) < 0.01: bad += 1; print("  упоры не держат ход")
    print("  ремень с одной дыркой: путь между дырками %.2f, дырки через %.2f, полоска %.2f, хвосты %.1f" % (PATH4, HOLE4, L_STRIP4, FLAT4))
    print("  v3: тележка по направляющим, ход до упоров ±%.1f; верх прижима %.1f" % (XB0 - CX3, ZB1 + G_BELT + T_PR3))
    # v4: тележка-пряжка + направляющие с заглушкой
    r4 = relsy4(); zg = zaglushka4(); st4 = {**{k: v for k, v in allp.items() if k != "клавиша"}, "направляющие4": r4, "заглушка": zg}
    if iv(r4, zg) > 0.05: bad += 1; print("  заглушка × направляющие %.3f" % iv(r4, zg))
    for xc in (-21.2, -15, -8, 0, 8, 15, 21.2):
        t4, pd4, b4 = telezhka4(xc), nakladka4(xc), belt_vis4(xc)
        for n, q in st4.items():
            for nm, part in (("тележка4", t4), ("накладка", pd4)):
                v = iv(part, q)
                if v > 0.01: bad += 1; print("  x=%+.1f %s × %s %.3f" % (xc, nm, n, v))
            if n not in ("ведущий", "свободный", "натяжной", "трубка"):
                v = iv(b4, q)
                if v > 0.01: bad += 1; print("  x=%+.1f ремень4 × %s %.3f" % (xc, n, v))
    if iv(Pos(0, 0, 0.3) * telezhka4(0), r4) < 0.01: bad += 1; print("  тележка4 поднимается")
    if iv(telezhka4(21.3), zg) < 0.01: bad += 1; print("  заглушка не держит ход")
    if iv(telezhka4(-21.3), r4) < 0.01: bad += 1; print("  упор −x не держит ход")
    print("  v4: кольцо %d зубьев (%.2f) на путь %.2f; верх накладки %.1f" % (N4, L4, PATH_IN4, ZT4 + T_PAD4))
    # v5: пластина-вилка на низких направляющих (стакан кнопки срезан до 18.6)
    osn_cut = osnova() - BB(-6, 6, -11, 0, 18.6, 30)
    r5 = relsy5(); z5 = zaglushka5()
    st5 = {**{k: v for k, v in allp.items() if k not in ("клавиша", "основа")}, "основа(срезан стакан)": osn_cut, "направляющие5": r5, "заглушка5": z5}
    if iv(r5, z5) > 0.05: bad += 1; print("  заглушка5 × направляющие %.3f" % iv(r5, z5))
    if iv(r5, osn_cut) > 0.3: bad += 1; print("  направляющие5 × дно %.3f" % iv(r5, osn_cut))
    for xc in (-21.2, -15, -8, 0, 8, 15, 21.2):
        v5, b5 = vilka5(xc), belt_vis5(xc)
        for n, q in st5.items():
            v = iv(v5, q)
            if v > 0.01: bad += 1; print("  x=%+.1f вилка × %s %.3f" % (xc, n, v))
            if n not in ("ведущий", "свободный", "натяжной", "трубка"):
                v = iv(b5, q)
                if v > 0.01: bad += 1; print("  x=%+.1f ремень5 × %s %.3f" % (xc, n, v))
    if iv(Pos(0, 0, 0.3) * vilka5(0), r5) < 0.01: bad += 1; print("  вилка поднимается")
    if iv(vilka5(21.3), z5) < 0.01: bad += 1; print("  заглушка5 не держит ход")
    print("  v5: вилка, верх пластины %.2f, ремень поверх язычка до %.2f (с плитой грифа так же); кольцо %d зубьев (%.2f) на путь %.2f" % (ZP1, ZP1 + G_BELT, N5, N5 * P, PATH_IN5))
    print("СТЕНД ГУСЕНИЦЫ: %s | ролики Ø%.2f на ±%.2f, ремень %d зубьев (длина %.2f, кольцо Ø%.1f); ось мотора %.1f; верх площадки %.1f" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, 2 * R_D, X_R, N, L, 2 * (R_ROOT + TB), Z_M, Z_C1))
    print("  натяжной ролик: центр касания z = %.2f, прорезь %.1f..%.1f (поднять на 2–5 мм = ремень длиннее на 0.25–1.6)" % (Z_T0, SLOT_Z0, SLOT_Z1))
    print("  крышка: низ %.2f, шток кнопки Ø6 — верх %.2f; стакан Ø%.1f до y = %.2f (ремень с −1.5)" % (Z_PL0, Z_PL0 - 0.05, 2 * (R_SOCK + CUP_W), Y_BTN + R_SOCK + CUP_W))
    parts = {"gus_osnova": (osnova(), (0, 0, 0)), "gus_klavisha": (klavisha(), (180, 0, 0)),
             "gus_ved_rolik": (ved_rolik(), (-90, 0, 0)), "gus_ved_rolik_pin17": (ved_rolik(1.7, 1), (-90, 0, 0)), "gus_ved_rolik_pin175": (ved_rolik(1.75, 2), (-90, 0, 0)), "gus_svob_rolik": (svob_rolik(), (-90, 0, 0)),   # наружной юбкой на стол, штыри вверх
             "gus_telezhka": (telezhka(), (180, 0, 0)), "gus_nat_rolik": (rolik_nat(), (-90, 0, 0)), "gus_nat_trubka": (trubka_nat(), (-90, 0, 0)), "gus_remen_3mm": (belt_ring(W), (0, 0, 0)), "gus_klavisha2": (klavisha2(), (180, 0, 0)), "gus_telezhka2": (telezhka2(), (180, 0, 0)), "gus_prizhim": (prizhim(), (180, 0, 0)), "gus_remen_polosa": (remen_polosa(), (0, 0, 0)), "gus_relsy": (relsy(), (180, 0, 0)), "gus_telezhka3": (telezhka3(), (0, 0, 0)), "gus_prizhim3": (prizhim3(), (0, 0, 0)), "gus_remen_polosa_dyrki": (remen_polosa2(), (0, 0, 0)), "gus_remen_polosa3": (remen_polosa3(), (0, 0, 0)), "gus_remen_polosa4": (remen_polosa4(), (0, 0, 0)), "gus_relsy4": (relsy4(), (180, 0, 0)), "gus_relsy4_uzkij": (relsy4_uzkij(), (180, 0, 0)), "gus_relsy5_uzkij": (relsy5(True), (180, 0, 0)), "gus_relsy5": (relsy5(False), (180, 0, 0)), "gus_relsy6_uzkij": (relsy6(True), (180, 0, 0)), "gus_relsy6": (relsy6(False), (180, 0, 0)), "gus_relsy7_uzkij": (relsy7(True), (180, 0, 0)), "gus_relsy7": (relsy7(False), (180, 0, 0)), "gus_vilka7": (vilka7(), (0, 0, 0)), "gus_zaglushka5": (zaglushka5(), (180, 0, 0)), "gus_vilka5": (vilka5(), (0, 0, 0)), "gus_vilka6": (vilka6(), (0, 0, 0)), "gus_kolco45": (kolco5(), (0, 0, 0)), "gus_zaglushka4": (zaglushka4(), (180, 0, 0)), "gus_telezhka4": (telezhka4(), (0, 0, 0)), "gus_nakladka4": (nakladka4(), (0, 0, 0)), "gus_remen_kolco4": (remen_kolco4(), (0, 0, 0)), "gus_remen_3mm_bez_ushek": (belt_ring(W, False), (0, 0, 0))}
    for n, (p, r) in parts.items():
        q = Rot(*r) * p; bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q
        f = os.path.join(OUT, n + ".stl"); export_stl(q, f, tolerance=0.004, angular_tolerance=0.05)
        m = trimesh.load(f); print("  %-26s %5.1f × %5.1f × %4.1f герм %s" % (n, *m.extents, m.is_watertight))
    A = os.path.join(HERE, "asm"); os.makedirs(A, exist_ok=True)
    for n, p in (("osnova", osnova()), ("klavisha", klavisha()), ("motor", mot), ("ved", ved_rolik()), ("svob", svob_rolik()), ("tel", telezhka(0)), ("remen", belt_loop(0)), ("nat_rolik", rolik_nat(0)), ("nat_trubka", trubka_nat(0)), ("klavisha2", klavisha2()), ("tel2", telezhka2(0)), ("prizhim", prizhim(0)), ("remen_razomkn", belt_open_vis(0)), ("relsy", relsy()), ("tel3", telezhka3(0)), ("prizhim3", prizhim3(0)), ("remen3", belt_open_vis3(0)), ("relsy4", relsy4()), ("zaglushka4", zaglushka4()), ("tel4", telezhka4(0)), ("nakladka4", nakladka4(0)), ("remen4", belt_vis4(0)), ("relsy5", relsy5()), ("relsy6", relsy6()), ("relsy7", relsy7()), ("vilka7", vilka7(0)), ("zaglushka5", zaglushka5()), ("vilka5", vilka5(0)), ("vilka6", vilka6(0)), ("remen5", belt_vis5(0)), ("osnova_srez", osnova() - BB(-6, 6, -11, 0, 18.6, 30))):
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
