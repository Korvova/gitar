# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 10 (11.12.2026): ПРИВОД ТОЛКАТЕЛЯ В КОРОБЕ — компоновка в настоящих размерах.
# Задание владельца: «внутри будет двигатель NEMA 17 или любой другой — посмотри, какой у меня в вики есть, — который будет этот
# толкатель туда-сюда перемещать; надо спроектировать рейки или любой другой механизм для движения толкателя; внутри толкателя
# будут идти провода: 24 от моторов (по 6 с каждого), 8 от вибромоторчиков, 8 от кнопок».
#
# Что получается (размеры — в cad_privod_param.py):
#   мотор        — из вики: LDO 36STH17-1004AHG (круглый NEMA 14, Ø36,5 × 17,5). Лежит под толкателем осью вверх, низом в кармане дна
#                  короба. NEMA 17 (42 × 42) сюда не встаёт: под толкателем 20 мм, до крышки 38 мм;
#   стол привода — мотор привинчен к нему снизу (2 × М3), сверху по столу скользит толкатель; печатается столешницей на стол;
#   шестерня     — m1 z12, надета на шестерёнку вала мотора «звёздочкой», стоит над столом;
#   толкатель    — плоский полый брус: снизу паз с рейкой m1 (шестерня ходит в пазу) и канал проводов с крышкой; печатается вверх
#                  дном — зубья рейки получаются вертикальными призмами. На заднем торце снизу упор: дальше стола толкатель не выйдет;
#   скоба        — мост над толкателем на столе: боковые направляющие и прижим. 4 винта M3×40 сверху стягивают скобу и стол с
#                  втулками в дне короба;
#   шлейф        — провода из канала выходят на заднем торце и ложатся на дно короба шпилькой (как в сканере): конец на толкателе
#                  ездит, конец у плат неподвижен. Показан условно в двух положениях; рядом — место под платы.
# Вход: nakladki_cad.FCStd и stl_nakladki/detali.npz (из cad_4_nakladki.py). Выход: privod.FCStd, stl_privod/*.stl,
# stl_privod/detali.npz (сетки для картинок), cad_privod_log.txt.
# Запуск:  cd в эту папку;  set NAKL_DIR=<эта папка>;  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_10_privod.py
import os, sys, math, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); LOG = open(os.path.join(H, "cad_privod_log.txt"), "w", encoding="utf-8")
sys.path.insert(0, H); import cad_privod_param as PR, cad_grif_param as GP
SHL_W, SHL_T, SHL_R = 25.4, 1.8, 12.0      # шлейф условно: два плоских кабеля по 20 жил друг на друге (ширина, толщина пачки) и радиус петли
PLATY = (6.0, 32.0, 585.0, 825.0, 15.0)    # место под платы на дне короба: x от и до, y от и до, высота


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def kub(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cil(x, y, z, d, h, os_=(0, 0, 1)): return Part.makeCylinder(d / 2.0, h, V(x, y, z), V(*os_))


def prizma(pts, z0, z1):
    """призма по многоугольнику в плане (x, y) от z0 до z1"""
    q = [V(float(x), float(y), z0) for x, y in pts]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(0, 0, z1 - z0))


def lenta(put, tol, x0, x1):
    """плоская лента: ось — ломаная (y, z), толщина tol, по x от x0 до x1"""
    c = np.array(put, float); d = np.gradient(c, axis=0); n = np.stack([-d[:, 1], d[:, 0]], axis=1); n /= np.linalg.norm(n, axis=1)[:, None]
    q = [V(x0, float(y), float(z)) for y, z in np.vstack([c + n * tol / 2, (c - n * tol / 2)[::-1]])]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(x1 - x0, 0, 0))


