# -*- coding: utf-8 -*-
# ДОСКА-КЛАВИША, ЕЁ ОПОРЫ И ТЕЛЕЖКА В БЛОКЕ НА ЧЕТЫРЕ ТЕЛЕЖКИ (14.12.2026).
# 1) Владелец на вопрос, перенести ли крепление доски из макета в блок: «Да, перенеси». В макете одного узла (3-0/dizajn/provodka/maket.py):
#    язычок доски продлён вниз и расширен влево, в нём щель; спереди, между ветвями ленты, сквозь щель в бобышку вкручен болт М2 × 8, на болте
#    втулка с буртиком; язычок стоит в пазу между двумя столбиками с клиньями-упорами.
# 2) Владелец: «надо сделать максимально просто, чтобы балку просто сверху положил и она там была, без всяких корявых выступов; просто один под
#    наклоном, и у балки наклон — чтобы щелчок по кнопке был». Шипов, упоров и гребней у опор нет, у доски нет пазов в торцах.
# 3) Владелец: «в идеале мы должны вставить, закрутить, и она должна только щёлкаться, а не болтаться хлюпко» → «Да, сделай зацеп».
# 4) Владелец о зацепе 0,4 мм: «меня смущают такие тонкие выступы, надо увеличить до 2 мм… лучше укоротить ширину выступа, может»; о запасах:
#    «ты рассчитываешь ровно, например, 0,2 мм… в жизни всякие люфты… получится, что упирается»; о краях хода: «там проходит клик?»; о тележке:
#    «крышку сверху можно сделать прямой, а низ под углом, чтобы тележка была сверху прямая»; «возможно, ты найдёшь какой-то прям правильный вариант
#    сборной тележки, которая будет щёлкать везде, причём хорошо». ЧТО ТЕПЕРЬ:
#   ребро доски     — зацеп стал ребром: вдоль всей задней кромки доски, толщиной как палка (1,9 мм, y −5,0…−3,1), высотой H_REB под доской.
#   угловое гнездо  — на обеих боковинах под ребро вырезан угол: дно (наклон назад-вниз) и стенка (наклон вперёд). Ребро кладётся в угол сверху
#                    и качается на своём переднем нижнем углу — это ось качания (y −3,1, z 17,15). Кнопка толкает доску вперёд — ребро упирается
#                    в стенку гнезда: упор на концах доски, в 50 мм друг от друга, прямо на оси качания. Опор раньше щелчка доска не коснётся:
#                    низ доски со скосом начинается прямо от оси.
#   плечи          — ось качания стала ниже и ближе к пальцу, оба плеча укоротились одинаково (кнопка 3,9 вместо 5,4; палец 3,75 вместо 4,9):
#                    усилие и ход пальца до щелчка остались прежними. Углы считаются от нового плеча PLECHO.
#   опоры держателей — под ребром, у самой оси (носик в 0,2 мм за ней): только несут доску, вперёд не держат.
#   тележка         — плавающая: лежит на доске и качается вместе с ней, к ленте не привинчена. Сзади её держит зуб в пазу доски (как и было),
#                    спереди — уступы под планкой. Верх тележки в покое ровный (низ — по наклонённой доске). В крыше лунка — куда давить.
#   планка          — пластинка 5,7 × 3,6 × 1,2 на винте М2 × 6 с потайной головкой, стоит на бобышке ушка ленты (бобышка выше: до 21,8).
#                    Возит тележку вбок и не даёт ей подняться спереди. Лента при нажатии стоит на месте — щелчок есть и у краёв хода.
# Крепление доски (как и раньше): язычок с щелью — по maket.klavisha(); втулка и болт — maket.vtulka(), maket.bolt(); правый столбик — от пола;
# бобышка с левым столбиком — консоль от полки кнопки (низ 4,8: под ней жгут проводов; тыл y −9,6: за ним фланцы моторов).
# Чужие файлы не меняются: модули provodka и remni только читаются из КОПИИ репозитория (в копии нужна заглушка 3-0/remni/cep_plashmya/cep_v2.py —
# скрипт создаёт пустую). Числа домашнего модуля klavisha_proba, которые зависят от оси качания (Y_OS, углы A0, TH…, поворот nazhat), здесь
# подменяются после импорта — в самом модуле ничего не тронуто.
# Проверка здесь же. Люфты доски — platforma_11_lyufty.py; щелчок по всему ходу в платформе — platforma_12_kraj_hoda.py.
# Вход: корень копии репозитория. Выход: stl_platforma/kreplenie/*.stl и param.json.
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
# --- качание доски: ребро в угловом гнезде
H_REB = 1.5                                                       # высота ребра под доской (при 1,2 за стенкой гнезда оставалось 0,2 мм, если поднять дальний конец доски до упора)
Y_OS, Z_OS = kp.Y_Z + kp.PL_T, kp.Z0 - H_REB                      # ось качания — передний нижний угол ребра: y −3,1 (там же начинается скос низа доски), z 17,15
PLECHO = Z_OS - kp.Z_KN                                           # от оси качания вниз до оси кнопки: 3,9
UG_POL, UG_ST, UGOL = 8.0, 12.0, 5.0                              # наклон дна гнезда (назад-вниз), стенки гнезда (вперёд), верха опоры перед стенкой
K_POL, K_ST, K_NAK = (math.tan(math.radians(a)) for a in (UG_POL, UG_ST, UGOL))
Z_VST = kp.Z0 - 0.15                                              # верх стенки гнезда: под низом доски 0,15
Z_DNO, DL_K = 16.7, 0.75                                          # дно гнезда уходит в пластину боковины до этой высоты; за ним карман ещё на DL_K (у средней пары карманы сливаются)
Y_NOS = Y_OS - 0.2                                                # носик опор на держателях: в 0,2 мм за осью качания
Y_PER = bl.OK_Y1 + 0.5                                            # перёд опоры на боковине: до столба за окном (перемычка над окном замкнута, тонкого мостика нет)
kp.Y_OS = Y_OS; kp.A0, kp.TH, kp.TH_M, kp.TH_K = kp.NATYAG / PLECHO, kp.KN_HOD / PLECHO, kp.KN_MAX / PLECHO, (kp.KN_MAX + kp.NATYAG + 0.1) / PLECHO
kp.nazhat = lambda body, th: body.rotate(Axis((0, Y_OS, Z_OS), (1, 0, 0)), -math.degrees(th))                # поворот вокруг новой оси, передним краем вниз
# --- тележка, планка, винт
TY0, TY1, TX = kp.TY0, 6.6, kp.TX                                 # тележка вдоль грифа −6,05…6,6 (между соседними 0,8), полуширина 4,25
Z_VERH = kp.Z1 + kp.ZAZ_T + kp.T_KR                               # верх тележки в покое 23,0 — как был
Z_BOB2 = 21.8                                                     # верх бобышки ушка ленты (было 20,24): на неё ложится планка
T_PL, X_PL, Y_PL0, Y_PL1 = Z_VERH - Z_BOB2, 2.85, 3.0, 6.6        # планка: толщина 1,2; полуширина; края вдоль грифа
X_SL, X_SHCH, LUFT_V = 1.7, 3.0, 0.3                              # паз под бобышку ±1,7; щёки тележки от ±3,0; люфт уступов под планкой
Z_NIZ_V = 19.85                                                   # низ переднего блока тележки (в ровной позе): над ушком ленты 1,2 мм
Y_VYR, Y_UST = 1.9, 3.35                                          # перёд крыши между щёками; откуда начинаются уступы (то и другое — в покое)
ZUB_UP = 0.25                                                     # зуб тележки: запас вверх до запирающей грани паза доски
LUN = (-0.6, 1.9, 3.0, 0.3)                                       # лунка под палец: вдоль грифа от и до (спереди открыта — до края крыши), полуширина, глубина
RAS, OSL = 0.25, 0.2                                              # щель язычка расширена к задней грани (язычок позади оси качания ходит вверх-вниз); ослабление тыла язычка под штоком кнопки
V6_L = 6.0                                                        # винт М2 × 6 с потайной головкой: головка заподлицо с планкой, кончик на 0,44 ниже ушек


