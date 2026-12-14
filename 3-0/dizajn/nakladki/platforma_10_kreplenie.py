# -*- coding: utf-8 -*-
# КРЕПЛЕНИЕ ДОСКИ-КЛАВИШИ В БЛОКЕ НА ЧЕТЫРЕ ТЕЛЕЖКИ (14.12.2026). Владелец на вопрос, перенести ли крепление из макета в блок: «Да, перенеси».
# В макете одного узла (3-0/dizajn/provodka/maket.py, выбор и идеи владельца 12–13.12): язычок доски продлён вниз и расширен влево, в нём щель;
# спереди, между ветвями ленты, сквозь щель в бобышку вкручен болт М2 × 8, на болте втулка с буртиком; язычок стоит в пазу между двумя столбиками
# с клиньями-упорами («пазы, куда вставляется язычок от балки; сборка простая, как автомат Калашникова»).
# В блоке на четыре узла (provodka/blok.py) этого не было. Здесь то же крепление перенесено на держатели кнопок блока — теми же функциями макета:
#   доска          — maket.klavisha(): язычок со щелью и «ботиком», одна на все четыре узла;
#   втулка и болт  — maket.vtulka(), maket.bolt(), по одному на узел;
#   правый столбик — как в макете: от пола, растёт от полки кнопки (у средней пары он же сливается со стенкой кнопки соседнего узла);
#   бобышка и левый столбик — НЕ как в макете: там они растут от пола и от сплошной спинки, а в блоке слева от кнопки по полу идёт жгут проводов
#                    (x −15…−9,3, до z 4,5), спинки нет, а у крайних узлов сразу за стенкой кнопки вращаются фланцы моторов (с y −9,95, при |x| ≥ 9,2).
#                    Поэтому бобышка с левым столбиком — консоль от полки кнопки: низ на 4,8 (над жгутом 0,3), тыл на y −9,6 (до фланца 0,35);
#   полка кнопки   — спереди короче на 0,5 мм, как в макете: туда отходит язычок.
# Чужие файлы не меняются: модули provodka и remni только читаются из КОПИИ репозитория. В копии нужна заглушка 3-0/remni/cep_plashmya/cep_v2.py
# (в git этой папки нет; из неё берётся только сборка столов 3mf, здесь она не нужна) — скрипт создаёт пустую, если её нет.
# Проверка здесь же: доска в покое, при щелчке, на упоре кнопки и в худшем случае против держателей, втулки и болта — пересечений быть не должно.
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


def kreplenie():
    """Что добавляется к держателю узла А (в его осях): консоль с бобышкой под болт, левый столбик на ней, правый столбик от пола."""
    nap = mk.napravlyayushchie()
    lev = nap & kp.kub(-40, -8, -40, 20, ZB, 40)                  # левый столбик макета — только то, что выше жгута
    prav = nap & kp.kub(-8, 20, -40, 20, 0, 40)                   # правый — как в макете
    konsol = kp.kub(XL0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.NAP_ZT) + kp.kub(mk.BOB_X0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.BOB_Z)
    return konsol + lev + prav


def vyrez(): return kp.kub(mk.XY3 - 0.3, kp.PL_X1 + 0.5, mk.BOB_Y, kp.Y_POLKA + 0.1, kp.Z_POL, kp.Z_POLKA + 0.1)       # полка кнопки спереди короче: туда отходит язычок


def otv(): return mk.cy(0.85, YB - 1.0, mk.BOB_Y + 0.5, mk.X3, mk.Z3)                                                # Ø1,7 под М2, насквозь


def derzhatel_kraj():
    """держатель крайнего узла с креплением доски"""
    return kp.derzhatel_kraj() - vyrez() + kreplenie() - otv()


def derzhatel_para():
    """держатель средней пары: крепление у обоих узлов (узел Б — тот же узел А, повёрнутый на 180°)"""
    return kp.derzhatel_para() - vyrez() - kp.B_(vyrez()) + kreplenie() + kp.B_(kreplenie()) - otv() - kp.B_(otv())


