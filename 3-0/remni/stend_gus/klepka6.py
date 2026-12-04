# -*- coding: utf-8 -*-
r"""Блок на 2 струны — тросовый привод (04.12.2026, владелец: «вариант со вторым мотором и второй тележкой — полный один блок»).
Всё из klepka4 (стенд на одну тележку); как в концепте 21.31 (klepka2), только на тросе:
- Струна 1 (y = 0): мотор А сзади на x = +20.2, барабан заодно с платформой; свободный ролик на x = −20.2 — на трубке заднего столбика,
  спереди — передний столбик-стопор.
- Струна 2 (y = LANE): узел струны 1, повёрнутый на 180° (тележка, трос, ролик на x = +20.2 со столбиками, доска с уголками).
  Барабан струны 2 — на x = −20.2, крутит его мотор Б, стоящий СЗАДИ рядом с мотором А (x = −20.2, так же, как А):
  ДЛИННЫЙ ШТЫК Ø5.4 заодно с барабаном Б проходит сквозь задний столбик, трубку (на ней крутится ролик струны 1) и передний столбик
  струны 1; задний конец — квадрат 3.8 (диагональ 5.37 — проходит в дырки Ø5.7) — в гнездо платформы Б. Спереди барабан Б держит
  ещё один передний столбик. Сборка: штык с барабаном вставляют спереди, потом ставят столбик.
- Шаг струн LANE = 13 (минимум для тележки-рамки 12.4; по ТЗ 21.4 — 11.25: для него тележку и доску надо сузить на ~1.8).
- Короба нет (владелец: может, и без короба — его потом). Накладки сужены до ±6.25 (между соседними 0.5).
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka6.py → asm_k6/*.stl; сцена — blender_klepka6.py → klepka6.blend
"""
import math, os
from build123d import *
import klepka4 as K4
import nasadka_demo as nd

k = K4.k
KR = lambda xc=0.0: Part() if K4.NIZ_TEL else K4.kryshka(xc)   # 04.12: низкая тележка — накладки нет
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_k6"); os.makedirs(A, exist_ok=True)
BB, CZ, CY = k.BB, k.CZ, k.CY
X_R, Z_M, R_DR, R_FLD, Y_FL, CORE_W, T_DIV = K4.X_R, K4.Z_M, K4.R_DR, K4.R_FLD, K4.Y_FL, K4.CORE_W, K4.T_DIV
LANE = 13.0
K4.BORT_Y = LANE / 2 - 0.25                  # накладки ±6.25 — соседние не касаются
SQ_B, SQ_G, BOSS_R, BOSS_L = 3.8, 0.1, 4.5, 1.0   # квадрат штыка Б 3.8 в гнезде 4.0; бобышка платформы Б Ø9 × 1.0 (до заднего столбика 0.35)
R_SH = K4.TB_RI - 0.15                       # штык Б Ø5.4 (в дырках Ø5.7 / Ø6.0)
Y_PT = k.Y_PLAT                              # верх платформы Б (мотор Б — так же, как А)
Y_BT = Y_PT + BOSS_L                         # верх бобышки = начало круглого штыка
Y_SB = Y_PT - nd.T_PL3 - 0.6 + 0.3           # дно гнезда (в пояске платформы осталось 0.3 — над шляпками винтов ротора)


def L2(p):                                   # узел струны 1 → струна 2 (поворот на 180° вокруг вертикали + сдвиг)
    return Pos(0, LANE, 0) * Rot(0, 0, 180) * p


def MB(p):                                   # мотор А → мотор Б (тот же узел на x = −20.2)
    return Pos(-2 * X_R, 0, 0) * p


