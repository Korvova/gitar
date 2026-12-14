# -*- coding: utf-8 -*-
# КРЕПЛЕНИЕ И ОПОРЫ ДОСКИ-КЛАВИШИ В БЛОКЕ НА ЧЕТЫРЕ ТЕЛЕЖКИ (14.12.2026).
# 1) Владелец на вопрос, перенести ли крепление из макета в блок: «Да, перенеси».
#    В макете одного узла (3-0/dizajn/provodka/maket.py, выбор и идеи владельца 12–13.12): язычок доски продлён вниз и расширен влево, в нём щель;
#    спереди, между ветвями ленты, сквозь щель в бобышку вкручен болт М2 × 8, на болте втулка с буртиком; язычок стоит в пазу между двумя столбиками
#    с клиньями-упорами («пазы, куда вставляется язычок от балки; сборка простая, как автомат Калашникова»).
# 2) Владелец, посмотрев блок (в сцене он сам убрал у одной опоры шип с упором и закрыл паз в торце доски): «да, надо сделать максимально просто,
#    чтобы балку просто сверху положил и она там была, без всяких корявых выступов; просто один под наклоном, и у балки наклон — чтобы щелчок
#    по кнопке был». Поэтому у опор доски больше нет шипов, упоров и гребней, а у доски — пазов в торцах:
#   опора          — одна наклонная площадка: её верхняя кромка лежит на оси качания доски (y −4,6 от оси ленты, z 18,65), от кромки площадка уходит
#                    вперёд вниз под 5°. Так на обеих боковинах и на держателях кнопок (колонна крайнего узла, козырьки средней пары). В наброске
#                    владельца наклон около 4°; взято 5°, чтобы доска не ложилась на площадку раньше, чем кнопка дойдёт до упора, даже в худшем случае;
#   доска          — без пазов в торцах; низ у неё со скосом к переднему краю, как и был. Кладётся сверху: язычок входит между столбиками;
#                    от ухода вперёд и вбок доску держат столбики с клиньями, от подъёма — втулка на болте.
# 3) Владелец 14.12: «Доска-клавиша норм будет стоять? она не будет хлюпка, не сорвётся, не будет дёргаться, крутиться? По факту в идеале мы должны
#    вставить, закрутить, и она должна только щёлкаться, а не болтаться хлюпко». Расчёт (platforma_11_lyufty.py) показал: без упоров в торцах
#    доску вперёд ничто не держит на нужной высоте, а кнопка в ответ на нажатие толкает её именно вперёд. На предложение — «Да, сделай зацеп»:
#   зацеп          — ступенька H_ZAC вдоль всей задней нижней кромки доски, от задней грани до оси качания (0,4 мм; доска печатается на задней
#                    грани, это два первых слоя). Заходит за кромку опор на обеих боковинах: там задний срез опоры прямой, от самой кромки,
#                    с подрезом PODREZ. Кнопка сама прижимает доску зацепом к боковинам — упор на концах доски, в 50 мм друг от друга;
#   опоры держателей — задний срез на OTST дальше кромки: они только несут доску, вперёд её не держат (иначе три упора спорят между собой).
# Крепление (как и раньше): доска с язычком и щелью — по maket.klavisha(); втулка и болт — maket.vtulka(), maket.bolt(); правый столбик — как
# в макете, от пола, от полки кнопки; бобышка с левым столбиком — консоль от полки кнопки: низ на 4,8 (под ней жгут проводов до 4,5), тыл на y −9,6
# (за ним у крайних узлов вращаются фланцы моторов, с y −9,95); полка кнопки спереди короче на 0,5 мм.
# Чужие файлы не меняются: модули provodka и remni только читаются из КОПИИ репозитория. В копии нужна заглушка 3-0/remni/cep_plashmya/cep_v2.py
# (в git этой папки нет; из неё берётся только сборка столов 3mf, здесь она не нужна) — скрипт создаёт пустую, если её нет.
# Проверка здесь же: доска в покое, при щелчке, на упоре кнопки и в худшем случае — против держателей, боковин, втулки, болта и кнопки; тележка
# у обоих краёв хода, висящая и нажатая, — против боковин и держателей. Пересечений быть не должно. Люфты доски — platforma_11_lyufty.py.
# Вход: корень копии репозитория (в нём 3-0/dizajn/provodka и 3-0/remni). Выход: stl_platforma/kreplenie/*.stl и param.json.
# Запуск: python platforma_10_kreplenie.py <корень копии>      потом: python platforma_9_klavishi.py <provodka/blok> stl_platforma/kreplenie
import os, sys, json, math
sys.dont_write_bytecode = True
ROOT = sys.argv[1]; PRV = os.path.join(ROOT, "3-0", "dizajn", "provodka"); ZAG = os.path.join(ROOT, "3-0", "remni", "cep_plashmya")
if not os.path.exists(os.path.join(ZAG, "cep_v2.py")): os.makedirs(ZAG, exist_ok=True); open(os.path.join(ZAG, "cep_v2.py"), "w", encoding="utf-8").write("# заглушка: сборка столов 3mf здесь не нужна\n")
sys.path.insert(0, PRV)
import klavisha_proba as kp, blok as bl, maket as mk
from build123d import *
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "stl_platforma", "kreplenie"); os.makedirs(OUT, exist_ok=True)
ZB, YB = 4.8, -9.6                                                # низ консоли (жгут проводов до 4,5) и её тыл (фланцы моторов с y −9,95)
XL0, XL1 = mk.XY3 - mk.ZAZ_N - mk.NAP_W, mk.XY3 - mk.ZAZ_N        # левый столбик: x −13,7…−12,2
UGOL = 5.0; K_NAK = math.tan(math.radians(UGOL))                  # наклон опорной площадки доски
Z_MOST, Y_MOST = 17.4, 0.5                                        # мостик, замыкающий перемычку над окном боковины: верх (под передней стенкой нажатой тележки) и заход в столб
H_ZAC, PODREZ, OTST = 0.9, 8.0, 0.15                              # зацеп доски: высота (0 — без зацепа, как в заходе 14); подрез заднего среза опоры боковины, град; отступ среза опор на держателях
K_POD = math.tan(math.radians(PODREZ))


