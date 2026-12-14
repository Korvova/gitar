# -*- coding: utf-8 -*-
# ЩЕЛЧОК ПО ВСЕМУ ХОДУ ТЕЛЕЖКИ (14.12.2026). Владелец: «надо смотреть, когда тележки в крайних положениях над роликом и роликом с зубцами, —
# там проходит клик?»; «может, чтобы у краёв тележка щёлкала, её как-то подрезать края — или из-за чего, во что упирается, что мешает щелчку?
# или может поднять на 1–2 мм вообще над шестерёнкой тележку с балкой»; «возможно, ты найдёшь какой-то прям правильный вариант сборной тележки,
# которая будет щёлкать везде, причём хорошо».
# ЧТО БЫЛО (этот же расчёт, заход 17): тележка, привинченная к концам ленты (вариант А из provodka/blok.py), у краёв хода упиралась — конец ленты
# лежит на ролике (x ≤ −18) и на звёздочке (x ≥ +17) и вниз не идёт: из нужных у винта 0,34 мм проходило 0,01. Мешал не корпус тележки.
# ЧТО ТЕПЕРЬ: тележка плавающая (platforma_10_kreplenie.py) — лежит на доске и качается вместе с ней; планка на винте, бобышка и концы ленты при
# нажатии стоят на месте. Скрипт ставит тележку первого узла в ряд положений по ходу, в покое и нажатую (щелчок, упор кнопки, щелчок короткой кнопки),
# и смотрит, не врезается ли она во что-нибудь в платформе stl_platforma/<PLAT_ISH>; то же — для планки, бобышки и винта, которые едут с ней.
# Запуск: python platforma_12_kraj_hoda.py
import os, sys, math, numpy as np, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import cad_shema2_param as SP2
K = SP2.KLAV; Z = np.load(os.path.join(H, "stl_platforma", SP2.PLAT_ISH), allow_pickle=True); IM = [str(s) for s in Z["imena"]]
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
TEL = "telezhka1"; EDUT = tuple(n for n in ("planka1", "bobyshka1", "vint_telezhki1", "lenta_flazhok_A1", "lenta_flazhok_B1") if n in IM)   # едут вбок вместе с тележкой, при нажатии стоят
ST = [n for n in IM if n != TEL and n not in EDUT and n not in ("klavisha1", "lenta1") and not n.startswith(("provod", "zhgut"))]   # лента гибкая; доска ставится в позу отдельно
BB = {n: M[n].bounding_box() for n in ST}
C = (0.0, K["Y_OS"], K["Z_OS"])
def pov(m, grad): return m.translate([-C[0], -C[1], -C[2]]).rotate([grad, 0, 0]).translate(list(C))     # +grad — передний край вверх
POZY = (("в покое", 0.0), ("щелчок", K["TH"]), ("упор кнопки", K["TH_M"]), ("щелчок кнопки, которая на 0,3 мм короче", (0.25 + 0.3) / K["PLECHO"]))   # поворот от покоя, рад; дальше потолок кармана тележки ложится на планку (упор)
XS = (-21.1, -20.2, -19.0, -18.0, -17.0, -16.0, -15.0, -12.0, -6.0, 0.0, 6.0, 12.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.2, 21.1)


def s_nepodvizhnym(m, dop=0.01, krome=()):
    r = []; b = m.bounding_box()
    for q in ST:
        if q.startswith(krome): continue
        c = BB[q]
        if b[0] > c[3] or c[0] > b[3] or b[1] > c[4] or c[1] > b[4] or b[2] > c[5] or c[2] > b[5]: continue
        v = (m ^ M[q]).volume()
        if v > dop: r.append((q, v))
    return r


if __name__ == "__main__":
    op = lambda y, th: (y - K["Y_OS"]) * th
    print("тележка качается вместе с доской: до щелчка у оси ленты (y 0) опускается на %.2f мм, у переднего края (y 6,6) — на %.2f мм; до упора кнопки — на %.2f и %.2f мм" % (op(0, K["TH"]), op(6.6, K["TH"]), op(0, K["TH_M"]), op(6.6, K["TH_M"])))
    ploho = 0
    for pz, th in POZY:
        zam = []
        for xc in XS:
            t = pov(M[TEL].translate([xc, 0, 0]), -math.degrees(th)); r = ["%s %.2f мм3" % qv for qv in s_nepodvizhnym(t)]
            for n in EDUT:
                v = (t ^ M[n].translate([xc, 0, 0])).volume()
                if v > 0.02: r.append("%s %.2f мм3" % (n, v))
            v = (t ^ pov(M["klavisha1"], -math.degrees(th))).volume()
            if v > 0.03: r.append("доска %.2f мм3" % v)
            if r: ploho += 1; zam.append("x = %+.1f: %s" % (xc, "; ".join(r[:3])))
        print("  %-42s %s" % (pz + ":", "свободно по всему ходу, от x −21,1 до +21,1" if not zam else "ВРЕЗАЕТСЯ — " + " | ".join(zam)))
    zam = []
    for xc in XS:                                                                                         # то, что едет с тележкой и не нажимается: против неподвижного
        for n in EDUT:
            r = s_nepodvizhnym(M[n].translate([xc, 0, 0]), krome=("rolik", "zvezdochka") if n.startswith("lenta_flazhok") else ())   # концы ленты на ролике и звёздочке лежат — это не врезание
            if r: ploho += 1; zam.append("x = %+.1f: %s в %s" % (xc, n, "; ".join("%s %.2f мм3" % qv for qv in r[:2])))
    print("  %-42s %s" % ("планка, бобышка, винт, концы ленты:", "свободно по всему ходу" if not zam else "ВРЕЗАЕТСЯ — " + " | ".join(zam[:6])))
    T2 = "telezhka2"; C2 = (0.0, 14.0 - K["Y_OS"], K["Z_OS"])                                              # соседняя тележка стоит зеркально: перёд к переду первой
    def pov2(m, grad): return m.translate([-C2[0], -C2[1], -C2[2]]).rotate([grad, 0, 0]).translate(list(C2))
    zam = []
    for pz, th in POZY[1:] + (("обе на упоре (потолок кармана лёг на планку)", (0.25 + 0.3 + 0.05) / K["PLECHO"]),):   # две соседние тележки на одной струне нажаты разом
        v = (pov(M[TEL], -math.degrees(th)) ^ pov2(M[T2], math.degrees(th))).volume()
        if v > 0.01: ploho += 1; zam.append("%s: %.2f мм3" % (pz, v))
    print("  %-42s %s" % ("две соседние тележки нажаты разом:", "не задевают друг друга" if not zam else "ЗАДЕВАЮТ — " + " | ".join(zam)))
    print("ИТОГ: %s" % ("щелчок проходит по всему ходу, пересечений нет" if not ploho else "есть замечания: %d" % ploho))
