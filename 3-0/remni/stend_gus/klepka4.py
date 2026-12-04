# -*- coding: utf-8 -*-
r"""«Клёпка» v8 — тросовый привод (capstan) вместо ремня (01.12.2026, идея владельца). КОНЦЕПТ.
- На моторе — барабан Ø10 ГЛАДКИЙ (01.12: без канавок), трос закреплён посередине установочным винтом М2 × 2; на другом конце — гладкий свободный ролик Ø10.
- Трос (плетёнка PE / Dyneema 0.3–0.5): от тележки на барабан — 3 витка, закреплён посередине барабана — на свободный ролик —
  обратно к тележке. Оба конца — в колодке под центром тележки (узлы в кармашках). Натяжка — салазками мотора.
- Ход ±21 сохраняется: оси барабана и ролика на ±20.2 (Ø10 + юбки Ø11.6 — до ±26.0, гриф 52).
- Концы троса — КРЕСТОМ (симуляция MuJoCo 01.12: при креплении на «своём» краю колодки точка уходила за ось барабана
  и трос тянул назад-вниз — тележка не доезжала 3 мм): правая ветвь идёт под колодкой и входит в неё в x = −1.5, левая — в x = +1.5;
  на всём ходу точки крепления ближе осей (±19.5 < ±20.4), трос от них к барабану горизонтален.
- Кнопка SMD, крышка на 2 × М1.4, таблетка Ø10 — как 21.33. Короб, дно, салазки, насадка — функции klepka.py с новыми размерами.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka4.py → asm_k4/*.stl; сцена — blender_klepka4.py
"""
import math, os
from build123d import *
import klepka as k
import nasadka_demo as nd

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_k4"); os.makedirs(A, exist_ok=True)
BB, CZ, CY = k.BB, k.CZ, k.CY

# --- барабан и ролик ---
R_DR = 5.0                                   # барабан Ø10 ГЛАДКИЙ (01.12, владелец: без канавок — 2–3 витка ложатся сами)
CORE_W = 3.8                                 # два отсека по 1.6 + перегородка 0.6 (01.12, владелец: каждая ветвь — в своём отсеке, не налезут)
T_DIV = 0.6
T_FLD, R_FLD = 0.6, R_DR + 0.8               # юбки Ø10.6
X_R = 20.2                                   # оси ±20.2 → юбки Ø11.6 до ±26.0 (гриф 52); крепления троса на тележке ±19.5 — ход ±21
k.X_R = X_R
k.W = CORE_W - 0.4                           # чтобы функции klepka (столбик ролика, паз стенки) встали по ширине барабана
Y_FL = CORE_W / 2 + T_FLD                    # 2.3
Z_M = k.Z_M
Z_TOP = Z_M + R_DR                           # верхняя ветвь троса 18.5
# --- тележка, короб ---
k.TZ0 = Z_M + R_FLD + 0.2                    # низ тележки над юбками 19.5
T_CART = 2.5
k.TZ1 = k.TZ0 + T_CART
k.TY = 6.2                                   # тележка 8.5 × 12.4 (как 21.33)
k.RY0 = 4.7                                  # планки 4.7…6.35: между ними и юбками свободно — там свисает провод (y = 4.0)
k.WEDGE = False                              # без скоса под планками (половинки короба печатаются плашмя)
k.RZ1 = k.TZ0; k.RZ0 = k.RZ1 - 1.2
k.LIP0 = k.TY + k.G; k.LIP1 = k.LIP0 + 1.0; k.LIPZ = k.TZ0 + 1.2
k.PY0 = k.RY0 + 0.4
k.CAPY0 = k.TY - 0.8; k.CAPZ0 = k.TZ1 + k.G; k.CAPZ1 = k.CAPZ0 + 0.8
k.CAPY0 = 2.5                                # 03.12 вечер (владелец: «все кишки видно»): козырьки стенок внутрь до щели 5 мм — вместо крышки
k.Y_PL1 = -Y_FL
k.Y_PLAT = -(k.LIP0 + k.WALL_T) - 2.0          # 03.12 (владелец): зазор платформа–стенка 2.0 (было 1.0), головки винтов дальше от стенки
k.Y_ROT = k.Y_PLAT - nd.T3 - nd.T_PL3; k.Y_CAP1 = k.Y_ROT - 13.0 - 7.5
k.SQ_L = (k.Y_PL1 - k.Y_PLAT) + 2 * T_FLD + CORE_W - 0.1
k.SH_L = (k.Y_PL1 - 0.05) - k.Y_PLAT
k.SK_Y1 = k.Y_CAP1 + 7.5 - 0.6; k.SK_Y0 = k.Y_CAP1 - 2.5 - 9.0; k.SK_SCR_Y = k.SK_Y0 + 4.5
k.SK_PAZ = False                             # 03.12 (владелец): без паза в дне — салазки плоские снизу, печать без поддержки
nd.SH_CH = 0.8                               # 03.12 (владелец): фаска 0.8 на углах уступа 6 × 6 — дальше от краёв дырки в стенке
TZ0, TZ1, TX, TY = k.TZ0, k.TZ1, k.TX, k.TY