def naklon(x0, x1, zb, yf):
    """Опора доски на держателе — одна наклонная площадка на основании высотой zb: от оси качания (y = Y_OS, z = Z0) площадка идёт вперёд вниз под UGOL,
    пока не дойдёт до zb или до yf. С зацепом у доски задний срез вертикальный, на OTST дальше оси качания: зацеп проходит мимо, опора только несёт
    доску. Без зацепа (H_ZAC = 0, как в заходе 14) кромка лежит на самой оси, сзади срез под 45° до задней грани гребней."""
    ym = kp.Y_OS + (kp.Z0 - zb) / K_NAK
    per = [(ym, zb)] if ym <= yf else [(yf, zb), (yf, kp.Z0 - K_NAK * (yf - kp.Y_OS))]
    if H_ZAC <= 0: return kp.prizma([(kp.Y_GR, zb)] + per + [(kp.Y_OS, kp.Z0), (kp.Y_GR, kp.Z0 - (kp.Y_OS - kp.Y_GR))], x0, x1)
    y0 = kp.Y_OS + OTST; return kp.prizma([(y0, zb)] + per + [(y0, kp.Z0 - K_NAK * OTST)], x0, x1)


def opora_bok(x0, x1):
    """Опора доски на боковине — подъём над пластиной с наклонной площадкой: кромка на оси качания, от неё площадка сходит под UGOL к Z_BD и дальше
    идёт ровно. С зацепом задний срез прямой, от самой кромки вниз, с подрезом PODREZ: за кромку заходит зацеп доски и упирается в неё (кнопка толкает
    доску вперёд). Без зацепа — как в заходе 14."""
    if H_ZAC <= 0: return kp.kub(x0, x1, kp.Y_GR, kp.Y_P, bl.Z_BK, bl.Z_BD) + naklon(x0, x1, bl.Z_BD, kp.Y_P)
    ym = kp.Y_OS + (kp.Z0 - bl.Z_BD) / K_NAK
    return kp.prizma([(kp.Y_OS + (kp.Z0 - bl.Z_BK) * K_POD, bl.Z_BK), (kp.Y_P, bl.Z_BK), (kp.Y_P, bl.Z_BD), (ym, bl.Z_BD), (kp.Y_OS, kp.Z0)], x0, x1)