def z_pola(y): return Z_OS - (Y_OS - y) * K_POL                   # дно гнезда и его продолжение назад


def gnezdo_bok(x0, x1):
    """Опора доски на боковине: угловое гнездо под ребро. Дно идёт от оси качания назад-вниз под UG_POL до верха пластины; стенка — от оси вперёд-вверх
    под UG_ST до Z_VST; дальше верх опоры сходит под UGOL к Z_BD и идёт ровно до столба за окном (перемычка над окном — сплошная балка)."""
    yr = Y_OS - (Z_OS - bl.Z_BK) / K_POL; yw = Y_OS + (Z_VST - Z_OS) * K_ST; yk = yw + (Z_VST - bl.Z_BD) / K_NAK
    return kp.prizma([(yr, bl.Z_BK), (Y_PER, bl.Z_BK), (Y_PER, bl.Z_BD), (yk, bl.Z_BD), (yw, Z_VST), (Y_OS, Z_OS)], x0, x1)


def karman_bok(x0, x1):
    """карман в пластине боковины позади опоры: дно гнезда продолжается в пластину, чтобы ребро доски, поднятой передним краем, не касалось её"""
    y17 = Y_OS - (Z_OS - bl.Z_BK) / K_POL; yr = Y_OS - (Z_OS - Z_DNO) / K_POL
    return kp.prizma([(yr - DL_K, Z_DNO), (yr, Z_DNO), (y17, bl.Z_BK + 0.01), (yr - DL_K, bl.Z_BK + 0.01)], min(x0, x1) - 0.05, max(x0, x1) + 0.05)


