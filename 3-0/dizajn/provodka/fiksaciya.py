# -*- coding: utf-8 -*-
r"""КАК ЗАКРЕПИТЬ ДОСКУ-КЛАВИШУ (12.12.2026). Владелец: «досточка просто ложится наверх и никак не закреплена, а должна ложиться и мочь только
поворачиваться; фиксировать, чтобы ни вбок, ни вверх выйти не могла. Может быть, язычок продолжить, чтобы он вставлялся в специальный паз,
который закручивался, или ещё как-то».

Два варианта на макете (maket.py), оба — прикидка для выбора, печатные столы не собираются:
  В1 «язычок до пола, винт снизу» — идея владельца. Палка доски продлена до пола, на конце башмак. Снизу сквозь прорезь в полу в башмак вкручен
     винт М2 × 6 с цилиндрической головкой: головка не пускает доску вверх, стержень в прорези — вбок, концы прорези ограничивают качание.
  В2 «шпильки с боков» — под доской у концов два ушка; с боковых граней грифа сквозь основу в ушки вставлены две шпильки Ø0,8 (скрепка).
     Доска качается на гребнях как раньше, шпильки ходят в отверстиях ушек с зазором и не дают ей подняться.
  В3 «болт спереди сквозь щель в язычке» — вторая идея владельца: «дно не задействовать, закрепить болтом сбоку». Язычок продлён на 4 мм ниже
     палки и расширен влево; в нём щель, под щелью «ботик». Спереди, между ветвями ленты, сквозь щель в бобышку основы вкручен болт М2 × 8:
     доска держится ботиком за болт, головка болта ограничивает поворот вверх.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python -B fiksaciya.py → maket/fiks/*.stl, param.json; картинки — blender_fiksaciya.py и shema_fiks.py
"""
import json, math, os, sys
sys.dont_write_bytecode = True
import maket as m
from build123d import *
kp, bl = m.kp, m.bl
HERE = os.path.dirname(os.path.abspath(__file__)); X = m.X; MN = (Align.CENTER, Align.CENTER, Align.MIN)
# --- В1 ---
Z_H0, H_BSH, Y_BSH = kp.Z_POL + 0.3, 4.8, -0.8                                                          # низ язычка 1,3 (над полом 0,3); башмак: высота и передний край
X_S, Y_S = (kp.PL_X0 + kp.PL_X1) / 2, -2.2                                                              # ось винта
L_S = kp.Z0                                                                                             # плечо от оси качания доски до пола
DY_POK, DY_NAZH, DY_HUD = kp.A0 * L_S, (kp.TH_M - kp.A0) * L_S, (kp.TH_K - kp.A0) * L_S                 # куда уходит винт у пола: в покое вперёд, нажато и худший случай — назад
PR_Y0, PR_Y1, PR_X = Y_S - 1.0 - DY_HUD - 0.3, Y_S + 1.0 + DY_POK + 0.5, 1.15                           # прорезь в полу 2,3 мм шириной
KAR_Z, GOL_H, GOL_Z = -0.3, 1.3, -0.6                                                                   # потолок кармана под головку; высота головки; её верхняя грань (люфт вверх 0,3)
V1_L = 6.0
Z_UT, Y_UT = 10.0, -3.5                                                                                 # с этой высоты язычок тоньше: передняя грань y −3,5
# --- В2 ---
XU0, XU1 = 12.0, 14.5                                                                                   # ушки под доской по обе стороны
Y_H, Z_P, R_OTV = -3.9, 15.6, 0.7                                                                       # отверстие ушка Ø1,4 (доска ровно)
Y_P, R_P = Y_H - 0.07, 0.4                                                                              # шпилька Ø0,8


# --- В3 ---
X3, Z3 = -7.6, 10.0                                                                                     # ось болта: левее корпуса кнопки, между ветвями ленты
XY3, Z_SH3 = -9.6, 12.2                                                                                 # язычок ниже палки расширен влево до x −9,6 (с высоты 12,2)
SHX3, SHZ3 = 1.2, 1.2                                                                                   # щель 2,4 × 2,4
Z_B3, Z_UT3 = 6.9, 8.4                                                                                  # низ «ботика»; ниже 8,4 он тоньше (1,5) — мимо кромки нижней ветви ленты
BOB_X1, BOB_Y, BOB_Z = -6.9, -6.5, 12.4                                                                 # бобышка основы под резьбу: до корпуса кнопки 0,35, под ножкой кнопки 0,35
L3 = kp.Z0 - Z3; ZAZ3, V3_L = 0.3, 8.0                                                                  # плечо; зазор головка — язычок в покое; болт М2 × 8
Y_G3 = kp.Y_Z + kp.PL_T + kp.A0 * L3 + ZAZ3                                                             # нижняя грань головки болта


