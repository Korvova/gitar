# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 8 (11.12.2026): маленький макет под печать — посмотреть, как дека выглядит вживую.
# Просьба владельца: «давай сделаем маленький макет, пока примерно с 10 см, поставлю на печать… просто деку пока, хотя можно и с грифом».
# Что делается:
#   — дека целиком, одним телом, в масштабе MASSHTAB (1:4 → длина 102,5 мм);
#   — канавки-швы («бутылка» и линия соединения) на макете шире и глубже настоящих: настоящие 1,4 × 0,8 мм в масштабе 1:4
#     дали бы 0,35 × 0,2 мм — сопло 0,4 их не напечатает. На макете они KAN_SH_M × KAN_GL_M (в мм настоящей деки);
#   — второй вариант: дека с гнездом в торце и отдельный условный гриф (плита с двумя рельсами по краям — как в сцене
#     blender_gitara_deka.py): обе детали печатаются плашмя, гриф вставляется в гнездо.
# Вход: deka_cad.FCStd, cad_dannye.npz. Выход: maket/deka_1k4.stl, maket/deka_s_gnezdom_1k4.stl, maket/grif_1k4.stl, maket/maket.FCStd,
# maket/maket_log.txt.   Запуск:  set NAKL_DIR=<эта папка>;  freecadcmd.exe cad_8_maket.py
import os, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "maket"); os.makedirs(OUT, exist_ok=True); LOG = open(os.path.join(OUT, "maket_log.txt"), "w", encoding="utf-8")
MASSHTAB = 0.25                      # 1:4 — дека 72,9 × 102,5 × 17,8 мм
KAN_SH_M, KAN_GL_M = 2.4, 1.6        # канавки-швы на макете, в мм настоящей деки (в масштабе 1:4 — 0,6 × 0,4 мм)
GR_X, GR_Z, GR_KAN = 26.0, (-3.6, 10.0), 21.6     # условный гриф: полуширина; низ и верх; полуширина жёлоба между рельсами (жёлоб — от z = 0 вверх)
GR_DL, GN_GL, GN_ZAZ = 470.0, 40.0, 0.8           # длина грифа от порожка до деки; глубина гнезда в деке; зазор в гнезде (в масштабе 1:4 — 0,2 мм)


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def vv(p): return V(float(p[0]), float(p[1]), float(p[2]))


def obem(s, d=0.2):
    m = s.tessellate(d); q = np.array([[p.x, p.y, p.z] for p in m[0]]); f = np.array(m[1]); a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def yashchik(n, d, snaruzhi, L=1600.0):
    nv = V(float(n[0]), float(n[1]), float(n[2])); nv.normalize(); rot = App.Rotation(V(0, 0, 1), nv); c0 = V(0.0, 690.0, -10.0); p0 = c0 - nv * (nv.dot(c0) - float(d)); b = Part.makeBox(L, L, L)
    b.Placement = App.Placement(p0 + rot.multVec(V(-L / 2, -L / 2, 0.0 if snaruzhi else -L)), rot); return b


def odno(sh, name):
    ss = sorted(((abs(obem(s, 0.5)), s) for s in sh.Solids), key=lambda q: -q[0])
    if len(ss) > 1: P("    «%s»: отброшены обрезки, мм³: %s" % (name, ", ".join("%.2f" % q[0] for q in ss[1:])))
    return ss[0][1]


def zerk(s): return s.mirror(V(0, 0, 0), V(1, 0, 0))


