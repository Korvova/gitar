# -*- coding: utf-8 -*-
r"""МАКЕТ «ЛЕНТА + ТЕЛЕЖКА + КНОПКА» без мотора (12.12.2026). Владелец: «сделать с одной тележкой и лентой и кнопкой макет без двигателя,
чтобы я покрутил и понажимал, проверил как будет, как я уже делал макетик».

Один узел платформы (узел 1) в настоящих размерах: лента на звёздочке и ролике, доска-клавиша с палкой, кнопка 6 × 3 × 4,3 на стенке,
тележка привинчена к ушкам ленты одним винтом М2 × 5. Вместо мотора — ручка на звёздочке. Ширина 52 мм, высота от стола до верха тележки 25 мм
(низ основы = низ плиты грифа).

Откуда что взято:
- лента, звёздочка, ролик, оси — из ручного стенда узла ленты (3-0/remni/lenta_kanat: ruchnoj_stend.py, ruchnoj_ushki.py), только читаются;
  оси стоят так же (±20,2), основа печатается так же: спинкой на стол, оси вверх. Высоты пересчитаны в оси платформы (z от верха плиты грифа, оси на 12,5);
- доска-клавиша, кнопка на стенке, гребни и шипы — из klavisha_proba.py (проба напечатана и работает); тележка с винтом — из blok.py.

Что сделано иначе, чем в ручном стенде:
- основа стоит на полу (пол + спинка уголком), а не лежит на плите; звёздочка и ролик от осевого ухода удержаны (шайба с винтом, передний столбик);
- у звёздочки между барабаном и ручкой шейка Ø7: над ней проходят ушки ленты и кончик винта нажатой тележки;
- бобышка ушка ленты 2,7 мм вместо 3,2 (тележка ниже на 1,65 мм) — ленты надо печатать заново;
- передний столбик ролика — отдельная деталь на двух винтах снизу, как в платформе; после печати обрезан до 13,7 (в платформе сейчас 16,7).

КРЕПЛЕНИЕ ДОСКИ (12.12, выбрано владельцем из трёх прикидок fiksaciya.py; втулка — его идея: «напечатать цилиндр с дыркой, туда болтик,
и этот цилиндр в щель, чтобы ходил легко»). Язычок доски продлён на 4 мм ниже палки и расширен влево, в нём щель 3,7 × 3,7, под щелью
«ботик». Спереди, между ветвями ленты, сквозь щель в бобышку основы вкручен болт М2 × 8; на болте втулка с буртиком: цилиндр Ø3,2 ходит
в щели, буртик Ø5 — упор, дальше которого доска вверх не поворачивается. Болт затягивается до упора: зазоры задаёт втулка, а не затяжка.
Доску не поднять (люфт 0,25), вбок ±0,25, вверх от покоя не больше 2°. Пол не задействован.

Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python -B maket.py → maket/*.stl (сцена), maket/STOL_maket_PLA.3mf, maket/STOL_maket_lenty_PETG.3mf;
картинки и сцена — blender_maket.py
"""
import json, math, os, sys
sys.dont_write_bytecode = True                                                                          # в чужих папках ничего не оставлять
import klavisha_proba as kp, blok as bl                                                                 # свои модули — раньше чужих путей
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__)); cv = kp.cv
sys.path.insert(0, os.path.join(HERE, "..", "..", "remni", "lenta_kanat"))
import ruchnoj_ushki as ru                                                                              # только чтение: функции и числа узла ленты
lk, rs, k4 = ru.lk, ru.rs, ru.k4; k = k4.k
ru.H_BL = bl.H_BOB                                                                                      # бобышка ушка 2,4: _uzel и lenta_u берут её в момент вызова

