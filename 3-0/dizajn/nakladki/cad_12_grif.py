# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 12 (11.12.2026): ГРИФ — плита с ладами и струнами на подложке из двух частей.
# Слова владельца: «будет просто гриф шириной 52 мм толщиной наверно 2 мм, где будут нарисованы лады и струны; поверх него же будет
# толкатель с нашей тележкой двигаться, и на конце специальная пятка, крутящаяся на 180, с креплением для телефона»; «скорее всего
# подложку грифа надо будет делать из двух частей и соединять как лего» (набросок: две части внахлёст ступенькой, «дырки или пазы для
# крепления»); «размеры длины грифа бери с настоящей гитары».
#
# Что получается (размеры — в cad_grif_param.py):
#   длина          — как у классической гитары: мензура 650 мм, гриф встречается с декой на XII ладу, от порожка до деки 325 мм;
#   плита грифа    — 52 × 2 мм, сверху канавками нарисованы порожек, лады I–XII и шесть струн; две полосы, стык спрятан в канавке
#                    III лада; держится шипами в бобышках подложки; печатается лицом вниз;
#   подложка       — корыто 52 × 14 мм с двумя продольными рёбрами, закрытое плитой: одна плита 2 мм телефон на конце не удержит.
#                    Две части внахлёст ступенькой, как в наброске владельца: у части к деке язык снизу с четырьмя шипами «лего»,
#                    у части к порожку язык сверху с гнёздами; два винта М3×8 снизу. Часть к деке печатается дном вниз, часть к порожку —
#                    вверх дном: поддержек нет;
#   вход в деку    — гриф целиком входит в окно пятки дна (корень сплошной), дальше хвостовик идёт под стол привода между стойкой и
#                    мотором и притянут к столу двумя винтами М3×8 сверху;
#   торец          — за порожком площадка 20 мм с двумя гнёздами под втулки: место под пятку с креплением телефона (не сделана).
# Вход: nakladki_cad.FCStd, privod.FCStd, stl_nakladki/detali.npz. Выход: grif.FCStd, stl_grif/*.stl, stl_grif/detali.npz, cad_grif_log.txt.
# Запуск (после cad_4 и cad_10):  set NAKL_DIR=<эта папка>;  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_12_grif.py
import os, sys, math, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); LOG = open(os.path.join(H, "cad_grif_log.txt"), "w", encoding="utf-8")
sys.path.insert(0, H); import cad_privod_param as PR, cad_grif_param as GP
E_PLA = 2500.0               # модуль упругости PLA, МПа — для оценки прогиба


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def kub(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cil(x, y, z, d, h, os_=(0, 0, 1)): return Part.makeCylinder(d / 2.0, h, V(x, y, z), V(*os_))


def profil(pts, y0, y1):
    """многоугольник (x, z) в плоскости y = y0, вытянутый вдоль грифа до y1"""
    q = [V(float(x), y0, float(z)) for x, z in pts]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(0, y1 - y0, 0))