def bokovina(s):
    """Боковина блока: пластина 1,5 мм в габарите 52 с окнами под концы лент; под каждой доской — опора с угловым гнездом под ребро доски."""
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, bl.Y_A + 0.3, bl.Y_B - 0.3, kp.Z_POL, bl.Z_BK)
    for _, ya, r in bl.UZLY:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D
        minus = kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), bl.OK_Y0, bl.OK_Y1, bl.OK_Z0, bl.OK_Z1)                              # окно под конец ленты
        b = b + bl.na_mesto(gnezdo_bok(x0, x1), ya, r) - bl.na_mesto(minus, ya, r) - bl.na_mesto(karman_bok(x0, x1), ya, r)
    return b


def klavisha_osnova():
    """Доска: плита 52 × 7,3 × 2,5, палка к кнопке, паз вдоль задней грани под зуб тележки, скос низа к переднему краю — как klavisha_proba.klavisha(),
    но без пазов в торцах; вдоль всей задней кромки снизу — ребро толщиной как палка: им доска лежит в угловых гнёздах боковин."""
    xl = kp.X_D + 0.1
    b = kp.kub(-kp.X_D, kp.X_D, kp.Y_Z, kp.Y_P, kp.Z0, kp.Z1) + kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, kp.Z_PLN, kp.Z0)
    b += kp.kub(-kp.X_D, kp.X_D, kp.Y_Z, Y_OS, Z_OS, kp.Z0 + 0.01)                                                                    # ребро
    b -= kp.prizma([(kp.Y_Z - 0.05, kp.Z_PZ0), (kp.Y_Z + kp.PZ_GL, kp.Z_PZD), (kp.Y_Z + kp.PZ_GL, kp.Z_PZ1), (kp.Y_Z - 0.05, kp.Z_PZ1)], -xl, xl)
    return b - kp.prizma([(kp.Y_SKN, kp.Z0 - 0.02), (kp.Y_P + 0.05, kp.Z0 - 0.02), (kp.Y_P + 0.05, kp.z_niz(kp.Y_P + 0.05)), (kp.Y_SKN, kp.Z0)], -xl, xl)