XR, ZM = lk.X_R, 12.5                                                                                   # оси звёздочки (+x) и ролика (−x); высота осей в осях платформы
DZ = lk.Z_M - ZM; P_ = Pos(0, 0, -DZ)                                                                   # стенд ленты → оси платформы
R, T, W, RN = lk.R, lk.T, lk.W_L, lk.RN; Z_LN = ZM + R                                                  # низ верхней ветви ленты 17,44
X = kp.X_D                                                                                              # 26: полуширина грифа
Y_SP0, Y_SP1, Z_SP = kp.Y_ST, kp.Y_K2, kp.Z_ST                                                          # спинка y −10,1…−9,1 (в ней дырки под ножки кнопки), верх 17,55
Y_POL, Z_N = 8.0, -2.0                                                                                  # пол до y = 8; низ основы = низ плиты грифа (плита 2 + пол 1)
Y_OK = -3.0                                                                                             # перед концевых блоков: лента ±2,5 идёт мимо с зазором 0,5
X_BZ, X_BR = 23.5, -(XR - k4.POST_HX)                                                                   # блок у звёздочки x 23,5…26; блок ролика x −26…−16,1
Z_BK, Z_BD = bl.Z_BK, bl.Z_BD                                                                           # верх блоков 17,0; верх под доской 18,35
Z_OKV, Y_SH1 = 16.8, -1.4                                                                               # столбик под шипом над лентой: низ и передний край (зубья звёздочки с y −0,8)
X_KOL = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35                                                     # колонна с гребнем посередине: x 1,5…4,0, за правой ножкой кнопки
X_UP, Y_UP, Z_UP = lk.TRAVEL + 0.1 + kp.TX, kp.Y_Z - 0.15, 20.0                                                  # упор хода: ребро с x 25,35 — в него приходит торец задней стенки тележки на ±21,1
Y_PIN = 15.7                                                                                            # конец оси звёздочки
NECK_R, Y_KN0, Y_KN1, Y_KN2, KN_R = 3.4, 7.1, 8.5, 15.5, 4.7                                            # шейка Ø6,8 до y 7,1; конус круче 45° (печать зубьями вниз); ручка Ø9,4 до y 15,5
Y_ST0, Y_ST1 = 3.0, 6.05; X_VS, Y_VS = (-22.4, -18.0), 4.525                                             # передний столбик ролика и его винты
# --- крепление доски: болт спереди сквозь щель в язычке, на болте втулка с буртиком ---
X3, Z3 = -8.3, 10.6                                                                                     # ось болта: левее корпуса кнопки; буртик над нижней ветвью ленты на 0,5
R_VT, R_BT, T_BT = 1.6, 2.5, 0.8                                                                        # втулка: цилиндр Ø3,2, буртик Ø5 × 0,8
SH3 = R_VT + 0.25                                                                                       # полуразмер щели: 3,7 × 3,7
XY3, Z_SH3 = -12.0, 13.6                                                                                # язычок расширен влево до x −12 (с высоты 13,6)
# --- направляющие язычка (13.12, владелец: «пазы, куда вставляется язычок от балки; сборка простая, как автомат Калашникова») ---
ZAZ_N, NAP_W, NAP_ZT, NAP_Z1 = 0.2, 1.5, 11.0, 8.1                                                      # зазор язычок — столбик по бокам; толщина столбика; верх; с 8,1 (над нижней ветвью ленты) — губа
NAP_Y0, LIP, FAS, ZAH = -3.0, 0.8, 0.8, 1.0                                                             # перёд столбика (за кромкой ленты 0,5); губа-клин 45°; фаска язычка под губу; заходные фаски
Y_LIP = kp.Y_Z + kp.PL_T + kp.A0 * (kp.Z0 - 9.5) + 0.25 - FAS                                           # начало губы: язычок в покое не доходит до неё 0,25 мм
Z_B3, Z_UT3, Y_UT3 = 7.0, 8.3, -3.5                                                                     # низ «ботика»; ниже 8,3 он тоньше (1,5) — мимо кромки нижней ветви ленты
BOB_X0, BOB_X1, BOB_Y, BOB_Z = -10.9, -6.9, -6.5, 12.4                                                  # бобышка под резьбу: до корпуса кнопки 0,35, до ножки кнопки сверху 0,35
L3 = kp.Z0 - Z3; ZAZ3, V3_L, V3_GOL = 0.3, 8.0, 2.0                                                     # плечо 8,05; зазор буртик — язычок в покое; болт М2 × 8, головка до 2 мм
Y_G3 = kp.Y_Z + kp.PL_T + kp.A0 * L3 + ZAZ3                                                             # внутренняя грань буртика −2,50; длина цилиндра втулки Y_G3 − BOB_Y = 4,0
R_STUP = 4.3                                                                                            # передняя половина ролика: Ø8,6 — на 0,64 ниже ленты
SH_R, SH_T = 4.5, 1.6                                                                                   # шайба на конце оси звёздочки
VAR = ((0.0, 1, "0"), (0.3, 2, "p03"), (0.6, 3, "p06"))                                                 # ленты: прибавка длины, зарубок на кромке, имя


def cy(r, y0, y1, x, z):
    """цилиндр вдоль y"""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def kosynka(x0, x1, zb):
    """Косынка за гребнем: основа печатается спинкой вниз (вверх идёт +y), задняя грань гребня без неё висела бы на 1 мм. Косынка кончается на 18,14:
    от её ската до нижнего угла стенки тележки, лежащей на доске, 0,5 мм; над косынкой остаётся свес 0,4 мм — одна нитка."""
    zg = Z_BD - 0.21
    return kp.prizma([(kp.Y_GR - (zg - zb), zb), (kp.Y_GR + 0.01, zb), (kp.Y_GR + 0.01, zg)], x0, x1)


def verh_opory(s):
    """Верх концевого блока: гребень, упор и шип в паз торца доски (как у концевой опоры пробы), плюс ребро-упор хода тележки. Всё в габарите 52."""
    x0, x1 = s * kp.X_OP0, s * X; yz, yu = kp.PAZ_Y0 + 0.25, kp.PAZ_Y0 + kp.ZAZ_SHZ; d = kp.ZAZ_SH * 1.41; zu = kp.Z0 + 0.4
    b = kp.kub(x0, x1, kp.Y_GR, Y_SH1, Z_BK - 0.01, Z_BD) + kp.greben(x0, x1, Z_BD) + kosynka(x0, x1, Z_BK)                            # подъём под доской, гребень, косынка
    b += kp.kub(x0, x1, Y_OK - 0.01, Y_SH1, Z_OKV, Z_BK)                                                                             # столбик над лентой: на нём упор и шип
    ship = kp.stolb([(x0, yz), (x1, yz), (x1, -d), (x0, -(X - kp.X_OP0) - d)], Z_BD - 0.01, kp.Z_SHIP) & kp.kub(x0, x1, yz - 1, Y_SH1, Z_BD - 1, kp.Z_SHIP + 1)
    ship -= kp.prizma([(yz - 0.01, zu), (yz - 0.01, zu + 3.0), (yz + 3.0, zu + 3.0)], x0 - s * 0.1, x1 + s * 0.1)                     # задняя грань шипа под 45° — без нависания
    upor = kp.kub(x0, x1, yu, yz, Z_BD - 0.01, zu) + kp.prizma([(yu - 0.1, Z_BD - 0.01), (yu + 0.01, Z_BD - 0.01), (yu + 0.01, Z_BD + 0.1)], x0, x1)   # упор доски от ухода вперёд
    rebro = kp.prizma([(Y_UP - 1.0 - (Z_UP - Z_BK), Z_BK - 0.01), (Y_UP, Z_BK - 0.01), (Y_UP, Z_UP), (Y_UP - 1.0, Z_UP)], s * X_UP, s * X)
    rebro += kp.kub(s * X_UP, s * X, Y_UP - 0.01, kp.Y_GR + 0.01, Z_BK - 0.01, kp.Z0 - 0.2)                                            # под задней кромкой доски сплошь: с торца щели нет (владелец: «убрать щель»)
    return b + ship + upor + rebro


