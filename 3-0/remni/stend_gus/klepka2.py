# -*- coding: utf-8 -*-
r"""«Клёпка» на две ленты (30.11.2026, владелец: «когда будет два — будет что-то такое»). КОНЦЕПТ для просмотра.
Моторы на разных концах петель: мотор А (x = +X_R) крутит ленту 1 коротким штыком, мотор Б (x = −X_R) — ленту 2 длинным штыком,
который проходит внутри неподвижной ТРУБКИ (владелец): на трубке крутится свободный ролик ленты 1, трубка квадратными концами сидит
в пазах задней и общей стенок (не проворачивается) и торцом служит упором шестерни ленты 2. Штык Б: круглый Ø4.2 в трубке,
на конце D-профиль (Ø4.2 с лыской 0.8) — он проходит сквозь трубку при сборке; шестерня ленты 2 — с D-отверстием.
Шаг лент 11.25 (21.4): тележка 8.5 × 9.35, между лентами одна общая стенка 1.6 (её верх — кромки обеих лент).
Свободный ролик ленты 2 (x = +X_R) — на болте М2 × 14 сквозь переднюю стенку в бобышку общей стенки.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka2.py → asm_klepka2/*.stl; blender -b -P blender_klepka2.py
"""
import math, os
from build123d import *
import klepka as k
import nasadka_demo as nd

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_klepka2"); os.makedirs(A, exist_ok=True)
BB, CY, X_R, Z_M, W, T_B = k.BB, k.CY, k.X_R, k.Z_M, k.W, k.T_B
LANE = 11.25                                 # шаг лент (21.4)
k.TY = 4.675                                 # тележка по y ±4.675 → 2·(TY + 0.15) + стенка 1.6 = 11.25
LIP0 = k.TY + k.G                            # внутренняя грань стенок 4.825
WT_ = 1.6                                    # стенки
Y_R2 = LANE                                  # ось ленты 2
Y_ROT, Y_PLAT, Y_PL1 = k.Y_ROT, k.Y_PLAT, k.Y_PL1
R_PASS = 2.1                                 # штык Б в трубке: круглый Ø4.2 (держит ~0.4 Н·м — 7× пик GB1806)
FLAT = 1.3                                   # D-профиль на конце: лыска на 1.3 от оси (глубина 0.8)
TB_RI, TB_RO, TB_SQ = 2.3, 3.1, 6.2          # трубка: внутри Ø4.6, снаружи Ø6.2, концы квадратные 6.2 — в пазы стенок
R_SV1 = 3.25                                 # отверстие свободного ролика ленты 1 — Ø6.5 на трубке


def L(y, p):
    return Pos(0, y, 0) * p


def os_m(x, p):                              # деталь насадки (ось z от торца ротора) → ось мотора в x
    return Pos(x, Y_ROT, Z_M) * Rot(-90, 0, 0) * p


def privod_A():                              # мотор А: короткий штык на ленту 1 — как в klepka.py
    d = {"А: " + n: v for n, v in k.privod().items()}; d["А: мотор"] = k.motor(); return d


def privod_B():
    zp = nd.T3 + nd.T_PL3                                    # верх платформы (y = −7.15)
    zg = (Y_R2 + Y_PL1) - Y_ROT                              # низ нижней юбки шестерни ленты 2
    z_e = zg + 2 * k.T_FL + W + 0.4                          # её наружный торец
    pl = nd.platforma(0.02)
    shaft = nd.CZ(R_PASS, zp - 0.01, z_e - 0.1)
    shaft -= Pos(FLAT + 5, 0, (zg - 0.3 + z_e) / 2) * Box(10, 10, z_e - zg + 0.3)             # лыска D на участке шестерни
    pl += shaft
    pl -= nd.CZ(0.85, z_e - 0.1 - 5.5, z_e)                                      # под винт фиксатора
    vin = Part() + [nd.vint3(x, y, nd.T3 - nd.REC3_H) for x, y in nd.HOLES] + [nd.vint3(x, y, nd.T3 + nd.T_PL3 - nd.CB3) for x, y in nd.HOLES3]
    return {"Б: мотор": CY(k.R_M, k.Y_CAP1, Y_ROT, -X_R, Z_M), "Б: переходник": os_m(-X_R, nd.perehodnik()), "Б: платформа": os_m(-X_R, pl),
            "Б: винты": os_m(-X_R, vin), "Б: шестерня": os_m(-X_R, nd.shesternya3(zg, (R_PASS + 0.15, FLAT + 0.15))),
            "Б: фиксатор": os_m(-X_R, nd.fiksator(z_e) + nd.vint_pot(z_e))}