def klavisha():
    """Доска блока: основа с ребром плюс язычок с щелью и «ботиком» — как maket.klavisha()."""
    b = klavisha_osnova() + kp.kub(mk.XY3, kp.PL_X0 + 0.01, kp.Y_Z, kp.Y_Z + kp.PL_T, mk.Z_UT3, mk.Z_SH3)                              # расширение влево
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, mk.Z_UT3, kp.Z_PLN + 0.01)                                             # язычок ниже палки
    b += kp.kub(mk.XY3, kp.PL_X1, kp.Y_Z, mk.Y_UT3, mk.Z_B3, mk.Z_UT3 + 0.01)                                                        # «ботик»
    b -= kp.kub(mk.X3 - mk.SH3, mk.X3 + mk.SH3, kp.Y_Z - 1, kp.Y_Z + kp.PL_T + 1, mk.Z3 - mk.SH3, mk.Z3 + mk.SH3)                     # щель под втулку
    yt = kp.Y_Z + kp.PL_T                                                                                                            # у передней грани язычка (под осью качания) щель прежняя: подъём доски держит она
    b -= kp.prizma([(yt + 0.01, mk.Z3 - mk.SH3), (yt + 0.01, mk.Z3 + mk.SH3), (kp.Y_Z - 0.01, mk.Z3 + mk.SH3 + RAS), (kp.Y_Z - 0.01, mk.Z3 - mk.SH3 - RAS)], mk.X3 - mk.SH3, mk.X3 + mk.SH3)   # к задней грани щель шире
    b -= kp.kub(kp.PL_X0 - 0.01, kp.PL_X1 + 0.01, kp.Y_Z - 0.01, kp.Y_Z + OSL, kp.Z_KN - kp.KN_Z / 2 - 0.6, kp.Z_KN - kp.SH_Z / 2 - 0.25)   # тыл язычка ниже штока отступает: в худшем случае до корпуса кнопки остаётся запас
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


def pol_rebra(x0, x1, yf, yb, zb):
    """Опора под ребром доски на держателе: верх — продолжение дна гнезда, от носика Y_NOS (у самой оси качания) до тыла yb. Тело опоры кончается
    на yf, носик нависает вперёд со скосом 45° снизу. Вперёд доску не держит — только несёт."""
    t = 0.3; zn = z_pola(Y_NOS)
    return kp.prizma([(yb, zb), (yf, zb), (yf, zn - t - (Y_NOS - yf)), (Y_NOS, zn - t), (Y_NOS, zn), (yb, z_pola(yb))], x0, x1)


def kozyryok(x0, x1):
    """Опора ребра доски А посередине пары: стоит на стенке кнопки узла Б."""
    ya, yb = 2 * kp.Y_SR - kp.Y_K2, 2 * kp.Y_SR - kp.Y_ST                                                                            # стенка Б в осях А
    return pol_rebra(x0, x1, yb, ya, kp.Z_KAR - 0.6)


def derzhatel_kraj():
    """держатель крайнего узла: стенка кнопки, колонна с опорой под ребро доски, крепление доски"""
    x0 = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35; x1 = x0 + 2.5
    return kp.stenka() + kp.kub(x0, x1, -6.2, -3.5, kp.Z_POL, 16.4) + pol_rebra(x0, x1, -3.5, -6.2, 16.3) - vyrez() + kreplenie() - otv()


def derzhatel_para():
    """держатель средней пары: две стенки кнопок, над каждой опора ребра соседней доски, крепление у обоих узлов (узел Б — узел А, повёрнутый на 180°)"""
    return (kp.stenka() + kp.B_(kp.stenka()) + kozyryok(2.0, 8.0) + kp.B_(kozyryok(2.0, 8.0)) - vyrez() - kp.B_(vyrez()) + kreplenie() + kp.B_(kreplenie()) - otv() - kp.B_(otv()))