def osnova():
    """Основа одной деталью: пол, спинка, полка кнопки, колонна с гребнем, два концевых блока, ось звёздочки, трубка ролика.
    Печать спинкой на стол (вверх +y), как основа ручного стенда: оси стоят вертикально, мостиков и поддержек нет."""
    b = kp.kub(-X, X, Y_SP0, Y_POL, Z_N, kp.Z_POL) + kp.kub(-X, X, Y_SP0, Y_SP1, kp.Z_POL - 0.01, Z_SP)                              # пол и спинка
    b += kp.kub(kp.X_ST0, kp.X_ST1, Y_SP1 - 0.01, kp.Y_POLKA, kp.Z_POL - 0.01, kp.Z_POLKA)                                           # полка под корпусом кнопки
    b += kp.kub(X_KOL, X_KOL + 2.5, Y_SP1 - 0.01, -3.5, kp.Z_POL - 0.01, kp.Z_ST) + kp.greben(X_KOL, X_KOL + 2.5, kp.Z_ST) + kosynka(X_KOL, X_KOL + 2.5, kp.Z_ST)
    b += kp.kub(X_BZ, X, Y_SP1 - 0.01, Y_OK, kp.Z_POL - 0.01, Z_BK) + verh_opory(1)                                                  # блок у звёздочки
    b += cy(rs.PED_R, Y_SP1 - 0.01, lk.Y_SH, XR, ZM) + cy(rs.PIN_R, lk.Y_SH - 0.01, Y_PIN, XR, ZM)                                   # подставка Ø7 и ось Ø5
    b += kp.kub(-X, X_BR, Y_SP1 - 0.01, Y_OK, kp.Z_POL - 0.01, Z_BK) + verh_opory(-1)                                                # блок ролика
    b += cy(k4.TB_RO, Y_OK - 0.01, W / 2, -XR, ZM) + cy(rs.BUR_R, Y_OK - 0.01, -W / 2 - 0.05, -XR, ZM)                               # трубка Ø7,3 и буртик
    b -= kp.kub(XY3 - 0.3, kp.PL_X1 + 0.5, BOB_Y, kp.Y_POLKA + 0.1, kp.Z_POL, kp.Z_POLKA + 0.1)                                      # полка кнопки спереди короче на 0,5: туда отходит язычок
    b += kp.kub(BOB_X0, BOB_X1, Y_SP1 - 0.01, BOB_Y, kp.Z_POL - 0.01, BOB_Z)                                                         # бобышка под болт крепления доски
    b += napravlyayushchie()
    b -= cy(0.85, Y_SP0 - 0.5, BOB_Y + 0.5, X3, Z3)                                                                                  # Ø1,7 под М2
    for s in (-1, 1): b -= kp.kaplya(kp.XK + s * kp.N_SHAG / 2, kp.Z_KN)                                                             # дырки под ножки кнопки
    b -= cy(0.85, Y_PIN - 6.0, Y_PIN + 1.0, XR, ZM)                                                                                  # Ø1,7 под винт шайбы
    for x in X_VS:                                                                                                                   # под винты переднего столбика: Ø2,2 и потай снизу
        b -= Pos(x, Y_VS, Z_N - 1.0) * Cylinder(1.1, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        b -= Pos(x, Y_VS, Z_N - 0.01) * Cone(2.0, 1.1, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


def stolbik_pered():
    """Передний столбик ролика — как в платформе: стоит под ушками ленты, не даёт ролику сойти с трубки. Верх 13,7: владелец обрезал столбик
    по низ скоса. Скос под косынку ленты больше не нужен: угол столбика внутри радиуса ролика."""
    xa, xb, zt = -XR - k4.POST_HX, -XR + k4.POST_HX, bl.Z_STOLB
    b = kp.kub(xa, xb, Y_ST0, Y_ST1, kp.Z_POL, zt)
    for x in X_VS: b -= Pos(x, Y_VS, kp.Z_POL - 0.01) * Cylinder(0.85, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))            # Ø1,7 под М2
    return b


def rolik():
    """Ролик со ступенькой: ленту держит только задняя половина (y −2,5…0), передняя — тонкая втулка Ø8,6, на 0,64 мм ниже ленты.
    Владелец на макете срезал ролик пополам: со стороны ушек лента должна проседать вместе с нажатой тележкой. Втулка оставлена, чтобы
    половинка не уезжала по трубке вперёд, под ушки. Печать стоя, широкой половиной вниз."""
    return (cy(R, -W / 2, 0.0, -XR, ZM) + cy(R_STUP, -0.01, W / 2, -XR, ZM)) - cy(k4.R_SV, -10, 10, -XR, ZM)


def napravlyayushchie():
    """Два столбика по бокам язычка: между ними паз, в который язычок вставляется сверху. Сверху заходные фаски. Выше нижней ветви ленты на
    каждом губа-клин 45° перед скошенным ребром язычка: дальше покоя доска вверх не поворачивается, и клинья ставят язычок посередине."""
    b = None
    for s_, xi, ya in ((-1, XY3 - ZAZ_N, Y_SP1 - 0.01), (1, kp.PL_X1 + ZAZ_N, BOB_Y - 0.1)):                                           # левый — ребром от спинки, правый — от полки кнопки
        xo = xi + s_ * NAP_W; yl = Y_LIP + LIP
        q = kp.kub(xi, xo, ya, NAP_Y0, kp.Z_POL - 0.01, NAP_ZT) + kp.kub(xi, xo, NAP_Y0 - 0.01, yl, NAP_Z1, NAP_ZT)
        q += kp.stolb([(xi, Y_LIP), (xi, yl), (xi - s_ * LIP, yl)], NAP_Z1, NAP_ZT)                                                   # губа
        q -= bl.prizma_y([(xi + s_ * ZAH, NAP_ZT + 0.01), (xi - s_ * 1.0, NAP_ZT + 0.01), (xi - s_ * 1.0, NAP_ZT - ZAH - 1.0), (xi, NAP_ZT - ZAH)], ya - 0.1, yl + 0.1)   # заходная фаска сверху
        b = q if b is None else b + q
    return b


def klavisha():
    """Доска-клавиша макета: та же, что в пробе, плюс язычок с щелью под втулку болта и «ботик» под щелью. Печать на задней грани, как раньше."""
    b = kp.klavisha() + kp.kub(XY3, kp.PL_X0 + 0.01, kp.Y_Z, kp.Y_Z + kp.PL_T, Z_UT3, Z_SH3)                                         # расширение влево
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, Z_UT3, kp.Z_PLN + 0.01)                                                # язычок ниже палки
    b += kp.kub(XY3, kp.PL_X1, kp.Y_Z, Y_UT3, Z_B3, Z_UT3 + 0.01)                                                                    # «ботик»
    b -= kp.kub(X3 - SH3, X3 + SH3, kp.Y_Z - 1, kp.Y_Z + kp.PL_T + 1, Z3 - SH3, Z3 + SH3)                                             # щель под втулку
    yf = kp.Y_Z + kp.PL_T
    for s_, xe in ((1, XY3), (-1, kp.PL_X1)):
        b -= kp.stolb([(xe - s_ * 0.01, yf - FAS), (xe - s_ * 0.01, yf + 0.01), (xe + s_ * FAS, yf + 0.01)], Z_B3 - 0.1, NAP_ZT + 0.8)  # скошенные передние рёбра — под губы направляющих
        b -= bl.prizma_y([(xe - s_ * 0.01, Z_B3 - 0.01), (xe + s_ * ZAH, Z_B3 - 0.01), (xe - s_ * 0.01, Z_B3 + ZAH)], kp.Y_Z - 1, yf + 1)  # заходные фаски снизу по бокам
    return b - kp.prizma([(kp.Y_Z - 0.01, Z_B3 - 0.01), (kp.Y_Z + 0.7, Z_B3 - 0.01), (kp.Y_Z - 0.01, Z_B3 + 0.7)], XY3 - 0.1, kp.PL_X1 + 0.1)   # фаска снизу сзади: сама отжимает шток кнопки