def platforma_b():                           # платформа Б: как у А, но вместо барабана — бобышка с квадратным гнездом под штык
    z0 = nd.T3
    pl = CZ(nd.R3, z0, z0 + nd.T_PL3) + CZ(nd.REC3_R - 0.15, z0 - 0.6, z0 + 0.01)
    for x, y in nd.HOLES3: pl -= CZ(1.1, z0 - 1, z0 + nd.T_PL3 + 1, x, y) + CZ(nd.HEAD_R + 0.2, z0 + nd.T_PL3 - nd.CB3, z0 + nd.T_PL3 + 1, x, y)
    pl += CZ(BOSS_R, z0 + nd.T_PL3 - 0.01, z0 + nd.T_PL3 + BOSS_L)
    zs = Y_SB - k.Y_ROT
    pl -= Pos(0, 0, zs) * Box(SQ_B + 2 * SQ_G, SQ_B + 2 * SQ_G, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return MB(k.na_os(pl))


def kap_y(axis_z=False):                     # дырка-капля, острие к −y (печать барабана Б торцом на стол, штык вверх)
    kp = K4.kaplya(None)
    return Rot(0, 0, 90) * Rot(0, 90, 0) * kp if axis_z else Rot(90, 0, 0) * kp


def baraban_b():                             # барабан Б заодно с длинным штыком; ось (x = −X_R, z = Z_M), середина на y = LANE
    x0, yc = -X_R, LANE
    d = CY(R_DR, yc - CORE_W / 2, yc + CORE_W / 2, x0, Z_M) + CY(R_DR + 0.6, yc - T_DIV / 2, yc + T_DIV / 2, x0, Z_M)
    d += CY(R_FLD, yc - Y_FL, yc - CORE_W / 2 + 0.01, x0, Z_M) + CY(R_FLD, yc + CORE_W / 2 - 0.01, yc + Y_FL, x0, Z_M)
    yb = yc - Y_FL                           # задний торец барабана: конус к штыку (жёсткость у корня; печать — штык вверх)
    d += Pos(x0, yb + 0.01, Z_M) * Rot(90, 0, 0) * Cone(4.5, R_SH, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    d += CY(R_SH, Y_BT, yb + 0.02, x0, Z_M)                                                  # круглый штык Ø5.4
    d += Pos(x0, (Y_SB + 0.2 + Y_BT + 0.3) / 2, Z_M) * Box(SQ_B, Y_BT + 0.3 - Y_SB - 0.2, SQ_B)   # квадрат 3.8 — в гнездо платформы Б
    d -= Pos(x0, yc + K4.B2_YM, Z_M) * kap_y(False)          # передний отсек — капля вдоль x
    d -= Pos(x0, yc - K4.B2_YM, Z_M) * kap_y(True)           # задний отсек — капля вдоль z (крестом)
    for (dx, dz), L in VN_B:                                 # винты М2 с переднего торца: каждый — поперёк своей капли
        x, z, y1 = x0 + dx, Z_M + dz, yc + Y_FL
        d -= CY(0.85, y1 - L - 0.1, y1 + 1, x, z) + Pos(x, y1 + 0.01, z) * Rot(-90, 0, 0) * Cone(2.0, 1.1, 0.91, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return d


VN_B = (((K4.VN_R, 0.0), 4.0), ((0.0, K4.VN_R), 6.0))   # (dx, dz), длина: М2 × 4 — в передний отсек, М2 × 6 — в задний


def vinty_b():
    v = Part()
    for (dx, dz), L in VN_B:
        x, z, y1 = -X_R + dx, Z_M + dz, LANE + Y_FL
        v += Pos(x, y1, z) * Rot(-90, 0, 0) * Cone(1.9, 1.0, 0.9, align=(Align.CENTER, Align.CENTER, Align.MAX)) + CY(1.0, y1 - L, y1 - 0.89, x, z)
    return v


def pazy1():                                 # пазы и дырки дна под узел струны 1 (как в klepka4.osnova_r)
    c = Part()
    for s_ in (-1, 1):
        c += BB(*sorted((s_ * (k.PX1 - K4.UG_LEN - K4.UG_G), s_ * (k.PX1 + K4.UG_G))), -K4.UG_W - K4.UG_G, K4.UG_W + K4.UG_G, k.T_B - K4.UG_D, k.T_B + 1)
        for x in K4.UG_SCR: c += dyrka_vint(s_ * x, 0)
    c += BB(-X_R - K4.POST_HX - K4.UG_G, -X_R + K4.POST_HX + K4.UG_G, K4.POST_Y0 - K4.UG_G, K4.POST_Y1 + K4.UG_G, k.T_B - K4.UG_D, k.T_B + 1)
    c += paz_pered(0.0)
    for x, y in K4.PB_SCR: c += dyrka_vint(x, y)
    return c


def paz_pered(dy):                           # паз под шип переднего столбика + 2 дырки под винты
    c = BB(-X_R - K4.PF_TX - K4.UG_G, -X_R + K4.PF_TX + K4.UG_G, K4.PF_TY0 - K4.UG_G + dy, K4.PF_TY1 + K4.UG_G + dy, k.T_B - K4.UG_D, k.T_B + 1)
    for x, y in K4.PF_SCR: c += dyrka_vint(x, y + dy)
    return c


def dyrka_vint(x, y):                        # сквозь дно под потайной М2 снизу
    return CZ(1.1, -1, k.T_B, x, y) + Pos(x, y, -0.01) * Cone(2.0, 1.1, 0.92, align=(Align.CENTER, Align.CENTER, Align.MIN))


def osnova6():
    y0 = k.SK_Y0 - k.SK_TR - 3.0; y1 = LANE - K4.POST_Y0 + 2.0
    b = BB(-34.5, 34.5, y0, y1, 0, k.T_B)
    b -= pazy1() + L2(pazy1()) + paz_pered(LANE)
    for xm in (X_R, -X_R):                   # салазки моторов А и Б — саморезы М2 × 6
        for sx in (-1, 1): b -= CZ(0.85, -1, k.T_B + 1, xm + sx * k.SK_EX, k.SK_SCR_Y)
    return b


def lane1_static():                          # неподвижное струны 1 без мотора и барабана
    d = {"ролик": K4.rolik(), "столбик": K4.stolbik(), "столбик передний": K4.stolbik_pered(), "уголки": K4.ugolki(), "доска": K4.rejka()}
    if K4.KLAVISHA: d.update({"клавиша": K4.klavisha(), "кнопка": K4.knopka_kl()})
    return d


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pv = K4.privod()
    stat = {"дно": osnova6(), "салазки А": k.salazki(), "мотор А": k.motor(), "салазки Б": MB(k.salazki()), "мотор Б": MB(k.motor()),
            "переходник А": pv["переходник"], "платформа А": pv["платформа"], "винты А": pv["винты"], "винты нити А": pv["винты нити"],
            "переходник Б": MB(pv["переходник"]), "платформа Б": platforma_b(), "винты Б": MB(pv["винты"]),
            "барабан Б": baraban_b(), "винты нити Б": vinty_b(), "столбик передний Б": Pos(0, LANE, 0) * K4.stolbik_pered(),
            "винты дна": K4.vinty_ug() + K4.vinty_st() + L2(K4.vinty_ug() + K4.vinty_st()) + Pos(0, LANE, 0) * K4.vinty_st()}
    for n, p in lane1_static().items():
        stat[n + " 1"] = p; stat[n + " 2"] = L2(p)
    ok = [{"дно", "мотор А"}, {"дно", "мотор Б"}, {"салазки А", "мотор А"}, {"салазки Б", "мотор Б"}, {"мотор А", "винты А"}, {"мотор Б", "винты Б"},
          {"переходник А", "винты А"}, {"платформа А", "винты А"}, {"переходник Б", "винты Б"}, {"платформа Б", "винты Б"},
          {"платформа А", "винты нити А"}, {"барабан Б", "винты нити Б"}, {"платформа Б", "барабан Б"},   # квадрат в гнезде (проверка зазора — ниже)
          {"дно", "винты дна"}, {"уголки 1", "винты дна"}, {"уголки 2", "винты дна"}, {"столбик 1", "винты дна"}, {"столбик 2", "винты дна"},
          {"столбик передний 1", "винты дна"}, {"столбик передний 2", "винты дна"}, {"столбик передний Б", "винты дна"},
          {"доска 1", "клавиша 1"}, {"доска 2", "клавиша 2"}, {"клавиша 1", "кнопка 1"}, {"клавиша 2", "кнопка 2"}]
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    v = iv(stat["платформа Б"], stat["барабан Б"])
    if v > 0.001: bad += 1; print("  квадрат штыка Б не входит в гнездо: %.3f" % v)
    for n in ("столбик 1", "столбик передний 1"):
        g = stat["барабан Б"].distance_to(stat[n])
        if g < 0.1: bad += 1; print("  штык Б — %s: зазор %.2f" % (n, g))
    xs = (-21.0, -10.0, 0.0, 10.0, 21.0)
    for xc in xs:
        mov = {"тележка 1": K4.telezhka(xc), "тележка 2": L2(K4.telezhka(-xc)), **({} if K4.NIZ_TEL else {"накладка 1": KR(xc), "накладка 2": L2(KR(-xc))})}
        for n, q in stat.items():
            for m, p in mov.items():
                v = iv(p, q)
                if v > 0.01: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, m, n, v))
        for m, tr in (("трос 1", K4.tros(xc)), ("трос 2", L2(K4.tros(-xc)))):
            for n in ("дно", "мотор А", "мотор Б", "салазки А", "салазки Б", "переходник А", "переходник Б", "платформа Б",
                      "столбик 1", "столбик 2", "столбик передний 1", "столбик передний 2", "столбик передний Б", "уголки 1", "уголки 2"):
                v = iv(tr, stat[n])
                if v > 0.005: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, m, n, v))
        for xc2 in xs:                      # тележки соседних струн при любом сочетании положений
            v = iv(K4.telezhka(xc) + KR(xc), L2(K4.telezhka(-xc2) + KR(-xc2)))
            if v > 0.001: bad += 1; print("  тележки 1 (x=%+.0f) и 2 (x=%+.0f) %.3f" % (xc, xc2, v))
    bb = stat["дно"].bounding_box()
    print("БЛОК НА 2 СТРУНЫ (трос): %s | шаг %.1f, штык Б Ø%.1f (квадрат %.1f в гнезде), дно %.1f × %.1f, верх %.2f" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, LANE, 2 * R_SH, SQ_B, bb.size.X, bb.size.Y, K4.Z_RT1 if K4.NIZ_TEL else K4.Z_BORT1))
    exp = {"osnova": stat["дно"], "salazki_a": stat["салазки А"], "motor_a": stat["мотор А"], "salazki_b": stat["салазки Б"], "motor_b": stat["мотор Б"],
           "perehodnik_a": stat["переходник А"], "platforma_a": stat["платформа А"], "vinty_a": stat["винты А"] + stat["винты нити А"],
           "perehodnik_b": stat["переходник Б"], "platforma_b": stat["платформа Б"], "vinty_b": stat["винты Б"],
           "baraban_b": stat["барабан Б"], "vinty_niti_b": stat["винты нити Б"], "stolbik_p_b": stat["столбик передний Б"], "vinty_dna": stat["винты дна"],
           "tel1": K4.telezhka(0), "tel2": L2(K4.telezhka(0)),
           **({} if K4.NIZ_TEL else {"nakl1": KR(0), "tab1": K4.tabletka(0), "nakl2": L2(KR(0)), "tab2": L2(K4.tabletka(0))})}
    for n, p in lane1_static().items():
        t = {"ролик": "rolik", "столбик": "stolbik", "столбик передний": "stolbik_p", "уголки": "ugolki", "доска": "rejka", "клавиша": "klavisha", "кнопка": "knopka"}[n]
        exp[t + "1"] = stat[n + " 1"]; exp[t + "2"] = stat[n + " 2"]
    for n, p in exp.items():
        if K4.NIZ_TEL and n.startswith(("nakl", "tab")): continue
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