def shesternya(fi):
    """печатная шестерня m·z со смещением профиля, повёрнута на fi: при fi = 0 ВПАДИНА смотрит на +x (на рейку). Низ на z = 0, высота SH_B.
    Отверстие — «звёздочка» под шестерёнку m0,5 z10 на валу мотора (как ступица кривошипа в стенде 2.0)"""
    m, z, x, al = PR.M, PR.ZSH, PR.XSM, math.radians(PR.ALFA); r = PR.RD; rb = r * math.cos(al); ra, rf = PR.RA, PR.RF
    inv = lambda a: math.tan(a) - a; s2 = (math.pi / 2 + 2 * x * math.tan(al)) / z; psi = lambda R: s2 + inv(al) - inv(math.acos(min(1.0, rb / R)))
    pts = []
    for k in range(z):
        t0 = 2 * math.pi * k / z + math.pi / z + fi; Rs = np.linspace(max(rb, rf), ra, 12)
        lev = [(R, t0 - psi(R)) for R in Rs]; prav = [(R, t0 + psi(R)) for R in Rs[::-1]]
        if rf < rb: lev = [(rf, t0 - psi(rb))] + lev; prav = prav + [(rf, t0 + psi(rb))]
        pts += lev + prav
    venec = prizma([(R * math.cos(t), R * math.sin(t)) for R, t in pts], 0.0, PR.SH_B)
    zv = []                                                                                    # звёздочка: 10 лучей, с зазором 0,12 к шестерёнке вала
    for k in range(10):
        t0 = 2 * math.pi * k / 10 + fi
        zv += [(2.2, t0 - math.radians(12.5)), (PR.SHM[0] / 2 + 0.12, t0 - math.radians(5.5)), (PR.SHM[0] / 2 + 0.12, t0 + math.radians(5.5)), (2.2, t0 + math.radians(12.5))]
    return venec.cut(prizma([(R * math.cos(t), R * math.sin(t)) for R, t in zv], -1.0, PR.SH_B + 1.0)), 2 * ra * psi(ra)


def tolkatel(yr):
    """толкатель с задним торцом на y = yr; зуб рейки стоит ровно напротив оси шестерни, когда толкатель ВДВИНУТ (yr = Y_VDV)"""
    x0, x1 = -PR.TW / 2, PR.TW / 2; z0 = PR.ZP; p = math.pi * PR.M; tg = math.tan(math.radians(PR.ALFA)); v0 = PR.X_REJ
    t = kub(x0, x1, yr - PR.TL, yr, z0, z0 + PR.TH)
    t = t.cut(kub(PR.PAZ_X[0], PR.PAZ_X[1], yr - PR.REJ_L, yr + 1.0, z0 - 1.0, z0 + PR.PAZ_GL))                       # паз до вершин зубьев рейки
    wt = p / 4 - PR.BOK / 2 - PR.M * tg; wr = p / 4 - PR.BOK / 2 + 1.25 * PR.M * tg; sd = yr - PR.Y_VDV                # полуширина зуба у вершины и у впадины; сдвиг рейки вместе с толкателем
    k0 = int(math.floor((yr - PR.REJ_L - PR.YA - sd) / p)) + 1; k1 = int(math.ceil((yr - PR.YA - sd) / p)) + 1
    gr = [(v0 - PR.M - 0.5, PR.YA + sd + k0 * p - wt)]                                                                # гребёнка впадин между зубьями (одним многоугольником)
    for k in range(k0, k1):
        yk = PR.YA + sd + k * p; gr += [(v0 - PR.M, yk + wt), (v0 + 1.25 * PR.M, yk + wr), (v0 + 1.25 * PR.M, yk + p - wr), (v0 - PR.M, yk + p - wt)]
    gr += [(v0 - PR.M - 0.5, PR.YA + sd + k1 * p - wt)]
    t = t.cut(prizma(gr, z0 - 1.0, z0 + PR.PAZ_GL).common(kub(-99, 99, yr - PR.REJ_L, yr + 1.0, -99, 99)))
    t = t.cut(kub(PR.KAN_X[0], PR.KAN_X[1], yr - PR.TL - 1.0, yr + 1.0, z0 - 1.0, z0 + PR.KAN_Z))                     # канал проводов и уступ под его крышку
    t = t.cut(kub(PR.KAN_X[0] - PR.KR_P, PR.KAN_X[1] + PR.KR_P, yr - PR.TL - 1.0, yr + 1.0, z0 - 1.0, z0 + PR.KR_T))
    t = t.fuse(kub(x0, x1, yr - PR.UP_L, yr, z0 - PR.UP_H, z0)).removeSplitter()                                      # упор снизу на заднем торце
    for xs in GP.STRUNY_X: t = t.cut(kub(xs - GP.STR_SH / 2, xs + GP.STR_SH / 2, yr - PR.TL - 1.0, yr + 1.0, z0 + PR.TH - GP.RIS_GL, z0 + PR.TH + 1.0))    # струны нарисованы и на толкателе — продолжают струны грифа
    kr = kub(PR.KAN_X[0] - PR.KR_P + 0.1, PR.KAN_X[1] + PR.KR_P - 0.1, yr - PR.TL, yr - PR.UP_L - 0.2, z0 + 0.1, z0 + PR.KR_T)
    return t, kr, (k1 - k0, wt * 2, p - 2 * wr)