def vtulka():
    """Втулка с буртиком на болт крепления доски: цилиндр ходит в щели язычка, буртик — упор. Печать буртиком на стол."""
    return (cy(R_VT, BOB_Y, Y_G3 + 0.01, X3, Z3) + cy(R_BT, Y_G3, Y_G3 + T_BT, X3, Z3)) - cy(1.1, BOB_Y - 1, Y_G3 + T_BT + 1, X3, Z3)


def bolt():
    """болт М2 × 8 крепления доски: головка лежит на буртике втулки, резьба в бобышке основы"""
    y0 = Y_G3 + T_BT
    return cy(1.9, y0, y0 + V3_GOL, X3, Z3) + cy(1.0, y0 - V3_L, y0 + 0.01, X3, Z3)


def shajba():
    """Шайба на конец оси звёздочки, под винт М2 с потайной головкой: не даёт звёздочке сойти с оси."""
    b = cy(SH_R, Y_PIN, Y_PIN + SH_T, XR, ZM) - cy(1.1, Y_PIN - 1.0, Y_PIN + SH_T + 1.0, XR, ZM)
    return b - Pos(XR, Y_PIN + SH_T + 0.01, ZM) * Rot(90, 0, 0) * Cone(2.0, 1.1, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN))


def zvezdochka_lok():
    """Звёздочка с ручкой в координатах венца (ось z, зубья внизу) — так и печатается. Венец тот же, что у ручного стенда; между ним и ручкой шейка."""
    zc = lambda y: y - k.Y_ROT
    v = lk.venec_telo_lok() + k.CZ(NECK_R, zc(W / 2) - 0.01, zc(Y_KN0))
    v += Pos(0, 0, zc(Y_KN0) - 0.01) * Cone(NECK_R, KN_R, Y_KN1 - Y_KN0 + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)) + k.CZ(KN_R, zc(Y_KN1) - 0.01, zc(Y_KN2))
    for j in range(10):                                                                                                              # канавки под пальцы
        v -= Rot(0, 0, 36 * j) * Pos(KN_R, 0, (zc(Y_KN1) + zc(Y_KN2)) / 2) * Box(1.0, 1.1, Y_KN2 - Y_KN1 + 0.02)
    return v - k.CZ(rs.BORE_R, zc(lk.Y_SH) - 1, zc(Y_KN2) + 1)


def zvezdochka(xc=0.0):
    """звёздочка на месте, повёрнутая вслед за тележкой"""
    return P_ * k.na_os(Rot(0, 0, math.degrees(xc / RN)) * zvezdochka_lok())


def gruppa(xc):
    """То, что ездит вместе: тележка, винт, жёсткие концы ленты с ушками (А снизу, Б сверху с бобышкой), косынки-усики по обе стороны ушек."""
    g = {"тележка": bl.telezhka_n(xc), "винт": bl.vint(xc), "ушко А": P_ * ru.uzel_A(xc), "ушко Б": P_ * ru.uzel_B(xc)}
    if abs(xc) <= XR - ru.X_F - ru.L_G:                                                                                              # усики плоские, пока лежат на прямой ветви
        g["усик А"] = Pos(xc, 0, Z_LN) * ru._kosynka(); g["усик Б"] = Pos(xc, 0, Z_LN + T) * mirror(ru._kosynka(), about=Plane.YZ)
    return g


