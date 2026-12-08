# -*- coding: utf-8 -*-
r"""СТЕНД С МОТОРОМ под вариант «флажки внахлёст на одном болте» (08.12.2026). Владелец, после ручного стенда с этим узлом:
«теперь кстати на этой основе можно переделать стенд с двигателями». Лента, флажки, винт и тележка — те же, что в ruchnoj_ushki.py;
механика (дно, салазки, мотор, платформа со штыком, венец, ролик, задний столбик) — как в lenta_kanat.py. Переделано то, что стоит на пути
нового узла, и то, что держит доску:
- УГОЛКИ-СТОЙКИ (их два, теперь зеркальные): доска узкая (y −5.0…2.3) и толще (2.5), поэтому опора доски — ПЕРЕМЫЧКА над окном звёздочки
  (z 18.3…21.8, под ней проходят зубья и лента) с шипом в паз доски; задняя колонка — как была, тоже с шипом. Передняя колонка — только до 21.5
  и с y 3.5: над ней проезжает толстая стенка тележки, мимо неё ложится на звёздочку косынка ленты.
- УПОР ХОДА: у тележки нет пола, а длиннее 52 мм стенд быть не может — поэтому низ обеих стенок тележки короче (±3.4 вместо ±4.25, ниже 21.7):
  на ±21.1 толстая стенка упирается в переднюю колонку уголка, тонкая — в блок на задней колонке. Печать тележки по-прежнему без мостиков.
- ПЕРЕДНИЙ СТОЛБИК РОЛИКА: срезан верхний дальний угол 2.4 × 2.4 (как у заднего) — у края хода на него опускается косынка верхнего конца ленты.
- ДОСКА 52 × 7.3 × 2.5 с пазами под шипы.
Запуск (после lenta_kanat.py, ruchnoj_stend.py и ruchnoj_ushki.py): python motor_flazhki.py → asm/m_*.stl, params_m.json (сцена), stl/mot_*.stl (на стол);
сцена — blender_lenta_kanat.py -- mflazhki check render → lenta_kanat_motor_flazhki.blend (+ img/m_*.png); стол 164 — make_3mf_lk.py (ленты — стол 163)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from build123d import *
import lenta_kanat as lk
import ruchnoj_ushki as ru

k, k4 = lk.k, lk.k4
BB, CZ, CY = lk.BB, lk.CZ, lk.CY
X_R, T, W_L, L0 = lk.X_R, lk.T, lk.W_L, lk.L0
X0, X1 = k4.LEG_X0, k.PX1                        # стенка уголка: x 24.5…26.0
Z_D0, Z_D1 = ru.Z_D0, ru.Z_D1                    # доска 21.8…24.3
YB0, YB1 = ru.YB0, ru.YB1                        # доска y −5.0…2.3
Y_C1 = 3.5                                       # передняя колонка уголка — с y 3.5 (была с 3.1): косынка ленты ложится на звёздочку мимо неё
Z_C1 = Z_D0 - 0.3                                # верх передней колонки и упорного блока 21.5 — под верхней частью стенок тележки (она с 21.7)
Z_LN0 = 18.3                                     # низ перемычки над окном: зубья звёздочки на x ≥ 24.5 поднимаются до 17.88
Z_N1 = Z_D0 - 0.1                                # ниже 21.7 стенки тележки короче (±3.4) — их торцы и есть упоры хода
Y_K0 = 0.8                                       # шип перемычки в паз доски: y 0.8…2.3
SREZ = 2.4                                       # срез верхнего дальнего угла переднего столбика (как у заднего в lenta_kanat.py)


def ugolok_m(s_):
    """уголок-стойка под узкую доску: s_ = +1 — у звёздочки, −1 — у ролика (зеркальные). От уголка klepka4 остались стенка с окном, лапка и задняя колонка"""
    X = lambda a, c: sorted((s_ * a, s_ * c))
    u = k4.ugolok(s_)
    u -= BB(*X(X0 - 1, X1 + 1), k4.LEG_Y0 - 0.01, Y_C1, k4.Z_WV, 40)                                    # окно шире спереди: передняя колонка — с y 3.5
    u -= BB(*X(X0 - 1, X1 + 1), YB1, 20, Z_C1, 40)                                                      # спереди от доски выше 21.5 ничего: там едет толстая стенка тележки
    u += BB(*X(X0, X1), -k4.LEG_Y0 - 0.01, Y_C1 + 0.01, Z_LN0, Z_C1)                                    # перемычка над окном, между колонками
    u += BB(*X(X0, X1), -k4.LEG_Y0 - 0.01, YB1, Z_C1 - 0.01, Z_D0)                                      # на ней — опора доски
    u += BB(*X(X0, X1), Y_K0, YB1, Z_D0 - 0.01, Z_D0 + k4.RN_D)                                         # и шип в паз доски
    u += BB(*X(X0, X1), -k4.TY, -(k4.RAIL_Y - 0.25) + 0.01, ru.Z_FL0, Z_C1)                             # блок на задней колонке — упор тонкой стенки тележки
    return u


def doska_m():
    """доска 52 × 7.3 × 2.5 (y −5.0…2.3): снизу на концах пазы под заднюю колонку уголка и под шип перемычки"""
    d = BB(-X1, X1, YB0, YB1, Z_D0, Z_D1)
    for s_ in (-1, 1):
        X = lambda a, c: sorted((s_ * a, s_ * c))
        d -= BB(*X(X0 - 0.1, X1 + 1), YB0 - 1, -(k4.LEG_Y0 - 0.1), Z_D0 - 1, Z_D0 + k4.RN_D)
        d -= BB(*X(X0 - 0.1, X1 + 1), Y_K0 - 0.1, YB1 + 1, Z_D0 - 1, Z_D0 + k4.RN_D)
    return d


def telezhka_m(xc=0.0):
    """тележка ручного стенда (ru.telezhka_u), но низ обеих стенок короче: ниже 21.7 — только ±3.4 вдоль хода. Эти торцы — упоры хода"""
    t = ru.telezhka_u(xc)
    for s in (1, -1):
        t -= BB(*sorted((xc + s * lk.XB, xc + s * (k4.TX + 1))), -20, 20, ru.Z_FL0 - 1, Z_N1)
    return t


def stolbik_pered_m():
    """передний столбик ролика из klepka4 со срезанным верхним дальним углом — под косынку верхнего конца ленты у края хода"""
    xl, zt = -X_R - k4.POST_HX, k4.POST_Z1
    prof = [(xl - 0.5, zt - SREZ - 0.5), (xl - 0.5, zt + 0.5), (xl + SREZ + 0.5, zt + 0.5)]
    klin = Pos(0, k4.PF_Y1 + 0.01, 0) * Rot(90, 0, 0) * extrude(make_face(Polyline(*prof, close=True)), k4.PF_Y1 - k4.PF_Y0 + 1.02)
    return k4.stolbik_pered() - klin


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = k4.privod(); vn_l = lk.venec_lok(memb=False)
    ugl = ugolok_m(-1) + ugolok_m(1); d = doska_m(); stp = stolbik_pered_m()
    stat = {"дно": k.osnova(), "салазки": k.salazki(), "мотор": k.motor(), "столбик": lk.stolbik_srez(), "столбик передний": stp,
            "винты столбика": k4.vinty_st(), "доска": d, "уголки": ugl, "винты уголков": k4.vinty_ug(),
            "переходник": pv["переходник"], "винты": pv["винты"], "платформа со штыком": k.na_os(lk.platforma_lok()), "венец": k.na_os(vn_l),
            "винт венца": k.na_os(lk.vint_venca_lok()), "ролик": lk.rolik()}
    ok = [{"дно", "мотор"}, {"салазки", "мотор"}, {"мотор", "винты"}, {"переходник", "винты"}, {"платформа со штыком", "винты"}, {"платформа со штыком", "винт венца"},
          {"венец", "винт венца"}, {"дно", "винты уголков"}, {"уголки", "винты уголков"}, {"дно", "винты столбика"}, {"столбик", "винты столбика"},
          {"столбик передний", "винты столбика"}]
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    xs = (-lk.TRAVEL - 0.1, -lk.TRAVEL, -20.0, -19.0, -15.0, 0.0, 15.0) + tuple(16.0 + 0.25 * i for i in range(21)) + (lk.TRAVEL + 0.1,)
    for xc in xs:
        st = dict(stat); st["венец"] = k.na_os(Rot(0, 0, math.degrees(xc / lk.RN)) * vn_l)             # венец повёрнут вслед за тележкой
        for nh, h in (("тележка", telezhka_m(xc)), ("флажок А", ru.uzel_A(xc)), ("флажок Б", ru.uzel_B(xc)), ("винт", ru.vint_u(xc))):
            for n, q in st.items():
                v = iv(h, q)
                if v > 0.005: bad += 1; print("  x=%+.2f %s × %s %.3f" % (xc, nh, n, v))
    tl, ua, ub, vn = telezhka_m(0), ru.uzel_A(0), ru.uzel_B(0), ru.vint_u(0)
    lt_sc = ru.lenta_u(scene=True)
    lt_a, lt_b = Pos(0, 0, ru.Z0) * lt_sc, Pos(-L0, 0, ru.Z0) * lt_sc
    for n, v in {"лента(А) × тележка": iv(lt_a, tl), "лента(Б) × тележка": iv(lt_b, tl), "тележка × флажок А": iv(tl, ua), "тележка × флажок Б": iv(tl, ub)}.items():
        if v > 0.005: bad += 1; print("  %s %.3f" % (n, v))
    tb = tl.bounding_box(); wb = YB1 - YB0
    print("СТЕНД С МОТОРОМ, «флажки внахлёст на одном болте»: %s | длина %.1f (гриф 52); доска %.1f × %.1f × %.1f (y %.1f…%.1f), жёсткость %.0f %% от 10 × 2; "
          "перемычка уголка z %.1f…%.1f, над зубьями звёздочки %.2f; передняя колонка y %.1f…%.2f до %.1f; "
          "тележка %.1f × %.1f × %.2f, верх %.2f, тел %d, низ стенок ±%.1f; до упора у края хода %.2f; тележка до доски %.2f; "
          "флажки над столбиками ролика %.2f, кончик винта над ними %.2f" % (
              "ЧИСТО" if not bad else "%d проблем" % bad, 2 * X1, 2 * X1, wb, ru.T_D, YB0, YB1, 100 * wb * ru.T_D ** 3 / (2 * k4.RAIL_Y * 2.0 ** 3),
              Z_LN0, Z_D0, Z_LN0 - (lk.Z_M + math.sqrt((lk.R + lk.TOOTH_H) ** 2 - (X0 - X_R) ** 2)), Y_C1, k4.RAIL_Y - 0.25, Z_C1,
              tb.size.X, tb.size.Y, tb.size.Z, ru.Z_RT1, len(tl.solids()), lk.XB, telezhka_m(lk.TRAVEL).distance_to(ugl), tl.distance_to(d),
              ru.Z0 - k4.POST_Z1, ru.Z_VT - ru.V_L - k4.POST_Z1))
    for n, q in (("m_ugolki", ugl), ("m_stolbik_p", stp), ("m_rejka", d), ("m_tel", tl), ("m_ushkoA", ua), ("m_ushkoB", ub), ("m_vint", vn), ("m_lenta_razvertka", lt_sc)):
        export_stl(q, os.path.join(lk.OUT, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    prm = json.load(open(os.path.join(HERE, "params.json"))); prm["A_X"] = 0.0; prm["A_XA"] = -ru.X_F; prm["A_XB"] = -ru.X_F
    json.dump(prm, open(os.path.join(HERE, "params_m.json"), "w"), indent=1)
    prn = {"mot_ugolok_zv": Rot(0, 90, 0) * ugolok_m(1),                             # наружной гранью на стол, лапка вверх
           "mot_ugolok_rol": Rot(0, -90, 0) * ugolok_m(-1),
           "mot_stolbik_p": Rot(90, 0, 0) * stp,                                     # как на столе 146
           "mot_doska": Rot(180, 0, 0) * d,                                          # пазами вверх
           "mot_telezhka": Rot(180, 0, 0) * tl}                                      # верхом на стол
    for n, q in prn.items():
        bb = q.bounding_box(); q = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * q; bb = q.bounding_box()
        export_stl(q, os.path.join(lk.PRN, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
        print("  на печать %-15s %6.2f × %5.2f × %5.2f  объём %7.1f мм³, тел %d" % (n, bb.size.X, bb.size.Y, bb.size.Z, q.volume, len(q.solids())))
    print("готово")