def telezhka(xc=0.0):
    """Плавающая тележка в покое (лежит на доске, наклонена вместе с ней; верх ровный). Строится в ровной позе, поворачивается в покой, потом срезается
    по ровному верху и вырезается место планки. Сзади стенка с зубом в пазу доски, спереди две щеки с уступами под планку и паз под бобышку ушка.
    Печать на задней грани (вверх +y): зуб и крыша растут стенкой вверх, щёки начинаются скатом 45°, поддержек не надо."""
    zs, yw, zt = kp.Z1, kp.Y_Z - kp.RAIL_Z, kp.Z_PZ1 - ZUB_UP; x0, x1 = -TX, TX
    b = kp.kub(x0, x1, TY0, kp.Y_P, zs, 26.0) + kp.kub(x0, x1, TY0, yw, kp.Z0 - 0.25, 26.0)                                            # крыша на доске и задняя стенка
    b += kp.prizma([(yw - 0.05, zt), (yw + kp.ZB_L, zt), (yw + kp.ZB_L, zt - 0.2), (yw - 0.05, zt - 0.68)], x0, x1)                    # зуб в паз доски
    b += kp.kub(x0, x1, kp.Y_P - 0.01, TY1 + 0.6, Z_NIZ_V, 26.0)                                                                      # передний блок (с запасом вперёд — срежется в покое)
    yv = kp.Y_P + kp.RAIL_P
    b -= kp.prizma([(kp.Y_P - 0.02, Z_NIZ_V - 0.01), (yv + (zs - Z_NIZ_V), Z_NIZ_V - 0.01), (yv, zs), (kp.Y_P - 0.02, zs)], x0 - 0.1, x1 + 0.1)   # перед доской зазор и скат 45°
    b -= kp.kub(x0 - 0.1, x1 + 0.1, -2.6, 0.4, zs - 0.01, zs + 0.2)                                                                   # тележка лежит на доске двумя полосами
    b = kp.nazhat(b, -kp.A0)                                                                                                         # в покой
    b &= kp.kub(x0 - 1, x1 + 1, TY0 - 1.0, TY1, 10.0, Z_VERH)                                                                         # ровный верх, передняя грань
    b -= kp.kub(-X_SHCH, X_SHCH, Y_VYR, TY1 + 1, Z_BOB2 - LUFT_V, 30.0)                                                               # место планки над уступами
    b -= kp.kub(-X_SL, X_SL, Y_VYR, TY1 + 1, 10.0, 30.0)                                                                              # паз под бобышку ушка и винт
    b -= kp.kub(-X_SHCH, X_SHCH, Y_VYR, Y_UST, 10.0, 30.0)                                                                            # уступы начинаются от Y_UST
    b -= kp.kub(-LUN[2], LUN[2], LUN[0], LUN[1] + 0.5, Z_VERH - LUN[3], 30.0)                                                               # лунка под палец
    b -= kp.prizma([(TY0 - 1.5, Z_VERH - 0.45), (TY0 - 1.5, Z_VERH + 0.05), (TY0 + 0.25, Z_VERH + 0.05), (TY0 - 0.25, Z_VERH - 0.45)], x0 - 0.1, x1 + 0.1)   # фаска заднего верхнего ребра
    return Pos(xc, 0, 0) * b


def planka(xc=0.0):
    """Планка: пластинка на бобышке ушка ленты, под винт М2 с потайной головкой. Возит тележку вбок (между щёками) и не даёт ей подняться (над уступами)."""
    b = kp.kub(xc - X_PL, xc + X_PL, Y_PL0, Y_PL1, Z_BOB2, Z_VERH)
    b -= Pos(xc, bl.Y_V, Z_BOB2 - 0.1) * Cylinder(1.1, T_PL + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b - Pos(xc, bl.Y_V, Z_VERH - bl.V_KON) * Cone(1.1, bl.V_GOL + 0.05, bl.V_KON + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))