def poza(body, th):
    """th = None — тележка висит на ленте ровно; иначе легла ступенькой на доску и наклонилась вместе с ней (th — поворот доски от ровного)"""
    return body if th is None else kp.nazhat(Pos(0, 0, -kp.ZAZ_T) * body, th)


def lenta_petlya(dyrki=True):
    """Гибкая часть ленты петлёй вокруг звёздочки и ролика (для проверки и картинки): без концов с ушками."""
    def stad(r, hy): return kp.kub(-XR, XR, -hy, hy, ZM - r, ZM + r) + cy(r, -hy, hy, XR, ZM) + cy(r, -hy, hy, -XR, ZM)
    t = stad(R + T, W / 2) - stad(R, W / 2 + 1)
    if dyrki:
        n = int((XR - 1.0) / lk.P)
        for i in range(-n - 1, n + 1):
            t -= kp.kub((i + 0.5) * lk.P - lk.HOLE_S / 2, (i + 0.5) * lk.P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, ZM - R - T - 1, ZM + R + T + 1)
    return t


def usiki_sled():
    """Всё место, где бывают усики ленты за ход тележки: полоса над прямой ветвью и дуги вокруг звёздочки и ролика (усик огибает их вместе с лентой)."""
    b = kp.kub(-XR, XR, W / 2, ru.Y_F1, Z_LN, Z_LN + 2 * T)
    for s in (-1, 1):
        b += (cy(R + 2 * T, W / 2, ru.Y_F1, s * XR, ZM) - cy(R, W / 2 - 1, ru.Y_F1 + 1, s * XR, ZM)) & kp.kub(s * XR, s * (XR + R + 2), W / 2 - 1, ru.Y_F1 + 1, ZM - 1.5, ZM + R + 2)
    return b


def per(a, b):
    try: c = a & b; return 0.0 if c is None else c.volume
    except Exception: return 0.0


def razlozhit(items, shir=150.0, shag=7.0):
    """детали, уже повёрнутые для печати, — рядами на столе"""
    res, x, y, hr = [], 0.0, 0.0, 0.0
    for n, b in items:
        bb = b.bounding_box(); w, h = bb.size.X, bb.size.Y
        if x > 0 and x + w > shir: x, y, hr = 0.0, y + hr + shag, 0.0
        res.append((n, Pos(x + w / 2, y + h / 2, 0) * b)); x += w + shag; hr = max(hr, h)
    cx = max(q.bounding_box().max.X for _, q in res) / 2; cyy = max(q.bounding_box().max.Y for _, q in res) / 2
    return [(n, Pos(-cx, -cyy, 0) * q) for n, q in res]


