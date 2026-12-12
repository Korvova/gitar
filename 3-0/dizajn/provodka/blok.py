# -*- coding: utf-8 -*-
r"""ПОЛНЫЙ БЛОК (12.12.2026): детали узла «доска-клавиша с палкой» для всей платформы — чтобы показать блок с лентами и проводами.
Берёт геометрию из klavisha_proba.py (проба напечатана, работает) и добавляет боковины — то, что в пробе было концевыми опорами.
Боковина — пластина 1,5 мм в габарите 52 (x 24,5…26) на всю область пальцев: окна под концы лент, над окнами перемычки, на них гребни
(на них качаются доски) и шипы в пазы торцов досок. Крепление боковин к полу здесь НЕ начерчено.
Оси блока — как у платформы в nakladki: x поперёк грифа, y вдоль (0 — ось ленты узла 1, ленты через 14 мм), z от верха плиты грифа.
Узлы: (ось ленты y, куда смотрит задняя грань доски): 1 (0, к порожку), 2 (14, к деке), 2_zerk (28, к порожку), 1_zerk (42, к деке).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python blok.py → blok/*.stl; сцену собирает blender_blok.py
"""
import json, os
from build123d import *
import klavisha_proba as kp

HERE = os.path.dirname(os.path.abspath(__file__))
UZLY = [("1", 0.0, -1), ("2", 14.0, 1), ("2_zerk", 28.0, -1), ("1_zerk", 42.0, 1)]      # имя, ось ленты, r: −1 — задняя грань к порожку
Y_A, Y_B = -6.7, 48.7                            # область пальцев между кожухами моторов
Z_BK, Z_BD = 17.0, kp.Z0 - 0.3                   # верх боковины: под стенками тележек и под досками
OK_Y0, OK_Y1, OK_Z0, OK_Z1 = -3.1, 3.0, 6.3, 16.8   # окно под конец ленты: лента ±2,5; зубья звёздочки у боковины до 16,15
# --- настоящая тележка: крепление к ушкам ленты как в узле ленты (lenta_kanat/ruchnoj_ushki.py), без гайки ---
# Концы ленты кончаются ушками-флажками 3,0 × 3,8 сбоку от ленты (y 2,5…6,3), они лежат внахлёст: А 0,4 мм (z 17,44…17,84), Б 0,8 мм с бобышкой.
# Винт М2 с потайной головкой идёт сверху сквозь толстую стенку тележки и вкручивается в бобышку и оба ушка (отверстие Ø1,7, винт сам режет резьбу).
Z_LN, Y_V, X_F, Y_B0, Y_B1 = 17.44, 4.6, 1.5, 3.25, 6.3   # низ ушка А; ось винта от оси ленты; полуширина ушка; бобышка по y
H_BOB = 2.4                                      # верх бобышки от низа ушка Б (17,84). В узле ленты 3,2. Было 2,7: на печати макета (12.12) бобышка оказалась длинна, владелец её укоротил — убрал ещё 0,3
Z_BOB = Z_LN + 0.4 + H_BOB                       # верх бобышки 20,24
Z_GN = Z_LN + 0.4 + 2.7 + 0.06                    # потолок гнезда тележки А 20,60 — над бобышкой 0,36 (было 0,06: бобышка садилась в потолок и приподнимала тележку)
V_L, V_GOL, V_KON = 5.0, 1.9, 1.08               # винт М2 × 5 (был М2 × 6): длина, радиус головки, высота конуса головки
Z_VK = Z_LN - 0.17                               # кончик винта: на 0,17 ниже ушка А, чтобы резьба прошла оба ушка
Z_VG = Z_VK + V_L                                # верх головки 22,27 — утоплена в крышу
TY1_N = 6.75                                     # передняя грань тележки: на 0,25 ближе, чем была — соседние тележки расходятся с зазором 0,5
# --- плавающая тележка (вариант Б, 12.12): винт только скрепляет ушки и садится конусом головки на бобышку, тележка надета на головку сверху и ходит по ней вверх-вниз.
# Зачем: тележка на болте тянет ленту вниз, а у краёв хода (дальше ±17) лента лежит на звёздочке и ролике и вниз не идёт — щелчка там не будет.
Z_FN = kp.Z0 + 1.2                                # низ толстой стенки 19,85: над ушком Б 1,2 мм — на столько тележка может опуститься
Z_VGF = Z_BOB + 1.2                               # верх головки винта, севшей на бобышку: 21,44; кончик Z_VGF − V_L = 16,44 и не движется
R_KAR = V_GOL + 0.15                              # карман под головку Ø4,1: головка возит тележку вбок, люфт ±0,15
Z_KAR = kp.Z1 + kp.ZAZ_T + kp.T_KR - 0.5          # потолок кармана 22,50: над головкой 1,06 (ход до упора кнопки 0,51); крыша над карманом 0,5 мм, сплошная
Z_STOLB = 13.7                                   # верх переднего столбика ролика (в платформе сейчас 16,7): владелец на макете обрезал его по низ скоса (12.12) — под винтом и ушками нажатой тележки свободно