def bobyshka(xc=0.0):
    """надставка бобышки ушка ленты: от прежнего верха 20,24 до низа планки"""
    return kp.kub(xc - bl.X_F, xc + bl.X_F, bl.Y_B0, bl.Y_B1, bl.Z_BOB, Z_BOB2) - Pos(xc, bl.Y_V, bl.Z_BOB - 0.1) * Cylinder(0.85, Z_BOB2 - bl.Z_BOB + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))


def vint(xc=0.0):
    """винт М2 × 6 с потайной головкой: головка в планке заподлицо, резьба в бобышке и обоих ушках"""
    return (Pos(xc, bl.Y_V, Z_VERH - bl.V_KON) * Cone(1.0, bl.V_GOL, bl.V_KON, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Pos(xc, bl.Y_V, Z_VERH - V6_L) * Cylinder(1.0, V6_L - bl.V_KON + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def ushki(xc=0.0):
    """концы ленты под тележкой (для проверки): ушко А, ушко Б с бобышкой до прежнего верха"""
    return (kp.kub(xc - bl.X_F, xc + bl.X_F, -2.5, bl.Y_B1, bl.Z_LN, bl.Z_LN + 1.2) + kp.kub(xc - bl.X_F, xc + bl.X_F, bl.Y_B0, bl.Y_B1, bl.Z_LN + 1.2 - 0.01, bl.Z_BOB))


if __name__ == "__main__":
    kl0 = klavisha(); vt, bt = mk.vtulka(), mk.bolt(); dk, dp = derzhatel_kraj(), derzhatel_para(); kn, sht = kp.knopka(); bL, bP = bokovina(-1), bokovina(1); tel = telezhka(0.0)
    pozy = (("в покое", -kp.A0), ("доска ровно", 0.0), ("щелчок", kp.TH - kp.A0), ("упор кнопки", kp.TH_M - kp.A0), ("худший случай", kp.TH_K - kp.A0))
    yp = (LUN[0] + LUN[1]) / 2
    print("ДЕТАЛИ: доска — тел %d, %.1f × %.1f × %.1f мм; держатели — тел %d и %d; боковины — тел %d и %d; тележка — тел %d, %.2f × %.2f × %.2f мм; планка %.1f × %.1f × %.1f; винт тележки М2 × %.0f; болт доски М2 × %.0f"
          % (len(kl0.solids()), kl0.bounding_box().size.X, kl0.bounding_box().size.Y, kl0.bounding_box().size.Z, len(dk.solids()), len(dp.solids()), len(bL.solids()), len(bP.solids()), len(tel.solids()),
             tel.bounding_box().size.X, tel.bounding_box().size.Y, tel.bounding_box().size.Z, 2 * X_PL, Y_PL1 - Y_PL0, T_PL, V6_L, mk.V3_L))
    print("ребро доски: %.1f × %.1f мм вдоль всей задней кромки (y %.1f…%.1f, низ на %.2f). Ось качания — его передний нижний угол: y %.1f, z %.2f (была y −4,6, z 18,65)" % (Y_OS - kp.Y_Z, H_REB, kp.Y_Z, Y_OS, Z_OS, Y_OS, Z_OS))
    print("плечи: кнопка %.1f мм под осью (было 5,4), палец давит в лунку, y %.1f — плечо %.1f (было 4,9). Усилие на пальце %.2f от усилия кнопки (было %.2f); ход пальца до щелчка %.2f мм (было %.2f)"
          % (PLECHO, yp, yp - Y_OS, PLECHO / (yp - Y_OS), 5.4 / 4.9, (yp - Y_OS) * kp.TH, 4.9 * 0.25 / 5.4))
    print("углы: в покое доска поднята передним краем на %.2f°, до щелчка %.2f°, до упора кнопки %.2f°, худший случай %.2f° (от ровного %.2f°)" % tuple(math.degrees(a) for a in (kp.A0, kp.TH, kp.TH_M, kp.TH_K, kp.TH_K - kp.A0)))
    print("гнездо на боковине: дно %.0f° назад-вниз, стенка %.0f° вперёд, высота стенки %.2f мм; перемычка над окном — балка %.2f мм до столба" % (UG_POL, UG_ST, Z_VST - Z_OS, bl.Z_BD - bl.OK_Z1))
    plohoe = 0; kr = kreplenie(); krB = kp.B_(kreplenie())
    for imya, d, dob in (("держатель крайнего узла", dk, (("крепление (консоль и столбики)", kr, 0.15),)), ("держатель пары", dp, (("крепление своего узла", kr, 0.15), ("крепление соседнего узла", krB, 0.15)))):
        for pz, th in pozy:
            kl = kp.nazhat(kl0, th)
            for im2, b in ((imya, d), ("боковина левая", bL), ("боковина правая", bP)):                  # ребро лежит в углу гнезда — касание по замыслу, поэтому тут только объём пересечения
                v = kp.per(kl, b); ok = v < 5e-3; plohoe += not ok
                if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3%s" % (pz, im2, v, "" if ok else "   <-- ПЛОХО"))
            for im2, b, nado in dob + (("втулка", vt, 0.1), ("болт", bt, 0.1), ("корпус кнопки", kn, 0.1)):
                v = kp.per(kl, b); r = kl.distance_to(b); ok = v < 5e-3 and r >= nado - 1e-6; plohoe += not ok
                if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3, зазор %.2f мм%s" % (pz, im2, v, r, "" if ok else "   <-- ПЛОХО (надо %.2f)" % nado))
        for im2, b in (("втулка", vt), ("корпус кнопки", kn), ("шток кнопки", sht)):
            v = kp.per(d, b); r = d.distance_to(b); ok = v < 5e-3; plohoe += not ok; print("   %s — %-16s пересечение %.3f мм3, зазор %.2f мм%s" % (imya, im2, v, r, "" if ok else "   <-- ПЛОХО"))
        v = kp.per(d, bt); print("   %s — болт: %.2f мм3 (резьба М2 в отверстии Ø1,7 — так и задумано)" % (imya, v))
    klv = kp.nazhat(kl0, -kp.A0 - math.radians(1.2))               # передний край поднят ещё на 1,2° (почти до упора — буртика втулки): ребро не должно задевать дно гнезда
    for im2, b in (("держатель крайнего узла", dk), ("держатель пары", dp), ("боковина левая", bL), ("боковина правая", bP)):
        v = kp.per(klv, b); ok = v < 5e-3; plohoe += not ok; print("   доска (передний край поднят на 1,2° от покоя) — %-24s пересечение %.3f мм3%s" % (im2, v, "" if ok else "   <-- ПЛОХО"))
    print("  Тележка (плавающая): в покое лежит на доске, при нажатии поворачивается вместе с ней; планка, бобышка, винт и концы ленты стоят на месте")
    for xc in (-21.1, 0.0, 21.1):
        t0 = telezhka(xc); nep = (("планка", planka(xc), 0.12), ("бобышка ушка", bobyshka(xc), 0.15), ("винт тележки", vint(xc), 0.4), ("концы ленты", ushki(xc), 0.15),
                                  ("боковина левая", bL, 0.25), ("боковина правая", bP, 0.25), ("держатель крайнего узла", dk, 0.25), ("держатель пары", dp, 0.25), ("корпус кнопки", kn, 0.3), ("втулка и болт доски", vt + bt, 0.3))
        for pz, th in pozy:
            t = kp.nazhat(t0, th + kp.A0); kl = kp.nazhat(kl0, th); v = kp.per(t, kl); ok = v < 0.02; plohoe += not ok
            if not ok: print("   тележка x = %+.1f (%s) — доска: пересечение %.3f мм3   <-- ПЛОХО" % (xc, pz, v))
            for im2, b, nado in nep:
                v = kp.per(t, b); r = t.distance_to(b); ok = v < 5e-3 and (pz == "худший случай" or r >= nado - 1e-6); plohoe += not ok
                if not ok or (xc == 0.0 and pz in ("в покое", "упор кнопки") and r < 1.0): print("   тележка x = %+.1f (%s) — %-24s пересечение %.3f мм3, зазор %.2f мм%s" % (xc, pz, im2, v, r, "" if ok else "   <-- ПЛОХО (надо %.2f)" % nado))
    t0 = telezhka(0.0); klp = kp.nazhat(kl0, -kp.A0); pl0 = planka(0.0)
    for dz, nado in ((0.15, False), (0.45, True)):                 # поднять тележку: держат зуб в пазу доски (сзади) и планка (спереди)
        t = Pos(0, 0, dz) * t0; v1, v2 = kp.per(t, klp), kp.per(t, pl0); ok = ((v1 > 1e-3) and (v2 > 1e-3)) == nado and ((v1 > 1e-3) or (v2 > 1e-3)) == nado; plohoe += not ok
        print("   поднять тележку на %.2f мм: зуб в пазу доски %s, уступы под планкой %s%s" % (dz, "держит" if v1 > 1e-3 else "свободен", "держат" if v2 > 1e-3 else "свободны", "" if ok else "   <-- ПЛОХО"))
    for dx, nado in ((0.1, False), (0.25, True)):                  # сдвинуть тележку вбок: планка между щёками
        v = kp.per(Pos(dx, 0, 0) * t0, pl0 + bobyshka(0.0)); ok = (v > 1e-3) == nado; plohoe += not ok; print("   сдвинуть тележку вбок на %.2f мм: %s%s" % (dx, "упирается в планку" if v > 1e-3 else "свободно", "" if ok else "   <-- ПЛОХО"))
    print("ИТОГ: плохих мест %d" % plohoe)
    kl = kp.nazhat(kl0, -kp.A0)                                    # доска в покое
    for n, b in (("klavisha", kl), ("derzhatel_kraj", dk), ("derzhatel_para", dp), ("vtulka", vt), ("bolt", bt), ("bokovina_L", bL), ("bokovina_P", bP), ("telezhka", tel), ("planka", planka(0.0)), ("bobyshka", bobyshka(0.0)), ("vint", vint(0.0))):
        export_stl(b, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    json.dump({"ZB": ZB, "YB": YB, "XL0": XL0, "XL1": XL1, "X3": mk.X3, "Z3": mk.Z3, "BOB_X0": mk.BOB_X0, "BOB_X1": mk.BOB_X1, "BOB_Y": mk.BOB_Y, "BOB_Z": mk.BOB_Z, "NAP_ZT": mk.NAP_ZT, "XY3": mk.XY3, "Z_B3": mk.Z_B3, "Y_G3": mk.Y_G3,
               "T_BT": mk.T_BT, "R_VT": mk.R_VT, "R_BT": mk.R_BT, "V3_L": mk.V3_L, "H_REB": H_REB, "Y_OS": Y_OS, "Z_OS": Z_OS, "PLECHO": PLECHO, "A0": kp.A0, "TH": kp.TH, "TH_M": kp.TH_M, "TH_K": kp.TH_K,
               "UG_POL": UG_POL, "UG_ST": UG_ST, "Z_VERH": Z_VERH, "Z_BOB2": Z_BOB2, "V6_L": V6_L, "TY1": TY1, "LUN": LUN}, open(os.path.join(OUT, "param.json"), "w", encoding="utf-8"), indent=1)
    print("готово: stl_platforma/kreplenie/ (klavisha, derzhatel_kraj, derzhatel_para, vtulka, bolt, bokovina_L, bokovina_P, telezhka, planka, bobyshka, vint)")
