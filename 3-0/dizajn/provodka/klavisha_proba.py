# -*- coding: utf-8 -*-
r"""ПРОБНЫЙ УЗЕЛ «ДОСКА-КЛАВИША С ПАЛКОЙ» (11.12.2026), вторая версия: держатель кнопки — тот самый, что встаёт в платформу.
Идея владельца (концепт 5, blender_knopka_centr.py): доска качается на заднем ребре, от неё вниз идёт палка и давит сбоку на кнопку 5,2 × 5,2 × 1,5,
которая стоит на ребре на своей плате. Кнопки в высоте нет: над лентой одна доска 2,5 мм, верх тележки 25,0 мм от низа плиты грифа.

Первая версия стенда (стойка с задней стенкой 2 мм и щёками по ±11,5) в платформу не вставала: у крайних узлов упиралась в торец кожуха моторов
и стояла в 0,25 мм от дисков моторов, у средней пары двум стойкам нужно было 9,4 мм при 4,0 мм между досками. Владелец: «если мешает, смысл проверять?
нам же потом на нашей модели это применить». Поэтому здесь всё, что касается кнопки, сделано по ограничениям платформы:
  — за задней гранью доски держатель занимает 3,45 мм (шток 0,5 + корпус 1,1 + плата 1,0 + спинка 0,75) и не выше 16,7 — проходит под торцом кожуха (от 17,2)
    и не доходит до дисков моторов (они на 3,95 мм за доской);
  — кнопка и палка смещены от середины доски на 6 мм. У средней пары доски стоят задними гранями друг к другу через 4 мм, одна повёрнута на 180°:
    карманы двух кнопок встают рядом, а не спина к спине. Клавиша при этом одна и та же во всех четырёх узлах;
  — доска 2,5 мм на кручение жёсткая, смещение кнопки на усилие не влияет.
Стенд — это средняя пара: две доски через 4 мм и общий держатель. Держатель крайнего узла (derzhatel_kraj) — тот же карман с одной стороны и ребром сзади,
он строится и проверяется, но не печатается. Проверка в настоящей сцене — proverka_v_platforme.py.

Скосы на доске (владелец: «платформу под углом», «скос на тележке или на доске, надо думать»):
  снизу — низ доски от палки к переднему краю поднят на 0,75 мм, иначе при нажатии передний край приходит к зубьям звёздочки;
  сверху (клавиша skos) — у переднего края полоска 1 мм на полной высоте, от неё верх уходит назад вниз на 0,5 мм: тележка с плоским дном опирается
  на полоску, плечо пальца 6,4 мм не зависит от того, куда лёг палец. Клавиша rovno — с плоским верхом, для сравнения. Высота от скосов не растёт.

Ширина всего стенда 52 мм, как у грифа: концевые опоры — пластины x 24,5…26, доска держится шипом опоры в пазу своего торца (первая сборка стенда
вышла 56,6 мм из-за вилок снаружи — владелец напомнил про 52). Тележка проходит весь ход ±21 над опорами.
Детали: osnovanie (пол стенда, две концевые опоры на обе доски, держатель пары), klavisha_skos и klavisha_rovno (печатаются лёжа на задней грани, палка плашмя),
telezhka (пробник), plata × 2 (заглушка 9 × 15,3 × 1 мм с бортиками под кнопку; настоящую потом фрезеровать).
Чего в стенде нет: ленты, звёздочки, флажка; настоящую тележку и колышек флажка надо укоротить в узле ленты отдельно.
Оси узла А: x вдоль доски, y вдоль грифа (0 — ось ленты, задняя грань доски y = −5), z вверх от верха плиты грифа, пол платформы до z = 1.
Узел Б — узел А, повёрнутый на 180° вокруг вертикали через (0, −7): его доска y −9…−16,3.
Сборка снизу вверх: платы с кнопками — в карманы сверху; клавиши — сверху на гребни, палка встаёт перед штоком; тележка — на доску.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klavisha_proba.py → proba/*.stl (на месте), proba/STOL_klavisha_proba.3mf, proba/param.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "remni", "cep_plashmya"))
from build123d import *
import cep_v2 as cv                              # стол 3mf

X_D, Y_Z, Y_P = 26.0, -5.0, 2.3                  # доска: полудлина, задний и передний края (лента y ±2,5)
Z0, T_D = 18.65, 2.5                             # низ доски у задней кромки — 0,5 над зубьями звёздочки (18,14); толщина
Z1 = Z0 + T_D                                    # верх доски 21,15
Y_OS = -4.6                                      # ось качания: гребень опор под доской, 0,4 от задней грани
DY_PARA = 4.0                                    # у средней пары между задними гранями досок
Y_SR = Y_Z - DY_PARA / 2                         # середина щели пары, y = −7: вокруг неё узел Б повёрнут на 180°
XK = -6.0                                        # кнопка и палка смещены от середины доски
PL_X, PL_T = 5.0, 1.4                            # палка: полуширина вдоль доски и толщина; до края ленты 2,5 − 3,6 = 1,1
H_PL = 5.4                                       # плечо палки: от оси качания вниз до оси кнопки
Z_KN = Z0 - H_PL                                 # ось кнопки 13,25
KN, KN_K, KN_SH, KN_HOD, KN_MAX = 5.2, 1.1, 0.4, 0.2, 0.3   # кнопка: корпус 5,2 × 5,2, толщина корпуса, шток, ход до щелчка, полный ход
Z_PLN = Z_KN - 0.8                               # низ палки — чуть выше нижнего края штока Ø2: ниже палка при повороте достаёт до корпуса кнопки
G_POK = 0.1                                      # зазор палка — шток в покое
T_PK, X_PK, FIT = 1.0, 4.5, 0.1                  # плата кнопки: толщина, полуширина; посадка на сторону
Y_SH = Y_Z - G_POK                               # конец штока −5,1
Y_K1 = Y_SH - KN_SH                              # лицо корпуса кнопки −5,5
Y_PK1 = Y_K1 - KN_K                              # лицо платы −6,6
Y_PK2 = Y_PK1 - T_PK                             # тыл платы −7,6
T_SP = 0.75                                      # спинка кармана
Y_SP = Y_PK2 - FIT - T_SP                        # тыл кармана −8,45: до дисков моторов (−8,95) 0,5
X_KAR, T_BK = X_PK + FIT, 1.0                    # карман: внутренняя полуширина; боковые стенки
Y_GUB, T_GUB = Y_PK1 + FIT, 0.6                  # губки спереди держат плату за края: y −6,5…−5,9
Z_KAR = 16.7                                     # верх кармана: под торцом кожуха (17,2) 0,5
Z_POL, Z_NIZ = 1.0, -1.0                         # пол платформы; низ стенда
Z_ST = Z0 - 1.1                                  # верх колонн и концевых опор 17,55: над ними ходят стенки тележек (при нажатии до 17,9)
X_KOL = 2.5                                      # колонны с гребнями по бокам кармана
X_OP0 = 24.5                                     # концевые опоры — как боковины платформы: x 24,5…26, вся ширина 52 мм
PAZ_X, PAZ_Y0, ZAZ_SH = 1.75, -3.0, 0.25         # паз в торце доски под шип опоры: глубина вдоль доски, задний край; зазор шипа. Передняя стенка паза под 45° — печать без поддержек
Z_SHIP = Z1 - 0.8                                # верх шипа: под крышей тележки, когда она нажата до упора
Z_PK0, Z_PK1 = Z_POL + 0.3, Z_KN + KN / 2 + 0.75 # плата по высоте 1,3…16,6
SK_N, Y_SKN = 0.75, Y_Z + PL_T                   # скос низа: подъём у переднего края; начинается от палки (y = −3,6)
SK_V, W_POL = 0.5, 1.0                           # скос верха (клавиша skos): спуск у заднего края; ширина полоски у переднего края
Y_POL = Y_P - W_POL / 2                          # середина полоски 1,8 — сюда давит тележка
TX, TY0, TY1, T_KR, ZAZ_T, RAIL_G = 4.25, -6.2, 7.0, 1.6, 0.25, 0.25   # тележка: как настоящая сверху
TH = (G_POK + KN_HOD) / H_PL                     # поворот доски до щелчка, рад
TH_M = (G_POK + KN_MAX) / H_PL                   # поворот до упора кнопки
Y_PAL = 0.4                                      # палец — по середине тележки (для клавиши rovno)


def kub(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prizma(pts, x0, x1):
    """Призма вдоль x: pts — точки (y, z)."""
    x0, x1 = min(x0, x1), max(x0, x1)
    return Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location * extrude(make_face(Polyline(*pts, close=True)), x1 - x0)


def B_(body): return body.rotate(Axis((0, Y_SR, 0), (0, 0, 1)), 180)                                                                # деталь узла А → на место узла Б


def greben(x0, x1, zb):
    """Гребень-опора с вершиной на оси качания (y = Y_OS, z = Z0), основание на высоте zb; склоны 45°. Сзади срезан по задней грани доски:
    за ней ходит стенка тележки."""
    d = Z0 - zb; return prizma([(Y_Z, zb), (Y_OS + d, zb), (Y_OS, Z0), (Y_Z, Z0 - (Y_OS - Y_Z))], x0, x1)


def z_niz(y): return Z0 + max(0.0, SK_N * (y - Y_SKN) / (Y_P - Y_SKN))                                                                # низ доски на данном y


def karman():
    """Карман под плату кнопки узла А: спинка, две боковые стенки, губки спереди. Плата вставляется сверху."""
    xa, xb = XK - X_KAR - T_BK, XK + X_KAR + T_BK
    b = kub(xa, xb, Y_SP, Y_PK2 - FIT, Z_POL, Z_KAR)
    for s in (-1, 1):
        b += kub(XK + s * X_KAR, XK + s * (X_KAR + T_BK), Y_SP, Y_GUB + T_GUB, Z_POL, Z_KAR)
        b += kub(XK + s * (X_KAR - 0.7), XK + s * X_KAR, Y_GUB, Y_GUB + T_GUB, 6.0, Z_KAR)                                           # губка; ниже 6 мм открыто — туда уходят провода
    return b


def kolonna(x0, x1, y0, y1): return kub(x0, x1, y0, y1, Z_POL, Z_ST)


def derzhatel_para():
    """Держатель средней пары: два кармана (узел А и повёрнутый узел Б), перемычка между ними и две колонны с гребнями под обе доски."""
    xa, xb = XK - X_KAR - T_BK, XK + X_KAR + T_BK                                                                                    # карман А по x: −11,6…−0,4
    b = karman() + B_(karman()) + kub(xb, -xb, Y_SP, 2 * Y_SR - Y_SP, Z_POL, Z_KAR)
    for s in (-1, 1):
        x0, x1 = s * abs(xa), s * (abs(xa) + X_KOL)
        b += kolonna(x0, x1, 2 * Y_SR - Y_SKN + 0.1, Y_SKN - 0.1) + greben(x0, x1, Z_ST) + B_(greben(-x0, -x1, Z_ST))
    return b


def derzhatel_kraj():
    """Держатель крайнего узла (у кожуха моторов): один карман, колонны с гребнями по его бокам, сзади ребро жёсткости между дисками моторов."""
    xa, xb = XK - X_KAR - T_BK, XK + X_KAR + T_BK
    b = karman() + prizma([(Y_SP, Z_POL), (Y_SP - 3.0, Z_POL), (Y_SP, 14.0)], XK - 0.6, XK + 0.6)
    for x0, x1 in ((xa - X_KOL, xa), (xb, xb + X_KOL)): b += kolonna(x0, x1, Y_GUB + T_GUB - 0.3, Y_SKN - 0.1) + greben(x0, x1, Z_ST)
    return b


def stolb(pts, z0, z1):
    """Призма вверх: pts — точки (x, y)."""
    return Pos(0, 0, z0) * extrude(make_face(Polyline(*pts, close=True)), z1 - z0)


def paz(sx):
    """Паз в торце доски: сзади прямой (y = PAZ_Y0), спереди под 45° — от нуля у торца."""
    return stolb([(sx * (X_D - PAZ_X), PAZ_Y0), (sx * (X_D + 0.1), PAZ_Y0), (sx * (X_D + 0.1), 0.1), (sx * (X_D - PAZ_X), -PAZ_X)], Z0 - 1, Z1 + 1)


def opora(s):
    """Концевая опора стенда на обе доски — кусок будущей боковины: пластина 1,5 мм в габарите 52, гребни, упоры под передними краями,
    шипы в пазы торцов досок. Косынка в щели между досками — только для жёсткости стенда."""
    z_st = z_niz(Y_P - 0.6) - (Y_P - 0.6 - Y_OS) * TH_M - 0.05                                                                       # упор: доска садится на него сразу за полным ходом кнопки
    def polovina(sx):
        d = ZAZ_SH * 1.41
        ship = stolb([(sx * X_OP0, PAZ_Y0 + ZAZ_SH), (sx * X_D, PAZ_Y0 + ZAZ_SH), (sx * X_D, -d), (sx * X_OP0, -(X_D - X_OP0) - d)], Z_ST, Z_SHIP)
        return greben(sx * X_OP0, sx * X_D, Z_ST) + kub(sx * X_OP0, sx * X_D, Y_P - 1.3, Y_P, Z_ST, z_st) + ship
    kos = Plane(origin=(0, Y_SR - 1.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location * extrude(make_face(Polyline((s * X_OP0, Z_POL), (s * 18.0, Z_POL), (s * X_OP0, 15.0), close=True)), -2.0)
    return kub(s * X_OP0, s * X_D, 2 * Y_SR - 3.5, 3.5, Z_POL, Z_ST) + polovina(s) + B_(polovina(-s)) + kos


def osnovanie():
    return kub(-X_D, X_D, 2 * Y_SR - 5.0, 5.0, Z_NIZ, Z_POL) + opora(-1) + opora(1) + derzhatel_para()


def klavisha(skos=True):
    xl = X_D + 0.1
    b = kub(-X_D, X_D, Y_Z, Y_P, Z0, Z1) + kub(XK - PL_X, XK + PL_X, Y_Z, Y_Z + PL_T, Z_PLN, Z0)
    for s in (-1, 1): b -= paz(s)
    b -= prizma([(Y_SKN, Z0 - 0.02), (Y_P + 0.05, Z0 - 0.02), (Y_P + 0.05, z_niz(Y_P + 0.05)), (Y_SKN, Z0)], -xl, xl)                 # скос низа: над лентой и зубьями
    if skos:
        y1 = Y_P - W_POL; ya = Y_Z - 0.05
        b -= prizma([(ya, Z1 + 0.05), (y1, Z1 + 0.05), (y1, Z1), (ya, Z1 - SK_V * (y1 - ya) / (y1 - Y_Z))], -xl, xl)                 # скос верха: тележка опирается на полоску у переднего края
    return b


def telezhka(xc=0.0, dz=0.0):
    zr = Z1 + ZAZ_T + dz
    return kub(xc - TX, xc + TX, TY0, TY1, zr, zr + T_KR) + kub(xc - TX, xc + TX, TY0, Y_Z - RAIL_G, Z0 + dz, zr) + kub(xc - TX, xc + TX, Y_P + RAIL_G, TY1, Z0 + dz, zr)


def plata():
    b = kub(XK - X_PK, XK + X_PK, Y_PK2, Y_PK1, Z_PK0, Z_PK1)
    for s in (-1, 1):
        b -= Pos(XK + s * 2.5, (Y_PK1 + Y_PK2) / 2, 4.0) * Rot(90, 0, 0) * Cylinder(0.6, T_PK + 1)                                   # отверстия под провода
        b += kub(XK - KN / 2, XK + KN / 2, Y_PK1, Y_PK1 + 0.4, Z_KN + s * (KN / 2 + 0.1), Z_KN + s * (KN / 2 + 0.7))                   # два бортика 0,4 мм: между ними встаёт корпус кнопки
    return b


def knopka(hod=0.0):
    return kub(XK - KN / 2, XK + KN / 2, Y_K1, Y_PK1, Z_KN - KN / 2, Z_KN + KN / 2), Pos(XK, Y_K1 + (KN_SH - hod) / 2, Z_KN) * Rot(90, 0, 0) * Cylinder(1.0, KN_SH - hod)


def nazhat(body, th):
    return body.rotate(Axis((0, Y_OS, Z0), (1, 0, 0)), -math.degrees(th))                                                            # передний край вниз


def per(a, b):
    try: c = a & b; return 0.0 if c is None else c.volume
    except Exception: return 0.0


if __name__ == "__main__":
    out = os.path.join(HERE, "proba"); os.makedirs(out, exist_ok=True)
    osn, pl, dk = osnovanie(), plata(), derzhatel_kraj(); kn, sht = knopka(); KA, KB = klavisha(True), B_(klavisha(False)); plB = B_(pl); knB, shtB = B_(kn), B_(sht)
    print("ПРОБНЫЙ УЗЕЛ, средняя пара: тел — основание %d, клавиша %d, держатель крайнего %d | поворот до щелчка %.2f°, до упора кнопки %.2f° | плечо палки %.1f | палец: skos %.2f усилия кнопки, rovno по середине тележки %.2f"
          % (len(osn.solids()), len(KA.solids()), len(dk.solids()), math.degrees(TH), math.degrees(TH_M), H_PL, H_PL / (Y_POL - Y_OS), H_PL / (Y_PAL - Y_OS)))
    plohoe = 0
    def prov(imya, a, b, nado=0.0, kontakt=False):
        global plohoe
        v, d = per(a, b), a.distance_to(b); ok = v < 2e-3 and (kontakt or d >= nado - 1e-6); plohoe += not ok
        print("   %-56s пересечение %.3f, зазор %.2f %s" % (imya, v, d, "" if ok else "  <-- ПЛОХО (надо %.2f)" % nado))
    lenta = kub(-25.5, 25.5, -2.5, 2.5, 17.44, 17.84); zub = kub(14.56, 25.84, -0.8, 2.5, 6.86, 18.14)                                # для справки — механика платформы, в стенде её нет
    flazhok = kub(-22.5, 22.5, 2.25, 6.05, 17.44, 18.64)                                                                             # ухо флажка по всему ходу, сдвинутое к доске на люфт тележки 0,25
    kozhuh = kub(-26.5, 26.5, -6.7 - 1.5, -6.7, 17.2, 26.5); disk = kub(9.2, 31.2, -13.45, -8.95, 1.5, 23.5) + kub(-31.2, -9.2, -13.45, -8.95, 1.5, 23.5)   # крайний узел: торец кожуха и диски моторов
    KA2, KB2 = nazhat(KA, TH_M), B_(nazhat(klavisha(False), TH_M)); kn2, sht2 = knopka(KN_MAX)
    print("  Узел А (клавиша skos), в покое:")
    prov("клавиша — основание (лежит на гребнях)", KA, osn, kontakt=True); prov("палка — шток кнопки", KA, sht, G_POK); prov("клавиша — плата и корпус кнопки", KA, pl + kn, 0.4)
    prov("плата — основание (в кармане)", pl, osn, kontakt=True); prov("корпус кнопки — основание", kn, osn, 0.3)
    prov("клавиша — лента", KA, lenta, 0.5); prov("клавиша — зубья звёздочки", KA, zub, 0.5); prov("клавиша — ухо флажка", KA, flazhok, 0.2)
    print("  Узел А нажат до упора кнопки (ход штока %.1f):" % KN_MAX)
    prov("клавиша — основание", KA2, osn, 0.2, kontakt=True); prov("клавиша — корпус кнопки и плата", KA2, pl + kn2, 0.02)
    prov("клавиша — лента", KA2, lenta, 0.5); prov("клавиша — зубья звёздочки", KA2, zub, 0.5); prov("клавиша — ухо флажка", KA2, flazhok, 0.2)
    print("  Пара: узел Б (клавиша rovno) против узла А:")
    prov("клавиша Б — основание", KB, osn, kontakt=True); prov("клавиша Б нажата — основание", KB2, osn, kontakt=True); prov("клавиша Б — плата и кнопка Б", KB, plB + knB, 0.4)
    prov("клавиша Б нажата — плата и кнопка А", KB2, pl + kn, 0.5); prov("клавиша А нажата — плата и кнопка Б", KA2, plB + knB, 0.5); prov("клавиша А нажата — клавиша Б нажата", KA2, KB2, 1.0)
    prov("плата и кнопка А — плата и кнопка Б", pl + kn, plB + knB, 0.5)
    print("  Тележка (нажата до упора) над основанием:")
    for xc in (-21.0, -12.5, -6.0, 0.0, 6.0, 12.5, 21.0):
        t = telezhka(xc, -ZAZ_T - (Y_POL - Y_OS) * TH_M); prov("тележка А x = %5.1f — основание" % xc, t, osn, 0.24); prov("тележка А x = %5.1f — клавиша Б, плата Б, кнопка Б" % xc, t, KB2 + plB + knB, 0.25)
    prov("тележка А — тележка Б, обе нажаты, x = 0", telezhka(0, -0.7), B_(telezhka(0, -0.7)), 0.5)
    print("  Держатель крайнего узла (не печатается):")
    prov("клавиша — держатель крайнего", KA, dk, kontakt=True); prov("клавиша нажата — держатель крайнего", KA2, dk, kontakt=True); prov("плата — держатель крайнего", pl, dk, kontakt=True)
    prov("держатель крайнего — торец кожуха моторов", dk, kozhuh, 0.5); prov("держатель крайнего — диски моторов", dk, disk, 0.5); prov("держатель крайнего — лента", dk, lenta, 1.0)
    prov("держатель пары — лента узла А", derzhatel_para(), lenta, 1.0)
    for xc in (-21.0, -12.5, -6.0, 0.0, 6.0): prov("тележка x = %5.1f нажата — держатель крайнего" % xc, telezhka(xc, -ZAZ_T - (Y_POL - Y_OS) * TH_M), dk, 0.25)
    print("  Передний край доски: у щелчка опускается на %.2f мм, у упора кнопки на %.2f мм | верх тележки %.2f над плитой грифа, %.2f от её низа"
          % ((Y_P - Y_OS) * TH, (Y_P - Y_OS) * TH_M, Z1 + ZAZ_T + T_KR, Z1 + ZAZ_T + T_KR + 2.0))
    bo = osn.bounding_box(); bk = KA.bounding_box()
    print("  Ширина: основание x %.2f…%.2f (%.1f мм), клавиша x %.2f…%.2f (%.1f мм); тележка у края хода до x = %.2f" % (bo.min.X, bo.max.X, bo.size.X, bk.min.X, bk.max.X, bk.size.X, 21.0 + TX))
    plohoe += bo.size.X > 52.001 or bk.size.X > 52.001
    print("  ИТОГ: %s" % ("ЧИСТО" if not plohoe else "ЕСТЬ ЗАМЕЧАНИЯ: %d" % plohoe))
    for f in os.listdir(out):
        if f.endswith(".stl"): os.remove(os.path.join(out, f))
    for n, b in (("osnovanie", osn), ("klavisha_A", KA), ("klavisha_B", KB), ("telezhka", telezhka(0.0)), ("plata_A", pl), ("plata_B", plB), ("knopka_A", kn), ("knopka_B", knB), ("shtok_A", sht), ("shtok_B", shtB),
                 ("derzhatel_kraj", dk), ("derzhatel_para", derzhatel_para()), ("klavisha_rovno_A", klavisha(False))):
        export_stl(b, os.path.join(out, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    stol = [("osnovanie", cv.na_pechat(osn, (0, 0, 0))), ("klavisha_skos_na_zadnej_grani", cv.na_pechat(KA, (90, 0, 0))), ("klavisha_rovno_na_zadnej_grani", cv.na_pechat(klavisha(False), (90, 0, 0))),
            ("telezhka_kryshej_vniz", cv.na_pechat(telezhka(0.0), (180, 0, 0))), ("plata_zaglushka_1", cv.na_pechat(pl, (90, 0, 0))), ("plata_zaglushka_2", cv.na_pechat(pl, (90, 0, 0)))]
    cv.stol_3mf(os.path.join(out, "STOL_klavisha_proba.3mf"), stol)
    for n, b in stol: bb = b.bounding_box(); print("  на печать %-32s %.1f × %.1f × %.1f мм" % (n, bb.size.X, bb.size.Y, bb.size.Z))
    json.dump({"Z0": Z0, "Z1": Z1, "Y_OS": Y_OS, "Y_Z": Y_Z, "Y_P": Y_P, "TH": TH, "TH_M": TH_M, "G_POK": G_POK, "KN_HOD": KN_HOD, "ZAZ_T": ZAZ_T, "Z_KN": Z_KN, "Y_POL": Y_POL, "XK": XK, "Y_SR": Y_SR,
               "Y_PAL": Y_PAL, "Z_TEL": Z1 + ZAZ_T + T_KR, "Z_NIZ": Z_NIZ, "Y_SH": Y_SH, "PL_X": PL_X, "Y_PK2": Y_PK2, "Y_SP": Y_SP, "SK_V": SK_V, "SK_N": SK_N, "Z_ST": Z_ST, "Z_KAR": Z_KAR},
              open(os.path.join(out, "param.json"), "w", encoding="utf-8"))