def prizma_y(pts, y0, y1):
    """Призма вдоль y: pts — точки (x, z)."""
    return Plane(origin=(0, max(y0, y1), 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location * extrude(make_face(Polyline(*pts, close=True)), abs(y1 - y0))


def opuskanie(y, th):
    """На сколько опускается точка тележки на данном y, когда доска повёрнута на th от покоя: тележка в покое висит на ленте ровно, с зазором ZAZ_T над ровной доской,
    при нажатии ложится ступенькой на доску и наклоняется вместе с ней."""
    return kp.ZAZ_T + (y - kp.Y_OS) * (th - kp.A0)


def na_mesto(body, ya, r):
    return Pos(0, ya, 0) * (body if r < 0 else body.rotate(Axis.Z, 180))


def bokovina(s):
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, Y_A + 0.3, Y_B - 0.3, kp.Z_POL, Z_BK)                                                        # до торцов кожухов по 0,3 мм
    for _, ya, r in UZLY:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D; d = kp.ZAZ_SH * 1.41; yz = kp.PAZ_Y0 + 0.25
        plus = (kp.kub(x0, x1, kp.Y_GR, kp.Y_P, Z_BK, Z_BD) + kp.greben(x0, x1, Z_BD)                                                # подъём под доской и гребень
                + kp.stolb([(x0, yz), (x1, yz), (x1, -d), (x0, -(kp.X_D - kp.X_OP0) - d)], Z_BD, kp.Z_SHIP)                           # шип в паз торца доски
                + kp.kub(x0, x1, kp.PAZ_Y0 + kp.ZAZ_SHZ, yz, Z_BD, kp.Z0 + 0.4))                                                      # упор доски от ухода вперёд
        minus = kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), OK_Y0, OK_Y1, OK_Z0, OK_Z1) + kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), kp.Y_P, OK_Y1, OK_Z0, Z_BK + 0.1)
        b = b + na_mesto(plus, ya, r) - na_mesto(minus, ya, r)
    return b


def telezhka_n(xc=0.0, dz=0.0):
    """Настоящая тележка: как пробник (ступенька, зуб), плюс гнездо под бобышку ушка и отверстие под винт М2 × 5 с потайной головкой.
    Печатается на торце (сторона −x вверх), поэтому со стороны −x гнездо и выемка головки кончаются скатами 45°, без нависаний."""
    b = kp.telezhka(xc, dz, 0.0, ty1=TY1_N)
    b -= kp.kub(xc - X_F - 0.1, xc + X_F + 0.1, Y_B0 - 0.1, TY1_N + 0.1, kp.Z0 + dz - 0.05, Z_GN + dz)                          # гнездо под бобышку, спереди открыто: иначе там стенка 0,4 мм
    b -= Pos(xc, Y_V, dz) * Pos(0, 0, kp.Z0) * Cylinder(1.1, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))                      # Ø2,2 — винт проходит свободно
    b -= Pos(xc, Y_V, Z_VG - V_KON + dz) * Cone(1.1, V_GOL + 0.05, V_KON, align=(Align.CENTER, Align.CENTER, Align.MIN))              # конус под головку
    b -= Pos(xc, Y_V, Z_VG + dz) * Cylinder(V_GOL + 0.05, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))                         # головка утоплена
    b -= kp.kub(xc - V_GOL - 0.05, xc + V_GOL + 0.05, Y_V, TY1_N + 0.1, Z_VG + dz, Z_VG + 3.0 + dz)                                      # выемка над головкой открыта вперёд: иначе там кромка 0,2 мм
    zc, zb, xs = Z_GN + dz, kp.Z0 + dz - 0.05, xc - X_F - 0.1
    b -= prizma_y([(xs + 0.01, zc), (xs + 0.01, zb), (xs - (zc - zb), zb)], Y_B0 - 0.1, TY1_N + 0.1)                                    # гнездо: со стороны −x скат 45° от потолка вниз
    xg = xc - V_GOL - 0.05
    b -= prizma_y([(xg + 0.01, Z_VG + dz), (xg + 0.01, Z_VG + dz + 0.8), (xg - 0.8, Z_VG + dz + 0.8)], Y_V, TY1_N + 0.1)                  # выемка над головкой: то же
    return b


def telezhka_f(xc=0.0, dz=0.0):
    """Плавающая тележка: как пробник (ступенька, зуб), в толстой стенке снизу и спереди открытый карман под головку винта и бобышку ушка.
    К ленте не привинчена: вбок её возит головка винта, вверх не пускает зуб в пазу доски. Печать на торце, сторона −x вверх (скат 45° у кармана)."""
    b = kp.telezhka(xc, dz, 0.0, ty1=TY1_N); zn, zk = kp.Z0 + dz - 0.1, Z_KAR + dz
    b -= kp.kub(xc - kp.TX - 0.1, xc + kp.TX + 0.1, kp.Y_P + kp.RAIL_P - 0.01, TY1_N + 0.1, zn, Z_FN + dz)                              # низ толстой стенки поднят над ушками
    b -= Pos(xc, Y_V, zn) * Cylinder(R_KAR, zk - zn, align=(Align.CENTER, Align.CENTER, Align.MIN)) + kp.kub(xc - R_KAR, xc + R_KAR, Y_V, TY1_N + 0.1, zn, zk)   # карман под головку, спереди открыт
    b -= kp.kub(xc - X_F - 0.15, xc + X_F + 0.15, Y_B0 - 0.15, Y_V, zn, Z_BOB + 0.5 + dz)                                              # место под задние углы бобышки
    zb = Z_FN + dz - 0.01
    b -= prizma_y([(xc - R_KAR + 0.01, zk), (xc - R_KAR + 0.01, zb), (xc - R_KAR - (zk - zb), zb)], Y_V, TY1_N + 0.1)                   # со стороны −x стенка кармана — скатом 45° от потолка
    return b


