# -*- coding: utf-8 -*-
r"""4 струны = 2 блока klepka6 (04.12.2026, владелец: «если зеркально поставить такой же блок — все 4 тележки станут норм?»).
- Блок 1 (струны 1, 2 на y = 0, 13) — klepka6, моторы А и Б сзади. Блок 2 — зеркало блока 1 (струны 4, 3 на y = 39, 26), моторы спереди.
- Шаг всех струн 13. Единственная помеха при зеркале — столбики с трубкой роликов струн 2 и 3 (оба на x = +20.2 между блоками):
  вместо них ОДИН ОБЩИЙ столбик 7.7 с трубками в обе стороны (сквозь — дырка Ø5.7, как у всех).
- Дно одно на 4 струны. Короба нет.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python klepka7.py → asm_k7/*.stl; сцена — blender_klepka7.py → klepka7.blend
"""
import os
from build123d import *
import klepka6 as K6
import klepka4 as K4

k = K4.k
KR = lambda xc=0.0: Part() if K4.NIZ_TEL else K4.kryshka(xc)   # 04.12: низкая тележка — накладки нет
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "asm_k7"); os.makedirs(A, exist_ok=True)
BB, CZ, CY = k.BB, k.CZ, k.CY
X_R, Z_M, Y_FL, LANE, L2 = K6.X_R, K6.Z_M, K6.Y_FL, K6.LANE, K6.L2
YM = LANE + LANE / 2                         # плоскость зеркала между струнами 2 и 3
Y_S2, Y_S3 = LANE, 2 * YM - LANE             # струны 2 и 3
SH_Y0, SH_Y1 = Y_S2 + Y_FL + 0.15, Y_S3 - Y_FL - 0.15   # общий столбик: от ролика 2 до ролика 3 (по 0.15)
SH_SCR = [(X_R - 2.6, Y_S2 + 4.4), (X_R + 2.6, Y_S2 + 4.4), (X_R - 2.6, Y_S3 - 4.4), (X_R + 2.6, Y_S3 - 4.4)]


def M(p):                                    # блок 1 → блок 2 (зеркало по y = YM)
    return Pos(0, 2 * YM, 0) * mirror(p, Plane.XZ)


def stolbik_obshij():                        # общий столбик роликов струн 2 и 3: печать на боку (дырка вертикально)
    t = BB(X_R - K4.POST_HX, X_R + K4.POST_HX, SH_Y0, SH_Y1, k.T_B - K4.UG_D, K4.POST_Z1)
    t += CY(K4.TB_RO, Y_S2 - Y_FL, SH_Y0 + 0.01, X_R, Z_M) + CY(K4.TB_RO, SH_Y1 - 0.01, Y_S3 + Y_FL, X_R, Z_M)
    t -= CY(K4.TB_RI, Y_S2 - Y_FL - 1, Y_S3 + Y_FL + 1, X_R, Z_M)
    for x, y in SH_SCR: t -= CZ(0.85, k.T_B - K4.UG_D - 1, 4.2, x, y)
    return t