def shlejf(yr, yf, zpol):
    """шлейф условно: из канала на заднем торце толкателя назад, петлёй вниз и по дну короба вперёд к неподвижному концу yf"""
    zv = PR.ZP + 0.5 * (PR.KR_T + PR.KAN_Z); zn = zpol + SHL_T / 2 + 0.2; R = (zv - zn) / 2.0; L = (PR.Y_VDV + 2.0 - yf) + math.pi * R + 2.0   # длина между концами задана вдвинутым положением
    yc = (L - math.pi * R + yr + yf) / 2.0                                                                            # центр петли: верхняя ветвь yc − yr, нижняя yc − yf
    put = [(yr - 30.0, zv), (yr, zv)] + [(yc + R * math.sin(a), zn + R + R * math.cos(a)) for a in np.linspace(0, math.pi, 19)] + [(yf, zn)]
    xs = 0.5 * (PR.KAN_X[0] + PR.KAN_X[1]); return lenta(put, SHL_T, xs - SHL_W / 2, xs + SHL_W / 2), yc + R, R, L


try:
    t00 = time.time(); D = np.load(os.path.join(H, "stl_nakladki", "detali.npz"), allow_pickle=True); XI, Y0k, YZ, ZPOL, ZKR, XBK = [float(v) for v in D["korob_vnutri"]]
    doc0 = App.openDocument(os.path.join(H, "nakladki_cad.FCStd")); deka = {o.Label: o.Shape.copy() for o in doc0.Objects if hasattr(o, "Shape")}
    P("короб изнутри: ширина %.0f мм (x ±%.1f), от y %.0f до задней стенки y %.1f, дно на z = %.2f, крышка («бутылка») снизу на z = %.2f; свободная высота %.2f мм, под толкателем %.2f мм"
      % (2 * XI, XI, Y0k, YZ, ZPOL, ZKR, ZKR - ZPOL, PR.ZP - ZPOL))
    zs0, zs1 = PR.ZP - PR.ST_T, PR.ZP; y0, y1 = PR.ST_Y; sx = PR.ST_X; us = PR.MOT_USHI / 2.0; zm1 = zs0; zm0 = zm1 - PR.MOT_H; det = {}
    assert sx < XI and zm0 > ZPOL - 5.0 and PR.Y_VDV + 2.0 + SHL_R < YZ, "привод не помещается в короб"
    # ---------------------------------------------------------------- мотор (условное тело)
    mot = cil(PR.XA, PR.YA, zm0, PR.MOT_D, PR.MOT_H).fuse(kub(PR.XA - 4.5, PR.XA + 4.5, PR.YA - us, PR.YA + us, zm1 - 4.0, zm1))
    for zn in (-1, 1): mot = mot.fuse(cil(PR.XA, PR.YA + zn * us, zm1 - 4.0, 9.0, 4.0))
    mot = mot.fuse(cil(PR.XA, PR.YA, zm1, PR.MOT_PIL[0], PR.MOT_PIL[1])).fuse(cil(PR.XA, PR.YA, zm1, 2.5, PR.VAL_L)).fuse(cil(PR.XA, PR.YA, zm1 + PR.SHM[1], 4.2, PR.SHM[2])).removeSplitter()      # шестерёнка вала показана цилиндром по впадинам (Ø4,2), чтобы «звёздочка» шестерни с ней не пересекалась
    det["Мотор NEMA 14 (LDO 36STH17)"] = mot
    # ---------------------------------------------------------------- стол привода
    st = kub(-sx, sx, y0, y1, zs0, zs1)
    for zx in (-1, 1):
        for ya, yb in ((y0, y0 + PR.STOJ[1]), (y1 - PR.STOJ[1], y1)): st = st.fuse(kub(min(zx * PR.STOJ[0], zx * sx), max(zx * PR.STOJ[0], zx * sx), ya, yb, ZPOL, zs0))
    st = st.fuse(kub(-sx, -sx + 2.5, y0, y1, ZPOL, zs0)).removeSplitter()                                              # ребро слева между стойками (справа под столом мотор)
    st = st.cut(cil(PR.XA, PR.YA, zs0 - 0.01, PR.MOT_PIL[0] + 0.4, PR.MOT_PIL[1] + 0.3)).cut(cil(PR.XA, PR.YA, zs0 - 1.0, PR.SHM[0] + 2.4, PR.ST_T + 2.0))      # гнездо под буртик мотора и проход вала с шестерёнкой
    for zn in (-1, 1): st = st.cut(cil(PR.XA, PR.YA + zn * us, zs0 - 1.0, 3.4, PR.ST_T + 2.0)).cut(cil(PR.XA, PR.YA + zn * us, zs1 - 3.2, 6.2, 3.3))               # винты М3×6 мотора, головки утоплены
    for x_, y_ in PR.VINT_ST: st = st.cut(cil(x_, y_, ZPOL - 1.0, 3.4, zs1 - ZPOL + 2.0))
    for x_, y_ in GP.HV_VINT: st = st.cut(cil(x_, y_, zs0 - 1.0, 3.4, PR.ST_T + 2.0)).cut(cil(x_, y_, zs1 - 3.2, 6.2, 3.3))                                 # два винта М3×8 сверху во втулки хвостовика грифа: гриф притянут к столу снизу
    det["Стол привода"] = st
    # ---------------------------------------------------------------- скоба над толкателем
    zb0 = PR.ZP + PR.TH + PR.ZAZ_V; zb1 = zb0 + PR.SK_T; xb = PR.TW / 2 + PR.ZAZ_B
    sk = kub(-sx, sx, y0, y1, zb0, zb1).fuse(kub(-sx, -xb, y0, y1, PR.ZP, zb0)).fuse(kub(xb, sx, y0, y1, PR.ZP, zb0)).removeSplitter()
    for x_, y_ in PR.VINT_ST: sk = sk.cut(cil(x_, y_, PR.ZP - 1.0, 3.4, zb1 - PR.ZP + 2.0))
    det["Скоба толкателя"] = sk
    # ---------------------------------------------------------------- шестерня, толкатель, крышка канала, шлейф, место под платы
    sh, zub_v = shesternya(0.0); sh.translate(V(PR.XA, PR.YA, PR.ZP + PR.SH_Z)); det["Шестерня m%g z%d" % (PR.M, PR.ZSH)] = sh
    T, KR, (nz, zub_r, vp_r) = tolkatel(PR.Y_VDV); det["Толкатель"] = T; det["Крышка канала"] = KR
    yf = y1 + 30.0; SH1, ap1, Rp, Lsh = shlejf(PR.Y_VDV, yf, ZPOL); SH2, ap2, _, _ = shlejf(PR.Y_VYD, yf, ZPOL); det["Шлейф (условно)"] = SH1
    det["Место под платы"] = kub(PLATY[0], PLATY[1], PLATY[2], PLATY[3], ZPOL + 0.5, ZPOL + 0.5 + PLATY[4])
    # выдвинутое положение — для проверок и картинок
    T2, KR2, _ = tolkatel(PR.Y_VYD); sh2, _ = shesternya(-PR.HOD / PR.RD); sh2.translate(V(PR.XA, PR.YA, PR.ZP + PR.SH_Z)); vyd = {"Толкатель": T2, "Крышка канала": KR2, "Шестерня m%g z%d" % (PR.M, PR.ZSH): sh2, "Шлейф (условно)": SH2}
    # ---------------------------------------------------------------- отчёт
    P("ДЕТАЛИ ПРИВОДА:")
    for k, s in det.items():
        bb = s.BoundBox
        try: s.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        P("  %-30s годна %s, тел %d, объём %6.1f см³, габариты %5.1f × %5.1f × %4.1f мм; проверка: %s" % (k + ":", s.isValid(), len(s.Solids), s.Volume / 1000, bb.XLength, bb.YLength, bb.ZLength, prv))
    P("мотор: низ корпуса z = %.2f (в кармане дна короба на %.2f мм), торец z = %.2f; вал выходит над столом на %.1f мм — паз в толкателе %.1f мм (над валом %.1f мм; вылет вала — оценка)"
      % (zm0, ZPOL - zm0, zm1, zm1 + PR.VAL_L - PR.ZP, PR.PAZ_GL, PR.PAZ_GL - (zm1 + PR.VAL_L - PR.ZP)))
    P("зацепление: m %g, шестерня z %d (делительный Ø%.0f, вершины Ø%.1f, впадины Ø%.1f, площадка на вершине зуба %.2f мм), рейка — %d зубьев на %.0f мм, вершина зуба рейки %.2f мм, впадина %.2f мм; боковой зазор %.2f мм"
      % (PR.M, PR.ZSH, 2 * PR.RD, 2 * PR.RA, 2 * PR.RF, zub_v, nz, PR.REJ_L, zub_r, vp_r, PR.BOK))
    P("ход %.0f мм: задний торец толкателя y %.1f (выдвинут, упор в стол) … %.1f (вдвинут; до задней стенки короба %.1f мм). За один оборот мотора %.1f мм; при 300 об/мин %.0f мм/с — весь ход за %.1f с"
      % (PR.HOD, PR.Y_VYD, PR.Y_VDV, YZ - PR.Y_VDV, 2 * math.pi * PR.RD, 2 * math.pi * PR.RD * 5, PR.HOD / (2 * math.pi * PR.RD * 5)))
    P("сила на рейке (расчёт, не замер): момент удержания мотора 0,10 Н·м → %.1f Н; в движении при 0,06–0,07 Н·м → %.0f–%.0f Н" % (PR.SILA(0.10), PR.SILA(0.06), PR.SILA(0.07)))
    kw = PR.KAN_X[1] - PR.KAN_X[0]; kh = PR.KAN_Z - PR.KR_T
    P("канал проводов в толкателе: %.1f × %.1f мм = %.0f мм²; 40 проводов Ø1,0 мм занимают %.0f мм² (с зазорами при заполнении 60 %% — %.0f мм²). Два плоских шлейфа по 20 жил (25,4 × 0,9 мм) ложатся друг на друга"
      % (kw, kh, kw * kh, 40 * math.pi / 4, 40 * math.pi / 4 / 0.6))
    P("шлейф (условно): между концами %.0f мм, радиус петли %.1f мм; вершина петли y %.1f (вдвинут; до задней стенки %.1f мм) … %.1f (выдвинут); неподвижный конец y %.0f" % (Lsh, Rp, ap1, YZ - ap1, ap2, yf))
    P("место под платы на дне короба: %.0f × %.0f мм в плане, высота до толкателя %.1f мм" % (PLATY[1] - PLATY[0], PLATY[3] - PLATY[2], PR.ZP - ZPOL - 0.5))
    # пересечения: общий объём пар деталей (касание по грани даёт 0)
    def obsh(a, b):
        try: return a.common(b).Volume
        except Exception: return -1.0
    pary = []; im = list(det.keys()); svoi = [k for k in im if "условно" not in k and "Место" not in k]
    for sost, nab in (("вдвинут", det), ("выдвинут", dict(det, **vyd))):
        for i, a in enumerate(svoi):
            for b in svoi[i + 1:]:
                if sost == "выдвинут" and a not in vyd and b not in vyd: continue
                pary.append(("%s — %s (%s)" % (a, b, sost), obsh(nab[a], nab[b])))
            for b, sb in deka.items():
                if sost == "выдвинут" and a not in vyd: continue
                if nab[a].BoundBox.intersect(sb.BoundBox): pary.append(("%s — %s (%s)" % (a, b, sost), obsh(nab[a], sb)))
    ploh = [q for q in pary if abs(q[1]) > 0.05]
    P("пересечения: проверено пар %d (детали привода между собой и с деталями деки, два положения толкателя) — %s" % (len(pary), "НЕТ НИ ОДНОГО" if not ploh else "ЕСТЬ у %d:" % len(ploh)))
    for nm, v in ploh: P("    %s: %.2f мм³" % (nm, v))
    for sost, a, b in (("вдвинут", sh, T), ("выдвинут", sh2, T2)): P("  шестерня — рейка (%s): наименьший просвет %.3f мм" % (sost, a.distToShape(b)[0]))
    P("  просветы: толкатель — скоба по бокам %.2f, сверху %.2f мм; скоба — стенка короба %.2f мм; верх скобы — крышка %.2f мм (головка винта М3 3 мм — остаётся %.2f); мотор — стенка короба %.2f мм"
      % (PR.ZAZ_B, PR.ZAZ_V, XI - sx, ZKR - zb1, ZKR - zb1 - 3.0, XI - (PR.XA + PR.MOT_D / 2)))
    # ---------------------------------------------------------------- файлы
    if "privod" in App.listDocuments(): App.closeDocument("privod")
    doc = App.newDocument("privod"); vse = []
    for i, (k, s) in enumerate(det.items()):
        o = doc.addObject("Part::Feature", "Privod%02d" % i); o.Label = k; o.Shape = s; vse.append((k, s))
    for k, s in vyd.items():
        o = doc.addObject("Part::Feature", "Vyd%02d" % len(vse)); o.Label = k + " — выдвинут"; o.Shape = s; vse.append((k + " — выдвинут", s))
    doc.recompute(); doc.saveAs(os.path.join(H, "privod.FCStd")); os.makedirs(os.path.join(H, "stl_privod"), exist_ok=True)
    import MeshPart
    arr = {}; imena = [k for k, _ in vse]; pech = ("Стол", "Скоба", "Шестерня", "Толкатель", "Крышка")
    open(os.path.join(H, "stl_privod", "SPISOK.txt"), "w", encoding="utf-8").write("Привод толкателя в коробе (cad_10_privod.py), мм. Печатаются: стол, скоба, шестерня, толкатель, крышка канала; остальное — условные тела.\n" + "".join("privod_%02d.stl — %s\n" % (i, nm) for i, nm in enumerate(imena)))
    for i, (k, s) in enumerate(vse):
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.1, Relative=False).write(os.path.join(H, "stl_privod", "privod_%02d.stl" % i))
        vs, fs, n0 = [], [], 0
        for fc in s.Faces:
            m = fc.tessellate(0.03); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
            if not len(tf): continue
            if fc.Orientation == "Reversed": tf = tf[:, ::-1]
            vs.append(pv_); fs.append(tf + n0); n0 += len(pv_)
        arr["v%d" % i] = np.vstack(vs); arr["f%d" % i] = np.vstack(fs); rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.1)]) for e in s.Edges if e.Length > 0.3]
        arr["rn%d" % i] = np.array([len(r) for r in rb]); arr["r%d" % i] = np.vstack(rb)
    arr["imena"] = np.array(imena); arr["par"] = np.array([PR.XA, PR.YA, PR.ZP, PR.TH, PR.HOD, PR.Y_VYD, PR.Y_VDV, ZPOL, ZKR, XI]); np.savez_compressed(os.path.join(H, "stl_privod", "detali.npz"), **arr)
    P("сохранено: privod.FCStd, stl_privod/*.stl, stl_privod/detali.npz; всего %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