try:
    t00 = time.time(); D = np.load(os.path.join(H, "stl_nakladki", "detali.npz"), allow_pickle=True); XI, Y0k, YZ, ZPOL, ZKR, XBK = [float(v) for v in D["korob_vnutri"]]
    deka = {o.Label: o.Shape.copy() for o in App.openDocument(os.path.join(H, "nakladki_cad.FCStd")).Objects if hasattr(o, "Shape")}
    priv = {o.Label: o.Shape.copy() for o in App.openDocument(os.path.join(H, "privod.FCStd")).Objects if hasattr(o, "Shape")}
    w = GP.GW / 2; zt = PR.ZP - GP.PL_T; zn = GP.Z_NIZ; c = GP.POD_FAS; zl = GP.Z_NAHL; ya, yb = GP.NAHL_Y; zd = zn + GP.POD_DNO; xi = w - GP.POD_ST; zst = PR.ZP - PR.ST_T - 0.05; det = {}
    kontur = [(-w, zt), (w, zt), (w, zn + c), (w - c, zn), (-w + c, zn), (-w, zn + c)]                        # сечение подложки: нижние кромки с фаской (под ладонь и под печать)
    yazyk_n = [(-w, zl), (w, zl), (w, zn + c), (w - c, zn), (-w + c, zn), (-w, zn + c)]                      # нижний язык нахлёста

    def yachejki(y0, y1):
        """три продольные ячейки корыта; у боковых внизу своя фаска, чтобы стенка у наружной фаски не истончалась"""
        r2 = GP.POD_REB / 2; f = 2.2; zv = zt + 1.0
        return [profil([(GP.REB_X + r2, zv), (xi, zv), (xi, zd + f), (xi - f, zd), (GP.REB_X + r2, zd)], y0, y1), profil([(-GP.REB_X - r2, zv), (-xi, zv), (-xi, zd + f), (-xi + f, zd), (-GP.REB_X - r2, zd)], y0, y1),
                profil([(-GP.REB_X + r2, zv), (GP.REB_X - r2, zv), (GP.REB_X - r2, zd), (-GP.REB_X + r2, zd)], y0, y1)]

    def bobyshki(s, y0, y1, v_koryte=True):
        """бобышки под шипы плиты (в корыте) и гнёзда в них; в сплошных местах — только гнёзда"""
        hg = GP.PL_SHIP[1] + 0.4
        for y_ in GP.PL_SHIP_Y:
            if not (y0 < y_ < y1): continue
            for zx in (-1, 1):
                if v_koryte: s = s.fuse(cil(zx * GP.PL_SHIP_X, y_, zd - 0.01, 9.0, zt - zd + 0.01))
                s = s.cut(cil(zx * GP.PL_SHIP_X, y_, zt - hg, GP.PL_SHIP[0] + GP.PL_SHIP[2], hg + 1.0))
        return s

    # ---------------------------------------------------------------- подложка, часть к деке: корыто → сплошной корень в пятке → хвостовик под стол привода; у нахлёста язык снизу
    A = profil(kontur, yb, GP.KOREN_Y[0]).fuse(kub(-w, w, GP.KOREN_Y[0], GP.KOREN_Y[1], zn, zt)).fuse(kub(GP.HV_X[0], GP.HV_X[1], GP.KOREN_Y[1], GP.HV_Y1, zn, zst)).fuse(profil(yazyk_n, ya, yb))
    for ce in yachejki(yb + GP.POD_ST, GP.KOREN_Y[0]): A = A.cut(ce)
    A = bobyshki(A, yb, GP.KOREN_Y[0]); A = bobyshki(A, GP.KOREN_Y[0], GP.KOREN_Y[1], v_koryte=False)
    for x_, y_ in GP.SHIP_XY: A = A.fuse(cil(x_, y_, zl - 0.01, GP.SHIP[0], GP.SHIP[1] + 0.01))                                    # шипы «лего» на нижнем языке
    for x_, y_ in GP.NAHL_VINT: A = A.cut(cil(x_, y_, zn - 1.0, 3.4, zl - zn + 2.0)).cut(cil(x_, y_, zn - 0.01, 6.5, 3.51))         # винты М3×8 снизу, головки утоплены
    for x_, y_ in GP.HV_VINT: A = A.cut(cil(x_, y_, zst + 0.01, 4.0, 6.5, (0, 0, -1)))                                             # втулки в хвостовике: винты сверху сквозь стол привода
    det["Подложка грифа 1 (к деке)"] = A.removeSplitter()
    # ---------------------------------------------------------------- подложка, часть к порожку: торец-площадка под пятку → корыто → у нахлёста язык сверху
    B = profil(kontur, GP.Y_KONEC, ya).fuse(kub(-w, w, ya, yb, zl, zt))
    for ce in yachejki(GP.Y_KONEC + 15.0, ya - GP.POD_ST): B = B.cut(ce)
    B = bobyshki(B, GP.Y_KONEC + 15.0, ya - GP.POD_ST)
    for x_, y_ in GP.SHIP_XY: B = B.cut(cil(x_, y_, zl - 0.01, GP.SHIP[0] + GP.SHIP[2], GP.SHIP[1] + 0.3))                         # гнёзда под шипы
    for x_, y_ in GP.NAHL_VINT: B = B.cut(cil(x_, y_, zl - 0.01, 4.0, 6.0))                                                        # втулки под винты нахлёста
    for xs in (-12.0, 12.0): B = B.cut(cil(xs, GP.Y_KONEC - 0.01, 0.5 * (zn + zt), 4.0, 6.5, (0, 1, 0)))                           # втулки в торце: сюда встанет пятка с креплением телефона
    det["Подложка грифа 2 (к порожку)"] = B.removeSplitter()
    # ---------------------------------------------------------------- плита грифа: две полосы с шипами снизу и рисунком сверху
    def plita(y0, y1):
        p = kub(-w, w, y0, y1, zt, PR.ZP); zr = PR.ZP - GP.RIS_GL
        for y_ in GP.PL_SHIP_Y:
            if y0 < y_ < y1:
                for zx in (-1, 1): p = p.fuse(cil(zx * GP.PL_SHIP_X, y_, zt - GP.PL_SHIP[1], GP.PL_SHIP[0], GP.PL_SHIP[1] + 0.01))
        for y_ in GP.LAD_Y: p = p.cut(kub(-w - 1, w + 1, y_ - GP.LAD_SH / 2, y_ + GP.LAD_SH / 2, zr, PR.ZP + 1))
        p = p.cut(kub(-w - 1, w + 1, GP.Y_POR - GP.POR_SH / 2, GP.Y_POR + GP.POR_SH / 2, zr, PR.ZP + 1))
        for xs in GP.STRUNY_X: p = p.cut(kub(xs - GP.STR_SH / 2, xs + GP.STR_SH / 2, GP.Y_POR, 600.0, zr, PR.ZP + 1))
        return p.removeSplitter()

    det["Плита грифа 1 (порожек — III лад)"] = plita(GP.Y_KONEC, GP.PL_STYK - 0.15); det["Плита грифа 2 (III — XII лад)"] = plita(GP.PL_STYK + 0.15, GP.KOREN_Y[1])
    yf = PR.Y_VDV - PR.TL; det["Блок тележек (условно)"] = kub(-w, w, yf - GP.BLOK_L, yf, PR.ZP, PR.ZP + GP.BLOK_H)
    # ---------------------------------------------------------------- отчёт
    P("ГРИФ: мензура %.0f мм, порожек y = %.1f, XII лад у торца деки y = %.1f; от порожка до деки %.1f мм; за порожком площадка %.0f мм" % (GP.MENZURA, GP.Y_POR, GP.LAD_Y[-1], GP.Y_DEKA - GP.Y_POR, GP.Y_POR - GP.Y_KONEC))
    P("  лады от порожка, мм: " + ", ".join("%s %.1f" % (r, y - GP.Y_POR) for r, y in zip("I II III IV V VI VII VIII IX X XI XII".split(), GP.LAD_Y)))
    P("ДЕТАЛИ ГРИФА:")
    for k, s in det.items():
        bb = s.BoundBox
        try: s.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        P("  %-36s годна %s, тел %d, объём %6.1f см³, габариты %5.1f × %5.1f × %4.1f мм%s; проверка: %s" % (k + ":", s.isValid(), len(s.Solids), s.Volume / 1000, bb.XLength, bb.YLength, bb.ZLength, "  (ДЛИННЕЕ 256 мм)" if max(bb.XLength, bb.YLength) > 256 else "", prv))
    Iz = (GP.GW * (GP.PL_T + GP.POD_H) ** 3 - (GP.GW - 2 * GP.POD_ST - 2 * GP.POD_REB) * (GP.POD_H - GP.POD_DNO) ** 3) / 12.0 - 600.0; L1 = GP.Y_DEKA - GP.Y_POR; L2 = GP.Y_DEKA - GP.Y_KONEC
    P("жёсткость (оценка по балке, PLA, плита работает вместе с подложкой; НЕ замер): момент инерции сечения %.0f мм⁴; прогиб у порожка под 10 Н (1 кг) — %.1f мм; под телефоном 2 Н на торце — %.1f мм. Одна плита 52 × 2 под тем же телефоном ушла бы на %.0f мм"
      % (Iz, 10 * L1 ** 3 / (3 * E_PLA * Iz), 2 * L2 ** 3 / (3 * E_PLA * Iz), 2 * L2 ** 3 / (3 * E_PLA * GP.GW * GP.PL_T ** 3 / 12.0)))
    hod = yf - (GP.Y_POR + 2.0 + GP.BLOK_L); f1 = 0.5 * GP.LAD_Y[0] + 0.5 * GP.Y_POR - GP.Y_POR + hod; nl = sum(1 for y in GP.LAD_Y if y - GP.Y_POR < f1)
    P("ход блока тележек по грифу: блок %.0f мм упирается в порожек и в торец деки — рабочий ход %.0f мм (привод даёт %.0f мм с запасом); первый палец доходит до %s лада"
      % (GP.BLOK_L, hod, PR.HOD, "I II III IV V VI VII VIII IX X XI XII".split()[nl]))
    P("нахлёст частей подложки: y %.0f…%.0f, языки по %.1f мм, 4 шипа Ø%.0f × %.0f, 2 винта М3×8 снизу; стык плиты — в канавке III лада, y = %.2f (в %.0f мм от нахлёста)" % (ya, yb, zl - zn, GP.SHIP[0], GP.SHIP[1], GP.PL_STYK, ya - GP.PL_STYK))
    P("вход в деку: корень y %.0f…%.0f в окне пятки; хвостовик %.0f × %.1f мм до y = %.0f под столом привода (до стойки стола %.1f мм, до мотора %.2f мм), 2 винта М3×8 сверху сквозь стол"
      % (GP.KOREN_Y[0], GP.KOREN_Y[1], GP.HV_X[1] - GP.HV_X[0], zst - zn, GP.HV_Y1, GP.HV_X[0] + PR.STOJ[0], (PR.XA - PR.MOT_D / 2) - GP.HV_X[1]))

    def obsh(a, b):
        try: return a.common(b).Volume
        except Exception: return -1.0
    pary = []; svoi = [k for k in det if "условно" not in k]
    for i, a in enumerate(svoi):
        for b in svoi[i + 1:]: pary.append(("%s — %s" % (a, b), obsh(det[a], det[b])))
        for nab in (deka, priv):
            for b, sb in nab.items():
                if "Шлейф" in b or "Место" in b: continue
                if det[a].BoundBox.intersect(sb.BoundBox): pary.append(("%s — %s" % (a, b), obsh(det[a], sb)))
    ploh = [q for q in pary if abs(q[1]) > 0.05]
    P("пересечения: проверено пар %d (детали грифа между собой, с деталями деки и привода, толкатель в двух положениях) — %s" % (len(pary), "НЕТ НИ ОДНОГО" if not ploh else "ЕСТЬ у %d:" % len(ploh)))
    for nm, v in ploh: P("    %s: %.2f мм³" % (nm, v))
    # ---------------------------------------------------------------- файлы
    if "grif" in App.listDocuments(): App.closeDocument("grif")
    doc = App.newDocument("grif"); vse = []
    for i, (k, s) in enumerate(det.items()):
        o = doc.addObject("Part::Feature", "Grif%02d" % i); o.Label = k; o.Shape = s; vse.append((k, s))
    doc.recompute(); doc.saveAs(os.path.join(H, "grif.FCStd")); os.makedirs(os.path.join(H, "stl_grif"), exist_ok=True)
    import MeshPart
    arr = {}; imena = [k for k, _ in vse]
    open(os.path.join(H, "stl_grif", "SPISOK.txt"), "w", encoding="utf-8").write("Гриф (cad_12_grif.py), мм. Печатаются: две части подложки и две полосы плиты; блок тележек — условное тело.\n" + "".join("grif_%02d.stl — %s\n" % (i, nm) for i, nm in enumerate(imena)))
    for i, (k, s) in enumerate(vse):
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.1, Relative=False).write(os.path.join(H, "stl_grif", "grif_%02d.stl" % i))
        vs, fs, n0 = [], [], 0
        for fc in s.Faces:
            m = fc.tessellate(0.03); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
            if not len(tf): continue
            if fc.Orientation == "Reversed": tf = tf[:, ::-1]
            vs.append(pv_); fs.append(tf + n0); n0 += len(pv_)
        arr["v%d" % i] = np.vstack(vs); arr["f%d" % i] = np.vstack(fs); rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.1)]) for e in s.Edges if e.Length > 0.3]
        arr["rn%d" % i] = np.array([len(r) for r in rb]); arr["r%d" % i] = np.vstack(rb)
    arr["imena"] = np.array(imena); arr["par"] = np.array([GP.Y_POR, GP.Y_DEKA, GP.Y_KONEC, hod, GP.NAHL_Y[0], GP.NAHL_Y[1], GP.PL_STYK, GP.Z_NIZ, GP.HV_VINT[0][0]]); np.savez_compressed(os.path.join(H, "stl_grif", "detali.npz"), **arr)
    P("сохранено: grif.FCStd, stl_grif/*.stl, stl_grif/detali.npz; всего %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