def vinty_pts(pts):                          # потайные М2 × 4 снизу дна в точках pts
    v = Part()
    for x, y in pts:
        v += Pos(x, y, 0) * Cone(1.9, 1.0, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + CZ(1.0, 0.89, 4.0, x, y)
    return v


def vinty_sh():
    return vinty_pts(SH_SCR)


def osnova7():
    y0 = k.SK_Y0 - k.SK_TR - 3.0
    b = BB(-34.5, 34.5, y0, 2 * YM - y0, 0, k.T_B)
    pz = K6.pazy1() + L2(K6.pazy1()) + K6.paz_pered(LANE)
    b -= pz + M(pz)
    b -= BB(X_R - K4.POST_HX - K4.UG_G, X_R + K4.POST_HX + K4.UG_G, SH_Y0 - K4.UG_G, SH_Y1 + K4.UG_G, k.T_B - K4.UG_D, k.T_B + 1)
    for x, y in SH_SCR: b -= K6.dyrka_vint(x, y)
    for xm in (X_R, -X_R):
        for sx in (-1, 1):
            h = CZ(0.85, -1, k.T_B + 1, xm + sx * k.SK_EX, k.SK_SCR_Y); b -= h + M(h)
    return b


def blok1():                                 # неподвижное блока 1 (без дна; столбика с трубкой струны 2 нет — он общий)
    pv = K4.privod()
    d = {"salazki_a": k.salazki(), "motor_a": k.motor(), "salazki_b": K6.MB(k.salazki()), "motor_b": K6.MB(k.motor()),
         "perehodnik_a": pv["переходник"], "platforma_a": pv["платформа"], "vinty_a": pv["винты"] + pv["винты нити"],
         "perehodnik_b": K6.MB(pv["переходник"]), "platforma_b": K6.platforma_b(), "vinty_b": K6.MB(pv["винты"]),
         "baraban_b": K6.baraban_b(), "vinty_niti_b": K6.vinty_b(), "stolbik_p_b": Pos(0, LANE, 0) * K4.stolbik_pered(),
         "vinty_dna": K4.vinty_ug() + L2(K4.vinty_ug()) + vinty_pts(list(K4.PB_SCR) + list(K4.PF_SCR) + [(x, y + LANE) for x, y in K4.PF_SCR]
                                                                    + [(-x, LANE - y) for x, y in K4.PF_SCR])}   # столбики: 1, передний 1, передний Б, передний 2
    t = {"ролик": "rolik", "столбик": "stolbik", "столбик передний": "stolbik_p", "уголки": "ugolki", "доска": "rejka", "клавиша": "klavisha", "кнопка": "knopka"}
    for n, p in K6.lane1_static().items():
        d[t[n] + "1"] = p
        if n != "столбик": d[t[n] + "2"] = L2(p)
    return d


def tel(lane, xc):                           # тележка + накладка струны 1…4 при положении xc (в координатах струны 1)
    p = K4.telezhka(xc) + KR(xc)
    return {1: p, 2: L2(K4.telezhka(-xc) + KR(-xc)), 3: M(L2(K4.telezhka(-xc) + KR(-xc))), 4: M(p)}[lane]


def tros(lane, xc):
    return {1: K4.tros(xc), 2: L2(K4.tros(-xc)), 3: M(L2(K4.tros(-xc))), 4: M(K4.tros(xc))}[lane]


if __name__ == "__main__":
    def bbx(a, b):
        P, Q = a.bounding_box(), b.bounding_box()
        return P.min.X < Q.max.X and Q.min.X < P.max.X and P.min.Y < Q.max.Y and Q.min.Y < P.max.Y and P.min.Z < Q.max.Z and Q.min.Z < P.max.Z
    def iv(a, b):
        if not bbx(a, b): return 0.0
        try:
            r = a & b; return 0.0 if r is None else r.volume
        except Exception:
            return 0.0
    b1 = blok1()
    stat = {"osnova": osnova7(), "stolbik_obshij": stolbik_obshij(), "vinty_sh": vinty_sh(), **{n + "_1": p for n, p in b1.items()}, **{n + "_2": M(p) for n, p in b1.items()}}
    def okp(a, b):                           # заведомые касания/посадки: винты в своих деталях, мотор на дне/салазках, квадрат в гнезде
        s = {a.rsplit("_", 1)[0] if a[-2:] in ("_1", "_2") else a, b.rsplit("_", 1)[0] if b[-2:] in ("_1", "_2") else b}
        same = (a[-2:] == b[-2:]) or "_" not in (a[-2:] + b[-2:]).strip("12")
        pairs = [{"osnova", "motor_a"}, {"osnova", "motor_b"}, {"salazki_a", "motor_a"}, {"salazki_b", "motor_b"}, {"motor_a", "vinty_a"}, {"motor_b", "vinty_b"},
                 {"perehodnik_a", "vinty_a"}, {"platforma_a", "vinty_a"}, {"perehodnik_b", "vinty_b"}, {"platforma_b", "vinty_b"},
                 {"baraban_b", "vinty_niti_b"}, {"platforma_b", "baraban_b"}, {"osnova", "vinty_dna"}, {"osnova", "vinty_sh"}, {"stolbik_obshij", "vinty_sh"}]
        pairs += [{"vinty_dna", n} for n in ("ugolki1", "ugolki2", "stolbik1", "stolbik_p1", "stolbik_p2", "stolbik_p_b")]
        pairs += [{"rejka1", "klavisha1"}, {"rejka2", "klavisha2"}, {"klavisha1", "knopka1"}, {"klavisha2", "knopka2"}]
        return s in pairs
    bad = 0; nm = list(stat)
    for i in range(len(nm)):
        for j in range(i + 1, len(nm)):
            if okp(nm[i], nm[j]): continue
            v = iv(stat[nm[i]], stat[nm[j]])
            if v > 0.01: bad += 1; print("  %s × %s %.3f" % (nm[i], nm[j], v))
    xs = (-21.0, 0.0, 21.0)
    for lane in (1, 2, 3, 4):
        for xc in xs:
            t, tr = tel(lane, xc), tros(lane, xc)
            for n, q in stat.items():
                v = iv(t, q)
                if v > 0.01: bad += 1; print("  струна %d x=%+.0f тележка × %s %.3f" % (lane, xc, n, v))
                if n.startswith(("osnova", "motor", "salazki", "perehodnik", "platforma_b", "stolbik", "ugolki")):
                    v = iv(tr, q)
                    if v > 0.005: bad += 1; print("  струна %d x=%+.0f трос × %s %.3f" % (lane, xc, n, v))
    for la, lb in ((1, 2), (2, 3), (3, 4)):
        for xa in xs:
            for xb in xs:
                v = iv(tel(la, xa), tel(lb, xb))
                if v > 0.001: bad += 1; print("  тележки %d (x=%+.0f) и %d (x=%+.0f) %.3f" % (la, xa, lb, xb, v))
    bb = stat["osnova"].bounding_box()
    print("4 СТРУНЫ (2 блока, трос): %s | шаг %.0f, общий столбик %.1f, дно %.1f × %.1f, верх %.2f" % (
        "ЧИСТО" if not bad else "%d проблем" % bad, LANE, SH_Y1 - SH_Y0, bb.size.X, bb.size.Y, K4.Z_RT1 if K4.NIZ_TEL else K4.Z_BORT1))
    for n, p in stat.items():
        export_stl(p, os.path.join(A, n + ".stl"), tolerance=0.01, angular_tolerance=0.1)
    for lane in (1, 2, 3, 4):
        for n, p in (("tel", tel(lane, 0)),) if K4.NIZ_TEL else (("tel", tel(lane, 0)), ("tab", {1: K4.tabletka(0), 2: L2(K4.tabletka(0)), 3: M(L2(K4.tabletka(0))), 4: M(K4.tabletka(0))}[lane])):
            export_stl(p, os.path.join(A, "%s%d.stl" % (n, lane)), tolerance=0.01, angular_tolerance=0.1)
    print("готово")