if __name__ == "__main__":
    kl0 = mk.klavisha(); vt, bt = mk.vtulka(), mk.bolt(); dk, dp = derzhatel_kraj(), derzhatel_para(); kn, sht = kp.knopka()
    pozy = (("в покое", -kp.A0), ("доска ровно", 0.0), ("щелчок", kp.TH - kp.A0), ("упор кнопки", kp.TH_M - kp.A0), ("худший случай", kp.TH_K - kp.A0))
    print("ДЕТАЛИ: доска — тел %d, %.1f × %.1f × %.1f мм; держатель крайнего узла — тел %d; держатель пары — тел %d; втулка Ø%.1f с буртиком Ø%.1f; болт М2 × %.0f"
          % (len(kl0.solids()), kl0.bounding_box().size.X, kl0.bounding_box().size.Y, kl0.bounding_box().size.Z, len(dk.solids()), len(dp.solids()), 2 * mk.R_VT, 2 * mk.R_BT, mk.V3_L))
    print("консоль с бобышкой: x %.1f…%.1f, y %.1f…%.1f, z %.1f…%.1f (бобышка до %.1f); под ней жгут проводов до 4,5; за ней фланец мотора с y −9,95 (зазор %.2f); резьбы в бобышке %.1f мм"
          % (XL0, mk.BOB_X1, YB, mk.BOB_Y, ZB, mk.NAP_ZT, mk.BOB_Z, YB + 9.95, mk.BOB_Y - YB))
    plohoe = 0; kr = kreplenie(); krB = kp.B_(kreplenie())
    for imya, d, dob in (("держатель крайнего узла", dk, (("крепление (консоль и столбики)", kr, 0.15),)), ("держатель пары", dp, (("крепление своего узла", kr, 0.15), ("крепление соседнего узла", krB, 0.15)))):
        for pz, th in pozy:
            kl = kp.nazhat(kl0, th); v = kp.per(kl, d); ok = v < 5e-3; plohoe += not ok                # доска лежит на гребне держателя — касание по замыслу, поэтому тут только объём пересечения
            if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3%s" % (pz, imya, v, "" if ok else "   <-- ПЛОХО"))
            for im2, b, nado in dob + (("втулка", vt, 0.1), ("болт", bt, 0.1), ("корпус кнопки", kn, 0.1)):
                v = kp.per(kl, b); r = kl.distance_to(b); ok = v < 5e-3 and r >= nado - 1e-6; plohoe += not ok
                if not ok or pz in ("в покое", "худший случай"): print("   доска (%s) — %-32s пересечение %.3f мм3, зазор %.2f мм%s" % (pz, im2, v, r, "" if ok else "   <-- ПЛОХО (надо %.2f)" % nado))
        for im2, b in (("втулка", vt), ("корпус кнопки", kn), ("шток кнопки", sht)):
            v = kp.per(d, b); r = d.distance_to(b); ok = v < 5e-3; plohoe += not ok; print("   %s — %-16s пересечение %.3f мм3, зазор %.2f мм%s" % (imya, im2, v, r, "" if ok else "   <-- ПЛОХО"))
        v = kp.per(d, bt); print("   %s — болт: %.2f мм3 (резьба М2 в отверстии Ø1,7 — так и задумано)" % (imya, v))
    print("ИТОГ: плохих мест %d" % plohoe)
    kl = kp.nazhat(kl0, -kp.A0)                                    # доска в покое — как в blok/klavisha.stl
    for n, b in (("klavisha", kl), ("derzhatel_kraj", dk), ("derzhatel_para", dp), ("vtulka", vt), ("bolt", bt)): export_stl(b, os.path.join(OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    json.dump({"ZB": ZB, "YB": YB, "XL0": XL0, "XL1": XL1, "X3": mk.X3, "Z3": mk.Z3, "BOB_X0": mk.BOB_X0, "BOB_X1": mk.BOB_X1, "BOB_Y": mk.BOB_Y, "BOB_Z": mk.BOB_Z, "NAP_ZT": mk.NAP_ZT, "XY3": mk.XY3, "Z_B3": mk.Z_B3, "Y_G3": mk.Y_G3,
               "T_BT": mk.T_BT, "R_VT": mk.R_VT, "R_BT": mk.R_BT, "V3_L": mk.V3_L}, open(os.path.join(OUT, "param.json"), "w", encoding="utf-8"), indent=1)
    print("готово: stl_platforma/kreplenie/ (klavisha, derzhatel_kraj, derzhatel_para, vtulka, bolt)")