def bokovina(s):
    """Боковина блока (как blok.bokovina): пластина 1,5 мм в габарите 52 с окнами под концы лент; под каждой доской — подъём с наклонной площадкой.
    Шипов в торцы досок и упоров больше нет. Перемычка над окном замкнута (14.12, владелец: «я бы замкнул… чтобы этот штырь не был не замкнут, а то
    будет хлюпко»): в blok.bokovina перед перемычкой была щель до самого верха и перемычка торчала свободным концом; здесь щели нет, от переднего
    конца перемычки к столбу идёт мостик высотой до Z_MOST — выше нельзя, над ним у края хода проходит передняя стенка нажатой тележки."""
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, bl.Y_A + 0.3, bl.Y_B - 0.3, kp.Z_POL, bl.Z_BK)
    for _, ya, r in bl.UZLY:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D
        plus = opora_bok(x0, x1) + kp.kub(x0, x1, kp.Y_P - 0.01, bl.OK_Y1 + Y_MOST, bl.OK_Z1, Z_MOST)                                                                    # подъём с площадкой и мостик к столбу
        minus = kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), bl.OK_Y0, bl.OK_Y1, bl.OK_Z0, bl.OK_Z1)                                                                # только окно: щели над ним больше нет
        b = b + bl.na_mesto(plus, ya, r) - bl.na_mesto(minus, ya, r)
    return b


def klavisha_osnova():
    """Доска как klavisha_proba.klavisha(), но без пазов в торцах под шипы: палка, паз вдоль задней грани под зуб тележки, скос низа к переднему краю.
    Снизу вдоль всей задней кромки — зацеп: ступенька от задней грани до оси качания, высотой H_ZAC; ею доска упирается в кромку опор на боковинах."""
    xl = kp.X_D + 0.1
    b = kp.kub(-kp.X_D, kp.X_D, kp.Y_Z, kp.Y_P, kp.Z0, kp.Z1) + kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, kp.Z_PLN, kp.Z0)
    if H_ZAC > 0: b += kp.kub(-kp.X_D, kp.X_D, kp.Y_Z, kp.Y_OS, kp.Z0 - H_ZAC, kp.Z0 + 0.01)
    b -= kp.prizma([(kp.Y_Z - 0.05, kp.Z_PZ0), (kp.Y_Z + kp.PZ_GL, kp.Z_PZD), (kp.Y_Z + kp.PZ_GL, kp.Z_PZ1), (kp.Y_Z - 0.05, kp.Z_PZ1)], -xl, xl)
    return b - kp.prizma([(kp.Y_SKN, kp.Z0 - 0.02), (kp.Y_P + 0.05, kp.Z0 - 0.02), (kp.Y_P + 0.05, kp.z_niz(kp.Y_P + 0.05)), (kp.Y_SKN, kp.Z0)], -xl, xl)