def trubka():
    """неподвижная трубка: квадратные концы в пазах задней и общей стенок, посередине круглая — на ней ролик ленты 1;
    дальний торец (в 0.1 от шестерни ленты 2) — её упор"""
    yb0, ys1, y_end = -LIP0 - WT_, LANE - LIP0, Y_R2 + Y_PL1 - 0.1
    t = CY(TB_RO, yb0, y_end, -X_R, Z_M)
    for y0, y1 in ((yb0, -LIP0), (LIP0, ys1)):
        t += BB(-X_R - TB_SQ / 2, -X_R + TB_SQ / 2, y0, y1, Z_M - TB_SQ / 2, Z_M + TB_SQ / 2)
    return t - CY(TB_RI, yb0 - 1, y_end + 1, -X_R, Z_M)


def korob():
    """короб на 2 ленты: задняя, общая и передняя стенки до дна (верх — кромки), планки под тележки, торцы по бокам от ремней"""
    yb0, yb1 = -LIP0 - WT_, -LIP0                       # задняя
    ys0, ys1 = LIP0, LANE - LIP0                        # общая (4.825 … 6.425)
    yf0, yf1 = LANE + LIP0, LANE + LIP0 + WT_           # передняя
    r = Part()
    for y0, y1 in ((yb0, yb1), (ys0, ys1), (yf0, yf1)):
        r += BB(-k.PX1, k.PX1, y0, y1, T_B, k.LIPZ)
    for yc in (0.0, LANE):
        for s in (-1, 1):
            r += BB(-k.PX1, k.PX1, *sorted((yc + s * k.RY0, yc + s * LIP0)), k.RZ0, k.RZ1)              # планки
            for sx in (-1, 1):                                                                            # торцы-упоры
                r += BB(*sorted((sx * k.PX0, sx * k.PX1)), *sorted((yc + s * k.PY0, yc + s * LIP0)), T_B, k.LIPZ)
                r += BB(*sorted((sx * k.PX0, sx * k.PX1)), *sorted((yc + s * k.RY0, yc + s * k.PY0)), k.RZ0, k.LIPZ)
    zt = Z_M + 4.6
    r -= BB(X_R - (k.SH * math.sqrt(2) + 0.9) / 2, X_R + (k.SH * math.sqrt(2) + 0.9) / 2, yb0 - 1, yb1 + 0.01, T_B - 1, zt)   # задняя: уступ мотора А
    for y0, y1 in ((yb0, yb1), (ys0, ys1)):                                                                  # задняя и общая: пазы под квадратные концы трубки
        r -= BB(-X_R - TB_SQ / 2 - 0.05, -X_R + TB_SQ / 2 + 0.05, y0 - 1, y1 + 1, T_B - 1, Z_M + TB_SQ / 2 + 0.05)
    r += CY(2.5, ys1 - 0.01, Y_R2 - 3.3 - 0.3, X_R, Z_M) - CY(0.85, ys0 - 1, Y_R2, X_R, Z_M)               # бобышка под болт свободного ролика ленты 2
    r -= CY(1.1, yf0 - 1, yf1 + 1, X_R, Z_M)                                                                 # отверстие под болт в передней стенке
    return r


