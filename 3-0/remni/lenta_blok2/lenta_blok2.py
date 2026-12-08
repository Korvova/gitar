# -*- coding: utf-8 -*-
r"""БЛОК НА ДВЕ ТЕЛЕЖКИ С ЛЕНТОЙ PETG — ПОД ПЕЧАТЬ (09.12.2026).
Владелец проверил ленту на ручном стенде («идеально работает») и предложил: в цепном блоке на две тележки (cep_plashmya/cep_blok2.py) вместо цепи — лента.
Такая компоновка с лентой уже есть как модель «посмотреть»: lenta_kanat/blok_stoja.py (моторы стоя рядом, петли-треугольники в два этажа). Здесь она доведена до печати.
Файлы лентной сессии не тронуты: детали берутся из blok_stoja / lenta_kanat / ruchnoj_ushki как есть, сюда добавлено только недостающее:
  1. ПРИЖИМНЫЕ РЁБРА у звёздочек (лента охватывает звёздочку на 86° и 122° — 1.9 и 2.7 зуба): на полу за каждой звёздочкой дуга-стенка, от неё к ленте рёбра
     с зазором 0.35; в ребре паз под зубья (над пазом скос 45°). Рёбра стоят через 45°, как зубья: звёздочка опускается сверху зубьями между рёбрами.
  2. КРЕПЁЖ КРОНШТЕЙНА: на полу порог за задней стенкой и две бобышки у боковых стенок; 4 винта М2 × 6 сбоку (2 сзади, по одному с боков) — ставятся в самом конце,
     блок переворачивать не надо.
  3. КРЕПЁЖ ПАЛУБЫ: 3 потайных винта М2 × 6 сверху заподлицо в опоры пола (две опоры у краёв расширены). Заподлицо — потому что над левым винтом
     в 0.4 мм от палубы проходит верхняя лента.
  3а. ПАЛУБА ПРОДЛЕНА К МОТОРАМ (владелец, 09.12, по сцене: «мне кажется, палубу можно продлить»): до порога (y −12), между боковыми стенками кронштейна.
     Верхняя лента теперь везде лежит над палубой (раньше у звёздочки висела в воздухе), рёбра верхней звёздочки стоят на палубе (5.4 мм вместо 13.5 от пола).
     В палубе окно под нижнюю звёздочку (она опускается сквозь палубу) и углубление под венец верхней. Продлённая часть лежит на пороге, бобышках и столбике (4-й винт).
  4. ТЕЛЕЖКА В ПАЗУ «ЛАСТОЧКИН ХВОСТ» (владелец, 09.12: «если тележку пальцем пихнуть, она наклонится… может, сделать заход сбоку, а паз — ласточкин хвост?»):
     шип тележки — трапеция 8 мм длиной, паз в палубе (ближняя) и в полу (дальняя) — трапеция со скосами 45°, открыт с одного края грифа (x = +26): тележка
     вдвигается сбоку. С другого края паз глухой — упор хода −21.1. Со стороны захода жёсткого упора нет: там ход ограничивают лента и прошивка.
  4а. КРОНШТЕЙН БЕЗ ПЕРЕДНЕЙ СТЕНКИ (владелец, 09.12: «стенку надо убрать, а то неудобно будет собирать»).
  4б. ЗВЁЗДОЧКИ СТАВЯТСЯ В БЛОК ДО МОТОРОВ (владелец, 09.12: «надо продумать, как всё это максимально удобно собирать» → моё предложение, его «да, делай»).
     Лента надевается на виду, блок ходит от руки без моторов, длину ленты можно менять, не снимая кронштейн. Моторы приходят последним шагом.
     Первая версия (кольцо на оси + 4 поводка платформы) отклонена владельцем: «боюсь, эти будут очень хлипкими». Его решение: звёздочка шейкой сидит
     в КРУГЛОМ ГНЕЗДЕ (в полу — глухое, в палубе — насквозь), а сверху в её квадратное гнездо входит КВАДРАТНЫЙ ШТЫК платформы 4.6 — тот же, что у стендов.
     Винта венца нет.
  5. ЛЕНТЫ на 31 и 38 шагов как детали на печать (плашмя, флажками вверх), по 4 длины: −0.3 / 0 / +0.3 / +0.6 (зарубок 0 / 1 / 2 / 3).
  6. Столы печати и проверки: пересечения по ходу, зазоры, винты.
Сборка слоями снизу вверх: пол → нижняя звёздочка, ролики и нижняя лента → палуба (4 винта) → верхняя звёздочка, ролики и верхняя лента → тележки (вдвинуть сбоку,
флажки в гнездо, по винту) → проверка рукой → кронштейн с моторами (квадратные штыки в гнёзда звёздочек) → 4 винта сбоку.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python lenta_blok2.py → asm/*.stl + param.json, zazory.md,
столы stl/STOL_lenta_blok2_PLA_krupnye.3mf (пол, кронштейн, палуба), …_PLA_melkie.3mf (тележки, переходники, платформы, венцы, ролики), …_lenty_PETG.3mf
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cep_plashmya")); sys.path.insert(0, os.path.join(HERE, "..", "lenta_kanat"))
from build123d import *
import blok_stoja as bs
import cep_v2 as cv                              # стол 3mf и укладка на печать

lk, ru, k, k4, nd = bs.lk, bs.ru, bs.k, bs.k4, bs.nd
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
A_ = os.path.join(HERE, "asm"); S_ = os.path.join(HERE, "stl")
T, W_L, P, R, RN, XE = bs.T, bs.W_L, bs.P, bs.R, bs.RN, bs.XE
TRAVEL = lk.TRAVEL
R_TIP = R + lk.TOOTH_H                           # вершины зубьев звёздочки 5.79
# ---- прижимные рёбра
G_RIB, W_RIB = 0.35, 1.2                         # от ленты до ребра 0.35; ребро вдоль ленты 1.2
R_RIB = RN + T / 2 + G_RIB                       # грань ребра 5.69 (зубья 5.79 — звёздочка опускается зубьями между рёбрами)
R_NOT = R_TIP + 0.5                              # дно паза под зубья 6.29 (зубья вращаются — зазор 0.5)
H_NOT = lk.TOOTH_Y / 2 + 0.5                     # паз: ±1.3 от середины ленты (зуб ±0.8)
Z_SHP = bs.ZU1 + 0.5                             # низ щитка кронштейна 14.0: над верхней лентой 0.5 (в модели «посмотреть» было 0.4)
RW0, RW1 = 7.7, 9.2                              # дуга-стенка, которая держит рёбра
# ---- крепёж
L_V = 6.0
Z_HV = 3.5                                       # высота боковых винтов кронштейна
Y_RL = (bs.Y_BK1 + 0.1, bs.Y_BK1 + 3.5)          # порог на полу за задней стенкой кронштейна: y −13.9…−10.5
Z_RL = bs.ZDK0                                   # порог и бобышки — до низа палубы 6.1: продлённая палуба лежит на них
Y_DKA, Y_DKB = 3.2, -12.0                        # палуба продлена: во всю ширину до y 3.2 (там кончаются боковые стенки кронштейна), дальше — между стенками до y −12
X_DKB = bs.X_SW - 0.2                            # между боковыми стенками кронштейна: |x| ≤ 23.3
R_OKNO = R + 0.55                                # окно в палубе под барабан платформы нижнего мотора (4.94): 5.49. Зубья звёздочки (5.79) в него не проходят — звёздочка под палубой не вынимается
# ---- звёздочка в своём гнезде, привод — квадратным штыком платформы
R_SHJ, FIT_ZV = 3.5, 0.2                         # шейка звёздочки Ø7.0 в гнезде Ø7.4 (0.2 на сторону)
Z_ZV0 = -W_L / 2 - 0.1                           # низ барабана звёздочки: на 0.1 ниже нижней кромки ленты (в осях ленты: 0 — её середина)
L_SHJ = 2.4                                      # шейка ниже барабана: в полу — 1.8 в гнезде и 0.6 в буртике, в палубе — насквозь
R_BRT = 4.2                                      # буртик вокруг гнезда — на нём лежит барабан звёздочки
SH_GAP = 0.25                                    # барабан платформы не доходит до звёздочки: осевой зазор 0.25
POST = (-2.0, -6.0)                              # столбик пола под продлённую палубу, в него 4-й винт палубы
X_BV = 15.0                                      # задние винты кронштейна на x = ±15
X_SB = (19.8, bs.X_SW - 0.1)                     # бобышки у боковых стенок: |x| 19.8…23.4
Y_SB = {-1: (-2.0, 4.0), 1: (-4.0, 2.0)}         # по y: слева и справа (у правого мотора звёздочка на 2 мм дальше от пальцев)
DK_SCR = [(-23.75, 7.1), (23.75, 7.1), (4.5, 16.5), (-2.0, -6.0)]   # винты палубы (последний — в столбик под продлённой частью)
X_DS = 21.5                                      # опоры палубы у краёв расширены до |x| 21.5 (под винт)
L_TNG = 4.0                                      # шип тележки ±4 (было ±1.5)
X_PAZ = TRAVEL + 0.1 + L_TNG                     # глухой конец паза на x = −25.1 — упор хода −21.1; с другой стороны паз открыт до края (заход тележки)
Y_DT, W_DT, D_DT = 6.55, 3.2, 1.2                # «ласточкин хвост»: ось паза от внутренней грани ленты, ширина паза поверху, глубина; скосы 45° (внизу 5.6)
C_DT, H_DT = 0.28, 1.0                           # зазор шипа по горизонтали на сторону (по нормали к скосу 0.2) и высота шипа (до дна паза 0.2)


def _wrap(kto):
    """углы, под которыми лента приходит на звёздочку и уходит с неё (наружные нормали ветвей), градусы, против часовой"""
    rr = bs._geo(kto)[1]
    a0 = math.degrees(math.atan2(rr[2][2][1], rr[2][2][0])) % 360; a1 = math.degrees(math.atan2(rr[0][2][1], rr[0][2][0])) % 360
    if a1 < a0: a1 += 360
    return a0, a1


def rebra_ugly(kto):
    """рёбра через 45° (как зубья), симметрично от середины охвата: на 86° — три (крайние на 2° за сходом ленты), на 122° — четыре (крайние на 6.5° за сходом).
    Грань ребра идёт вдоль ленты: на барабане — по дуге, за сходом — параллельно ветви, везде в 0.35 от ленты."""
    a0, a1 = _wrap(kto); c = (a0 + a1) / 2
    if a1 - a0 < 100: return [c - 45, c, c + 45]
    return [c - 67.5, c - 22.5, c + 22.5, c + 67.5]


def _sektor(r0, r1, a0, a1, z0, z1, n=24):
    pts = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts += [(r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return Pos(0, 0, z0) * extrude(make_face(Polyline(*pts, close=True)), z1 - z0)


def dugi(kto, zb=-0.01):
    """дуга-стенка за звёздочкой и рёбра от неё к ленте; у рёбер паз под зубья (над пазом скос 45° — печать без поддержки). Стоит на полу (нижняя) или на палубе (верхняя, zb — её верх)."""
    xs, d, z0, z1, n = bs.LOOPS[kto]; ys = bs.YS[kto]; zc = (z0 + z1) / 2
    ug = rebra_ugly(kto)
    p = _sektor(RW0, RW1, ug[0] - 7, ug[-1] + 7, zb, z1)
    rb = BB(R_RIB - 0.6, RW0 + 0.2, -W_RIB / 2, W_RIB / 2, zb, z1)
    rb -= BB(R_RIB - 1, R_NOT, -W_RIB, W_RIB, zc - H_NOT, zc + H_NOT)
    dr = R_NOT - R_RIB
    klin = Pos(0, W_RIB, 0) * Rot(90, 0, 0) * extrude(make_face(Polyline((R_RIB - 0.01, zc + H_NOT - 0.01), (R_NOT, zc + H_NOT - 0.01), (R_RIB - 0.01, zc + H_NOT + dr + 0.01), close=True)), 2 * W_RIB)
    rb -= klin
    for a in ug: p += Rot(0, 0, a) * rb
    a0, a1 = _wrap(kto)                                                                                 # место ленты с зазором: барабан и обе ветви, уходящие по касательной
    zona = CZ(R_RIB, -1, z1 + 1)
    for an, sg in ((a0, -1), (a1, 1)):                                                                  # ветвь идёт от точки касания в сторону an ± 90°
        zona += Rot(0, 0, an + 90 * sg) * BB(0, 30, -30, 30, -1, z1 + 1) & Rot(0, 0, an) * BB(-30, R_RIB, -30, 30, -1, z1 + 1)
    return Pos(xs, ys, 0) * (p - zona)


def _hvost(yc, ztop, hw, h, x0, x1):
    """призма-трапеция вдоль x: поверху (z = ztop) полуширина hw, книзу шире под 45° на глубину h"""
    prof = [(yc - hw, ztop), (yc + hw, ztop), (yc + hw + h, ztop - h), (yc - hw - h, ztop - h)]
    return Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location * extrude(make_face(Polyline(*prof, close=True)), x1 - x0)   # профиль (y, z) → призма вдоль x


def paz_hvost(y0, ztop):                         # паз: глухой на x = −X_PAZ, открыт на край x = +26
    return _hvost(y0 + Y_DT, ztop + 0.01, W_DT / 2, D_DT + 0.01, -X_PAZ, XE + 1)


def gnezdo_zv(kto, ztop):
    """место звёздочки: (что добавить, что вырезать). Буртик Ø8.4 до низа барабана звёздочки и круглое гнездо Ø7.4 под её шейку —
    в полу глухое (глубина 1.9, дно 0.6), в палубе насквозь. ztop — верх пола или палубы."""
    xs, d, z0, z1, n = bs.LOOPS[kto]; zc = (z0 + z1) / 2; zl = zc + Z_ZV0
    return CZ(R_BRT, ztop - 0.01, zl, xs, bs.YS[kto]), CZ(R_SHJ + FIT_ZV, zl - L_SHJ - 0.1, zl + 1, xs, bs.YS[kto])


_KESH = {}


def zvezd0():
    """ЗВЁЗДОЧКА В СВОЁМ ГНЕЗДЕ, в своих осях (z = 0 — середина ленты). Владелец, 09.12, про поводки: «боюсь, эти будут очень хлипкими… в центр входил квадрат,
    а звёздочка наполовину входила в круглый паз: и держится в пазу, и сверху войдёт квадратный штырь». Сплошное тело: барабан Ø9.9 от низа ленты до верха зубьев,
    8 зубьев на верхнем торце (как у венца lenta_kanat: 1.9 × 1.6 × 0.85), снизу шейка Ø7.0 × 2.4 — она сидит в круглом гнезде пола или палубы,
    сверху квадратное гнездо 4.9 × 1.95 под штык платформы (как у венца, только без винта). Одна и та же деталь для обеих лент. Печать зубьями на стол."""
    if "zv" not in _KESH:
        tt, ty, th = lk.TOOTH_T, lk.TOOTH_Y, lk.TOOTH_H
        v = CZ(R, Z_ZV0, ty / 2)
        zub = Pos(0, 0, -ty / 2) * extrude(make_face(Polyline((R - 0.4, -tt / 2), (R + th, -tt / 2), (R + th, tt / 2), (R - 0.4, tt / 2), close=True)), ty)
        for j in range(lk.N): v += Rot(0, 0, 22.5 + 360.0 / lk.N * j) * zub
        v &= CZ(R + th, Z_ZV0 - 1, ty / 2 + 1)
        v += CZ(R_SHJ, Z_ZV0 - L_SHJ, Z_ZV0 + 0.01)                                                        # шейка
        sq = nd.SQ + 2 * nd.SQ_CLR; d_ = lk.Y_SHT - lk.Y_SH + 0.45                                        # гнездо 4.9, глубина 1.95: под торцом штыка остаётся 0.45
        v -= Pos(0, 0, ty / 2 - d_ / 2 + 0.5) * Box(sq, sq, d_ + 1.0)
        _KESH["zv"] = v
    return _KESH["zv"]


def platforma_p(zc):
    """платформа мотора лентной сессии (bs.platforma_lok) с её квадратным штыком 4.6 — штык входит в гнездо звёздочки сверху. Отличия: барабан короче на 0.25
    (осевой зазор до звёздочки, штык при этом прежней длины), кромка барабана со скосом 0.5 (входит в петлю ленты, не цепляя её), конец штыка со скосом 0.4
    (заход в гнездо). Винта в торец штыка нет. Координаты насадки: z от ротора к звёздочке. Печать платформой на стол, штыком вверх."""
    if zc not in _KESH:
        sh = zc + lk.Y_SH; e = sh - SH_GAP; tip = zc + lk.Y_SHT                                           # sh — верхний торец звёздочки, e — торец барабана, tip — конец штыка
        p = bs.platforma_lok(zc)
        p -= CZ(R + 2, e, sh + 0.01) - Pos(0, 0, (e + sh) / 2) * Box(nd.SQ, nd.SQ, sh - e + 0.2)           # барабан короче, штык остаётся
        p -= CZ(R + 1, e - 0.5, e + 0.01) - Pos(0, 0, e - 0.5) * Cone(R, R - 0.5, 0.51, align=(Align.CENTER, Align.CENTER, Align.MIN))
        p -= CZ(R, tip - 0.4, tip + 1)
        p += Pos(0, 0, tip - 0.4) * extrude(Rectangle(nd.SQ, nd.SQ), 0.4, taper=45) - CZ(0.85, tip - 1, tip + 1)   # конец штыка — усечённая пирамида; отверстие под прежний винт остаётся
        _KESH[zc] = p
    return _KESH[zc]


def privod_p(kto, fi):
    """привод: мотор, переходник и платформа со штыком висят на кронштейне; звёздочка стоит в своём гнезде (в полу или в палубе)"""
    xs, d, z0, z1, n = bs.LOOPS[kto]; zc = bs.ZC_UP if kto == "up" else bs.ZC_LO
    w = lambda p: Pos(xs, bs.YS[kto], bs.Z_ROT) * Rot(0, 0, fi) * Rot(180, 0, 0) * p
    if "vint" not in _KESH: _KESH["vint"] = Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3]
    return {"мотор": w(CZ(k.R_M, -bs.L_MOT, 0)), "переходник": w(nd.perehodnik()), "платформа": w(platforma_p(zc)),
            "венец": Pos(xs, bs.YS[kto], (z0 + z1) / 2) * Rot(0, 0, fi) * zvezd0(), "винты привода": w(_KESH["vint"])}


def pol_p():
    b = bs.pol() - paz_hvost(bs.Y0F, 0.0)
    b += BB(-X_SB[1], X_SB[1], Y_RL[0], Y_RL[1], -0.01, Z_RL)                                           # порог за задней стенкой кронштейна
    for sx in (-1, 1):
        b += BB(*sorted((sx * X_SB[0], sx * X_SB[1])), Y_SB[sx][0], Y_SB[sx][1], -0.01, Z_RL)           # бобышки у боковых стенок
        b += BB(*sorted((sx * X_DS, sx * XE)), 5.2, 9.0, -0.01, bs.ZDK0)                                # опоры палубы у краёв — шире, под винт
        b -= CY(0.85, Y_RL[0] - 1, Y_RL[1] + 1, sx * X_BV, Z_HV)                                        # под задние винты кронштейна
        ym = sum(Y_SB[sx]) / 2
        b -= Pos(sx * (X_SB[0] + X_SB[1]) / 2, ym, Z_HV) * Rot(0, 90, 0) * Cylinder(0.85, X_SB[1] - X_SB[0] + 2)   # под боковые винты
    b += dugi("lo") + CZ(2.6, -0.01, bs.ZDK0, *POST)                                                    # рёбра нижней звёздочки и столбик под продлённую палубу
    add, cut = gnezdo_zv("lo", 0.0); b = b + add - cut                                                  # буртик и круглое гнездо нижней звёздочки
    for x, y in DK_SCR: b -= CZ(0.85, bs.ZDK0 - 4.5, bs.ZDK0 + 1, x, y)
    return b


def paluba_p():
    p = bs.paluba() - paz_hvost(bs.Y0N, bs.ZDK1)
    p += BB(-XE, XE, Y_DKA, bs.Y_DK0 + 0.01, bs.ZDK0, bs.ZDK1) + BB(-X_DKB, X_DKB, Y_DKB, Y_DKA + 0.01, bs.ZDK0, bs.ZDK1)      # продление к моторам
    p -= CZ(R_OKNO, bs.ZDK0 - 1, bs.ZDK1 + 1, bs.LOOPS["lo"][0], bs.YS["lo"])                             # окно: сквозь него опускается барабан платформы нижнего мотора
    add, cut = gnezdo_zv("up", bs.ZDK1); p = p + add - cut                                              # буртик и отверстие под шейку верхней звёздочки
    p += dugi("up", bs.ZDK1 - 0.01)                                                                     # рёбра верхней звёздочки — на палубе
    for x, y in DK_SCR:
        p -= CZ(1.1, bs.ZDK0 - 1, bs.ZDK1 + 1, x, y) + Pos(x, y, bs.ZDK1 - 0.9) * Cone(1.1, 2.0, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))   # потай: головка заподлицо
    return p


def kronshtejn_p():
    """кронштейн лентной сессии без передней стенки + отверстия под 4 боковых винта М2 × 6 с потаем (головки не выступают за гриф)"""
    b = bs.kronshtejn() - BB(-XE - 1, XE + 1, 2.9, bs.SH_Y1 + 1, bs.Z_SH0 - 0.5, Z_SHP)                # передние части боковых стенок — на 0.1 выше
    b -= BB(-bs.X_SW, bs.X_SW, bs.SH_Y0 - 0.01, bs.SH_Y1 + 1, Z_SHP - 1, bs.Z_ST)                       # ПЕРЕДНЕЙ СТЕНКИ (щитка) НЕТ — владелец, 09.12: «стенку надо убрать, а то неудобно будет собирать»: спереди видны звёздочки и ленты, ротор можно довернуть пальцем
    for sx in (-1, 1):
        b -= CY(1.1, bs.Y_BK0 - 1, bs.Y_BK1 + 1, sx * X_BV, Z_HV)
        b -= Pos(sx * X_BV, bs.Y_BK0 - 0.01, Z_HV) * Rot(-90, 0, 0) * Cone(2.0, 1.1, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))
        ym = sum(Y_SB[sx]) / 2
        b -= Pos(sx * (bs.X_SW + XE) / 2, ym, Z_HV) * Rot(0, 90, 0) * Cylinder(1.1, XE - bs.X_SW + 2)
        b -= Pos(sx * (XE + 0.01), ym, Z_HV) * Rot(0, -90 * sx, 0) * Cone(2.0, 1.1, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


def telezhka_p(kto, xc):
    _, d, z0, z1, _ = bs.LOOPS[kto]; y0 = d + R; zd = bs.ZDK1 if kto == "up" else 0.0
    t = bs.telezhka(kto, xc) - BB(xc - 2, xc + 2, y0 + bs.Y_TNG0 - 0.5, y0 + bs.Y_TNG1 + 0.5, zd - bs.TNG - 1, zd)      # прежний прямой шип убран
    return t + _hvost(y0 + Y_DT, zd + 0.01, W_DT / 2 - C_DT, H_DT + 0.01, xc - L_TNG, xc + L_TNG)             # шип «ласточкин хвост» 8 мм


def _potaj(L=L_V):                               # потайной М2: ось по +z от головки (головка в нуле)
    return Cone(1.9, 1.0, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, 0.89, L)


def vinty_kr():
    w = Part()
    for sx in (-1, 1):
        w += Pos(sx * X_BV, bs.Y_BK0, Z_HV) * Rot(-90, 0, 0) * _potaj()
        w += Pos(sx * XE, sum(Y_SB[sx]) / 2, Z_HV) * Rot(0, -90 * sx, 0) * _potaj()
    return w


def vinty_pal():
    w = Part()
    for x, y in DK_SCR: w += Pos(x, y, bs.ZDK1) * Rot(180, 0, 0) * _potaj()                             # потайные, головка заподлицо с палубой
    return w


def lenta_pech(n, dl=0.0, marks=0):
    """лента на n шагов на печать (как ru.lenta_u, но своей длины): плашмя, флажки на концах — А тонкий, Б с колышком; зарубки — на кромке без флажков"""
    l0 = n * P; xf = ru.X_F
    t = BB(-xf, l0 + xf, -W_L / 2, W_L / 2, 0, T)
    for i in range(-1, n + 1):
        t -= BB((i + 0.5) * P - lk.HOLE_S / 2, (i + 0.5) * P + lk.HOLE_S / 2, -lk.HOLE_Y / 2, lk.HOLE_Y / 2, -1, T + 1)
    t += ru._kosynka(0.01) + Pos(l0, 0, 0) * mirror(ru._kosynka(0.01), about=Plane.YZ)
    fa = BB(-xf, xf, W_L / 2 - 0.01, ru.Y_F1, 0, T) - CZ(ru.R_PIL, -1, T + 1, 0, ru.Y_V)
    fb = BB(-xf, xf, W_L / 2 - 0.01, ru.Y_F1, 0, ru.T_FB) + BB(-xf, xf, ru.Y_P0, ru.Y_F1, ru.T_FB - 0.01, ru.H_BL) - CZ(ru.R_PIL, -1, ru.H_BL + 1, 0, ru.Y_V)
    t += fa + Pos(l0, 0, 0) * fb
    for m in range(marks):
        x = l0 / 2 + 2.0 * (m - (marks - 1) / 2)
        t -= BB(x - 0.4, x + 0.4, -W_L / 2 - 1, -W_L / 2 + 0.6, -1, T + 1)
    return scale(t, (1 + dl / l0, 1, 1)) if dl else t


def rolik0(): return CZ(R, 0, W_L) - CZ(k4.R_SV, -1, W_L + 1)


if __name__ == "__main__":
    for d_ in (A_, S_): os.makedirs(d_, exist_ok=True)

    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0

    o, dk, kr = pol_p(), paluba_p(), kronshtejn_p()
    vk, vp = vinty_kr(), vinty_pal()
    rl = {q: bs.roliki(q) for q in bs.LOOPS}
    stat = {"пол": o, "палуба": dk, "кронштейн": kr}
    bad = 0
    for a_, b_ in (("пол", "палуба"), ("пол", "кронштейн"), ("палуба", "кронштейн")):
        v = iv(stat[a_], stat[b_])
        if v > 0.01: bad += 1; print("  %s × %s %.3f" % (a_, b_, v))
    # ---- винты сидят в деталях и не лезут в чужое
    for nm, w, rezba, skvoz, n_ in (("винты кронштейна", vk, "пол", "кронштейн", 4), ("винты палубы", vp, "пол", "палуба", 4)):
        for m, part in stat.items():
            v = iv(w, part)
            if m not in (rezba, skvoz) and v > 0.005: bad += 1; print("  %s × %s %.3f" % (nm, m, v))
            if m == rezba and v < 2.0 * n_: bad += 1; print("  %s: мало резьбы в детали «%s» (%.2f мм³ на %d винта)" % (nm, m, v, n_))   # винт Ø2 в отверстии Ø1.7: 0.87 мм³ на мм резьбы
            if m == skvoz and v > 0.05: bad += 1; print("  %s задевают «%s» (%.3f) — отверстие должно быть свободным" % (nm, m, v))
        gol = Part()                                                                                    # под потайной головкой должен быть материал: слой вокруг потая (он на 0.1 шире головки)
        if skvoz == "палуба":
            for x, y in DK_SCR: gol += Pos(x, y, bs.ZDK1) * Rot(180, 0, 0) * (Cone(2.3, 1.4, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cone(2.1, 1.2, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        else:
            for sx in (-1, 1):
                kol = Cone(2.3, 1.4, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cone(2.1, 1.2, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN))
                gol += Pos(sx * X_BV, bs.Y_BK0, Z_HV) * Rot(-90, 0, 0) * kol + Pos(sx * XE, sum(Y_SB[sx]) / 2, Z_HV) * Rot(0, -90 * sx, 0) * kol
        f_ = iv(gol, stat[skvoz]) / gol.volume
        if f_ < 0.85: bad += 1; print("  %s: под головками материала %.0f%%" % (nm, 100 * f_))
    xa = TRAVEL + 0.1
    poses = [(-TRAVEL, TRAVEL), (0.0, 0.0), (TRAVEL, -TRAVEL), (xa, -xa), (-xa, -xa), (xa, xa), (10.0, -14.0), (-6.0, 17.0)]
    mind = {}
    def md(key, a, b):
        dd = a.distance_to(b)
        if key not in mind or dd < mind[key][0]: mind[key] = (dd,)
    for xn, xf in poses:
        d = {}
        for q, xc in (("up", xn), ("lo", xf)):
            pv = privod_p(q, bs.faza(q, xc)); ua, ub = bs.uzly(q, xc)
            d[q] = dict(pv, лента=bs.lenta(q, xc), тележка=telezhka_p(q, xc), флажокА=ua, флажокБ=ub, винт=bs.vint(q, xc), ролики=rl[q])
        for q in bs.LOOPS:
            w = d["lo" if q == "up" else "up"]
            for nh in ("тележка", "флажокА", "флажокБ", "винт", "лента"):
                for n, part in list(stat.items()) + [("ролики", d[q]["ролики"]), ("мотор", d[q]["мотор"]), ("платформа", d[q]["платформа"]), ("переходник", d[q]["переходник"]),
                                                     ("венец", d[q]["венец"]), ("чужие ролики", w["ролики"]), ("чужая лента", w["лента"]), ("чужая тележка", w["тележка"]),
                                                     ("чужой мотор", w["мотор"]), ("чужая платформа", w["платформа"]), ("чужой венец", w["венец"]), ("чужой флажок Б", w["флажокБ"]),
                                                     ("винты кронштейна", vk), ("винты палубы", vp)]:
                    if nh == "лента" and n in ("ролики", "венец"): continue
                    v = iv(d[q][nh], part)
                    if v > 0.005: bad += 1; print("  %s x=%+.1f/%+.1f %s × %s %.3f" % (q, xn, xf, nh, n, v))
            for n in ("платформа", "венец", "ролики", "переходник", "мотор", "винты привода"):
                for m, part in list(stat.items()) + [("винты кронштейна", vk), ("винты палубы", vp)]:
                    v = iv(d[q][n], part)
                    if v > 0.005 and not (n == "ролики" and m in ("пол", "палуба")): bad += 1; print("  %s %s × %s %.3f" % (q, n, m, v))
            v = iv(d[q]["тележка"], d[q]["лента"]) + iv(d[q]["тележка"], d[q]["флажокА"]) + iv(d[q]["тележка"], d[q]["флажокБ"])
            if v > 0.005: bad += 1; print("  %s тележка × своя лента/флажки %.3f" % (q, v))
            # зазоры
            md(("лента " + q, "пол (рёбра, дуги, бобышки)"), d[q]["лента"], o)
            md(("лента " + q, "палуба"), d[q]["лента"], dk)
            md(("лента " + q, "кронштейн"), d[q]["лента"], kr)
            md(("венец " + q, "пол"), d[q]["венец"], o)
            md(("платформа " + q, "пол"), d[q]["платформа"], o)
            md(("платформа " + q, "палуба"), d[q]["платформа"], dk)
            md(("венец " + q, "палуба"), d[q]["венец"], dk)
            md(("платформа " + q, "венец " + q), d[q]["платформа"], d[q]["венец"])
            v = iv(d[q]["платформа"], d[q]["венец"])
            if v > 0.005: bad += 1; print("  %s x=%+.1f платформа × звёздочка %.3f" % (q, xn if q == "up" else xf, v))
            md(("тележка " + q, "кронштейн"), d[q]["тележка"], kr)
            md(("тележка " + q, "палуба" if q == "up" else "пол"), d[q]["тележка"], dk if q == "up" else o)
            md(("тележка " + q, "винты палубы"), d[q]["тележка"], vp)
            md(("лента " + q, "винты палубы"), d[q]["лента"], vp)
            md(("лента " + q, "винты кронштейна"), d[q]["лента"], vk)
            md(("флажки " + q, "пол"), d[q]["флажокБ"] + d[q]["флажокА"], o)
            md(("флажки " + q, "палуба"), d[q]["флажокБ"] + d[q]["флажокА"], dk)
        md(("тележка up", "тележка lo"), d["up"]["тележка"], d["lo"]["тележка"])
        md(("лента up", "лента lo"), d["up"]["лента"], d["lo"]["лента"])
    # ---- сборка: звёздочка надевается на свою ось сверху зубьями между рёбрами (нижняя — до палубы); потом сверху приходит мотор с платформой
    for q in bs.LOOPS:
        ug = rebra_ugly(q); pv = privod_p(q, ug[0])                                                      # зубья под 22.5° + 45°·j от первого ребра → рёбра посередине между зубьями
        ven = pv["венец"]; mot = pv["платформа"] + pv["переходник"] + pv["мотор"]
        worst = 0.0; worst_m = 0.0
        for dz in (0.0, 1.0, 2.0, 4.0, 6.0, 9.0, 12.0):
            worst = max(worst, iv(Pos(0, 0, dz) * ven, o) + (iv(Pos(0, 0, dz) * ven, dk) if q == "up" else 0.0))
            worst_m = max(worst_m, iv(Pos(0, 0, dz) * mot, o) + iv(Pos(0, 0, dz) * mot, dk) + iv(Pos(0, 0, dz) * pv["платформа"], ven))
        if worst > 0.005: bad += 1; print("  звёздочка %s НЕ НАДЕВАЕТСЯ на ось мимо рёбер: %.3f" % (q, worst))
        if worst_m > 0.005: bad += 1; print("  мотор %s НЕ ОПУСКАЕТСЯ на звёздочку: %.3f" % (q, worst_m))
        print("рёбра %s: углы %s, охват %.1f°…%.1f°" % (q, ", ".join("%.1f°" % a for a in ug), *_wrap(q)))
    if iv(privod_p("lo", 0.0)["венец"], Pos(0, 0, -3.0) * dk) < 0.01: bad += 1; print("  нижняя звёздочка проходит в окно палубы — не должна")
    rows = []; malo = 0
    FITS = {("венец lo", "пол"): "звёздочка в гнезде пола: лежит на буртике, шейка в гнезде 0.2 на сторону; пазы рёбер 0.5", ("венец up", "палуба"): "звёздочка в отверстии палубы: лежит на буртике, шейка 0.2 на сторону; пазы рёбер 0.5",
            ("платформа up", "венец up"): "квадратный штык платформы в гнезде звёздочки, 0.15 на сторону; по оси 0.25", ("платформа lo", "венец lo"): "квадратный штык платформы в гнезде звёздочки, 0.15 на сторону; по оси 0.25",
            ("тележка up", "палуба"): "тележка стоит на палубе, шип «ласточкин хвост» в пазу, 0.2", ("тележка lo", "пол"): "тележка стоит на полу, шип «ласточкин хвост» в пазу, 0.2",
            ("тележка up", "винты палубы"): "тележка едет над потайным винтом, головка заподлицо с палубой", ("лента up", "винты палубы"): "лента над потайным винтом, 0.4 над палубой",
            ("лента up", "пол (рёбра, дуги, бобышки)"): "прижимные рёбра, 0.35", ("лента lo", "пол (рёбра, дуги, бобышки)"): "прижимные рёбра, 0.35; лента над полом 0.7",
            ("лента up", "палуба"): "прижимные рёбра на палубе, 0.35; лента на ребре над палубой, 0.4", ("лента lo", "палуба"): "лента под палубой, 0.4", ("флажки up", "палуба"): "флажки над палубой",
            ("флажки lo", "пол"): "флажки над полом"}
    for key, (dd,) in sorted(mind.items(), key=lambda kv: kv[1][0]):
        why = FITS.get(key, ""); ok = dd >= 0.49 or bool(why); malo += not ok
        rows.append("| %s | %s | %.2f | %s | %s |" % (key[0], key[1], dd, why or "зазор", "да" if ok else "**НЕТ**"))
        if not ok: print("  МАЛО: %s — %s %.2f" % (key[0], key[1], dd))
    open(os.path.join(HERE, "zazory.md"), "w", encoding="utf-8").write(
        "# Зазоры: блок на две тележки с лентой\n\nПравило: у подвижного ≥ 0.5 мм; меньше — только там, где так задумано (графа «Что это»).\n\n"
        "| Деталь | Деталь | Мин. расстояние, мм | Что это | Годится |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    tb = telezhka_p("up", 0).bounding_box(); tf = telezhka_p("lo", 0).bounding_box()
    print("ЛЕНТА, БЛОК НА 2 ТЕЛЕЖКИ ПОД ПЕЧАТЬ: %s (%d наборов положений), зазоров меньше 0.5 без причины — %d | %.1f × 52 мм (два блока на 4 пальца — %.1f) | "
          "площадки %.1f, верх мотора %.2f, верх кронштейна %.2f | петли %d и %d шагов (%.1f и %.1f мм) | между тележками %.2f"
          % ("ЧИСТО" if not bad else "%d проблем" % bad, len(poses), malo, bs.Y_MIR - bs.Y_FL0, 2 * (bs.Y_MIR - bs.Y_FL0), bs.Z_P1, bs.Z_ST, bs.Z_ST + 2.5,
             bs.N_UP, bs.N_LO, bs.N_UP * P, bs.N_LO * P, bs.GAP))
    # ---- сборка для сцены
    exp = {"pol": o, "paluba": dk, "kronshtejn": kr, "vinty_kronshtejna": vk, "vinty_paluby": vp}
    for q in bs.LOOPS:
        pv = privod_p(q, bs.faza(q, 0.0)); ua, ub = bs.uzly(q, 0.0)
        exp.update({q + "_motor": pv["мотор"], q + "_perehodnik": pv["переходник"], q + "_platforma": pv["платформа"], q + "_venec": pv["венец"], q + "_vinty_privoda": pv["винты привода"],
                    q + "_roliki": rl[q], q + "_lenta": bs.lenta(q, 0.0) + ua + ub, q + "_tel": telezhka_p(q, 0.0), q + "_vint": bs.vint(q, 0.0)})
    for n, p in exp.items(): export_stl(p, os.path.join(A_, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    # ---- печать
    NP = cv.na_pechat; UP = (180, 0, 0); G = 3.0
    krup = [[("pol", NP(o))], [("kronshtejn_vverh_nogami", NP(kr, UP))], [("paluba", NP(dk))]]          # крупные — слой 0.2
    melk = [[("telezhka_blizhnyaya", NP(telezhka_p("up", 0), UP)), ("telezhka_dalnyaya", NP(telezhka_p("lo", 0), UP))],                       # мелкие — слой 0.12, как столы 152 и 164
            [("perehodnik", NP(nd.perehodnik()))] * 2 + [("platforma_korotkaya_verhnyaya_lenta", NP(platforma_p(bs.ZC_UP))), ("platforma_dlinnaya_nizhnyaya_lenta", NP(platforma_p(bs.ZC_LO)))],
            [("zvezdochka", NP(zvezd0(), UP))] * 2 + [("rolik", NP(rolik0()))] * 4]                          # звёздочки — зубьями на стол, шейкой вверх
    lenty = [[("lenta_%d_shagov_%s_zarubok_%d" % (n, nm, mk), NP(lenta_pech(n, dl, mk))) for dl, mk, nm in lk.VAR] for n in (bs.N_UP, bs.N_LO)]

    def stol(grp, fn, wmax=175.0):
        items = []; yy = 0.0; mesto = []
        for g_ in grp:
            xx = 0.0; hh = 0.0
            for n, p in g_:
                b = p.bounding_box(); w, h = b.max.X - b.min.X, b.max.Y - b.min.Y
                if xx and xx + w > wmax: xx = 0.0; yy += hh + G; hh = 0.0
                items.append(("%s_%02d" % (n, len(items) + 1), Pos(xx + w / 2, yy + h / 2, 0) * p)); mesto.append((n, round(xx + w / 2, 1), round(yy + h / 2, 1), round(w, 1), round(h, 1)))
                xx += w + G; hh = max(hh, h)
            yy += hh + G
        cv.stol_3mf(os.path.join(S_, fn + ".3mf"), items)
        c = Compound(children=[p for _, p in items]); export_stl(c, os.path.join(S_, fn + ".stl"), tolerance=0.005, angular_tolerance=0.05); sb = c.bounding_box()
        print("стол %s: %.0f × %.0f мм, высота %.1f мм, объектов %d" % (fn, sb.max.X - sb.min.X, sb.max.Y - sb.min.Y, sb.max.Z - sb.min.Z, len(items)))
        return mesto, [sb.max.X - sb.min.X, sb.max.Y - sb.min.Y, sb.max.Z - sb.min.Z]

    m1, s1 = stol(krup, "STOL_lenta_blok2_PLA_krupnye"); m3, s3 = stol(melk, "STOL_lenta_blok2_PLA_melkie")
    for fn in ("STOL_lenta_blok2_PLA.3mf", "STOL_lenta_blok2_PLA.stl"):
        if os.path.exists(os.path.join(S_, fn)): os.remove(os.path.join(S_, fn))
    stack = [[it] for g_ in lenty for it in g_]                                                         # ленты — одна под другой
    m2, s2 = stol(stack, "STOL_lenta_blok2_lenty_PETG")
    json.dump({"loops": {q: dict(xs=bs.LOOPS[q][0], ys=bs.YS[q], yr=bs.LOOPS[q][1], z0=bs.LOOPS[q][2], z1=bs.LOOPS[q][3], n=bs.LOOPS[q][4], rebra=rebra_ugly(q)) for q in bs.LOOPS},
               "Y0N": bs.Y0N, "Y0F": bs.Y0F, "Y_FL0": bs.Y_FL0, "Y_MIR": bs.Y_MIR, "Y_DK": [bs.Y_DK0, bs.Y_DK1], "ZDK": [bs.ZDK0, bs.ZDK1], "Z_P1": bs.Z_P1, "Z_ST": bs.Z_ST, "Z_ROT": bs.Z_ROT,
               "Z_SH0": bs.Z_SH0, "DK_SCR": DK_SCR, "X_BV": X_BV, "Z_HV": Z_HV, "Y_SB": {str(a): b for a, b in Y_SB.items()}, "Y_RL": Y_RL, "Z_RL": Z_RL, "Y_BK0": bs.Y_BK0, "RW1": RW1,
               "X_RO": bs.X_RO, "XE": XE, "mesto_krup": m1, "stol_krup": s1, "mesto_melk": m3, "stol_melk": s3, "mesto_lenty": m2, "stol_lenty": s2}, open(os.path.join(A_, "param.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("готово: asm, stl")