def klavisha():
    """Доска блока: основа без пазов в торцах плюс язычок с щелью и «ботиком» — как maket.klavisha()."""
    b = klavisha_osnova() + kp.kub(mk.XY3, kp.PL_X0 + 0.01, kp.Y_Z, kp.Y_Z + kp.PL_T, mk.Z_UT3, mk.Z_SH3)                              # расширение влево
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, mk.Z_UT3, kp.Z_PLN + 0.01)                                             # язычок ниже палки
    b += kp.kub(mk.XY3, kp.PL_X1, kp.Y_Z, mk.Y_UT3, mk.Z_B3, mk.Z_UT3 + 0.01)                                                        # «ботик»
    b -= kp.kub(mk.X3 - mk.SH3, mk.X3 + mk.SH3, kp.Y_Z - 1, kp.Y_Z + kp.PL_T + 1, mk.Z3 - mk.SH3, mk.Z3 + mk.SH3)                     # щель под втулку
    yf = kp.Y_Z + kp.PL_T
    for s_, xe in ((1, mk.XY3), (-1, kp.PL_X1)):
        b -= kp.stolb([(xe - s_ * 0.01, yf - mk.FAS), (xe - s_ * 0.01, yf + 0.01), (xe + s_ * mk.FAS, yf + 0.01)], mk.Z_B3 - 0.1, mk.NAP_ZT + 0.8)   # скошенные передние рёбра — под клинья столбиков
        b -= bl.prizma_y([(xe - s_ * 0.01, mk.Z_B3 - 0.01), (xe + s_ * mk.ZAH, mk.Z_B3 - 0.01), (xe - s_ * 0.01, mk.Z_B3 + mk.ZAH)], kp.Y_Z - 1, yf + 1)   # заходные фаски снизу по бокам
    return b - kp.prizma([(kp.Y_Z - 0.01, mk.Z_B3 - 0.01), (kp.Y_Z + 0.7, mk.Z_B3 - 0.01), (kp.Y_Z - 0.01, mk.Z_B3 + 0.7)], mk.XY3 - 0.1, kp.PL_X1 + 0.1)   # фаска снизу сзади: сама отжимает шток кнопки


def kreplenie():
    """Что добавляется к держателю узла А (в его осях): консоль с бобышкой под болт, левый столбик на ней, правый столбик от пола."""
    nap = mk.napravlyayushchie()
    lev = nap & kp.kub(-40, -8, -40, 20, ZB, 40)                  # левый столбик макета — только то, что выше жгута
    prav = nap & kp.kub(-8, 20, -40, 20, 0, 40)                   # правый — как в макете
    konsol = kp.kub(XL0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.NAP_ZT) + kp.kub(mk.BOB_X0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.BOB_Z)
    return konsol + lev + prav


def vyrez(): return kp.kub(mk.XY3 - 0.3, kp.PL_X1 + 0.5, mk.BOB_Y, kp.Y_POLKA + 0.1, kp.Z_POL, kp.Z_POLKA + 0.1)       # полка кнопки спереди короче: туда отходит язычок


def otv(): return mk.cy(0.85, YB - 1.0, mk.BOB_Y + 0.5, mk.X3, mk.Z3)                                                # Ø1,7 под М2, насквозь


def kozyryok(x0, x1):
    """Опора задней кромки доски А посередине пары (стоит на стенке кнопки узла Б) — как klavisha_proba.kozyryok, но вместо гребня наклонная площадка."""
    ya, yb = 2 * kp.Y_SR - kp.Y_K2, 2 * kp.Y_SR - kp.Y_ST; yg = kp.Y_OS + kp.Z0 - kp.Z_ST                                             # стенка Б в осях А; перёд опоры
    b = kp.kub(x0, x1, ya, yb, kp.Z_KAR, kp.Z_ST) + naklon(x0, x1, kp.Z_ST, yg)
    yz = kp.Y_GR if H_ZAC <= 0 else kp.Y_OS + OTST                                                                                   # задний срез опоры
    if ya > yz + 0.01: b += kp.prizma([(ya, kp.Z_ST - (ya - yz)), (yz, kp.Z_ST), (ya, kp.Z_ST)], x0, x1)                             # нависание назад
    if yg > yb + 0.01: b += kp.prizma([(yb, kp.Z_ST - (yg - yb)), (yg, kp.Z_ST), (yb, kp.Z_ST)], x0, x1)                             # нависание вперёд
    return b


def derzhatel_kraj():
    """держатель крайнего узла: стенка кнопки, колонна с наклонной площадкой под доску, крепление доски"""
    x0 = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35; x1 = x0 + 2.5
    return kp.stenka() + kp.kub(x0, x1, -6.2, -3.5, kp.Z_POL, kp.Z_ST) + naklon(x0, x1, kp.Z_ST, -3.5) - vyrez() + kreplenie() - otv()


def derzhatel_para():
    """держатель средней пары: две стенки кнопок, над каждой опора-площадка соседней доски, крепление у обоих узлов (узел Б — узел А, повёрнутый на 180°)"""
    return (kp.stenka() + kp.B_(kp.stenka()) + kozyryok(2.0, 8.0) + kp.B_(kozyryok(2.0, 8.0)) - vyrez() - kp.B_(vyrez()) + kreplenie() + kp.B_(kreplenie()) - otv() - kp.B_(otv()))