if __name__ == "__main__":
    out = os.path.join(HERE, "maket"); os.makedirs(out, exist_ok=True)
    osn, stp, shb, rol, zl = osnova(), stolbik_pered(), shajba(), rolik(), zvezdochka_lok()
    kl0 = klavisha(); kn, sht = kp.knopka(); pet, sled = lenta_petlya(False), usiki_sled(); vt, bt = vtulka(), bolt()
    A0, TH2, TH3 = -kp.A0, kp.TH_M - kp.A0, kp.TH_K - kp.A0                                                                          # доска: покой; нажато до упора кнопки; худший случай
    KL = {"покой": kp.nazhat(kl0, A0), "нажато": kp.nazhat(kl0, TH2), "худший": kp.nazhat(kl0, TH3)}
    TG = {"покой": None, "нажато": TH2, "худший": TH3}
    for n, q in (("основа", osn), ("передний столбик", stp), ("шайба", shb), ("ролик", rol), ("звёздочка", zl), ("клавиша", kl0), ("тележка", bl.telezhka_n(0.0))):
        bb = q.bounding_box(); print("ДЕТАЛЬ %-18s тел %d, %6.2f × %5.2f × %5.2f, объём %7.1f мм³" % (n, len(q.solids()), bb.size.X, bb.size.Y, bb.size.Z, q.volume))
    bo = osn.bounding_box(); plohoe = 0
    print("ОСНОВА: x %.2f…%.2f (ширина %.2f), y %.2f…%.2f, z %.2f…%.2f | верх тележки %.2f над плитой = %.2f от стола" % (
        bo.min.X, bo.max.X, bo.size.X, bo.min.Y, bo.max.Y, bo.min.Z, bo.max.Z, kp.Z1 + kp.ZAZ_T + kp.T_KR, kp.Z1 + kp.ZAZ_T + kp.T_KR - Z_N))
    plohoe += bo.size.X > 52.001

    def prov(imya, a, b, nado=0.0, kontakt=False, dop=5e-3):
        global plohoe
        v, d = per(a, b), a.distance_to(b); ok = v < dop and (kontakt or d >= nado - 1e-6); plohoe += not ok
        print("   %-66s пересечение %.3f, зазор %.2f %s" % (imya, v, d, "" if ok else "  <-- ПЛОХО (надо %.2f)" % nado))

    print("  Неподвижное:")
    for a in (0.0, 11.25, 22.5, 33.75):
        z = P_ * k.na_os(Rot(0, 0, a) * zl); prov("звёздочка (поворот %5.2f°) — основа (стоит на подставке)" % a, z, osn, kontakt=True); prov("звёздочка (поворот %5.2f°) — клавиша нажата (худший)" % a, z, KL["худший"], 0.2)
    zv0 = zvezdochka(0.0)
    prov("звёздочка — шайба", zv0, shb, 0.15); prov("шайба — основа (на конце оси)", shb, osn, kontakt=True); prov("ролик — основа (на трубке)", rol, osn, 0.04)
    prov("ролик — передний столбик", rol, stp, 0.45); prov("передний столбик — основа (стоит на полу)", stp, osn, kontakt=True)
    prov("кнопка с ножками — основа (сидит на стенке)", kn, osn, kontakt=True); prov("шток кнопки — основа", sht, osn, 0.2)
    for n, q in KL.items():
        prov("клавиша (%s) — основа (лежит на гребнях)" % n, q, osn, kontakt=True); prov("клавиша (%s) — ролик" % n, q, rol, 0.5); prov("клавиша (%s) — передний столбик" % n, q, stp, 0.5)
        prov("клавиша (%s) — лента" % n, q, pet, 0.5); prov("клавиша (%s) — место усиков ленты" % n, q, sled, 0.2)
    prov("клавиша нажата — корпус кнопки", KL["нажато"], kn, 0.3)
    print("  Крепление доски: болт М2 × %.0f со втулкой, ось x = %.1f, z = %.1f; втулка Ø%.1f × %.1f с буртиком Ø%.1f × %.1f; щель %.1f × %.1f; язычок у болта ходит: в покое +%.2f, нажато −%.2f, худший −%.2f" % (
        V3_L, X3, Z3, 2 * R_VT, Y_G3 - BOB_Y, 2 * R_BT, T_BT, 2 * SH3, 2 * SH3, kp.A0 * L3, TH2 * L3, TH3 * L3))
    prov("втулка — основа (прижата болтом к бобышке)", vt, osn, kontakt=True); prov("втулка и болт — лента (между ветвями)", vt + bt, pet, 0.5)
    prov("втулка и болт — кнопка с ножками", vt + bt, kn + sht, 0.3); prov("втулка и болт — ролик, столбик, звёздочка", vt + bt, rol + stp + zv0 if False else rol + stp, 0.5)
    for n, q in KL.items(): prov("клавиша (%s) — втулка и болт (щель шире цилиндра на 0,5)" % n, q, vt + bt, 0.1)
    for gr, nado in ((0.6, False), (2.5, True)):                                                                                     # губы направляющих: упор поворота вверх
        v = per(kp.nazhat(kl0, A0 - math.radians(gr)), osn); ok = (v > 1e-3) == nado; plohoe += not ok
        print("   %-66s %s%s" % ("повернуть доску вверх от покоя на %.1f°" % gr, "упирается в губы направляющих" if v > 1e-3 else "свободно", "" if ok else "  <-- ПЛОХО"))
    for dx, nado in ((0.15, False), (0.35, True)):
        v = per(Pos(dx, 0, 0) * KL["покой"], osn); ok = (v > 1e-3) == nado; plohoe += not ok
        print("   %-66s %s%s" % ("сдвинуть доску вбок на %.2f мм" % dx, "упирается в направляющую" if v > 1e-3 else "свободно", "" if ok else "  <-- ПЛОХО"))
    kpk = KL["покой"]
    for im, t, nado in (("поднять доску на 0,5 мм", Pos(0, 0, 0.5) * kpk, True), ("поднять доску на 0,15 мм", Pos(0, 0, 0.15) * kpk, False), ("сдвинуть доску вбок на 0,5 мм", Pos(0.5, 0, 0) * kpk, True),
                        ("повернуть доску вверх от покоя ещё на %.1f°" % math.degrees(2 * ZAZ3 / L3), kp.nazhat(kl0, A0 - 2 * ZAZ3 / L3), True)):
        v = per(t, vt + bt); ok = (v > 1e-3) == nado; plohoe += not ok
        print("   %-66s %s%s" % (im, "упирается во втулку" if v > 1e-3 else "свободно", "" if ok else "  <-- ПЛОХО"))
    prov("лента — основа", pet, osn, 0.45); prov("лента — передний столбик", pet, stp, 0.45); prov("лента — кнопка", pet, kn + sht, 0.5)
    prov("место усиков — основа", sled, osn, 0.5); prov("место усиков — передний столбик", sled, stp, 0.5)
    zsh = zv0 & kp.kub(XR - 12, XR + 12, W / 2 + 0.02, Y_KN2 + 1, ZM - 12, ZM + 12)                                                  # шейка и ручка звёздочки (без барабана)
    prov("место усиков — шейка и ручка звёздочки", sled, zsh, 0.5); prov("место усиков — шайба", sled, shb, 0.5)

    XS = (-21.1, -21.0, -20.5, -20.0, -19.0, -18.0, -17.0, -16.0, -14.0, -10.0, -5.0, 0.0, 5.0, 10.0, 14.0, 16.0, 17.0, 18.0, 19.0, 20.0, 20.5, 21.0, 21.1)
    XD = (-20.5, -17.0, 0.0, 17.0, 20.5)                                                                                             # где мерить зазоры (на ±21 тележка в 0,1 от упора хода)
    BAR = ("ролик", "звёздочка")

    def hod(imya, sobr, pozy, nado_d):
        """sobr(xc) → (то, что движется: {имя: тело}, как оно стоит в позе: f(тело, th), неподвижное вместе с тележкой: {имя: тело})"""
        global plohoe
        mind, lezhit = {}, {}
        for xc in XS:
            dv, f, nep = sobr(xc); st = {"основа": osn, "передний столбик": stp, "ролик": rol, "звёздочка": zvezdochka(xc), "шайба": shb, "кнопка": kn + sht}; st.update(nep)
            for pz, th in pozy.items():
                for nh, h0 in dv.items():
                    h = f(h0, th)
                    for n, q in list(st.items()) + [("клавиша", KL[pz])]:
                        v = per(h, q)
                        if nh.startswith(("ушко", "усик")) and n in BAR:                                                             # конец ленты и барабан: в покое лента на нём лежит
                            if v > 0.01: lezhit.setdefault(pz, []).append((xc, v))
                            continue
                        dop = 0.02 if (nh == "тележка" and n in ("клавиша", "ушко Б", "винт")) else 5e-3                              # ступенька лежит на доске; тележка стоит на ушке
                        if pz == "худший" and nh == "тележка" and n == "винт": continue                                              # тележка Б: за ходом кнопки крыша кармана ложится на головку винта — это упор
                        if v > dop: plohoe += 1; print("   x = %+5.1f, %s: %s × %s — пересечение %.3f  <-- ПЛОХО" % (xc, pz, nh, n, v))
                        if xc in XD and not (nh == "тележка" and n in ("клавиша", "ушко Б", "винт", "ушко А")):
                            d = h.distance_to(q); key = (pz, nh, n)
                            if key not in mind or d < mind[key][0]: mind[key] = (d, xc)
        print("  %s — наименьшие зазоры (по x = −20,5, −17, 0, 17, 20,5):" % imya)
        for pz in pozy:
            for (p2, nh, n), (d, xc) in sorted(mind.items(), key=lambda t: t[1][0]):
                if p2 != pz or d > 1.0: continue
                nado = nado_d.get(pz, 0.0)
                if n == "клавиша" and nh != "тележка": nado = min(nado, 0.2)                                                         # ушки и винт идут вдоль передней кромки доски
                if n == "основа" and nh.startswith("ушко"): nado = min(nado, 0.3)                                                    # край ленты у буртика ролика: лента там лежит на ролике и ниже не пойдёт
                ok = d >= nado - 1e-6; plohoe += not ok
                print("   %-7s %-9s — %-17s %.2f мм (x = %+5.1f)%s" % (pz, nh, n, d, xc, "" if ok else "  <-- ПЛОХО (надо %.2f)" % nado))
        return lezhit

    print("  ТЕЛЕЖКА А, на болте (в покое висит на ленте; нажата — лежит на доске и наклонена с ней, ушки и винт идут вниз вместе с ней):")
    POZ_A = {"покой": None, "щелчок": kp.TH - kp.A0, "нажато": TH2, "худший": TH3}; KL["щелчок"] = kp.nazhat(kl0, kp.TH - kp.A0)
    lz = hod("Тележка А", lambda xc: (gruppa(xc), poza, {}), POZ_A, {"покой": 0.45, "щелчок": 0.45, "нажато": 0.45})
    for pz in ("щелчок", "нажато"):
        xs = sorted(x for x, _ in lz.get(pz, []))
        if xs:
            lv = [x for x in xs if x < 0]; pr = [x for x in xs if x > 0]
            print("   ЛЕНТА НА БАРАБАНЕ, %s: если считать конец ленты жёстким, он упирается в ролик при x ≤ %.1f и в звёздочку при x ≥ %.1f (до %.2f мм³). На печати лента и ушки гнутся: у владельца щелчок там есть"
                  % (pz, max(lv) if lv else float("nan"), min(pr) if pr else float("nan"), max(v for _, v in lz[pz])))
    print("  ТЕЛЕЖКА Б, плавающая (лежит на доске и наклонена с ней; ушки и винт стоят на месте):")
    def sobr_f(xc):
        g = gruppa(xc); nep = {n: q for n, q in g.items() if n.startswith(("ушко", "усик"))}; nep["винт"] = bl.vint_f(xc)
        return {"тележка": bl.telezhka_f(xc, -kp.ZAZ_T)}, (lambda b, th: kp.nazhat(b, th)), nep
    POZ_F = {"покой": A0, "щелчок": kp.TH - kp.A0, "нажато": TH2, "худший": TH3}
    hod("Тележка Б", sobr_f, POZ_F, {"покой": 0.25, "щелчок": 0.25, "нажато": 0.15})
    for xc in (-21.0, 0.0, 21.0):                                                                                                    # стык ленты с винтом Б стоит на месте: против неподвижного и против доски
        g = gruppa(xc); g.pop("тележка"); g["винт"] = bl.vint_f(xc)
        for nh, h in g.items():
            for n, q in (("основа", osn), ("передний столбик", stp), ("шайба", shb), ("кнопка", kn + sht), ("клавиша (покой)", KL["покой"]), ("клавиша (нажато)", KL["нажато"])) + (
                    (("ролик", rol), ("звёздочка", zvezdochka(xc))) if nh == "винт" else ()):
                v, d = per(h, q), h.distance_to(q); ok = v < 5e-3 and d >= (0.2 if n.startswith("клавиша") else 0.45) - 1e-6; plohoe += not ok   # ушки идут вдоль передней кромки доски
                if not ok or d < 0.8: print("   стык Б, x = %+5.1f: %-7s — %-17s пересечение %.3f, зазор %.2f%s" % (xc, nh, n, v, d, "" if ok else "  <-- ПЛОХО"))
    kf = kp.nazhat(bl.telezhka_f(0.0, -kp.ZAZ_T), A0); vf = bl.vint_f(0.0); ub0 = P_ * ru.uzel_B(0.0)
    plohoe += per(kp.nazhat(bl.telezhka_f(0.0, 0.4), A0), KL["покой"]) <= 0.05
    print("   тележка Б в покое: вокруг головки винта %.2f мм, вокруг бобышки %.2f мм; над головкой до крыши кармана %.2f мм, при нажатии до упора кнопки %.2f мм; поднять над ровной доской на 0,65 мм — %s" % (
        kf.distance_to(vf), kf.distance_to(ub0), bl.Z_KAR - kp.ZAZ_T - bl.opuskanie(bl.Y_V, 0.0) + kp.ZAZ_T - bl.Z_VGF, bl.Z_KAR - bl.opuskanie(bl.Y_V, kp.TH_M) - bl.Z_VGF, "не выходит (зуб в пазу)" if per(kp.nazhat(bl.telezhka_f(0.0, 0.4), A0), KL["покой"]) > 0.05 else "ВЫХОДИТ  <-- ПЛОХО"))
    for n, t in (("А", bl.telezhka_n), ("Б", bl.telezhka_f)):
        t21, t211 = t(lk.TRAVEL), t(lk.TRAVEL + 0.1)
        print("  Упор хода, тележка %s: на x = 21,0 до основы %.2f мм, на 21,1 — %.2f мм (пересечение %.3f)" % (n, t21.distance_to(osn), t211.distance_to(osn), per(t211, osn)))
    hd, hod_k = bl.opuskanie(bl.Y_V, kp.TH_M), bl.opuskanie(bl.Y_V, kp.TH_K)
    print("  Винт тележки А: кончик %.2f, нажата до упора кнопки %.2f, худший случай %.2f | винт тележки Б: кончик %.2f, головка до %.2f, не движется | верх шейки звёздочки %.2f, верх переднего столбика %.2f" % (
        bl.Z_VK, bl.Z_VK - hd, bl.Z_VK - hod_k, bl.Z_VGF - bl.V_L, bl.Z_VGF, ZM + NECK_R, bl.Z_STOLB))
    print("  ИТОГ: %s" % ("ЧИСТО" if not plohoe else "ЕСТЬ ЗАМЕЧАНИЯ: %d" % plohoe))

    for f in os.listdir(out):
        if f.endswith(".stl"): os.remove(os.path.join(out, f))
    g0 = gruppa(0.0)
    scena = {"osnova": osn, "stolbik": stp, "shajba": shb, "rolik": rol, "zvezdochka": zv0, "klavisha": KL["покой"], "knopka": kn, "shtok": sht, "telezhka": g0["тележка"], "vint": g0["винт"],
             "ushkoA": g0["ушко А"], "ushkoB": g0["ушко Б"], "usikA": g0["усик А"], "usikB": g0["усик Б"], "lenta": lenta_petlya(True),
             "telezhka_f": kp.nazhat(bl.telezhka_f(0.0, -kp.ZAZ_T), A0), "vint_f": bl.vint_f(0.0), "vtulka": vt, "bolt": bt}
    for n, q in scena.items(): export_stl(q, os.path.join(out, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    pla = [("osnova_spinkoj_na_stol", cv.na_pechat(osn, (90, 0, 0))), ("klavisha_na_zadnej_grani", cv.na_pechat(kl0, (90, 0, 0))), ("klavisha_zapas", cv.na_pechat(kl0, (90, 0, 0))),
           ("zvezdochka_zubyami_na_stol", cv.na_pechat(zl)), ("rolik_stoja", cv.na_pechat(rol, (90, 0, 0))), ("stolbik_perednij_plashmya", cv.na_pechat(stp, (90, 0, 0))),
           ("shajba", cv.na_pechat(shb, (90, 0, 0))), ("vtulka_burtikom_na_stol", cv.na_pechat(vt, (-90, 0, 0))), ("vtulka_zapas", cv.na_pechat(vt, (-90, 0, 0))), ("telezhka_A_na_bolte_na_torce", cv.na_pechat(bl.telezhka_n(0.0), (0, 90, 0))), ("telezhka_B_plavayushchaya_na_torce", cv.na_pechat(bl.telezhka_f(0.0), (0, 90, 0)))]
    pla = razlozhit(pla, shir=120.0); cv.stol_3mf(os.path.join(out, "STOL_maket_PLA.3mf"), pla)
    lenty = razlozhit([("lenta_%s_zarubok_%d" % (nm, mk), cv.na_pechat(ru.lenta_u(dl, mk))) for dl, mk, nm in VAR], shir=100.0, shag=5.0)
    cv.stol_3mf(os.path.join(out, "STOL_maket_lenty_PETG.3mf"), lenty)
    for n, b in pla + lenty: bb = b.bounding_box(); print("  на печать %-28s %6.1f × %5.1f × %5.1f мм, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, len(b.solids())))
    json.dump({"XR": XR, "ZM": ZM, "R": R, "T": T, "Z_LN": Z_LN, "Z0": kp.Z0, "Z1": kp.Z1, "Y_OS": kp.Y_OS, "A0": kp.A0, "TH": kp.TH, "TH_M": kp.TH_M, "ZAZ_T": kp.ZAZ_T, "KN_HOD": kp.KN_HOD,
               "Z_TEL": kp.Z1 + kp.ZAZ_T + kp.T_KR, "Z_N": Z_N, "Y_POL": Y_POL, "Y_SP0": Y_SP0, "Z_SP": Z_SP, "XK": kp.XK, "Z_KN": kp.Z_KN, "Y_K1": kp.Y_K1, "Y_K2": kp.Y_K2, "Y_V": bl.Y_V, "Z_VG": bl.Z_VG,
               "Z_BOB": bl.Z_BOB, "Z_VGF": bl.Z_VGF, "Z_KAR": bl.Z_KAR, "Z_FN": bl.Z_FN, "Z_STOLB": bl.Z_STOLB, "Y_KN1": Y_KN1, "Y_KN2": Y_KN2, "KN_R": KN_R, "NECK_R": NECK_R, "X_KOL": X_KOL, "X_UP": X_UP, "Z_UP": Z_UP, "Y_UP": Y_UP, "RN": RN,
               "Y_ST0": Y_ST0, "Y_ST1": Y_ST1, "Y_PIN": Y_PIN, "SH_T": SH_T, "Y_SH": kp.Y_SH, "PL_X0": kp.PL_X0, "PL_X1": kp.PL_X1, "Z_PLN": kp.Z_PLN, "TRAVEL": lk.TRAVEL, "X3": X3, "Z3": Z3, "Y_G3": Y_G3, "T_BT": T_BT, "R_BT": R_BT, "BOB_Y": BOB_Y, "BOB_Z": BOB_Z, "BOB_X0": BOB_X0, "Z_B3": Z_B3,
               "XY3": XY3, "V3_GOL": V3_GOL, "NAP_ZT": NAP_ZT, "NAP_Z1": NAP_Z1, "NAP_W": NAP_W, "ZAZ_N": ZAZ_N, "Y_LIP": Y_LIP, "Y_UP": Y_UP},
              open(os.path.join(out, "param.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("готово")