def baraban(x, bore=None, square=True):
    if square and BAR2: return bar_half(x, -1) + bar_razd(x) + bar_half(x, 1)
    d = CY(R_DR, -CORE_W / 2, CORE_W / 2, x, Z_M)
    d += CY(R_FLD, -Y_FL, -CORE_W / 2, x, Z_M) + CY(R_FLD, CORE_W / 2, Y_FL, x, Z_M)
    if square:                               # перегородка посередине; трос переходит из отсека в отсек через вырез — там его прижимает винт
        d += CY(R_DR + 0.6, -T_DIV / 2, T_DIV / 2, x, Z_M) - BB(x + R_DR - 0.3, x + R_FLD + 1, -T_DIV, T_DIV, Z_M - 0.3, Z_M + 0.3)   # перегородка на 0.6 выше барабана (трос 0.4)
    d -= CY(0.35, -0.5, 0.5, x, Z_M + R_DR - 1.5) if False else Part()
    if square:                               # трос — в радиальную дырку посередине, сверху установочный винт М2 × 2 (DIN 916): прижимает трос к грани штыка и стопорит барабан
        d -= Pos(x, 0, Z_M) * Rot(0, 0, 0) * Pos(0, 0, 0) * (Pos(0, 0, 0) * Part() + CY(0.85, -0.01, 0.01, x, Z_M) * 0) if False else Part()
        d -= Pos(x, 0, Z_M) * Rot(0, 90, 0) * Cylinder(0.85, R_DR + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
        d -= Pos(x, 0, Z_M) * Box(nd.SQ + 2 * nd.SQ_CLR, 30, nd.SQ + 2 * nd.SQ_CLR)
    if bore:
        d -= CY(bore, -10, 10, x, Z_M)
    return d


# 03.12 (владелец, рисунок): БАРАБАН ИЗ ДВУХ ОДИНАКОВЫХ ПОЛОВИНОК + разделитель-диск. Половинка = втулка Ø10 (отсек 1.6) + юбка Ø11.6 × 0.6;
# во втулке сверху (со стороны разделителя) выемка Ø1.6 до середины отсека, открыта сбоку; из её дна дырка Ø0.7 вдоль оси сквозь юбку;
# снаружи на краю юбки 2 щели. Нить у каждой половинки своя: с втулки в выемку, в дырку, по наружной стороне юбки через 2 щели, узелок.
# Сборка на штыке: половинка → разделитель → половинка → фиксатор. Печать: половинка юбкой на стол, разделитель плашмя — без поддержки.
BAR2 = True
B2_RH, B2_DH, B2_RP, B2_SW = 3.85, 0.35, 0.8, 1.0   # 03.12 (владелец: дырка у края «обрывается»): дырка глубже — до поверхности 0.8; выемка вокруг неё + прорезь 1.0 к поверхности
B2_YM = T_DIV / 2 + (CORE_W / 2 - T_DIV / 2) / 2
B2_SL = ((22.0, 0.5, 0.6), (40.0, 0.5, 0.6))           # щели: угол, ширина, глубина


def bar_half(x, s):
    h = CY(R_DR, *sorted((s * T_DIV / 2, s * CORE_W / 2)), x, Z_M) + CY(R_FLD, *sorted((s * CORE_W / 2, s * Y_FL)), x, Z_M)
    h -= Pos(x, 0, Z_M) * Box(nd.SQ + 2 * nd.SQ_CLR, 30, nd.SQ + 2 * nd.SQ_CLR)
    h -= CY(B2_RP, *sorted((s * (T_DIV / 2 - 0.1), s * B2_YM)), x + B2_RH, Z_M)
    h -= BB(x + B2_RH, x + R_DR + 1, *sorted((s * (T_DIV / 2 - 0.1), s * B2_YM)), Z_M - B2_SW / 2, Z_M + B2_SW / 2)   # прорезь к поверхности втулки
    h -= CY(B2_DH, *sorted((s * (B2_YM - 0.01), s * (Y_FL + 1))), x + B2_RH, Z_M)
    for a, w, d in B2_SL:
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        h -= Pos(x + R_FLD * c, s * (CORE_W / 2 + 0.3), Z_M + R_FLD * sn) * Rot(0, -a, 0) * Box(2 * d, 2, w)
    return h


def bar_razd(x):
    return CY(R_DR + 0.6, -T_DIV / 2, T_DIV / 2, x, Z_M) - Pos(x, 0, Z_M) * Box(nd.SQ + 2 * nd.SQ_CLR, 30, nd.SQ + 2 * nd.SQ_CLR)


# 04.12 (владелец: «штык сразу шестернёй»): БАРАБАН ЗАОДНО С ПЛАТФОРМОЙ — без половинок, разделителя, фиксатора и винта.
# Печать платформой на стол, штык вверх: под ближней юбкой шейка Ø8.2 + скос 45° (полочка 1.3); разделитель и дальняя юбка — полочки 0.6/0.8.
# По центру каждого отсека — сквозная радиальная дырка-КАПЛЯ Ø0.9 (острие вверх, к торцу штыка): ось горизонтальна при печати — без поддержки.
# Нить у каждого отсека своя: продеть сквозь дырку, узелок с другой стороны (или капля клея).
SHTYK_BAR = True
KAP_R = 0.45                                  # дырка Ø0.9 под трос 0.4


def kaplya(zc, r=KAP_R, L=2 * R_DR + 2):     # капля вдоль x (координаты насадки: ось штыка — z), острие к +z
    return Rot(0, 90, 0) * Cylinder(r, L) + Pos(0, 0, r / math.sqrt(2)) * Rot(45, 0, 0) * Box(L, r, r) if zc is None else Pos(0, 0, zc) * kaplya(None, r, L)


def platforma_bar():
    """платформа + штык + барабан одной деталью (координаты насадки: торец ротора z = 0, штык вдоль +z)"""
    zc = lambda y: y - k.Y_ROT
    p = nd.platforma(k.SQ_L, k.SH_L, k.SH, 0.0)
    p += CZ(R_DR, zc(-CORE_W / 2), zc(CORE_W / 2)) + CZ(R_DR + 0.6, zc(-T_DIV / 2), zc(T_DIV / 2))
    p += CZ(R_FLD, zc(-Y_FL), zc(-CORE_W / 2) + 0.01) + CZ(R_FLD, zc(CORE_W / 2) - 0.01, zc(Y_FL))
    # под юбкой: стойка доски (x ≥ 24.5, |y| ≥ 3.1) не даёт конус 45° во всю юбку → шейка Ø8.2 от платформы до y −2.9 (зазор до стойки 0.2)
    # + скос 45° юбки на последних 0.4; остаётся кольцевая полочка 1.3 мм (нижняя сторона нерабочая)
    y_c = -(3.1 - 0.2); rc = 24.5 - X_R - 0.2; r0 = R_FLD - (-Y_FL - y_c)
    p += CZ(rc, zc(k.Y_PLAT) - 0.01, zc(y_c) + 0.01)
    p += Pos(0, 0, zc(y_c)) * Cone(r0, R_FLD, zc(-Y_FL) - zc(y_c) + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for s in (-1, 1):                        # 04.12 (владелец): капли под 90° друг к другу — длинный винт к дальнему отсеку не цепляет чужую нить
        p -= kaplya(zc(s * B2_YM)) if s > 0 else Rot(0, 0, 90) * kaplya(zc(s * B2_YM))
    for (x, y), L in VN:                     # 04.12 (владелец): винты М2 с торца вдоль оси, каждый поперёк своей капли — зажимают нить
        z1 = zc(Y_FL)
        p -= CZ(0.85, z1 - L - 0.1, z1 + 1, x, y) + Pos(x, y, z1 - 0.9) * Cone(1.1, 2.0, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return p


VN_R = 2.8                                   # винты на r 2.8: потай Ø3.8 под 90° не сливаются (между головками 0.1); головки вровень с торцом — стойке не мешают
VN = (((VN_R, 0.0), 4.0), ((0.0, VN_R), 6.0))   # (x, y) в координатах насадки, длина: М2 × 4 — в ближний к торцу отсек (капля вдоль x), М2 × 6 — в дальний (капля вдоль y)


def vinty_niti():                            # потайные М2 (DIN 965) вровень с торцом барабана
    z1 = Y_FL - k.Y_ROT; v = Part()
    for (x, y), L in VN:
        v += Pos(x, y, z1 - 0.9) * Cone(1.0, 1.9, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, z1 - L, z1 - 0.89, x, y)
        v -= Pos(x, y, z1) * Rot(0, 0, 90 if x == 0 else 0) * Box(0.5, 2.6, 1.0)
    return v


# --- тележка с кнопкой (как 21.33) + колодка троса снизу ---
BTN_A, BTN_H, BTN_TRAVEL = 5.1, 1.5, 0.25
POCK_X, POCK_Y = 3.4, 2.7
Z_BTN0 = TZ0 + 1.3; Z_BTN1 = Z_BTN0 + BTN_H      # 02.12: кнопка выше верха тележки на 0.3 — крышка жмёт её, не касаясь тележки (было 0.9 — крышка врезалась)
R_CAP = 6.2
Z_CAP0 = k.CAPZ1 + BTN_TRAVEL + 0.12
CAP_IN = k.CAPY0 - 0.15
Z_MID0 = Z_BTN1 + 0.02
SCR = [(0.0, -3.7), (0.0, 3.7)]              # 03.12: были ±4.1 — шайба Ø3 вылезала из-под плиты с фаской
R_BOSS, R_TAP = 1.0, 0.55
Z_FLOOR1 = max(Z_MID0 + 0.6, k.CAPZ1 + 0.07)
WASH_R, WASH_H, HEAD_R, HEAD_H = 1.5, 0.3, 1.25, 0.9
Z_SEAT = Z_FLOOR1 + WASH_H + HEAD_H + BTN_TRAVEL + 0.2
R_COIN, H_COIN, COIN_SEAT = 5.0, 2.7, 1.0
Z_CAP1 = Z_SEAT + COIN_SEAT
X_WIRE, Y_WIRE = 2.2, 4.0                     # провод выходит снизу тележки сбоку и свисает к дну мимо барабана/ролика (их винты до |y| 3.6)
# 02.12 (владелец: «дырка должна быть сквозная»): колодки с кармашком больше нет. Под тележкой два ушка (по одному на конец троса),
# в каждом — сквозная дырка прямо вверх, ровно над своим отсеком барабана (y = ±1.1), в дно гнезда кнопки: узел — в углублении дна, сверху его закрывает кнопка.
X_ANC, Y_ANC = 4.5, 1.1                      # 02.12 (владелец: «а чё не дальше?»): крестом на самых краях — в носиках тележки; от барабана в x = −4.5, от ролика в +4.5
NOSE_X1, NOSE_Y = 5.6, 2.3                   # носики до x = ±5.6, |y| < 2.3 — вокруг углубления под узел ≥ 0.5 (02.12, владелец: стенка была тонкая)
EAR = 0.6                                    # ушко 1.2 × 1.2
Z_EAR0 = Z_TOP + 0.3                         # низ ушка над барабаном (0.3) — над перегородкой ушко не ходит (оно в своём отсеке)
VIBRO = False                                # 03.12 (владелец): пока без вибромотора — крышка ниже, без ложа под таблетку
USHKI = False                                # 03.12: ушек под тележкой нет — тележка плоская снизу, печать без поддержки; нить входит прямо в низ носика
BORT = True                                  # 03.12 (владелец): крышка с бортиками под палец — плита на всю тележку прячет узлы на носиках, бортики во всю ширину
Z_CORD = Z_EAR0 if USHKI else TZ0
BORT_X0 = X_ANC - 0.9                        # бортик от x = ±3.6 до конца носика ±5.6
BORT_X1, BORT_Y = NOSE_X1, TY               # плита крышки до концов носиков, во всю ширину тележки (над козырьками короба)
MID_X = X_ANC - 0.6 - 0.2                    # нижняя часть крышки (жмёт кнопку) — не доходит до углублений под узлы
Z_BORT1 = Z_SEAT + 2.5                       # верх бортика на 2.5 выше крышки
# 03.12 (владелец, вариант А): КРЫШКА КОРОБА со щелью 5 мм — сверху видна только накладка. Под крышкой толкатель (пластина на 2 штырях
# тележки жмёт кнопку) со штырьком сквозь щель; над крышкой на штырёк надевается накладка с бортиками (на клей). Винтов М1.4 нет —
# толкатель не снять: пластина шире щели. Провод кнопки — снизу тележки к дну, как раньше; узлы и всё остальное под крышкой.
LID = False                                  # 03.12 вечер (владелец: «усложнил»): крышка короба, шторка и кольцо — отложены; вместо них стойка + широкая накладка
Z_PL1 = 24.0                                 # верх пластины толкателя (между козырьками, ±5.25)
PIN_Z1 = Z_PL1 - 0.3                         # штыри тележки Ø2 (были бобышки под винты)
Z_LID0 = Z_PL1 + 0.15; Z_LID1 = Z_LID0 + 1.2  # крышка короба 1.2
SLOT_Y = 2.5                                 # щель 5.0
POST_X, POST_Y = 3.0, 2.25                   # штырёк 6 × 4.5 (по 0.25 до краёв щели)
Z_CB0 = Z_LID1 + 0.4                         # низ накладки (нажата — 0.15 до крышки)
Z_CB1 = Z_CB0 + 1.4
Z_POST1 = Z_CB0 + 0.8                        # штырёк входит в гнездо накладки на 0.8
if LID: Z_BORT1 = Z_CB1 + 2.5
SLOT_X = (k.PX0 - TX) + POST_X + 0.25        # щель до упоров хода + 0.25
YW = k.LIP0 + k.WALL_T
# 03.12 (владелец): ШТОРКА — полоска под щелью во всю длину, сквозь щель видна только она; толкатель обхватывает её кольцом (тоннель).
# Шторка висит на 2 стойках со штырями в крышку короба (за ходом). Кнопка — внизу в тележке, провод — снизу тележки, как раньше.
SHT = False
KNOPKA = False                               # 03.12 (владелец): пока без кнопки — кольцо со штырьком заодно с тележкой, пол тоннеля = верх тележки
if SHT:
    Z_RB1 = Z_MID0 + 0.8 if KNOPKA else TZ1 - 0.2   # пластина толкателя = пол тоннеля; без кнопки — верх тележки (под шторкой 0.8 + углубление 0.8 — место узлу)
    PIN_Z1 = Z_RB1 - 0.3
    STR_Y, STR_T = 3.5, 0.6                  # шторка 7 × 0.6 (щель 5 — по 1 мм перекрыта)
    Z_S0 = Z_RB1 + (0.2 if KNOPKA else 1.0); Z_S1 = Z_S0 + STR_T   # под шторкой 0.2 (толкатель поднят — 0.05); без кнопки — 0.8 над носиками под узлы
    Z_AR0 = Z_S1 + (0.35 if KNOPKA else 0.2); Z_AR1 = Z_AR0 + 0.6  # верх кольца; над шторкой 0.35 (кнопка нажата — 0.1)
    TUN_Y = STR_Y + 0.2
    Z_LID0 = Z_AR1 + 0.15; Z_LID1 = Z_LID0 + 1.0
    Z_CB0 = Z_LID1 + 0.4; Z_CB1 = Z_CB0 + 1.2; Z_POST1 = Z_CB0 + 0.8
    Z_BORT1 = Z_CB1 + 2.5
    SX_P0, SX_P1, SX_PIN = 25.1, 26.5, 25.8  # стойки шторки за концами щели, штырь Ø1.6 в крышку
# 03.12 вечер (владелец): ПРОЩЕ — из тележки вверх между козырьками короба стойка, на неё сверху клеится накладка с бортиками
# во всю ширину короба: закрывает сверху козырьки и щель между ними; узелки на носиках — под накладкой.
# 03.12 вечер (владелец, рисунок): ТЕЛЕЖКА-РАМКА НА ПЛАНКЕ. Тележка — рамка, надетая на плоскую планку-направляющую (вдоль хода),
# скользит по ней; над рамкой — шейка между боковыми пластинами (козырьки половинок короба до щели 5 мм), сверху — накладка под палец.
# Планки под тележкой и кромки короба не нужны. Концы планки — на столбиках дна, сверху их прижимают торцы короба.
REJKA = True
# 04.12 (владелец: «пора шестерёнку делать полой — через неё пойдёт штык другого мотора»): свободный ролик — ПОЛЫЙ, крутится на неподвижной трубке;
# столбик — отдельный блок в пазу дна (клей или 2 × М2 снизу), паз задней стенки короба под него шире.
ROLIK_POLY = True
# 04.12 вечер (владелец: «сквозь неё пойдёт штык другого мотора — диаметр как можно шире, для жёсткости»): трубка ЗАОДНО со столбиком
# (печать задней гранью на стол, трубка вверх — без поддержки), сквозь всё — дырка Ø5.7 под штык Ø5.4 (жёстче Ø4.2 на кручение в 2.7×).
# Предел — ролик Ø10: стенка ролика 1.2 (3 линии), стенка трубки 0.8 (2 линии).
TB_RI, TB_RO, R_SV = 2.85, 3.65, 3.8         # трубка: внутри Ø5.7 (штык Ø5.4, зазор 0.15), снаружи Ø7.3; отверстие ролика Ø7.6
POST_HX, POST_Z1 = 4.1, Z_M + 4.2            # столбик ролика: x ±4.1 (до стойки доски 0.2), верх 18.2 (тележка над ним с 20.0); стенка у дырки 1.25
POST_Y0, POST_Y1 = -8.6, -(k.W / 2 + 0.4 + k.T_FL + 0.3)   # как в klepka.osnova: от −8.6 до −3.0
TB_END = Y_FL                                # трубка вровень с передним торцом ролика
# 04.12 вечер (владелец): кольцо-стопор убрано; ролик держит ПЕРЕДНИЙ СТОЛБИК — такой же блок в пазу дна спереди ролика (зазор 0.15),
# сквозь него дырка под штык (дальше — к соседней струне). Короб на ролик не опирается (владелец: «может, и без короба, его — в конце»),
# в его передней стенке только дырка под штык.
PF_Y0, PF_Y1, PF_HOLE = Y_FL + 0.15, k.LIP0 - 0.3, 3.0   # передний столбик y 2.65…6.05 (до стенки короба 0.3, паз — мимо паза стенки), дырка Ø6


def korob_dyrka():                           # дырка под штык в передней стенке короба — капля острием вверх (короб печатается вверх ногами)
    return Pos(-X_R, (k.LIP0 + k.LIP0 + k.WALL_T) / 2, Z_M) * Rot(0, 0, 90) * kaplya(None, PF_HOLE, k.WALL_T + 2)


def rolik(x=-X_R):
    return baraban(x, R_SV if ROLIK_POLY else 1.1, False)


UGOL = False                                 # уголки-стойки (включаются внутри блока REJKA)
TABL, TABL_R, TAB_Y = True, 5.1, 1.0                     # гнездо под вибро-таблетку Ø10 × 2.7 в накладке (Ø10.2)
KANAL, KN_W, KN_D, KN_Y0, KN_HX = True, 0.6, 1.0, 0.7, 3.1   # кабель-канал под провод кнопки: ширина 0.6 (сопло 0.4), глубина 1.0
if REJKA:
    RAIL_Y = 5.0                             # планка 10 × 2 (вырез торцов ±5.1 = как пазы дна под торцы)
    Z_RB1 = TZ0 + 1.0                        # дно рамки 1.0 (дырки под нити, углубления под узелки 0.6)
    Z_RL0 = Z_RB1 + 0.5; Z_RL1 = Z_RL0 + 2.0  # планка; под ней 0.5 — место узелкам
    Z_RT0 = Z_RL1 + 0.15; Z_RT1 = Z_RT0 + 0.6  # верх рамки
    k.CAPZ0 = Z_RT1 + 0.15; k.CAPZ1 = k.CAPZ0 + 0.8   # боковые пластины (козырьки) над рамкой
    X_ANC = 2.6                              # дырки под нити — в дне рамки (рамка ±4.25); 04.12 (владелец: у края хлипко) 3.5 → 2.6: от углубления до края 1.05

    def korob_r():                           # стенки до дна + боковые пластины до щели 5 + торцы (снизу вырез над планкой — стоят верхом на её концах)
        YW_ = k.LIP0 + k.WALL_T; r = Part()
        for s_ in (-1, 1):
            r += BB(-k.PX1, k.PX1, *sorted((s_ * k.LIP0, s_ * YW_)), k.T_B - k.TONG, k.CAPZ1)
            r += BB(-k.PX1, k.PX1, *sorted((s_ * k.CAPY0, s_ * (k.LIP0 + 0.01))), k.CAPZ0, k.CAPZ1)
            r += BB(*sorted((s_ * k.PX0, s_ * k.PX1)), -YW_, YW_, k.T_B - k.TONG, k.CAPZ1) - BB(*sorted((s_ * (k.PX0 - 1), s_ * (k.PX1 + 1))), -RAIL_Y - 0.1, RAIL_Y + 0.1, 0, Z_RL1)
        for x, w in ((X_R, k.SH * math.sqrt(2) + 0.9), (-X_R, (2 * POST_HX if ROLIK_POLY else 5.0) + 0.8)):
            r -= BB(x - w / 2, x + w / 2, -YW_ - 1, -k.LIP0 + 0.01, k.T_B - k.TONG - 1, Z_M + 4.6)
        return r
    def korob_r2():                          # 04.12: в передней стенке — дырка под штык соседнего мотора
        r = korob_r()
        if ROLIK_POLY: r = r - korob_dyrka()
        return r
    k.napravl = korob_r2                     # половинки (k.korob_half) режутся из него же
    _osnova0 = k.osnova

    # 03.12 (владелец): планка — «перевёрнутый стол»: с каждого конца 2 ножки по бокам от юбок (|y| 2.7…5.0) + перекладина внизу,
    # перекладина стоит в пазу дна 1.5. Ножки x 24.5…26 (мимо штыка и фиксатора ≥ 0.3); над z 19.85 — только x ≥ 25.3 (там упирается рамка тележки).
    LEG_X0, LEG_Y0, Z_LB0, Z_LB1 = 24.5, 3.1, k.T_B - 1.5, k.T_B + 3.0
    Z_WV = 9.7                               # окно под юбки: по бокам от z 9.7, посередине клин до 7.0 (юбки на x ≥ 24.5 — от z 10.1)

    def stojki():                            # стойки заодно с дном: стенка 1.5 с окном под юбку (низ окна клином 45°); колонки по бокам окна
        r = Part()                           # — полной толщины до доски и на 1.0 в её пазы (03.12, владелец: вырез — в тележке, а не в ножках)
        for s_ in (-1, 1):
            w = BB(*sorted((s_ * LEG_X0, s_ * k.PX1)), -RAIL_Y, RAIL_Y, k.T_B - 0.01, Z_RL0 + RN_D)
            w -= BB(*sorted((s_ * (LEG_X0 - 1), s_ * (k.PX1 + 1))), -LEG_Y0, LEG_Y0, Z_WV, Z_RL1 + 1)
            w -= Pos(s_ * (LEG_X0 + k.PX1) / 2, 0, Z_WV) * Rot(45, 0, 0) * Box(4, LEG_Y0 * math.sqrt(2), LEG_Y0 * math.sqrt(2))
            r += w
        return r

    # 04.12 (владелец): стойки — ОТДЕЛЬНЫЕ УГОЛКИ: стенка как была + лапка внутрь, лапка сидит в пазу дна (клей или 2 × М2 снизу).
    # Лапка ±2.6 по y — мимо столбика свободного ролика (он с y −3.0); уголки одинаковые (повёрнуты на 180°) — печать одной деталью × 2.
    UGOL = True
    UG_LEN, UG_W, UG_T, UG_D, UG_G = 7.5, 2.45, 2.5, 1.0, 0.15   # 04.12: ширина ±2.45 (было 2.6) — до переднего столбика ролика 0.2   # лапка от наружного края 7.5 внутрь, ширина ±2.6, толщина 2.5, в пазу 1.0, зазор паза 0.15
    UG_SCR = (k.PX1 - 3.0, k.PX1 - 6.0)                         # винты М2 × 4 потай снизу дна — в лапку (мимо стенки)

    def ugolok(s_):
        u = stojki() & BB(*sorted((0, s_ * 40)), -20, 20, k.T_B, 40)       # стенка стоит на дне (стойки начинались на 0.01 ниже)
        u += BB(*sorted((s_ * (k.PX1 - UG_LEN), s_ * k.PX1)), -UG_W, UG_W, k.T_B - UG_D, k.T_B - UG_D + UG_T)
        for x in UG_SCR: u -= CZ(0.85, k.T_B - UG_D - 1, k.T_B + UG_T + 1, s_ * x)
        return u

    def ugolki():
        return ugolok(-1) + ugolok(1)

    PB_SCR = ((-X_R - 2.6, -4.4), (-X_R + 2.6, -4.4))   # винты М2 × 4 потай снизу в блок столбика (мимо паза задней стенки)
    PF_SCR = ((-X_R - 2.6, 4.4), (-X_R + 2.6, 4.4))     # и в передний столбик
    PF_TX, PF_TY0, PF_TY1 = 3.6, 3.2, 5.8                # шип переднего столбика в паз дна: между пазами — лапки уголка и стенки короба — 0.45 / 0.3

    def stolbik_pered():                     # передний столбик-стопор ролика: в пазу дна 1.0, сквозь — дырка Ø6 под штык; печать на боку
        t = BB(-X_R - POST_HX, -X_R + POST_HX, PF_Y0, PF_Y1, k.T_B, POST_Z1) + BB(-X_R - PF_TX, -X_R + PF_TX, PF_TY0, PF_TY1, k.T_B - UG_D, k.T_B + 0.01)   # + шип в паз
        t -= CY(PF_HOLE, PF_Y0 - 1, PF_Y1 + 1, -X_R, Z_M)
        for x, y in PF_SCR: t -= CZ(0.85, k.T_B - UG_D - 1, 4.2, x, y)
        return t

    def stolbik():                           # блок столбика с трубкой: стоит в пазу дна 1.0, сквозь — дырка Ø5.7 под штык
        t = BB(-X_R - POST_HX, -X_R + POST_HX, POST_Y0, POST_Y1, k.T_B - UG_D, POST_Z1) + CY(TB_RO, POST_Y1 - 0.01, TB_END, -X_R, Z_M)   # + трубка заодно
        t -= CY(TB_RI, POST_Y0 - 1, TB_END + 1, -X_R, Z_M)                                    # сквозная дырка под штык соседнего мотора
        for x, y in PB_SCR: t -= CZ(0.85, k.T_B - UG_D - 1, 4.2, x, y)
        return t

    def vinty_st():
        v = Part()
        for x, y in PB_SCR + PF_SCR:
            v += Pos(x, y, 0) * Cone(1.9, 1.0, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, 0.89, 4.0, x, y)
            v -= Pos(x, y, 0) * Box(0.5, 2.6, 1.0)
        return v

    def vinty_ug():                          # потайные М2 × 4 снизу: головка вровень с низом дна
        v = Part()
        for s_ in (-1, 1):
            for x in UG_SCR:
                v += Pos(s_ * x, 0, 0) * Cone(1.9, 1.0, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, 0.89, 4.0, s_ * x)
                v -= Pos(s_ * x, 0, 0) * Box(0.5, 2.6, 1.0)
        return v

    def osnova_r():                          # дно + стойки под доску (с уголками — дно с пазами под лапки)
        b = _osnova0()
        if ROLIK_POLY:                       # 04.12 (владелец): столбик — ОТДЕЛЬНЫЙ блок (печать на боку — дырка круглая), в дне паз под него
            b -= BB(-X_R - 2.6, -X_R + 2.6, POST_Y0 - 0.1, POST_Y1 + 0.1, k.T_B, POST_Z1 + 1)               # старый столбик klepka.osnova
            b -= BB(-X_R - POST_HX - UG_G, -X_R + POST_HX + UG_G, POST_Y0 - UG_G, POST_Y1 + UG_G, k.T_B - UG_D, k.T_B + 1)
            b -= BB(-X_R - PF_TX - UG_G, -X_R + PF_TX + UG_G, PF_TY0 - UG_G, PF_TY1 + UG_G, k.T_B - UG_D, k.T_B + 1)   # паз под шип переднего
            for x, y in PB_SCR + PF_SCR:
                b -= CZ(1.1, -1, k.T_B, x, y) + Pos(x, y, -0.01) * Cone(2.0, 1.1, 0.92, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if not UGOL: return b + stojki()
        for s_ in (-1, 1):
            b -= BB(*sorted((s_ * (k.PX1 - UG_LEN - UG_G), s_ * (k.PX1 + UG_G))), -UG_W - UG_G, UG_W + UG_G, k.T_B - UG_D, k.T_B + 1)
            for x in UG_SCR:
                b -= CZ(1.1, -1, k.T_B, s_ * x) + Pos(s_ * x, 0, -0.01) * Cone(2.0, 1.1, 0.92, align=(Align.CENTER, Align.CENTER, Align.MIN))
        return b
    k.osnova = osnova_r

    RN_D = 1.0                               # 03.12 (владелец): колонки стоек входят на 1.0 в пазы снизу на углах доски — доска не сдвигается

    def rejka():                             # доска 52 × 10 × 2 — отдельно (тележку надевают с торца), лежит на стойках
        r = BB(-k.PX1, k.PX1, -RAIL_Y, RAIL_Y, Z_RL0, Z_RL1)
        for s_ in (-1, 1):
            for sy in (-1, 1):
                r -= BB(*sorted((s_ * (LEG_X0 - 0.1), s_ * (k.PX1 + 1))), *sorted((sy * (LEG_Y0 - 0.1), sy * (RAIL_Y + 1))), Z_RL0 - 1, Z_RL0 + RN_D)
        return r
STOJKA = not LID
if STOJKA:
    Z_CB0 = k.CAPZ1 + 0.3; Z_CB1 = Z_CB0 + 1.2; Z_POST1 = Z_CB0 + 0.8   # накладка над стенками короба 0.3
    Z_BORT1 = Z_CB1 + 2.5
    POST_X, POST_Y = MID_X, CAP_IN           # стойка 7.4 × 10.5 (между козырьками 0.15; носики с узелками открыты)
    if REJKA: POST_X = TX                    # 03.12 (владелец): шейка во всю длину рамки — тележка печатается на торце без поддержки
    BORT_Y = YW + 0.5                        # накладка поперёк 16.9 — шире короба
    if REJKA: BORT_X1 = 8.25; BORT_X0 = BORT_X1 - 2.0   # 03.12 (владелец): накладка вдоль 16.5 — таблетка между бортиками, выступ целиком в щели
Y_TOPH = 3.35                                # выход канала наверх — между гнездом кнопки (2.7) и бобышкой винта крышки


def _rod(p0, p1, r):
    v = Vector(*p1) - Vector(*p0)
    return Pos(*p0) * Solid.make_cylinder(r, v.length, Plane(origin=(0, 0, 0), z_dir=v.normalized()))


def telezhka(xc=0.0):
    if REJKA:                                # рамка вокруг планки + шейка; нити — снизу в дно рамки, узелки сверху дна (под планкой)
        t = BB(xc - TX, xc + TX, -TY, TY, TZ0, Z_RB1) + BB(xc - TX, xc + TX, -TY, TY, Z_RT0, Z_RT1)
        for s in (-1, 1):
            t += BB(xc - TX, xc + TX, *sorted((s * (RAIL_Y + 0.15), s * TY)), Z_RB1 - 0.01, Z_RT0 + 0.01)
            x, y = xc - s * X_ANC, s * Y_ANC
            t -= CZ(0.35, TZ0 - 1, Z_RB1 + 1, x, y) + CZ(0.6, Z_RB1 - 0.6, Z_RB1 + 1, x, y)
            for sy in (-1, 1):               # 03.12 (владелец): вырезы на концах дна рамки — сюда у края хода заходят колонки стоек (1.5 до доски)
                y0, y1 = sorted((sy * (LEG_Y0 - 0.15), sy * (RAIL_Y + 0.15)))           # потолок выреза «домиком» поперёк (45°) — печать на торце без мостов
                x0 = xc + s * (TX - (k.PX0 - LEG_X0) - 0.15); x1 = xc + s * (TX + 1); xp = x0 - s * (y1 - y0) / 2
                f = make_face(Polyline((x1, y0), (x1, y1), (x0, y1), (xp, (y0 + y1) / 2), (x0, y0), close=True))
                t -= Pos(0, 0, TZ0 - 1) * extrude(f, Z_RB1 + 0.01 - (TZ0 - 1))
        t += BB(xc - POST_X, xc + POST_X, -POST_Y, POST_Y, Z_RT1 - 0.01, Z_POST1)
        if KANAL:                            # 03.12 (владелец): кабель-канал 0.6 × 1.0 на торце +x (к мотору): вниз по шейке, поперёк по верху рамки, вниз по углу боковой стенки
            gx0, gx1 = xc + TX - KN_D, xc + TX + 1
            t -= BB(gx0, gx1, KN_Y0, KN_Y0 + KN_W, Z_RT1 - KN_W, Z_POST1 + 1)                  # по шейке
            t -= BB(xc + KN_HX - 0.5, gx1, KN_Y0, KN_Y0 + KN_W, Z_POST1 - KN_W, Z_POST1 + 1)  # по верху шейки — от дырки накладки к каналу
            t -= BB(gx0, gx1, KN_Y0, TY + 1, Z_RT1 - KN_W, Z_RT1 + 0.01)                       # поперёк по верху рамки (в торце)
            t -= BB(gx0, gx1, TY - KN_W, TY + 1, TZ0 - 1, Z_RT1)                               # вниз по углу боковой стенки
        return t
    t = BB(xc - TX, xc + TX, -TY, TY, TZ0, TZ1)
    if KNOPKA: t -= BB(xc - POCK_X, xc + POCK_X, -POCK_Y, POCK_Y, Z_BTN0, TZ1 + 1)
    if not KNOPKA and STOJKA:                # стойка между козырьками — под накладку
        t += BB(xc - POST_X, xc + POST_X, -POST_Y, POST_Y, TZ1 - 0.01, Z_POST1)
    if not KNOPKA and SHT:                   # кольцо вокруг шторки + штырёк сквозь щель — заодно с тележкой
        for s in (-1, 1): t += BB(xc - MID_X, xc + MID_X, *sorted((s * TUN_Y, s * CAP_IN)), TZ1 - 0.01, Z_AR1)
        t += BB(xc - MID_X, xc + MID_X, -CAP_IN, CAP_IN, Z_AR0, Z_AR1) + BB(xc - POST_X, xc + POST_X, -POST_Y, POST_Y, Z_AR1 - 0.01, Z_POST1)
    for x, y in (SCR if KNOPKA else []):
        t += CZ(R_BOSS, TZ1 - 0.01, PIN_Z1 if LID else Z_FLOOR1, xc + x, y)
        if not LID: t -= CZ(R_TAP, TZ0 + 0.2, Z_FLOOR1 + 1, xc + x, y)
    for s in (-1, 1):                                                                    # s = +1 правая ветвь (x = −1.5, y = +1.1), −1 левая
        x, y = xc - s * X_ANC, s * Y_ANC
        if USHKI: t += BB(x - EAR, x + EAR, y - EAR, y + EAR, Z_EAR0, TZ0 + 0.01)           # ушко
        t += BB(xc - s * TX + 0.01 * s, xc - s * NOSE_X1, -NOSE_Y, NOSE_Y, TZ0, TZ1) if False else Part()
        t += BB(*sorted((xc - s * (TX - 0.01), xc - s * NOSE_X1)), -NOSE_Y, NOSE_Y, TZ0, TZ1)   # носик на торце
        ztop = TZ1                                                                          # 03.12: бортики — на крышке, узел под её плитой
        t -= CZ(0.35, Z_EAR0 - 1, ztop + 1, x, y)                                           # прямо вверх над своим отсеком барабана — насквозь
        t -= CZ(0.6, ztop - (1.2 if LID and KNOPKA else 0.8), ztop + 1, x, y)                          # углубление под узел сверху (03.12: 1.2 — под выступом толкателя)
    if KNOPKA:
        t -= BB(xc + X_WIRE - 0.45, xc + X_WIRE + 0.45, POCK_Y - 0.01, Y_WIRE + 0.45, Z_BTN0, TZ1 + 1)   # выемка от гнезда кнопки к проводу (под крышкой)
        t -= CZ(0.45, TZ0 - 1, Z_BTN0 + 0.01, xc + X_WIRE, Y_WIRE)                       # провод вниз сквозь тележку
    return t


def kryshka(xc=0.0, dz=0.0):
    ztop = Z_CAP1 if VIBRO else Z_SEAT
    c = Part() if BORT else CZ(R_CAP, Z_CAP0, ztop, xc)                                   # с бортиками вместо круга — плита с фаской
    mid = CZ(R_CAP, Z_MID0, Z_CAP0 + 0.01, xc) & BB(xc - 10, xc + 10, -CAP_IN, CAP_IN, Z_MID0, Z_CAP0 + 0.01)
    if BORT:
        pl = BB(xc - BORT_X1, xc + BORT_X1, -BORT_Y, BORT_Y, Z_CAP0, ztop)
        for s in (-1, 1): pl -= Pos(xc, s * BORT_Y, Z_CAP0) * Rot(45, 0, 0) * Box(30, 1.2 * math.sqrt(2), 1.2 * math.sqrt(2))   # 03.12 (владелец: задевает углы): фаска 1.2 над козырьками короба
        c += pl
        for s in (-1, 1): c += BB(*sorted((xc + s * BORT_X0, xc + s * BORT_X1)), -BORT_Y, BORT_Y, ztop - 0.01, Z_BORT1)
        mid &= BB(xc - MID_X, xc + MID_X, -10, 10, 0, 50)
    c += mid
    if VIBRO: c -= CZ(R_COIN + 0.15, Z_SEAT, Z_CAP1 + 1, xc)
    for x, y in SCR:
        c -= CZ(R_BOSS + 0.1, Z_MID0 - 1, Z_FLOOR1 + 0.01, xc + x, y)
        c -= CZ(WASH_R + (0.1 if BORT else 0.2), Z_FLOOR1, Z_CAP1 + 1, xc + x, y)
    if VIBRO:
        c -= CZ(0.6, Z_MID0 - 1, Z_SEAT + 0.01, xc - (R_COIN - 0.3), 0)
        c -= BB(xc - (R_COIN - 0.3) - 0.6, xc - 3.2, -0.55, 0.55, Z_MID0 - 1, Z_MID0 + 0.6)
    return Pos(0, 0, dz) * c


_kryshka_bez_lid = kryshka


def tolkatel(xc=0.0, dz=0.0):               # пластина жмёт кнопку, ходит по штырям; штырёк — сквозь щель крышки короба
    if SHT:                                  # кольцо вокруг шторки: пластина-пол, стенки, верх; штырёк — с верха кольца
        p = BB(xc - MID_X, xc + MID_X, -CAP_IN, CAP_IN, Z_MID0, Z_RB1)
        for s in (-1, 1):
            p += BB(*sorted((xc + s * (MID_X - 0.01), xc + s * NOSE_X1)), -NOSE_Y, NOSE_Y, Z_MID0, Z_RB1)        # выступы над узлами
            p += BB(xc - MID_X, xc + MID_X, *sorted((s * TUN_Y, s * CAP_IN)), Z_RB1 - 0.01, Z_AR1)               # стенки кольца
        p += BB(xc - MID_X, xc + MID_X, -CAP_IN, CAP_IN, Z_AR0, Z_AR1)
        p += BB(xc - POST_X, xc + POST_X, -POST_Y, POST_Y, Z_AR1 - 0.01, Z_POST1)
        for x, y in SCR:
            p -= CZ(R_BOSS + 0.1, Z_MID0 - 1, Z_RB1, xc + x, y)                     # сквозь пластину (нажата — до стенки кольца 0.05)
        return Pos(0, 0, dz) * p
    p = BB(xc - MID_X, xc + MID_X, -CAP_IN, CAP_IN, Z_MID0, Z_PL1) + BB(xc - POST_X, xc + POST_X, -POST_Y, POST_Y, Z_PL1 - 0.01, Z_POST1)
    for s in (-1, 1):                        # 03.12 (владелец): выступы над носиками — узлы не видно сквозь щель
        p += BB(*sorted((xc + s * (MID_X - 0.01), xc + s * NOSE_X1)), -NOSE_Y, NOSE_Y, Z_MID0, Z_PL1)
    for x, y in SCR:
        p -= CZ(R_BOSS + 0.1, Z_MID0 - 1, Z_PL1 + 1, xc + x, y)
    return Pos(0, 0, dz) * p


def nakladka(xc=0.0, dz=0.0):               # над крышкой короба: площадка под палец + бортики, гнездо под штырёк снизу (на клей)
    c = BB(xc - BORT_X1, xc + BORT_X1, -BORT_Y, BORT_Y, Z_CB0, Z_CB1)
    for s in (-1, 1):
        c += BB(*sorted((xc + s * BORT_X0, xc + s * BORT_X1)), -BORT_Y, BORT_Y, Z_CB1 - 0.01, Z_BORT1)
    c -= BB(xc - POST_X - 0.1, xc + POST_X + 0.1, -POST_Y - 0.1, POST_Y + 0.1, Z_CB0 - 1, Z_POST1 + 0.05)
    if KANAL: c -= CZ(0.5, Z_CB0 - 1, Z_BORT1 + 1, xc + KN_HX, KN_Y0 + KN_W / 2)          # 03.12 (владелец): дырка Ø1.0 — провод кнопки в кабель-канал
    if TABL:
        c -= CZ(TABL_R, Z_POST1, Z_BORT1 + 1, xc)                                       # 03.12 (владелец): гнездо Ø10.2 под таблетку — дно = верх шейки
        c -= BB(xc + 4.0, xc + 12, TAB_Y - 1.6, TAB_Y + 1.6, Z_POST1, Z_BORT1 + 1)             # щель 3.2 под выступ таблетки 3 × 3 × 2 — к мотору, к кабель-каналу
    return Pos(0, 0, dz) * c


def kryshka(xc=0.0, dz=0.0):
    if not LID and not STOJKA: return _kryshka_bez_lid(xc, dz)
    return tolkatel(xc, dz) + nakladka(xc, dz) if KNOPKA else nakladka(xc, dz)


def kryshka_korob():                         # крышка короба: юбки снаружи стенок, рёбра на верх стенок, щель 5 мм; печать верхом на стол
    L = BB(-k.PX1, k.PX1, -YW - 0.9, YW + 0.9, Z_LID0, Z_LID1)
    for s in (-1, 1):
        L += BB(-k.PX1, k.PX1, *sorted((s * (YW + 0.1), s * (YW + 0.9))), k.CAPZ1 - 2.0, Z_LID0 + 0.01)              # юбка снаружи стенки
        L += BB(-k.PX1, k.PX1, *sorted((s * (k.CAPY0 + 0.2), s * (YW + 0.11))), k.CAPZ1, Z_LID0 + 0.01)              # ребро на верх стенки
        for sy in (-1, 1):                                                                                             # упоры по x — снаружи торцов, мимо носиков
            L += BB(*sorted((s * (k.PX1 + 0.1), s * (k.PX1 + 0.9))), *sorted((sy * (STR_Y + 0.2 if SHT else 3.0), sy * (YW + 0.9))), k.CAPZ1 - 1.0, Z_LID0 + 0.01)
    L += BB(-k.PX1 - 0.9, -k.PX1, -YW - 0.9, YW + 0.9, Z_LID0, Z_LID1) + BB(k.PX1, k.PX1 + 0.9, -YW - 0.9, YW + 0.9, Z_LID0, Z_LID1)
    L -= BB(-SLOT_X, SLOT_X, -SLOT_Y, SLOT_Y, Z_LID0 - 1, Z_LID1 + 1)
    if SHT:
        for s in (-1, 1): L -= CZ(0.85, Z_LID0 - 0.01, Z_LID0 + 0.6, s * SX_PIN, 0)                                     # гнёзда штырей шторки
    return L


def shtorka():                               # полоска под щелью + 2 стойки со штырями в крышку; печать плашмя
    s_ = BB(-SX_P1, SX_P1, -STR_Y, STR_Y, Z_S0, Z_S1)
    for s in (-1, 1):
        s_ += BB(*sorted((s * SX_P0, s * SX_P1)), -2.0, 2.0, Z_S1 - 0.01, Z_LID0) + CZ(0.8, Z_LID0 - 0.01, Z_LID0 + 0.55, s * SX_PIN, 0)
    return s_


def knopka(xc=0.0):
    if not KNOPKA: return BB(xc, xc + 0.001, 0, 0.001, 100, 100.001)
    return BB(xc - BTN_A / 2, xc + BTN_A / 2, -BTN_A / 2, BTN_A / 2, Z_BTN0, Z_BTN1 - 0.5) + CZ(1.25, Z_BTN1 - 0.5, Z_BTN1, xc)


def tabletka(xc=0.0):
    if TABL and not VIBRO: return CZ(R_COIN, Z_POST1, Z_POST1 + H_COIN, xc) + BB(xc + R_COIN - 0.2, xc + R_COIN + 3.0, TAB_Y - 1.5, TAB_Y + 1.5, Z_POST1, Z_POST1 + 2.0)
    if not VIBRO: return BB(xc, xc + 0.001, 0, 0.001, 100, 100.001)
    return CZ(R_COIN, Z_SEAT, Z_SEAT + H_COIN, xc)


def vinty(xc=0.0):
    if LID or not KNOPKA: return BB(xc, xc + 0.001, 0, 0.001, 100, 100.001)
    v = Part()
    for x, y in SCR:
        v += CZ(WASH_R, Z_FLOOR1, Z_FLOOR1 + WASH_H, xc + x, y) + CZ(HEAD_R, Z_FLOOR1 + WASH_H, Z_FLOOR1 + WASH_H + HEAD_H, xc + x, y)
        v += CZ(0.7, Z_FLOOR1 + WASH_H - 2.5, Z_FLOOR1 + WASH_H, xc + x, y)
    return v


def provod(xc=0.0):                          # провод: вниз от тележки до дна (петля-запас на ход — у дна)
    if not KNOPKA: return BB(xc, xc + 0.001, 0, 0.001, 100, 100.001)
    return CZ(0.3, k.T_B + 0.5, TZ0 + 0.5, xc + X_WIRE, Y_WIRE)


def tros(xc=0.0, r=0.2):                     # трос: от колодки — к верху барабана, вокруг, нижняя ветвь, вокруг ролика, к колодке
    def seg(p0, p1):
        v = Vector(*p1) - Vector(*p0); L = v.length
        return Pos(*p0) * Solid.make_cylinder(r, L, Plane(origin=(0, 0, 0), z_dir=v.normalized()))
    def tangent(px, pz, cx, side):           # точка касания с окружности барабана от точки (px, pz), верхняя сторона
        dx, dz = px - cx, pz - Z_M; d = math.hypot(dx, dz); a = math.atan2(dz, dx); b = math.acos(R_DR / d)
        t = a - side * b
        return (cx + R_DR * math.cos(t), 0, Z_M + R_DR * math.sin(t)), t
    pa = (xc - X_ANC, 0, Z_CORD); pb = (xc + X_ANC, 0, Z_CORD)            # крестом (ушки; по y — в своих отсеках)
    t1, a1 = tangent(pa[0], pa[2], X_R, -1) if pa[0] < X_R + R_DR else tangent(pa[0], pa[2], X_R, -1)
    t2, a2 = tangent(pb[0], pb[2], -X_R, 1)
    c = seg(pa, t1) + seg(pb, t2) + seg((X_R, 0, Z_M - R_DR), (-X_R, 0, Z_M - R_DR))
    for cx, a_from, a_to in ((X_R, -math.pi / 2, a1), (-X_R, a2, 3 * math.pi / 2)):
        n = 24
        for i in range(n):
            u0 = a_from + (a_to - a_from) * i / n; u1 = a_from + (a_to - a_from) * (i + 1) / n
            c += seg((cx + R_DR * math.cos(u0), 0, Z_M + R_DR * math.sin(u0)), (cx + R_DR * math.cos(u1), 0, Z_M + R_DR * math.sin(u1)))
    return c


def privod():
    zg = k.Y_PL1 - k.Y_ROT
    d = {"переходник": k.na_os(nd.perehodnik()), "платформа": k.na_os(nd.platforma(k.SQ_L, k.SH_L, k.SH, 5.5))}
    if SHTYK_BAR:                            # 04.12: барабан заодно с платформой — фиксатора и винта нет
        d["платформа"] = k.na_os(platforma_bar()); d["винты нити"] = k.na_os(vinty_niti())
        d["винты"] = k.na_os(Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3])
        return d
    z_e = zg + 2 * T_FLD + CORE_W
    d["фиксатор"] = k.na_os(nd.fiksator(z_e)); d["винт фиксатора"] = k.na_os(nd.vint_pot(z_e))
    d["винты"] = k.na_os(Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3])
    d["барабан"] = baraban(X_R)
    return d


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = privod()
    stat = {"дно": k.osnova(), "салазки": k.salazki(), "мотор": k.motor(), "ролик": rolik(), **({"столбик": stolbik(), "столбик передний": stolbik_pered(), "винты столбика": vinty_st()} if ROLIK_POLY else {}), "короб": k.napravl(), **({"крышка короба": kryshka_korob()} if LID else {}), **({"шторка": shtorka()} if SHT else {}), **({"планка": rejka()} if REJKA else {}), **({"уголки": ugolki(), "винты уголков": vinty_ug()} if UGOL else {}), **pv}
    ok = [{"дно", "мотор"}, {"салазки", "мотор"}, {"дно", "ролик"}, {"мотор", "винты"}, {"переходник", "винты"}, {"платформа", "винты"},
          {"фиксатор", "винт фиксатора"}, {"платформа", "винт фиксатора"}, {"платформа", "винты нити"}, {"дно", "винты уголков"}, {"уголки", "винты уголков"}, {"дно", "винты столбика"}, {"столбик", "винты столбика"}, {"столбик передний", "винты столбика"}]
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    for xc in (-21.0, -15, 0, 15, 21.0):
        mov = {"тележка": telezhka(xc), "крышка": kryshka(xc), "крышка нажата": kryshka(xc, -BTN_TRAVEL if KNOPKA else 0.0), "таблетка": tabletka(xc), "винты М1.4": vinty(xc)}
        for a_, b_, lim in (("тележка", "крышка", 0.01), ("тележка", "крышка нажата", 0.01), ("крышка", "винты М1.4", 0.01), ("таблетка", "винты М1.4", 0.01)):
            v = iv(mov[a_], mov[b_])
            if v > lim: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, a_, b_, v))
        v = iv(knopka(xc), mov["тележка"]) if KNOPKA else 0
        if v > 0.01: bad += 1; print("  x=%+.0f кнопка × тележка %.3f" % (xc, v))
        v = iv(kryshka(xc), knopka(xc)); vp = iv(kryshka(xc, -BTN_TRAVEL), knopka(xc))
        if KNOPKA and (v > 0.01 or vp < 0.05): bad += 1; print("  x=%+.0f крышка не жмёт кнопку как надо (покой %.3f, нажата %.3f)" % (xc, v, vp))
        for n, q in stat.items():
            for m, p in mov.items():
                v = iv(p, q)
                if v > 0.01: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, m, n, v))
        pr = provod(xc)
        for n, q in stat.items():
            if n == "дно": continue
            v = iv(pr, q)
            if v > 0.002: bad += 1; print("  x=%+.0f провод × %s %.3f" % (xc, n, v))
        tr = tros(xc)
        for n in ("дно", "короб", "мотор", "салазки", "переходник", "платформа", "фиксатор"):
            if n not in stat or (SHTYK_BAR and n == "платформа"): continue   # трос нарисован по y = 0 — на барабане платформы он схематичен
            v = iv(tr, stat[n])
            if v > 0.005: bad += 1; print("  x=%+.0f трос × %s %.3f" % (xc, n, v))
    if iv(telezhka(21.3), k.napravl()) < 0.01: bad += 1; print("  упоры не держат ход")
    turns = 42.0 / (2 * math.pi * R_DR)
    print("КЛЁПКА v8 (трос): %s | ход до упоров ±%.1f, оси ±%.1f, юбки до ±%.2f (гриф 52), низ тележки %.2f, верх %s %.2f; "
          "ход 42 мм = %.2f оборота барабана Ø%.0f" % ("ЧИСТО" if not bad else "%d проблем" % bad, k.PX0 - TX, X_R, X_R + R_FLD, TZ0, "таблетки" if VIBRO else "бортиков", Z_SEAT + H_COIN if VIBRO else Z_BORT1, turns, 2 * R_DR))
    for n, p in (("osnova", stat["дно"]), ("salazki", stat["салазки"]), ("motor", stat["мотор"]), ("korob", stat["короб"]), ("korob_kryshka", kryshka_korob() if LID else None), ("shtorka", shtorka() if SHT else None), ("rejka", rejka() if REJKA else None), ("ugolki", ugolki() if UGOL else None), ("vinty_ug", vinty_ug() if UGOL else None), ("rolik", stat["ролик"]),  ("stolbik", stat.get("столбик")), ("stolbik_p", stat.get("столбик передний")), ("vinty_st", stat.get("винты столбика")),
                 ("baraban", pv.get("барабан")), ("perehodnik", pv["переходник"]), ("platforma", pv["платформа"]), ("vinty_m2", pv["винты"]), ("vinty_niti", pv.get("винты нити")),
                 ("fiksator", pv["фиксатор"] + pv["винт фиксатора"] if "фиксатор" in pv else None), ("tel", telezhka(0)), ("kryshka", kryshka(0)), ("knopka", knopka(0)),
                 ("tabletka", tabletka(0)), ("vinty", vinty(0)), ("tros_0", tros(0)), ("provod", provod(0)), ("tros_p21", tros(21)), ("tros_m21", tros(-21))):
        if (n == "tabletka" and not (VIBRO or TABL)) or (n == "vinty" and (LID or not KNOPKA)) or (n in ("knopka", "provod") and not KNOPKA) or p is None:
            if os.path.exists(os.path.join(A, n + ".stl")): os.remove(os.path.join(A, n + ".stl"))
            continue
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