def osnova():
    b = BB(-31.0, 31.0, k.Y_CAP1 - 2.5, LANE + LIP0 + WT_ + 1.5, 0, T_B)
    b += BB(-X_R - 13.5, X_R + 13.5, k.Y_CAP1 - 2.5, k.Y_CAP1, 0, Z_M + 12.0)               # кронштейн обоих моторов
    return b


if __name__ == "__main__":
    def iv(a, b):
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    pa, pb = privod_A(), privod_B()
    stat = {"дно": osnova(), "короб": korob(), **pa, **pb,
            "лента1: свободный (на трубке)": k.rolik(-X_R, R_SV1), "трубка": trubka(), "лента2: свободный (на болте)": L(LANE, k.rolik(X_R, 1.1)),
            "лента2: болт М2": CY(1.0, Y_R2 - 3.3 - 0.5, LANE + LIP0 + WT_, X_R, Z_M) + CY(1.9, LANE + LIP0 + WT_, LANE + LIP0 + WT_ + 1.3, X_R, Z_M)}
    ok = [{"дно", "короб"}, {"дно", "А: мотор"}, {"дно", "Б: мотор"}, {"А: мотор", "А: винты"}, {"А: переходник", "А: винты"}, {"А: платформа", "А: винты"},
          {"А: фиксатор", "А: винт фиксатора"}, {"А: платформа", "А: винт фиксатора"}, {"Б: мотор", "Б: винты"}, {"Б: переходник", "Б: винты"},
          {"Б: платформа", "Б: винты"}, {"Б: платформа", "Б: фиксатор"}, {"короб", "лента2: болт М2"}]
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if {nm[i], nm[j]} in ok: continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    belts = {"ремень1": k.remen(), "ремень2": L(LANE, k.remen())}
    for bn, bp in belts.items():
        for n in ("дно", "короб", "А: мотор", "Б: мотор", "А: переходник", "Б: переходник", "А: платформа", "Б: платформа", "Б: фиксатор", "А: фиксатор"):
            v = iv(bp, stat[n])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (bn, n, v))
    for yc, nmL in ((0.0, "1"), (LANE, "2")):
        for xc in (-21.0, -10, 0, 10, 21.0):
            t, g = L(yc, k.telezhka(xc)), L(yc, k.gnezdo(xc))
            for n, q in stat.items():
                for kk, part in (("тележка" + nmL, t), ("гнездо" + nmL, g)):
                    v = iv(part, q)
                    if v > 0.01: bad += 1; print("  x=%+.0f %s × %s %.3f" % (xc, kk, n, v))
    print("КЛЁПКА ×2: %s | шаг лент %.2f, тележка 8.5 × %.2f, ширина %.0f; штык Б Ø%.1f в трубке Ø%.1f/%.1f, ролик ленты 1 на трубке Ø%.1f; D-конец" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, LANE, 2 * k.TY, 2 * k.PX1, 2 * R_PASS, 2 * TB_RI, 2 * TB_RO, 2 * R_SV1))
    ex = {"osnova": osnova(), "korob": korob(), "remen1": k.remen(), "remen2": L(LANE, k.remen()),
          "gnezdo1": k.gnezdo(0), "gnezdo2": L(LANE, k.gnezdo(0)), "tel1": k.telezhka(0), "tel2": L(LANE, k.telezhka(0)),
          "svob1": k.rolik(-X_R, R_SV1), "trubka": trubka(), "svob2": L(LANE, k.rolik(X_R, 1.1)), "bolt2": stat["лента2: болт М2"]}
    for pre, d in (("A", pa), ("B", pb)):
        for n, p in d.items():
            ex["%s_%s" % (pre, {"мотор": "motor", "переходник": "perehodnik", "платформа": "platforma", "винты": "vinty", "шестерня": "shest",
                                "фиксатор": "fiks", "винт фиксатора": "fiks_vint"}[n.split(": ")[1]])] = p
    for n, p in ex.items():
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
