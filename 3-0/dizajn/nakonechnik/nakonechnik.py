# -*- coding: utf-8 -*-
r"""НАКЛАДКА НА КОНЕЦ ГРИФА (11.12.2026) — прямоугольник со скосом угла. Форма одобрена владельцем 11.12 («да, подходит»).
Владелец в сцене sborka_deki_7_flazhki.blend поставил на конец грифа брусок и сказал: «пока небольшую накладку можно сделать, чтобы гриф был не такой
обрубленный, чтобы эстетика была». Первая проба («стрела» с сужением и канавкой) отклонена: «не так, не красиво, просто сделай прямоугольник,
а на конце небольшой скос» — и эскиз: брусок по ширине грифа, у дальнего конца срезан один угол (со стороны x > 0), примерно 19 мм поперёк и 14 вдоль.
Накладка — брусок 52 × 123 × 6,9 мм заподлицо с боками и низом плиты грифа; по кромке лицевой грани фаска 1 мм.
Ложится на конец плиты грифа сверху внахлёст 14 мм и продолжает её дальше. Два самореза М3 × 6 снизу сквозь готовые отверстия плиты
(x = ±12, в 8 мм от торца) — под них в накладке глухие отверстия Ø2,5.
Печать лицевой гранью на стол, без поддержек: уступ под плиту открыт вверх, фаска кромки — 45° от стола.
Координаты гитары, как в nakladki/cad_shema2_param.py: x поперёк, y вдоль грифа (порожек y = 145, торец плиты y = 125, дека с y = 470), z = 0 — верх плиты.
На будущее на этом месте задумана пятка с креплением телефона — эта накладка её не заменяет.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python nakonechnik.py → nakonechnik.stl (на месте), stl/STOL_nakonechnik.3mf (на печать), param.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nakladki")); sys.path.insert(0, os.path.join(HERE, "..", "..", "remni", "cep_plashmya"))
from build123d import *
import cad_shema2_param as S
import cep_v2 as cv                              # стол 3mf

GW, PL_T = S.GW, S.PL_T                          # плита грифа 52 × 2
Y_PL = S.Y_KONEC                                 # торец плиты 125
Y1 = S.Y_POR - 6.0                               # край накладки у порожка 139 (порожек 145; кожух платформы у порожка останавливается на 147)
Y0 = 16.0                                        # дальний конец — как у бруска владельца
W = GW                                           # ширина — заподлицо с плитой
Z_TOP = 4.9                                      # лицевая грань над плитой; вся толщина 6,9 — как у бруска владельца
Z_BOT = -PL_T                                    # низ — вровень с низом плиты
SK_X, SK_Y = 19.0, 14.0                          # скос угла на дальнем конце: поперёк и вдоль (с эскиза владельца)
SK_ZN = 1                                        # с какой стороны скос: +1 — x > 0 (как на эскизе), −1 — со стороны кнопок
FASKA = 1.0                                      # фаска кромки лицевой грани
ZAZ_T = 0.3                                      # зазор между торцом плиты и уступом накладки
VINT = [(-12.0, Y_PL + 8.0), (12.0, Y_PL + 8.0)] # отверстия плиты под пятку — ими и крепится
D_PIL, DNO = 2.5, 0.85                           # отверстие под саморез М3; до лицевой грани остаётся


def kontur():
    w = W / 2
    return [(-w * SK_ZN, Y1), (w * SK_ZN, Y1), (w * SK_ZN, Y0 + SK_Y), ((w - SK_X) * SK_ZN, Y0), (-w * SK_ZN, Y0)]


def nakladka():
    f = make_face(Polyline(*kontur(), close=True))
    b = Pos(0, 0, Z_BOT) * extrude(f, Z_TOP - Z_BOT)
    b = chamfer(b.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), length=FASKA)       # фаска по кромке лицевой грани
    ya = Y_PL - ZAZ_T                                                                                 # уступ под плиту: накладка лежит на плите (z = 0)
    b -= Pos(0, (ya + Y1 + 1) / 2, (Z_BOT - 1) / 2) * Box(W + 2, Y1 + 1 - ya, -(Z_BOT - 1))
    for x, y in VINT: b -= Pos(x, y, -0.1) * Cylinder(D_PIL / 2, Z_TOP - DNO + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    n = nakladka(); bb = n.bounding_box()
    plita = Pos(0, (Y_PL + 200) / 2, -PL_T / 2) * Box(GW, 200 - Y_PL, PL_T)                            # конец плиты грифа
    kozhuh = Pos(0, 147.0 + 22.7, 12.0) * Box(70.8, 45.4, 28.8)                                       # кожух платформы у порожка в крайнем положении (y 147…192,4)
    try: per = n & plita; v = 0.0 if per is None else per.volume
    except Exception: v = 0.0
    print("НАКЛАДКА НА КОНЕЦ ГРИФА: тел %d, объём %.1f см³ (PLA ~%.0f г) | %.1f × %.1f × %.2f мм: x ±%.1f, y %.1f…%.1f, z %.2f…%.2f"
          % (len(n.solids()), n.volume / 1000, n.volume / 1000 * 1.24, bb.size.X, bb.size.Y, bb.size.Z, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z))
    print("   с плитой грифа: пересечение %.3f, зазор %.2f (лежит на плите) | до кожуха платформы у порожка %.1f мм | внахлёст %.1f мм, над плитой %.2f | скос угла %.0f × %.0f мм"
          % (v, n.distance_to(plita), n.distance_to(kozhuh), Y1 - Y_PL, Z_TOP, SK_X, SK_Y))
    print("   саморезы М3 × 6 снизу: плита %.0f + резьба в накладке %.2f мм, до лицевой грани остаётся %.2f" % (PL_T, Z_TOP - DNO, DNO))
    export_stl(n, os.path.join(HERE, "nakonechnik.stl"), tolerance=0.01, angular_tolerance=0.1)
    p = cv.na_pechat(n, (180, 0, 0)); pb = p.bounding_box()                                           # лицевой гранью на стол
    export_stl(p, os.path.join(HERE, "stl", "nakonechnik_na_pechat.stl"), tolerance=0.005, angular_tolerance=0.05)
    cv.stol_3mf(os.path.join(HERE, "stl", "STOL_nakonechnik.3mf"), [("nakladka_na_konec_grifa", p)])
    print("   на печать: %.1f × %.1f мм, высота %.2f мм, лицевой гранью на стол" % (pb.size.X, pb.size.Y, pb.size.Z))
    json.dump({"Y0": Y0, "Y1": Y1, "Y_PL": Y_PL, "W": W, "Z_TOP": Z_TOP, "Z_BOT": Z_BOT, "VINT": VINT, "Y_POR": S.Y_POR, "SK_X": SK_X, "SK_Y": SK_Y, "SK_ZN": SK_ZN},
              open(os.path.join(HERE, "param.json"), "w", encoding="utf-8"))
