# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 4 (10–11.12.2026): тело деки разрезано на детали, которые собираются вокруг прямоугольного короба.
# Задание владельца: «сделать 4 накладки (то есть две по бокам) и снизу, наверно, дно тоже, чтобы собрать их вокруг прямоугольника;
# прямоугольник — это короб шириной 8 см; сверху — как бутылка, то есть накрывать короб так, чтобы был такой рисунок;
# продумай, как потом эти блоки соединить: печатать будем на 3D-принтере».
#
# Что получается (все размеры — в параметрах ниже):
#   короб          — прямоугольник по оси деки (здесь заглушка KS·2 × длина × высота): его делает владелец, детали садятся на него;
#   «бутылка»      — верхняя крышка по контуру вставки (шов — по оси канавки вставки, дальше по подножию «клыка» до кромки хвоста):
#                    лежит на коробе и на полках боковых блоков; у хвоста кончается на ребре кромки;
#   боковые блоки  — по два с каждой стороны (у грифа и у хвоста), шов между ними — по линии соединения (от талии к узлу у «клыка»)
#                    и дальше поперёк к коробу. Внутренняя грань каждого — одна плоскость вдоль стенки короба: горлышко «бутылки»
#                    сделано шириной с короб (решение владельца 11.12), поэтому блоки нигде не заходят на короб и печатаются плашмя;
#   дно            — корыто под коробом: полоса шириной с короб, с передней и задней стенками (пятка и середина хвоста).
# Между соседними деталями зазор ZAZ, между деталями и коробом — тоже ZAZ.
# Соединения (под печать, без клея): боковые блоки — винтами M3 изнутри короба во вплавляемые втулки; между верхним и нижним
# блоком — два штифта Ø4; «бутылка» — на магнитах 6 × 2 (к полкам блоков и к крышке короба); дно — винтами M3 снизу в короб.
# Вход: deka_cad.FCStd (тело из cad_2_freecad.py), cad_dannye.npz. Выход: nakladki_cad.FCStd, nakladki_cad.step, stl_nakladki/*.stl,
# stl_nakladki/detali.npz (сетки для картинок), cad_nakladki_log.txt.
# Запуск:  cd в эту папку;  set NAKL_DIR=<эта папка>;  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_4_nakladki.py
import os, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); LOG = open(os.path.join(H, "cad_nakladki_log.txt"), "w", encoding="utf-8")
# ---------------------------------------------------------------- параметры
KS = 40.0                     # половина ширины короба (короб 80 мм)
KOR_Y = (495.0, 845.0)        # короб вдоль деки: длина 350 мм (у грифа дека уже короба до y ≈ 485)
KOR_Z = (-26.2, 17.8)         # короб по высоте: 44 мм; верх — на 3 мм ниже языка вставки у хвоста (толщина «бутылки» там 3,1 мм, над плато 6 мм)
REZ_T = [612.0, 748.0]        # поперечные резы «бутылки» (иначе 407 мм не лягут на стол 256 мм): за изломом-«плечами» и по концу плато; пустой список — одной деталью
REZ_D = [675.0]               # поперечный рез дна (410 мм)
SOED = True                   # делать ли отверстия под соединения
VT_D, VT_H = 4.0, 6.5         # гнездо под вплавляемую втулку M3: диаметр и глубина
SHT_D, SHT_H = 4.1, 8.0       # отверстие под штифт Ø4 между верхним и нижним блоком
MAG_D, MAG_H = 6.2, 2.3       # гнездо под магнит 6 × 2 («бутылка» — крышка короба)
MAG2_D = 5.2                  # гнездо под магнит 5 × 2 («бутылка» — полка бокового блока: полка узкая)
VIN_D, VIN_G, VIN_GH = 3.4, 6.5, 3.5   # винт M3 в дне: отверстие, потай под головку и его глубина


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
    korob = kub(-KS, KS, Y0k, Y1k, Z0, Z1)
    # ---------------------------------------------------------------- 3. соединения
    if SOED:
        t0 = time.time(); zs = 0.5 * (Z0 + Z1); otv = {k: [] for k in det}; otv_k = []; xb = XBK
        for nm, ys_ in (("Бок левый у грифа", (520.0, 600.0, 690.0)), ("Бок левый у хвоста", (770.0, 830.0))):                   # винты M3 изнутри короба во втулки в блоках
            for y_ in ys_:
                for z_ in (zs - 12.0, zs + 12.0):
                    otv[nm].append(cil(-xb + 0.01, y_, z_, VT_D, VT_H, (-1, 0, 0))); otv[nm.replace("левый", "правый")].append(cil(xb - 0.01, y_, z_, VT_D, VT_H, (1, 0, 0)))
                    otv_k += [cil(-KS - 1, y_, z_, 3.4, KS + 1, (1, 0, 0)).common(kub(-KS - 1, -KS + 3, 400, 960, -100, 100)), cil(KS + 1, y_, z_, 3.4, KS + 1, (-1, 0, 0)).common(kub(KS - 3, KS + 1, 400, 960, -100, 100))]
        ysh = float(sv[0][-1][1] + sv[1][-1][1]) / 2.0; xsh = -0.5 * (xb + abs(float(D["uzel"][0])))                                # штифты Ø4 на прямом куске шва у короба (он идёт поперёк деки)
        for z_ in (-28.0, 2.0):
            for zn, lv, ln in ((1.0, "Бок левый у грифа", "Бок левый у хвоста"), (-1.0, "Бок правый у грифа", "Бок правый у хвоста")):
                otv[lv].append(cil(zn * xsh, ysh - g + 0.01, z_, SHT_D, SHT_H, (0, -1, 0))); otv[ln].append(cil(zn * xsh, ysh + g - 0.01, z_, SHT_D, SHT_H, (0, 1, 0)))
        xm = 0.5 * (xb + XB - (ZT - Z1)) if YA is not None else 0.5 * (xb + XB)                                                                                  # магниты: «бутылка» к полкам боковых блоков (где она шире короба) и к крышке короба
        for y_ in (630.0, 720.0):
            for zn in (-1.0, 1.0):
                bt = [k for k in det if k.startswith("Бутылка") and det[k].BoundBox.YMin < y_ < det[k].BoundBox.YMax][0]; bk = [k for k in det if k.startswith("Бок") and ("левый" in k) == (zn < 0) and "у грифа" in k][0]
                otv[bt].append(cil(zn * xm, y_, Z1 + g - 0.01, MAG2_D, MAG_H, (0, 0, 1))); otv[bk].append(cil(zn * xm, y_, Z1 - g + 0.01, MAG2_D, MAG_H, (0, 0, -1)))
        for y_ in (510.0, 585.0, 770.0, 840.0):
            for x_ in (-22.0, 22.0):
                bt = [k for k in det if k.startswith("Бутылка") and det[k].BoundBox.YMin < y_ < det[k].BoundBox.YMax][0]; otv[bt].append(cil(x_, y_, Z1 + g - 0.01, MAG_D, MAG_H, (0, 0, 1))); otv_k.append(cil(x_, y_, Z1 + 0.01, MAG_D, MAG_H, (0, 0, -1)))
        zd = float(D["z_dno"])
        for y_ in (560.0, 640.0, 715.0, 785.0):                                                                                       # винты M3 снизу сквозь дно в короб
            for x_ in (-25.0, 25.0):
                dn = [k for k in det if k.startswith("Дно") and det[k].BoundBox.YMin < y_ < det[k].BoundBox.YMax][0]; otv[dn] += [cil(x_, y_, zd - 1.0, VIN_D, Z0 - zd + 2.0, (0, 0, 1)), cil(x_, y_, zd - 1.0, VIN_G, VIN_GH + 1.0, (0, 0, 1))]; otv_k.append(cil(x_, y_, Z0 - 0.01, 2.6, 6.0, (0, 0, 1)))
        for k in det:
            for c in otv[k]: det[k] = det[k].cut(c)
            det[k] = glavnoe(det[k], k)[0]
        for c in otv_k: korob = korob.cut(c)
    for k in det:                                                                                      # лишние швы на гранях (грань блока к коробу — одна плоскость)
        try:
            r = det[k].removeSplitter()
            if r.isValid() and len(r.Solids) == 1 and abs(obem(r)[0] - obem(det[k])[0]) < 60.0: det[k] = r
        except Exception as e: P("    «%s»: швы не убраны: %s" % (k, e))
        P("соединения: гнёзда под втулки M3 — 20 (по 6 в блоках у грифа и по 4 в блоках у хвоста); штифты Ø4 — 4 (по два на шов между верхним и нижним блоком); магниты — 4 пары 5×2 «бутылка — полка блока» и 8 пар 6×2 «бутылка — крышка короба»; винты M3 сквозь дно в короб — 8; %.1f с" % (time.time() - t0))
    # ---------------------------------------------------------------- 4. отчёт и файлы
    summa = 0.0; P("ДЕТАЛИ (зазор между соседними %.2f мм):" % ZAZ)
    for k in det:
        s = det[k]; ob = obem(s)[0]; bb = s.BoundBox; summa += ob; rz = sorted([bb.XLength, bb.YLength, bb.ZLength], reverse=True)
        try: s.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        P("  %-22s годна %s, тел %d, граней %3d, объём %6.0f см³, габариты %5.1f × %5.1f × %4.1f мм%s; проверка: %s" % (k + ":", s.isValid(), len(s.Solids), len(s.Faces), ob / 1000, bb.XLength, bb.YLength, bb.ZLength, "  (ДЛИННЕЕ 256 мм)" if rz[0] > 256.0 else "", prv))
    obk = (2 * KS) * (Y1k - Y0k) * (Z1 - Z0); P("короб (заглушка): %.0f × %.0f × %.0f мм, y %.0f…%.0f, z %.1f…%.1f; внутренние грани боковых блоков на x = ±%.2f (до стенки короба %.2f мм); горлышко «бутылки» %.1f мм" % (2 * KS, Y1k - Y0k, Z1 - Z0, Y0k, Y1k, Z0, Z1, XBK, XBK - KS, 2 * gx))
    P("объёмы: детали %.0f см³ + место под короб с зазорами + швы = тело деки %.0f см³ (в швы и зазоры ушло %.0f см³)" % (summa / 1000, ob0 / 1000, (ob0 - summa - obem(telo.common(kub(-XBK, XBK, Y0k - g, Y1k + g, Z0 - g, Z1 + g)))[0]) / 1000))
    if "nakladki_cad" in App.listDocuments(): App.closeDocument("nakladki_cad")
    doc = App.newDocument("nakladki_cad"); cveta = {"Бок": (0.36, 0.40, 0.47), "Бут": (0.72, 0.58, 0.36), "Дно": (0.25, 0.27, 0.31), "Кор": (0.80, 0.82, 0.85)}; vse = []
    for i, (k, s) in enumerate(list(det.items()) + [("Короб (заглушка)", korob)]):
        o = doc.addObject("Part::Feature", "Detal%02d" % i); o.Label = k; o.Shape = s; vse.append(s)
        if App.GuiUp:
            try: o.ViewObject.ShapeColor = cveta[k[:3]]
            except Exception: pass
    doc.recompute(); doc.saveAs(os.path.join(H, "nakladki_cad.FCStd")); Part.makeCompound(vse).exportStep(os.path.join(H, "nakladki_cad.step")); os.makedirs(os.path.join(H, "stl_nakladki"), exist_ok=True)
    import MeshPart
    arr = {}; imena = list(det.keys()) + ["Короб (заглушка)"]
    for i, s in enumerate(vse):
        if i < len(det): MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.1, Relative=False).write(os.path.join(H, "stl_nakladki", "detal_%02d.stl" % i))
        vs, fs, n0 = [], [], 0
        for fc in s.Faces:                                                                           # грани по отдельности — чтобы на картинках рёбра были острыми
            m = fc.tessellate(0.05); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
            if not len(tf): continue
            if fc.Orientation == "Reversed": tf = tf[:, ::-1]
            vs.append(pv_); fs.append(tf + n0); n0 += len(pv_)
        arr["v%d" % i] = np.vstack(vs); arr["f%d" % i] = np.vstack(fs); rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.1)]) for e in s.Edges if e.Length > 0.3]
        arr["rn%d" % i] = np.array([len(r) for r in rb]); arr["r%d" % i] = np.vstack(rb)
    arr["imena"] = np.array(imena); arr["korob"] = np.array([KS, Y0k, Y1k, Z0, Z1]); np.savez_compressed(os.path.join(H, "stl_nakladki", "detali.npz"), **arr)
    P("сохранено: nakladki_cad.FCStd, nakladki_cad.step, stl_nakladki/*.stl; всего %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