def klavisha_v3():
    b = kp.klavisha() + kp.kub(XY3, kp.PL_X0 + 0.01, kp.Y_Z, kp.Y_Z + kp.PL_T, Z_UT3, Z_SH3)                                         # расширение влево
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, Z_UT3, kp.Z_PLN + 0.01)                                                # язычок ниже палки
    b += kp.kub(XY3, kp.PL_X1, kp.Y_Z, Y_UT, Z_B3, Z_UT3 + 0.01)                                                                     # «ботик»
    return b - kp.kub(X3 - SHX3, X3 + SHX3, kp.Y_Z - 1, kp.Y_Z + kp.PL_T + 1, Z3 - SHZ3, Z3 + SHZ3)                                   # щель под болт


def vint_v3():
    """болт М2 × 8 с цилиндрической головкой, спереди; стоит в основе неподвижно"""
    return m.cy(1.9, Y_G3, Y_G3 + 1.3, X3, Z3) + m.cy(1.0, Y_G3 - V3_L, Y_G3 + 0.01, X3, Z3)


def osnova_v3():
    b = m.osnova() - kp.kub(XY3 - 0.3, kp.PL_X1 + 0.5, BOB_Y, kp.Y_POLKA + 0.1, kp.Z_POL, kp.Z_POLKA + 0.1)                           # полка кнопки спереди короче на 0,5: туда отходит язычок
    b += kp.kub(XY3, BOB_X1, m.Y_SP1 - 0.01, BOB_Y, kp.Z_POL - 0.01, BOB_Z)                                                          # бобышка
    return b - m.cy(0.85, m.Y_SP0 - 0.5, BOB_Y + 0.5, X3, Z3)                                                                         # Ø1,7 под М2


def cx(r, x0, x1, y, z):
    """цилиндр вдоль x"""
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))


def klavisha_v1():
    b = kp.klavisha() + kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, kp.Y_Z + kp.PL_T, Z_UT, kp.Z_PLN + 0.01)                                  # язычок продлён
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, Y_UT, Z_H0, Z_UT + 0.01)                                                                 # ниже 10 мм он тоньше (1,5): идёт мимо кромки нижней ветви ленты
    b += kp.kub(kp.PL_X0, kp.PL_X1, kp.Y_Z, Y_BSH, Z_H0, Z_H0 + H_BSH)                                                               # башмак
    return b - Pos(X_S, Y_S, Z_H0 - 0.01) * Cylinder(0.85, 4.6, align=MN)                                                            # Ø1,7 под М2


def vint_v1():
    """винт М2 × 6 с цилиндрической головкой, вкручен в башмак (доска ровно)"""
    return Pos(X_S, Y_S, GOL_Z - GOL_H) * Cylinder(1.9, GOL_H, align=MN) + Pos(X_S, Y_S, GOL_Z - 0.01) * Cylinder(1.0, V1_L, align=MN)


def osnova_v1():
    b = m.osnova()
    b -= kp.kub(X_S - PR_X, X_S + PR_X, PR_Y0, PR_Y1, m.Z_N - 1, kp.Z_POL + 1)                                                       # прорезь под стержень винта
    b -= kp.kub(X_S - 2.2, X_S + 2.2, PR_Y0 - 1.1, PR_Y1 + 1.1, m.Z_N - 1, KAR_Z)                                                    # карман под головку снизу
    return b - kp.kub(kp.PL_X0 - 0.6, kp.PL_X1 + 0.6, -7.0, kp.Y_POLKA + 0.1, kp.Z_POL, 9.5)                                         # полка кнопки подрезана снизу: туда уходит язычок


def klavisha_v2():
    b = kp.klavisha()
    for s in (-1, 1):
        x0, x1 = sorted((s * XU0, s * XU1))
        b += (kp.kub(x0, x1, kp.Y_Z, -3.1, Z_P + 1.0, kp.Z0 + 0.01) + kp.kub(x0, x1, kp.Y_Z, -2.8, Z_P - 1.1, Z_P + 1.1)) - cx(R_OTV, x0 - 1, x1 + 1, Y_H, Z_P)
    return b


def shpilki():
    return cx(R_P, -X, -XU0 + 0.2, Y_P, Z_P), cx(R_P, XU0 - 0.2, X, Y_P, Z_P)


def osnova_v2():
    return m.osnova() - cx(R_P + 0.1, -X - 0.1, -XU0 + 0.5, Y_P, Z_P) - cx(R_P + 0.1, XU0 - 0.5, X + 0.1, Y_P, Z_P)