def vint_f(xc=0.0):
    """винт М2 × 5 плавающего варианта: головка сидит конусом на бобышке"""
    return (Pos(xc, Y_V, Z_BOB) * Cone(1.0, V_GOL, V_KON, align=(Align.CENTER, Align.CENTER, Align.MIN)) + Pos(xc, Y_V, Z_BOB + V_KON - 0.01) * Cylinder(V_GOL, Z_VGF - Z_BOB - V_KON + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Pos(xc, Y_V, Z_VGF - V_L) * Cylinder(1.0, V_L - 1.19, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def vint(xc=0.0, dz=0.0):
    return (Pos(xc, Y_V, Z_VG - V_KON + dz) * Cone(1.0, V_GOL, V_KON, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Pos(xc, Y_V, Z_VK + dz) * Cylinder(1.0, V_L - V_KON + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)))


if __name__ == "__main__":
    out = os.path.join(HERE, "blok"); os.makedirs(out, exist_ok=True)
    kl = kp.nazhat(kp.klavisha(), -kp.A0); tel = telezhka_n(0.0); vn = vint(0.0); kn, sht = kp.knopka()                              # клавиша в покое; тележка висит на ленте ровно
    zk = kp.Z1 + kp.ZAZ_T + kp.T_KR; ztel = kp.Z1 + (kp.ST_Y0 + kp.ST_Y1) / 2 * 0 + (0.3 - kp.Y_OS) * kp.A0                           # верх тележки; верх доски под ступенькой в покое
    hod, hod_k = opuskanie(Y_V, kp.TH_M), opuskanie(Y_V, kp.TH_K)                                                                    # на столько опускается винт при нажатии до упора кнопки и в худшем случае
    print("ТЕЛЕЖКА: тел %d | верх %.2f, головка винта утоплена на %.2f | под головкой до гнезда %.2f мм | резьбы в бобышке и ушках %.2f мм | кончик винта %.2f, при нажатии до упора кнопки %.2f (с запасом хода кнопки ещё 0,3 мм — %.2f); "
          "ушко А при нажатии %.2f; столбик ролика надо опустить до %.2f (сейчас 16,70) | между соседними тележками %.2f мм"
          % (len(tel.solids()), zk, zk - Z_VG, Z_VG - V_KON - Z_GN, Z_BOB - Z_LN, Z_VK, Z_VK - hod, Z_VK - hod_k, Z_LN - hod, Z_STOLB, 14.0 - 2 * TY1_N))
    L, P_ = bokovina(-1), bokovina(1)
    print("БЛОК: боковины — тел %d и %d, %.1f × %.1f × %.1f мм; окна y %.1f…%.1f, z %.1f…%.1f; перемычка над окном %.2f мм; верх под досками %.2f"
          % (len(L.solids()), len(P_.solids()), L.bounding_box().size.X, L.bounding_box().size.Y, L.bounding_box().size.Z, OK_Y0, OK_Y1, OK_Z0, OK_Z1, Z_BD - OK_Z1, Z_BD))
    for n, b in (("bokovina_L", L), ("bokovina_P", P_), ("klavisha", kl), ("telezhka", tel), ("vint", vn), ("knopka", kn), ("shtok", sht), ("derzhatel_kraj", kp.derzhatel_kraj()), ("derzhatel_para", kp.derzhatel_para())):
        export_stl(b, os.path.join(out, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    json.dump({"UZLY": UZLY, "Y_A": Y_A, "Y_B": Y_B, "Z0": kp.Z0, "Z1": kp.Z1, "Z_KN": kp.Z_KN, "XK": kp.XK, "N_SHAG": kp.N_SHAG, "Y_ST": kp.Y_ST, "Y_K2": kp.Y_K2, "Y_Z": kp.Y_Z, "Y_P": kp.Y_P,
               "X_ST0": kp.X_ST0, "X_ST1": kp.X_ST1, "Z_KAR": kp.Z_KAR, "TH": kp.TH, "A0": kp.A0, "Y_OS": kp.Y_OS, "Z_TEL": kp.Z1 + kp.ZAZ_T + kp.T_KR, "TX": kp.TX, "Z_BOB": Z_BOB, "Z_GN": Z_GN, "Z_STOLB": Z_STOLB, "Y_V": Y_V, "Z_VG": Z_VG, "Z_VK": Z_VK, "TY1_N": TY1_N},
              open(os.path.join(out, "param.json"), "w", encoding="utf-8"))
    print("готово")