def kub(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


try:
    t00 = time.time(); D = np.load(os.path.join(H, "cad_dannye.npz")); KUB = Part.makeBox(440.0, 520.0, 160.0, V(-220.0, 420.0, -90.0))
    doc0 = App.openDocument(os.path.join(H, "deka_cad.FCStd")); telo = doc0.getObject("Deka").Shape.copy(); P("тело деки: граней %d, годное %s" % (len(telo.Faces), telo.isValid()))
    # ---------------------------------------------------------------- канавки-швы пошире и поглубже (иначе на макете их не видно)

    def shire(kn):
        c = 0.5 * (kn[0] + kn[1]); n = kn[0] - kn[1]; n /= np.linalg.norm(n, axis=1)[:, None]; return c + n * KAN_SH_M / 2, c - n * KAN_SH_M / 2

    def stolb(a, b):
        c1 = Part.BSplineCurve(); c1.interpolate([V(float(x), float(y), -20.0) for x, y in a]); c2 = Part.BSplineCurve(); c2.interpolate([V(float(x), float(y), -20.0) for x, y in b[::-1]])
        t1 = Part.LineSegment(V(float(a[-1][0]), float(a[-1][1]), -20.0), V(float(b[-1][0]), float(b[-1][1]), -20.0)); t2 = Part.LineSegment(V(float(b[0][0]), float(b[0][1]), -20.0), V(float(a[0][0]), float(a[0][1]), -20.0))
        return Part.Face(Part.Wire([c1.toShape(), t1.toShape(), c2.toShape(), t2.toShape()])).extrude(V(0, 0, 90.0))

    t0 = time.time(); st = stolb(*shire(D["kan_vst"]))
    for i in (0, 1):
        w = KUB
        for n, d in zip(D["yaz_%d_n" % i], D["yaz_%d_d" % i]): w = w.cut(yashchik(n, float(d) - KAN_GL_M * float(n[2]), False))
        w = w.common(st)
        if w.Solids: telo = telo.cut(w); telo = telo.cut(zerk(w))
    Pk = D["krylo_P"]; pov = Part.BSplineSurface(); pov.buildFromPolesMultsKnots([[vv(p) for p in row] for row in Pk], [int(x) for x in D["krylo_um"]], [int(x) for x in D["krylo_vm"]], [float(x) for x in D["krylo_uk"]], [float(x) for x in D["krylo_vk"]], False, False, 3, 3)
    nk = pov.toShape().extrude(V(0, 0, 90.0))
    if obem(nk, 1.0) < 0: nk.reverse()
    nk.translate(V(0, 0, -KAN_GL_M)); w = odno(nk.common(stolb(*shire(D["kan_soed"]))), "канавка соединения"); telo = telo.cut(w); telo = telo.cut(zerk(w)); telo = odno(telo, "дека с канавками макета")
    try: r = telo.removeSplitter(); telo = odno(r, "швы") if r.isValid() and len(r.Solids) == 1 else telo
    except Exception as e: P("швы не убраны: %s" % e)
    P("канавки макета %.1f × %.1f мм (в масштабе %.2f × %.2f): тело годное %s, граней %d, %.1f с" % (KAN_SH_M, KAN_GL_M, KAN_SH_M * MASSHTAB, KAN_GL_M * MASSHTAB, telo.isValid(), len(telo.Faces), time.time() - t0))
    # ---------------------------------------------------------------- три детали в масштабе
    zn = telo.BoundBox.ZMin; y0 = telo.BoundBox.YMin; gn = kub(-GR_X - GN_ZAZ, GR_X + GN_ZAZ, y0 - 5.0, y0 + GN_GL, GR_Z[0] - GN_ZAZ, GR_Z[1] + GN_ZAZ)
    deka_g = odno(telo.cut(gn), "дека с гнездом"); grif = kub(-GR_X, GR_X, y0 - GR_DL, y0 + GN_GL - 2.0, GR_Z[0], GR_Z[1]).cut(kub(-GR_KAN, GR_KAN, y0 - GR_DL - 1.0, y0 + GN_GL, 0.0, GR_Z[1] + 1.0))
    det = [("deka_1k4", "Дека, макет", telo, zn), ("deka_s_gnezdom_1k4", "Дека с гнездом под гриф, макет", deka_g, zn), ("grif_1k4", "Гриф условный, макет", grif, GR_Z[0])]
    if "maket" in App.listDocuments(): App.closeDocument("maket")
    doc = App.newDocument("maket"); import MeshPart
    for fn, nm, s, z_ in det:
        m = s.copy(); m.translate(V(0, -y0, -z_)); m.scale(MASSHTAB, V(0, 0, 0)); bb = m.BoundBox                                  # торец у грифа — в y = 0, низ — на столе
        try: m.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        o = doc.addObject("Part::Feature", fn); o.Label = nm; o.Shape = m
        MeshPart.meshFromShape(Shape=m, LinearDeflection=0.008, AngularDeflection=0.06, Relative=False).write(os.path.join(OUT, fn + ".stl"))
        P("%-34s годна %s, тел %d, граней %3d, %5.1f × %5.1f × %4.1f мм, объём %.1f см³; проверка: %s" % (nm + ":", m.isValid(), len(m.Solids), len(m.Faces), bb.XLength, bb.YLength, bb.ZLength, abs(obem(m, 0.02)) / 1000, prv))
    doc.recompute(); doc.saveAs(os.path.join(OUT, "maket.FCStd")); P("сохранено: maket/*.stl, maket/maket.FCStd; %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
