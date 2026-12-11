# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 4 (10–11.12.2026): тело деки разрезано на детали, которые собираются вокруг прямоугольного короба.
# Задание владельца: «сделать 4 накладки (то есть две по бокам) и снизу, наверно, дно тоже, чтобы собрать их вокруг прямоугольника;
# прямоугольник — это короб шириной 8 см; сверху — как бутылка, то есть накрывать короб так, чтобы был такой рисунок;
# продумай, как потом эти блоки соединить: печатать будем на 3D-принтере».
#
# Что получается (все размеры — в параметрах ниже):
#   короб          — полый лоток по оси деки (KS·2 × длина × высота), открыт сверху и спереди (туда входит гриф): в нём механика
#                    и электроника, к нему винтами изнутри крепятся бока и дно. Набросок владельца 11.12: «короб полый, а там крепить
#                    к нему бока, то есть сбоку просто дырки для боков и для дна, чтобы напечатать и собрать»;
#   «бутылка»      — верхняя крышка по контуру вставки (шов — по оси канавки вставки, дальше по подножию «клыка» до кромки хвоста):
#                    лежит на коробе и на полках боковых блоков; у хвоста кончается на ребре кромки;
#   боковые блоки  — по два с каждой стороны (у грифа и у хвоста), шов между ними — по линии соединения (от талии к узлу у «клыка»)
#                    и дальше поперёк к коробу. Внутренняя грань каждого — одна плоскость вдоль стенки короба: горлышко «бутылки»
#                    сделано шириной с короб (решение владельца 11.12), поэтому блоки нигде не заходят на короб и печатаются плашмя;
#   дно            — корыто под коробом: полоса шириной с короб, с передней и задней стенками (пятка и середина хвоста).
# Между соседними деталями зазор ZAZ, между деталями и коробом — тоже ZAZ.
# Соединения (под печать, без клея): всё крепится к коробу винтами M3 ИЗНУТРИ короба во вплавляемые втулки — в боковые блоки
# (сквозь стенки), в дно (сквозь дно короба) и в заднюю стенку дна; головки утоплены, снаружи их не видно. Между верхним и нижним
# блоком — два штифта Ø4; «бутылка» — на магнитах 5 × 2 (к полкам блоков и к кромкам стенок короба), снимается для доступа.
# Вход: deka_cad.FCStd (тело из cad_2_freecad.py), cad_dannye.npz. Выход: nakladki_cad.FCStd, nakladki_cad.step, stl_nakladki/*.stl,
# stl_nakladki/detali.npz (сетки для картинок), cad_nakladki_log.txt.
# Запуск:  cd в эту папку;  set NAKL_DIR=<эта папка>;  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_4_nakladki.py
import os, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); LOG = open(os.path.join(H, "cad_nakladki_log.txt"), "w", encoding="utf-8")
import sys; sys.path.insert(0, H); import cad_privod_param as PR, cad_grif_param as GP     # размеры привода толкателя и грифа: окно в пятке, карман под мотор и втулки в дне короба
# ---------------------------------------------------------------- параметры
KS = 40.0                     # половина ширины короба (короб 80 мм)
KOR_Y = (495.0, 845.0)        # короб вдоль деки: длина 350 мм (у грифа дека уже короба до y ≈ 485)
KOR_Z = (-26.2, 17.8)         # короб по высоте: 44 мм; верх — на 3 мм ниже языка вставки у хвоста (толщина «бутылки» там 3,1 мм, над плато 6 мм)
REZ_T = [612.0, 748.0]        # поперечные резы «бутылки» (иначе 407 мм не лягут на стол 256 мм): за изломом-«плечами» и по концу плато; пустой список — одной деталью
REZ_D = [675.0]               # поперечный рез дна (410 мм)
SOED = True                   # делать ли отверстия под соединения
VT_D, VT_H = 4.0, 6.5         # гнездо под вплавляемую втулку M3: диаметр и глубина
SHT_D, SHT_H = 4.1, 8.0       # отверстие под штифт Ø4 между верхним и нижним блоком
MAG_D, MAG_H = 5.2, 2.3       # гнездо под магнит 5 × 2 («бутылка» — к полкам боковых блоков и к кромкам стенок короба)
VIN_D, VIN_G, VIN_GH = 3.4, 6.5, 3.5   # винт M3 в коробе: отверстие, потай под головку (изнутри короба) и его глубина
KOR_ST, KOR_DNO, KOR_ZAD = 7.0, 6.0, 8.0   # короб — полый лоток (набросок владельца в Blender 11.12): стенка, дно, задняя стенка; сверху и спереди открыт
REZ_K = [700.0]               # поперечный рез короба (350 мм на стол 256 мм не ложится); пустой список — одной деталью
VINT_Y_V, VINT_Y_N = (520.0, 600.0, 680.0, 730.0), (770.0, 830.0)   # где по длине винты в боковые блоки: у грифа и у хвоста (в два ряда по высоте)
VINT_Y_D = (515.0, 640.0, 688.0, 760.0, 820.0)                      # где винты в дно (по два в ряд); первый ряд — в стороне от кармана мотора и втулок стола привода
MAG_Y = (510.0, 585.0, 660.0, 760.0, 805.0)                         # где магниты «бутылки» на кромках стенок короба


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def obem(s, d=0.2):
    m = s.tessellate(d); q = np.array([[p.x, p.y, p.z] for p in m[0]]); f = np.array(m[1]); a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0), q