if __name__ == "__main__":
    kl0 = klavisha(); vt, bt = mk.vtulka(), mk.bolt(); dk, dp = derzhatel_kraj(), derzhatel_para(); kn, sht = kp.knopka(); bL, bP = bokovina(-1), bokovina(1)
    pozy = (("в покое", -kp.A0), ("доска ровно", 0.0), ("щелчок", kp.TH - kp.A0), ("упор кнопки", kp.TH_M - kp.A0), ("худший случай", kp.TH_K - kp.A0))
    print("ДЕТАЛИ: доска — тел %d, %.1f × %.1f × %.1f мм, пазов в торцах нет; держатель крайнего узла — тел %d; держатель пары — тел %d; боковины — тел %d и %d; втулка Ø%.1f с буртиком Ø%.1f; болт М2 × %.0f"
          % (len(kl0.solids()), kl0.bounding_box().size.X, kl0.bounding_box().size.Y, kl0.bounding_box().size.Z, len(dk.solids()), len(dp.solids()), len(bL.solids()), len(bP.solids()), 2 * mk.R_VT, 2 * mk.R_BT, mk.V3_L))
    print("опора доски: наклонная площадка %.0f°, верхняя кромка на оси качания y %.1f, z %.2f; на боковинах площадка сходит к %.2f на y %.2f; доска от покоя до упора кнопки поворачивается на %.2f°, в худшем случае на %.2f° (от ровного — %.2f°)"
          % (UGOL, kp.Y_OS, kp.Z0, bl.Z_BD, kp.Y_OS + (kp.Z0 - bl.Z_BD) / K_NAK, math.degrees(kp.TH_M), math.degrees(kp.TH_K), math.degrees(kp.TH_K - kp.A0)))
    print("зацеп доски: ступенька %.1f × %.1f мм вдоль всей задней нижней кромки (y %.1f…%.1f, низ на %.2f); задний срез опор боковин — от кромки, подрез %.0f°; у опор держателей срез на y %.2f (на %.2f дальше кромки), до колонны под зацепом %.2f мм"
          % (kp.Y_OS - kp.Y_Z, H_ZAC, kp.Y_Z, kp.Y_OS, kp.Z0 - H_ZAC, PODREZ, kp.Y_OS + OTST, OTST, kp.Z0 - H_ZAC - kp.Z_ST))
    print("перемычка над окном боковины замкнута: мостик y %.1f…%.1f, z %.1f…%.1f (толщина %.1f мм, вместе с перемычкой окно — замкнутая рамка)" % (kp.Y_P, bl.OK_Y1 + Y_MOST, bl.OK_Z1, Z_MOST, Z_MOST - bl.OK_Z1))
    print("консоль с бобышкой: x %.1f…%.1f, y %.1f…%.1f, z %.1f…%.1f (бобышка до %.1f); под ней жгут проводов до 4,5; за ней фланец мотора с y −9,95 (зазор %.2f); резьбы в бобышке %.1f мм"
          % (XL0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.NAP_ZT, mk.BOB_Z, YB + 9.95, mk.BOB_Y - YB))
    plohoe = 0; kr = kreplenie(); krB = kp.B_(kreplenie())
    for imya, d, dob in (("держатель крайнего узла", dk, (("крепление (консоль и столбики)", kr, 0.15),)), ("держатель пары", dp, (("крепление своего узла", kr, 0.15), ("крепление соседнего узла", krB, 0.15)))):
        for pz, th in pozy:
            kl = kp.nazhat(kl0, th)
            for im2, b in ((imya, d), ("боковина левая", bL), ("боковина правая", bP)):                  # доска лежит на кромках площадок — касание по замыслу, поэтому тут только объём пересечения
                v = kp.per(kl, b); ok = v < 5e-3; plohoe += not ok
                if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3%s" % (pz, im2, v, "" if ok else "   <-- ПЛОХО"))
            for im2, b, nado in dob + (("втулка", vt, 0.1), ("болт", bt, 0.1), ("корпус кнопки", kn, 0.1)):
                v = kp.per(kl, b); r = kl.distance_to(b); ok = v < 5e-3 and r >= nado - 1e-6; plohoe += not ok
                if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3, зазор %.2f мм%s" % (pz, im2, v, r, "" if ok else "   <-- ПЛОХО (надо %.2f)" % nado))
        for im2, b in (("втулка", vt), ("корпус кнопки", kn), ("шток кнопки", sht)):
            v = kp.per(d, b); r = d.distance_to(b); ok = v < 5e-3; plohoe += not ok; print("   %s — %-16s пересечение %.3f мм3, зазор %.2f мм%s" % (imya, im2, v, r, "" if ok else "   <-- ПЛОХО"))
        v = kp.per(d, bt); print("   %s — болт: %.2f мм3 (резьба М2 в отверстии Ø1,7 — так и задумано)" % (imya, v))
    klv = kp.nazhat(kl0, -kp.A0 - math.radians(1.2))               # передний край поднят почти до упора (буртик втулки): зацеп не должен задевать срезы опор
    for im2, b in (("держатель крайнего узла", dk), ("держатель пары", dp), ("боковина левая", bL), ("боковина правая", bP)):
        v = kp.per(klv, b); ok = v < 5e-3; plohoe += not ok; print("   доска (передний край поднят на 1,2° от покоя) — %-24s пересечение %.3f мм3%s" % (im2, v, "" if ok else "   <-- ПЛОХО"))
    klp = kp.nazhat(kl0, -kp.A0)
    for xc in (-21.1, 21.1):                                       # тележка у краёв хода: над боковинами и опорами
        for pz, t in (("висит на ленте", bl.telezhka_n(xc)), ("нажата, худший случай", kp.nazhat(Pos(0, 0, -kp.ZAZ_T) * bl.telezhka_n(xc), kp.TH_K - kp.A0))):
            for im2, b in (("боковина левая", bL), ("боковина правая", bP), ("держатель крайнего узла", dk), ("держатель пары", dp)):
                v = kp.per(t, b); r = t.distance_to(b); ok = v < 5e-3; plohoe += not ok
                if not ok or r < 0.3 or im2.startswith("боковина"): print("   тележка x = %+.1f (%s) — %-24s пересечение %.3f мм3, зазор %.2f мм%s" % (xc, pz, im2, v, r, "" if ok else "   <-- ПЛОХО"))
            if pz.startswith("висит"):
                v = kp.per(t, klp); ok = v < 5e-3; plohoe += not ok; print("   тележка x = %+.1f (%s) — доска в покое: пересечение %.3f мм3%s" % (xc, pz, v, "" if ok else "   <-- ПЛОХО"))
    print("ИТОГ: плохих мест %d" % plohoe)
    kl = kp.nazhat(kl0, -kp.A0)                                    # доска в покое — как в blok/klavisha.stl
    for n, b in (("klavisha", kl), ("derzhatel_kraj", dk), ("derzhatel_para", dp), ("vtulka", vt), ("bolt", bt), ("bokovina_L", bL), ("bokovina_P", bP)): export_stl(b, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    json.dump({"ZB": ZB, "YB": YB, "XL0": XL0, "XL1": XL1, "X3": mk.X3, "Z3": mk.Z3, "BOB_X0": mk.BOB_X0, "BOB_X1": mk.BOB_X1, "BOB_Y": mk.BOB_Y, "BOB_Z": mk.BOB_Z, "NAP_ZT": mk.NAP_ZT, "XY3": mk.XY3, "Z_B3": mk.Z_B3, "Y_G3": mk.Y_G3,
               "T_BT": mk.T_BT, "R_VT": mk.R_VT, "R_BT": mk.R_BT, "V3_L": mk.V3_L, "UGOL": UGOL, "H_ZAC": H_ZAC, "PODREZ": PODREZ, "OTST": OTST}, open(os.path.join(OUT, "param.json"), "w", encoding="utf-8"), indent=1)
    print("готово: stl_platforma/kreplenie/ (klavisha, derzhatel_kraj, derzhatel_para, vtulka, bolt, bokovina_L, bokovina_P)")