if __name__ == "__main__":
    out = os.path.join(HERE, "maket", "fiks"); os.makedirs(out, exist_ok=True)
    A0, TH2, TH3 = -kp.A0, kp.TH_M - kp.A0, kp.TH_K - kp.A0; POZ = {"покой": A0, "нажато": TH2, "худший": TH3}
    kn, sht = kp.knopka(); rol, stp, zv, pet, shb = m.rolik(), m.stolbik_pered(), m.zvezdochka(0.0), m.lenta_petlya(False), m.shajba()
    plohoe = 0

    def prov(imya, a, b, nado=0.0, kontakt=False, dop=5e-3):
        global plohoe
        v, d = m.per(a, b), a.distance_to(b); ok = v < dop and (kontakt or d >= nado - 1e-6); plohoe += not ok
        print("   %-64s пересечение %.3f, зазор %.2f %s" % (imya, v, d, "" if ok else "  <-- ПЛОХО (надо %.2f)" % nado))

    k1, o1, v1 = klavisha_v1(), osnova_v1(), vint_v1()
    print("В1 «язычок до пола, винт снизу»: клавиша тел %d, основа тел %d | винт у пола ходит: в покое +%.2f мм вперёд, нажато −%.2f, худший −%.2f | прорезь y %.2f…%.2f (%.1f × %.1f мм), "
          "люфт вверх %.1f мм, вбок ±%.2f мм; доска может повернуться вверх от покоя ещё на %.1f° (передний край +%.2f мм)" % (
              len(k1.solids()), len(o1.solids()), DY_POK, DY_NAZH, DY_HUD, PR_Y0, PR_Y1, 2 * PR_X, PR_Y1 - PR_Y0, GOL_Z - KAR_Z + 0.6 if False else KAR_Z - GOL_Z, PR_X - 1.0,
              math.degrees(0.5 / L_S), (kp.Y_P - kp.Y_OS) * 0.5 / L_S))
    for pz, th in POZ.items():
        k, v = kp.nazhat(k1, th), kp.nazhat(v1, th)
        prov("клавиша (%s) — основа (лежит на гребнях)" % pz, k, o1, kontakt=True); prov("винт (%s) — основа" % pz, v, o1, 0.12 if pz != "худший" else 0.05)
        prov("клавиша (%s) — лента" % pz, k, pet, 0.5); prov("клавиша (%s) — кнопка" % pz, k, kn, {"покой": 0.0, "нажато": 0.3, "худший": 0.05}[pz], kontakt=(pz == "покой"))
        prov("клавиша (%s) — ролик, столбик, звёздочка" % pz, k, rol + stp + zv, 0.5)
    prov("тележка А у палки, нажата — клавиша В1 (ступенька лежит)", m.poza(bl.telezhka_n(-5.0), TH2), kp.nazhat(k1, TH2), kontakt=True, dop=0.02)
    kv = kp.nazhat(k1, A0); bb = kv.bounding_box()
    print("   клавиша В1 в покое: низ %.2f (над полом %.2f), башмак до %.2f (под нижней ветвью ленты %.2f)" % (bb.min.Z, bb.min.Z - kp.Z_POL, Z_H0 + H_BSH, m.ZM - m.R - m.T - (Z_H0 + H_BSH)))

    k2, o2 = klavisha_v2(), osnova_v2(); sh = shpilki(); sp = sh[0] + sh[1]
    print("В2 «шпильки с боков»: клавиша тел %d, основа тел %d | шпильки Ø%.1f, длина %.1f мм, в отверстиях ушек Ø%.1f" % (len(k2.solids()), len(o2.solids()), 2 * R_P, X - XU0 + 0.2, 2 * R_OTV))
    prov("шпильки — основа (сидят в отверстиях)", sp, o2, kontakt=True, dop=0.05)
    for pz, th in POZ.items():
        k = kp.nazhat(k2, th)
        prov("клавиша (%s) — основа (лежит на гребнях)" % pz, k, o2, kontakt=True); prov("клавиша (%s) — шпильки" % pz, k, sp, 0.03)
        prov("клавиша (%s) — лента" % pz, k, pet, 0.5); prov("клавиша (%s) — ролик, столбик, звёздочка" % pz, k, rol + stp + zv, 0.5); prov("клавиша (%s) — кнопка" % pz, k, kn, {"покой": 0.0, "нажато": 0.3, "худший": 0.05}[pz], kontakt=(pz == "покой"))
    for dz in (0.2, 0.5):
        v = m.per(Pos(0, 0, dz) * kp.nazhat(k2, A0), sp); print("   поднять доску В2 на %.1f мм: %s" % (dz, "упирается в шпильки" if v > 1e-3 else "свободно"))
    k3, o3, v3 = klavisha_v3(), osnova_v3(), vint_v3()
    print("В3 «болт спереди сквозь щель в язычке»: клавиша тел %d, основа тел %d | болт М2 × %.0f на высоте %.1f, x = %.1f; головка y %.2f…%.2f — между ветвями ленты | язычок у болта ходит: в покое +%.2f, "
          "нажато −%.2f, худший −%.2f | вверх от покоя доска поворачивается ещё на %.1f° (передний край +%.2f мм)" % (
              len(k3.solids()), len(o3.solids()), V3_L, Z3, X3, Y_G3, Y_G3 + 1.3, kp.A0 * L3, (kp.TH_M - kp.A0) * L3, (kp.TH_K - kp.A0) * L3, math.degrees(ZAZ3 / L3), (kp.Y_P - kp.Y_OS) * ZAZ3 / L3))
    prov("болт — лента (головка между ветвями)", v3, pet, 0.5); prov("болт — кнопка с ножками", v3, kn, 0.3); prov("основа В3 — кнопка с ножками (сидит на стенке)", o3, kn, kontakt=True)
    prov("болт — ролик, столбик, звёздочка", v3, rol + stp + zv, 0.5)
    for pz, th in POZ.items():
        k = kp.nazhat(k3, th)
        prov("клавиша (%s) — основа (лежит на гребнях)" % pz, k, o3, kontakt=True); prov("клавиша (%s) — болт" % pz, k, v3, 0.1)
        prov("клавиша (%s) — лента" % pz, k, pet, 0.5); prov("клавиша (%s) — кнопка" % pz, k, kn, {"покой": 0.0, "нажато": 0.3, "худший": 0.05}[pz], kontakt=(pz == "покой"))
        prov("клавиша (%s) — ролик, столбик, звёздочка" % pz, k, rol + stp + zv, 0.5)
    for dz in (0.2, 0.5):
        v = m.per(Pos(0, 0, dz) * kp.nazhat(k3, A0), v3); print("   поднять доску В3 на %.1f мм: %s" % (dz, "упирается в болт" if v > 1e-3 else "свободно"))
    for dx in (0.15, 0.4):
        v = m.per(Pos(dx, 0, 0) * kp.nazhat(k3, A0), v3); print("   сдвинуть доску В3 вбок на %.2f мм: %s" % (dx, "упирается в болт" if v > 1e-3 else "свободно"))
    v = m.per(kp.nazhat(k3, A0 - 2 * ZAZ3 / L3), v3); print("   повернуть доску В3 вверх ещё на %.1f°: %s" % (math.degrees(2 * ZAZ3 / L3), "упирается в головку болта" if v > 1e-3 else "свободно  <-- ПЛОХО")); plohoe += v <= 1e-3
    for xc in (-21.0, -13.0, 0.0, 13.0, 21.0):
        for pz, th in (("покой", None), ("нажато", TH2)):
            t = m.poza(bl.telezhka_n(xc), th)
            for n, q in (("основа В1", o1), ("основа В2", o2), ("шпильки", sp), ("основа В3", o3), ("болт В3", v3)):
                v = m.per(t, q)
                if v > 5e-3: plohoe += 1; print("   тележка x = %+5.1f, %s × %s — пересечение %.3f  <-- ПЛОХО" % (xc, pz, n, v))
    print("ИТОГ: %s" % ("ЧИСТО" if not plohoe else "ЕСТЬ ЗАМЕЧАНИЯ: %d" % plohoe))
    for f in os.listdir(out):
        if f.endswith(".stl"): os.remove(os.path.join(out, f))
    for n, q in (("osnova_v1", o1), ("klavisha_v1", kp.nazhat(k1, A0)), ("vint_v1", kp.nazhat(v1, A0)), ("osnova_v2", o2), ("klavisha_v2", kp.nazhat(k2, A0)), ("shpilka_L", sh[0]), ("shpilka_P", sh[1]),
                 ("osnova_v3", o3), ("klavisha_v3", kp.nazhat(k3, A0)), ("vint_v3", v3)):
        export_stl(q, os.path.join(out, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    json.dump({"X_S": X_S, "Y_S": Y_S, "Z_H0": Z_H0, "H_BSH": H_BSH, "Y_BSH": Y_BSH, "PR_Y0": PR_Y0, "PR_Y1": PR_Y1, "PR_X": PR_X, "KAR_Z": KAR_Z, "GOL_Z": GOL_Z, "GOL_H": GOL_H, "DY_POK": DY_POK,
               "DY_NAZH": DY_NAZH, "Z_UT": Z_UT, "Y_UT": Y_UT, "XU0": XU0, "XU1": XU1, "Y_P": Y_P, "Z_P": Z_P, "X3": X3, "Z3": Z3, "Y_G3": Y_G3, "Z_B3": Z_B3, "BOB_Z": BOB_Z, "BOB_Y": BOB_Y, "XY3": XY3}, open(os.path.join(out, "param.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("готово")