def kub(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def krivaya(pts, z=-90.0):
    c = Part.BSplineCurve(); c.interpolate([V(float(x), float(y), z) for x, y in pts]); return c.toShape()


def otrezok(a, b, z=-90.0): return Part.LineSegment(V(float(a[0]), float(a[1]), z), V(float(b[0]), float(b[1]), z)).toShape()


def prizma(rebra): return Part.Face(Part.Wire(Part.__sortEdges__(rebra))).extrude(V(0, 0, 190.0))


def zerk(s): return s.mirror(V(0, 0, 0), V(1, 0, 0))


def glavnoe(sh, name, skolko=1):
    """оставить skolko самых больших тел, про обрезки написать"""
    ss = sorted(((abs(obem(s, 0.5)[0]), s) for s in sh.Solids), key=lambda q: -q[0])
    if len(ss) < skolko: raise RuntimeError("«%s»: тел %d, а нужно %d" % (name, len(ss), skolko))
    if len(ss) > skolko: P("    «%s»: отброшены обрезки, мм³: %s" % (name, ", ".join("%.1f" % q[0] for q in ss[skolko:])))
    return [q[1] for q in ss[:skolko]]


def cil(x, y, z, d, h, os_):
    """цилиндр-отверстие от точки вдоль оси os_ на глубину h"""
    return Part.makeCylinder(d / 2.0, h, V(x, y, z), V(*os_))


try:
    t00 = time.time(); D = np.load(os.path.join(H, "cad_dannye.npz")); ZAZ = float(D["shov_zaz"]); g = ZAZ / 2.0; YT = float(D["hvost_y"]); GW = float(D["guba_v"][1]); Z1 = KOR_Z[1]; Z0 = KOR_Z[0]; Y0k, Y1k = KOR_Y; BIG = 300.0
    gx = abs(float(D["kan_x"][0])); XBK = gx + g if 0.0 <= gx + g - (KS + ZAZ) < 0.6 else KS + ZAZ      # где внутренняя грань боковых блоков: если горлышко «бутылки» шириной с короб — по её шву (одна плоскость снизу доверху), иначе в зазоре ZAZ от короба
    doc0 = App.openDocument(os.path.join(H, "deka_cad.FCStd")); telo = doc0.getObject("Deka").Shape.copy(); ob0 = obem(telo)[0]; P("тело деки: граней %d, объём %.0f см³" % (len(telo.Faces), ob0 / 1000))
    # ---------------------------------------------------------------- 1. области в плане: «бутылка» и половины по линии соединения
    bv = D["shov_vst"]; vnut, nar = (bv[0], bv[1]) if bv[0][:, 0].mean() > bv[1][:, 0].mean() else (bv[1], bv[0])      # у левой половины внутренний берег шва — тот, что ближе к оси

    def butylka(bereg):
        """область «бутылки» в плане. Прямой участок берега у грифа — настоящий отрезок (у призмы там плоская грань): с горлышком шириной с короб
        эта грань лежит в одной плоскости с внутренней гранью бокового блока, и две плоскости FreeCAD сливает надёжно"""
        L = bereg; k = int(np.nonzero(np.abs(L[:, 0] - L[0][0]) > 1e-6)[0][0]) - 1; c = Part.BSplineCurve(); c.interpolate(Points=[V(float(x), float(y), -90.0) for x, y in L[k:]], InitialTangent=V(0, 1, 0))
        lev_ = [otrezok(L[0], L[k]), c.toShape()]; return prizma(lev_ + [e.mirror(V(0, 0, 0), V(1, 0, 0)) for e in lev_] + [otrezok(L[-1], L[-1] * [-1.0, 1.0]), otrezok(L[0] * [-1.0, 1.0], L[0])])

    BUT_in, BUT_out = butylka(vnut), butylka(nar); Ylip = YT - GW                                      # ребро кромки хвоста: за ним «бутылки» нет
    # Средняя часть «бутылки» (между поперечными резами, там она шире короба и её контур — прямые x = ±XB) садится на полки под 45°:
    # кромка крышки скошена, блок под ней — тоже. Так у блока нет «потолка» при печати внутренней гранью вниз, а крышка сама встаёт по месту.
    XB = abs(float(D["kan_x"][1])); ZT = float(D["PLATO"]) - float(D["kan_gl"]); YA, YB = (REZ_T[0], REZ_T[1]) if len(REZ_T) == 2 else (None, None)

    def klin45(xt):
        zl = Z1 - 2.0; xl = xt - (ZT - zl); return Part.Face(Part.makePolygon([V(-xt, YA, 100), V(-xt, YA, ZT), V(-xl, YA, zl), V(xl, YA, zl), V(xt, YA, ZT), V(xt, YA, 100), V(-xt, YA, 100)])).extrude(V(0, YB - YA, 0))

    if YA is not None:
        sred_in, sred_out = klin45(XB - g), klin45(XB + g); kr = kub(-BIG, BIG, 400, YA, -100, 100).fuse(kub(-BIG, BIG, YB, 960, -100, 100)); BUT_in = BUT_in.common(kr).fuse(sred_in); BUT_out = BUT_out.common(kr).fuse(sred_out)
    sv = D["shov_soed"]; per, zad = (sv[0], sv[1]) if sv[0][:, 1].mean() < sv[1][:, 1].mean() else (sv[1], sv[0])      # берега линии соединения: передний (к грифу) и задний

    def oblast(bereg, vpered):
        a, b = bereg[0], bereg[-1]; yk = 400.0 if vpered else 960.0; return prizma([krivaya(bereg), otrezok(b, (b[0], yk)), otrezok((b[0], yk), (-BIG, yk)), otrezok((-BIG, yk), a)])

    OBL_V, OBL_N = oblast(per, True), oblast(zad, False)
    # ---------------------------------------------------------------- 2. детали
    t0 = time.time(); T = glavnoe(telo.common(BUT_in.common(kub(-BIG, BIG, 400, Ylip - g, Z1 + g, 100))), "бутылка")[0]; P("«бутылка» целиком: годна %s, граней %d, %.0f см³, %.1f с" % (T.isValid(), len(T.Faces), obem(T)[0] / 1000, time.time() - t0))
    t0 = time.time(); AD = kub(-KS, KS, 400, 960, -100, Z0 - g).fuse(kub(-KS, KS, 400, Y0k - g, -100, Z1 - g)).fuse(kub(-KS, KS, Y1k + g, 960, -100, Z1 - g)).fuse(kub(-KS, KS, Ylip + g, 960, -100, 100))
    Dn = glavnoe(telo.common(AD), "дно")[0]; P("дно-корыто целиком: годно %s, граней %d, %.0f см³, %.1f с" % (Dn.isValid(), len(Dn.Faces), obem(Dn)[0] / 1000, time.time() - t0))
    t0 = time.time(); EX = kub(-XBK, XBK, 400, 960, -100, Z1 + g).fuse(kub(-XBK, XBK, Ylip - g, 960, -100, 100)).fuse(BUT_out.common(kub(-BIG, BIG, 400, Ylip + g, Z1 - g, 100)))
    boka = glavnoe(telo.cut(EX), "бока", 2); lev, prav = (boka[0], boka[1]) if boka[0].BoundBox.Center.x < 0 else (boka[1], boka[0]); P("бока: два тела, годны %s и %s, %.0f и %.0f см³, %.1f с" % (lev.isValid(), prav.isValid(), obem(lev)[0] / 1000, obem(prav)[0] / 1000, time.time() - t0))
    det = {}                                                                                           # имя → тело
    t0 = time.time(); det["Бок левый у грифа"] = glavnoe(lev.common(OBL_V), "бок левый у грифа")[0]; det["Бок левый у хвоста"] = glavnoe(lev.common(OBL_N), "бок левый у хвоста")[0]
    det["Бок правый у грифа"] = glavnoe(prav.common(zerk(OBL_V)), "бок правый у грифа")[0]; det["Бок правый у хвоста"] = glavnoe(prav.common(zerk(OBL_N)), "бок правый у хвоста")[0]; P("бока разрезаны по линии соединения: %.1f с" % (time.time() - t0))
    gr = [400.0] + list(REZ_T) + [960.0]
    for i in range(len(gr) - 1): det["Бутылка %d" % (i + 1) if REZ_T else "Бутылка"] = glavnoe(T.common(kub(-BIG, BIG, gr[i] + (g if i else 0), gr[i + 1] - (g if i < len(gr) - 2 else 0), -100, 100)), "бутылка %d" % (i + 1))[0]
    gr = [400.0] + list(REZ_D) + [960.0]
    for i in range(len(gr) - 1): det["Дно %d" % (i + 1) if REZ_D else "Дно"] = glavnoe(Dn.common(kub(-BIG, BIG, gr[i] + (g if i else 0), gr[i + 1] - (g if i < len(gr) - 2 else 0), -100, 100)), "дно %d" % (i + 1))[0]
    k_ = [k for k in det if k.startswith("Дно") and det[k].BoundBox.YMin < Y0k - 5.0 < det[k].BoundBox.YMax][0]           # окно в пятке под толкатель; низ окна — на уровне плиты грифа, толкатель по нему скользит
    wo = max(PR.TW, GP.GW) / 2 + PR.OKNO_ZAZ; det[k_] = glavnoe(det[k_].cut(kub(-wo, wo, 400, Y0k, GP.Z_NIZ - GP.VHOD_ZAZ, PR.ZP + PR.TH + PR.OKNO_ZAZ)), k_)[0]      # в то же окно снизу входит гриф (плита и подложка), толкатель едет по его плите
    P("окно в пятке под гриф и толкатель: %.1f × %.1f мм, от z = %.1f (низ грифа) до %.1f (верх толкателя); над окном до верха стенки %.2f мм" % (2 * wo, PR.ZP + PR.TH + PR.OKNO_ZAZ - (GP.Z_NIZ - GP.VHOD_ZAZ), GP.Z_NIZ - GP.VHOD_ZAZ, PR.ZP + PR.TH + PR.OKNO_ZAZ, Z1 - g - (PR.ZP + PR.TH + PR.OKNO_ZAZ)))
    # ---------------------------------------------------------------- 3. короб: полый лоток, открыт сверху и спереди (туда входит гриф) — по наброску владельца в Blender
    # Место под короб — KS·2 × KOR_Y × KOR_Z. Наружные грани лотка доведены до соседних деталей (бока, дно, задняя стенка дна, «бутылка»):
    # детали стягиваются с ним винтами, и щель между ними увела бы их с мест — на видимых стыках вышли бы ступеньки. Спереди зазор g.
    kor = kub(-XBK, XBK, Y0k, Y1k + g, Z0 - g, Z1 + g).cut(kub(-KS + KOR_ST, KS - KOR_ST, Y0k - 1.0, Y1k - KOR_ZAD, Z0 + KOR_DNO, Z1 + 1.0)); telo_det = list(det.keys())
    # ---------------------------------------------------------------- 4. соединения: всё крепится к коробу винтами M3 изнутри него — снаружи головок нет
    zs = 0.5 * (Z0 + Z1); otv = {k: [] for k in det}; otv_k = []; gnezda = []; xb = XBK; xi = KS - KOR_ST; schet = {"бока": 0, "дно": 0, "зад": 0, "штифты": 0, "магниты": 0}

    def gde(pref, y_): return [k for k in det if k.startswith(pref) and det[k].BoundBox.YMin < y_ < det[k].BoundBox.YMax][0]

    def gn(k, vid, x, y, z, d, h, os_):
        """глухое гнездо в детали k («Короб» — в коробе): запомнить для проверки запаса материала и добавить в вырезы"""
        gnezda.append((k, vid, x, y, z, d, h, os_)); (otv_k if k == "Короб" else otv[k]).append(cil(x, y, z, d, h, os_))

    if SOED:
        t0 = time.time()
        for nm, ys_ in (("Бок левый у грифа", VINT_Y_V), ("Бок левый у хвоста", VINT_Y_N)):                 # бока: втулки в блоках; в стенках короба — сквозные отверстия с потаем под головку изнутри
            for y_ in ys_:
                for z_ in (zs - 12.0, zs + 12.0):
                    for zn in (-1.0, 1.0):
                        gn(nm if zn < 0 else nm.replace("левый", "правый"), "втулка", zn * (xb - 0.01), y_, z_, VT_D, VT_H, (zn, 0, 0)); schet["бока"] += 1
                        otv_k += [cil(zn * (xi - 1.0), y_, z_, VIN_D, xb - xi + 2.0, (zn, 0, 0)), cil(zn * (xi - 0.01), y_, z_, VIN_G, VIN_GH, (zn, 0, 0))]
        for y_ in VINT_Y_D:                                                                               # дно: втулки в дне сверху; в дне короба — отверстия с потаем
            for x_ in (-25.0, 25.0):
                gn(gde("Дно", y_), "втулка", x_, y_, Z0 - g + 0.01, VT_D, VT_H, (0, 0, -1)); schet["дно"] += 1
                otv_k += [cil(x_, y_, Z0 + KOR_DNO + 1.0, VIN_D, KOR_DNO + g + 2.0, (0, 0, -1)), cil(x_, y_, Z0 + KOR_DNO + 0.01, VIN_G, VIN_GH, (0, 0, -1))]
        for x_ in (-22.0, 22.0):                                                                          # задняя стенка короба — к задней стенке дна (середина хвоста)
            gn(gde("Дно", Y1k + 5.0), "втулка", x_, Y1k + g - 0.01, zs, VT_D, VT_H, (0, 1, 0)); schet["зад"] += 1
            otv_k += [cil(x_, Y1k - KOR_ZAD - 1.0, zs, VIN_D, KOR_ZAD + g + 2.0, (0, 1, 0)), cil(x_, Y1k - KOR_ZAD - 0.01, zs, VIN_G, VIN_GH, (0, 1, 0))]
        ysh = float(sv[0][-1][1] + sv[1][-1][1]) / 2.0; xsh = -0.5 * (xb + abs(float(D["uzel"][0])))                                # штифты Ø4 на прямом куске шва у короба (он идёт поперёк деки)
        for z_ in (-28.0, 2.0):
            for zn, lv, ln in ((1.0, "Бок левый у грифа", "Бок левый у хвоста"), (-1.0, "Бок правый у грифа", "Бок правый у хвоста")):
                gn(lv, "штифт", zn * xsh, ysh - g + 0.01, z_, SHT_D, SHT_H, (0, -1, 0)); gn(ln, "штифт", zn * xsh, ysh + g - 0.01, z_, SHT_D, SHT_H, (0, 1, 0)); schet["штифты"] += 1
        xm = 0.5 * (xb + XB - (ZT - Z1)) if YA is not None else 0.5 * (xb + XB)                           # магниты 5 × 2: «бутылка» — к полкам боковых блоков (где она шире короба) и к верхним кромкам стенок короба
        for y_ in (630.0, 720.0):
            for zn in (-1.0, 1.0):
                bk = [k for k in det if k.startswith("Бок") and ("левый" in k) == (zn < 0) and "у грифа" in k][0]
                gn(gde("Бутылка", y_), "магнит", zn * xm, y_, Z1 + g - 0.01, MAG_D, MAG_H, (0, 0, 1)); gn(bk, "магнит", zn * xm, y_, Z1 - g + 0.01, MAG_D, MAG_H, (0, 0, -1)); schet["магниты"] += 1
        for y_ in MAG_Y:
            for x_ in (-(KS - 0.5 * KOR_ST), KS - 0.5 * KOR_ST):
                gn(gde("Бутылка", y_), "магнит", x_, y_, Z1 + g - 0.01, MAG_D, MAG_H, (0, 0, 1)); gn("Короб", "магнит", x_, y_, Z1 + g + 0.01, MAG_D, MAG_H, (0, 0, -1)); schet["магниты"] += 1
        kg = (Z0 + KOR_DNO) - (PR.ZP - PR.ST_T - PR.MOT_H) + 0.3; assert 0.0 < kg < KOR_DNO - 2.5, kg                              # привод толкателя: карман под мотор в дне короба и 4 сквозных гнезда под втулки (винты стола и скобы)
        otv_k.append(Part.makeCylinder(PR.MOT_D / 2.0 + 0.5, kg + 0.01, V(PR.XA, PR.YA, Z0 + KOR_DNO - kg)))
        for x_, y_ in PR.VINT_ST: otv_k.append(cil(x_, y_, Z0 + KOR_DNO + 1.0, VT_D, KOR_DNO + g + 2.0, (0, 0, -1)))
        P("привод толкателя: карман под мотор в дне короба Ø%.1f глубиной %.1f мм (под ним остаётся %.2f мм), 4 сквозных гнезда под втулки M3 для стола и скобы" % (PR.MOT_D + 1.0, kg, KOR_DNO + g - kg))
        for k in det:
            for c in otv[k]: det[k] = det[k].cut(c)
            det[k] = glavnoe(det[k], k)[0]
        for c in otv_k: kor = kor.cut(c)
        P("соединения: винты M3 изнутри короба во вплавляемые втулки — в бока %d, в дно %d, в заднюю стенку дна %d (всего %d винтов и втулок); штифты Ø4 между верхним и нижним блоком — %d; магниты 5×2 под «бутылку» — %d пар; %.1f с"
          % (schet["бока"], schet["дно"], schet["зад"], schet["бока"] + schet["дно"] + schet["зад"], schet["штифты"], schet["магниты"], time.time() - t0))
        P("  под головкой винта остаётся: в стенке короба %.2f мм, в дне %.2f мм, в задней стенке %.2f мм; винт M3×8 входит во втулку на %.1f / %.1f / %.1f мм"
          % (xb - xi - VIN_GH, KOR_DNO + g - VIN_GH, KOR_ZAD + g - VIN_GH, 8.0 - (xb - xi - VIN_GH), 8.0 - (KOR_DNO + g - VIN_GH), 8.0 - (KOR_ZAD + g - VIN_GH)))
    gr = [400.0] + list(REZ_K) + [960.0]; gk = 0.05                                                       # короб режется поперёк (350 мм на стол 256 мм не ложится); половины стягивают боковые блоки и дно, швы у них в других местах
    for i in range(len(gr) - 1): det["Короб %d" % (i + 1) if REZ_K else "Короб"] = glavnoe(kor.common(kub(-BIG, BIG, gr[i] + (gk if i else 0), gr[i + 1] - (gk if i < len(gr) - 2 else 0), -100, 100)), "короб %d" % (i + 1))[0]
    # запас материала вокруг гнёзд: оболочка вокруг гнезда (по радиусу zr, за дном zd) должна целиком лежать в теле детали
    ZAP = {"втулка": (1.6, 1.0), "штифт": (1.6, 1.0), "магнит": (0.8, 0.6)}; ploho = []; hud = {}; t0 = time.time()
    for k, vid, x, y, z, d, h, os_ in gnezda:
        zr, zd = ZAP[vid]; ym = y + 0.5 * h * os_[1]
        if k == "Короб": k = [q for q in det if q.startswith("Короб") and det[q].BoundBox.YMin - 1e-6 <= ym <= det[q].BoundBox.YMax + 1e-6][0]
        o = Part.makeCylinder(d / 2.0 + zr, h + zd, V(x, y, z), V(*os_)).cut(Part.makeCylinder(d / 2.0, h + 0.02, V(x, y, z) - V(*os_) * 0.01, V(*os_)))
        try: dol = abs(obem(det[k].common(o), 0.02)[0]) / abs(obem(o, 0.02)[0])
        except Exception: dol = 0.0
        hud[vid] = min(hud.get(vid, 9.0), dol)
        if dol < 0.985: ploho.append("    %s, %s в точке (%.1f, %.1f, %.1f): материала вокруг %.0f %%" % (k, vid, x, y, z, 100 * dol))
    if gnezda: P("запас материала вокруг гнёзд (втулка и штифт: %.1f мм по радиусу и %.1f за дном; магнит: %.1f и %.1f): гнёзд %d, %s; самое слабое — %s; %.1f с"
                 % (ZAP["втулка"] + ZAP["магнит"] + (len(gnezda), "ВСЕ В ТЕЛЕ" if not ploho else "НЕ ХВАТАЕТ у %d:" % len(ploho), ", ".join("%s %.1f %%" % (q, 100 * hud[q]) for q in hud), time.time() - t0)))
    for s_ in ploho: P(s_)
    for k in det:                                                                                      # лишние швы на гранях (грань блока к коробу — одна плоскость)
        try:
            r = det[k].removeSplitter()
            if r.isValid() and len(r.Solids) == 1 and abs(obem(r)[0] - obem(det[k])[0]) < 60.0: det[k] = r
        except Exception as e: P("    «%s»: швы не убраны: %s" % (k, e))
    # ---------------------------------------------------------------- 5. отчёт и файлы
    summa = 0.0; P("ДЕТАЛИ (зазор между соседними %.2f мм):" % ZAZ)
    for k in det:
        s = det[k]; ob = obem(s)[0]; bb = s.BoundBox; summa += ob; rz = sorted([bb.XLength, bb.YLength, bb.ZLength], reverse=True)
        try: s.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        P("  %-22s годна %s, тел %d, граней %3d, объём %6.0f см³, габариты %5.1f × %5.1f × %4.1f мм%s; проверка: %s" % (k + ":", s.isValid(), len(s.Solids), len(s.Faces), ob / 1000, bb.XLength, bb.YLength, bb.ZLength, "  (ДЛИННЕЕ 256 мм)" if rz[0] > 256.0 else "", prv))
    P("короб: полый лоток; место под него %.0f × %.0f × %.0f мм (y %.0f…%.0f, z %.1f…%.1f), наружные грани доведены до соседних деталей — %.1f × %.2f × %.1f мм; стенки %.1f, дно %.2f, задняя стенка %.2f мм; внутри %.0f × %.0f мм в сечении, длина %.0f мм; открыт сверху и спереди; горлышко «бутылки» %.1f мм"
      % (2 * KS, Y1k - Y0k, Z1 - Z0, Y0k, Y1k, Z0, Z1, 2 * XBK, Y1k + g - Y0k, Z1 - Z0 + 2 * g, XBK - KS + KOR_ST, KOR_DNO + g, KOR_ZAD + g, 2 * (KS - KOR_ST), Z1 + g - Z0 - KOR_DNO, Y1k - KOR_ZAD - Y0k, 2 * gx))
    sd = sum(obem(det[k])[0] for k in telo_det); P("объёмы: детали из тела деки %.0f см³ + место под короб с зазорами + швы и отверстия = тело деки %.0f см³ (в швы, зазоры и отверстия ушло %.0f см³)" % (sd / 1000, ob0 / 1000, (ob0 - sd - obem(telo.common(kub(-XBK, XBK, Y0k - g, Y1k + g, Z0 - g, Z1 + g)))[0]) / 1000))
    if "nakladki_cad" in App.listDocuments(): App.closeDocument("nakladki_cad")
    doc = App.newDocument("nakladki_cad"); cveta = {"Бок": (0.36, 0.40, 0.47), "Бут": (0.72, 0.58, 0.36), "Дно": (0.25, 0.27, 0.31), "Кор": (0.80, 0.82, 0.85)}; vse = []
    for i, (k, s) in enumerate(list(det.items())):
        o = doc.addObject("Part::Feature", "Detal%02d" % i); o.Label = k; o.Shape = s; vse.append(s)
        if App.GuiUp:
            try: o.ViewObject.ShapeColor = cveta[k[:3]]
            except Exception: pass
    doc.recompute(); doc.saveAs(os.path.join(H, "nakladki_cad.FCStd")); Part.makeCompound(vse).exportStep(os.path.join(H, "nakladki_cad.step")); os.makedirs(os.path.join(H, "stl_nakladki"), exist_ok=True)
    import MeshPart
    arr = {}; imena = list(det.keys()); open(os.path.join(H, "stl_nakladki", "SPISOK.txt"), "w", encoding="utf-8").write("Детали деки вокруг короба (cad_4_nakladki.py), мм.\n" + "".join("detal_%02d.stl — %s\n" % (i, nm) for i, nm in enumerate(imena)))
    for i, s in enumerate(vse):
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.1, Relative=False).write(os.path.join(H, "stl_nakladki", "detal_%02d.stl" % i))
        vs, fs, n0 = [], [], 0
        for fc in s.Faces:                                                                           # грани по отдельности — чтобы на картинках рёбра были острыми
            m = fc.tessellate(0.05); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
            if not len(tf): continue
            if fc.Orientation == "Reversed": tf = tf[:, ::-1]
            vs.append(pv_); fs.append(tf + n0); n0 += len(pv_)
        arr["v%d" % i] = np.vstack(vs); arr["f%d" % i] = np.vstack(fs); rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.1)]) for e in s.Edges if e.Length > 0.3]
        arr["rn%d" % i] = np.array([len(r) for r in rb]); arr["r%d" % i] = np.vstack(rb)
    arr["imena"] = np.array(imena); arr["korob"] = np.array([KS, Y0k, Y1k, Z0, Z1]); arr["korob_vnutri"] = np.array([KS - KOR_ST, Y0k, Y1k - KOR_ZAD, Z0 + KOR_DNO, Z1 + g, XBK]); np.savez_compressed(os.path.join(H, "stl_nakladki", "detali.npz"), **arr)
    P("сохранено: nakladki_cad.FCStd, nakladki_cad.step, stl_nakladki/*.stl; всего %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
