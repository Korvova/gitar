# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 4 (10.12.2026): собрать во FreeCAD твёрдые тела из гладких поверхностей (сплайны, не грани).
# Каждая накладка: наружная поверхность — сплайн через сетку точек, внутренняя — такая же на 3 мм внутрь, по краям — линейчатые
# грани; получается «сырое» тело с запасом, от него резаками-призмами отрезается лишнее по плавным контурам швов.
# Вход: gladkie_dannye.npz (gladkie_3_verh_dno.py). Выход: nakladki_gladkie.FCStd, nakladki_gladkie.step, stl_gladkie/*.stl, gladkie_freecad_log.txt.
# Запуск без окна:  set NAKL_DIR=<эта папка> & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" gladkie_4_freecad.py
# В открытом FreeCAD (через MCP или консоль Python):  NAKL_DIR = r"<эта папка>"; exec(open(NAKL_DIR + r"\gladkie_4_freecad.py", encoding="utf-8").read())
import os, time, traceback
import FreeCAD as App, Part
import numpy as np
H = os.environ.get("NAKL_DIR") or globals().get("NAKL_DIR"); V = App.Vector
LOG = open(os.path.join(H, "gladkie_freecad_log.txt"), "w", encoding="utf-8")


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def vv(p):
    return V(float(p[0]), float(p[1]), float(p[2]))


def obem(s, d=0.03):
    """объём и габариты тела по его сетке. Свойство Volume у обрезанных сплайновых граней врёт (у дна давало и другой знак, и другую величину)"""
    m = s.tessellate(d); q = np.array([[p.x, p.y, p.z] for p in m[0]]); f = np.array(m[1]); a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0), q.max(0) - q.min(0)


def telo(D, key, name):
    """сырое тело из готовых сплайнов (полюса и узлы считает gladkie_splajn.py: встроенная интерполяция FreeCAD портит края сетки).
    Наружная и внутренняя поверхности имеют общие узлы, поэтому четыре торцевые грани — поверхности «куб × прямая» ровно по их краям."""
    t0 = time.time(); Po, Pi = D[key + "_Po"], D[key + "_Pi"]; uk, um, vk, vm = [float(x) for x in D[key + "_uk"]], [int(x) for x in D[key + "_um"]], [float(x) for x in D[key + "_vk"]], [int(x) for x in D[key + "_vm"]]; gr = []
    for Pp in (Po, Pi):
        s = Part.BSplineSurface(); s.buildFromPolesMultsKnots([[vv(p) for p in row] for row in Pp], um, vm, uk, vk, False, False, 3, 3); gr.append(s.toShape())
    for a, b, kn, ml in ((Po[0], Pi[0], vk, vm), (Po[-1], Pi[-1], vk, vm), (Po[:, 0], Pi[:, 0], uk, um), (Po[:, -1], Pi[:, -1], uk, um)):
        s = Part.BSplineSurface(); s.buildFromPolesMultsKnots([[vv(p), vv(q)] for p, q in zip(a, b)], ml, [2, 2], kn, [0.0, 1.0], False, False, 3, 1); gr.append(s.toShape())
    sh = Part.makeShell(gr)
    if not (sh.isValid() and sh.isClosed()):
        sw = Part.Compound(gr).copy(); sw.sewShape(); sh = sw.Shells[0]
    t = Part.Solid(sh)
    if obem(t, 0.3)[0] < 0: t.reverse()
    P("  сырое тело «%s»: полюсов %d × %d, оболочка замкнута %s, годно %s, %.1f с" % (name, Po.shape[0], Po.shape[1], sh.isClosed(), t.isValid(), time.time() - t0)); return t


def redko(c, shag=1.5):
    """из густой ломаной оставить точки примерно через shag (концы — всегда)"""
    c = np.asarray(c, float)
    if len(c) <= 3: return c
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = max(2, int(round(s[-1] / shag))); idx = np.unique(np.r_[0, np.searchsorted(s, np.linspace(0, s[-1], n + 1)[1:-1]), len(c) - 1]); return c[idx]


def provoloka(kuski, z=0.0):
    """замкнутый контур из кусков: короткие куски — отрезки, длинные — сплайны через точки"""
    rb = []
    for c in kuski:
        c = redko(c); pts = [V(float(x), float(y), z) for x, y in c]
        if len(pts) == 2: rb.append(Part.LineSegment(pts[0], pts[1]).toShape())
        else:
            k = Part.BSplineCurve(); k.interpolate(pts); rb.append(k.toShape())
    return Part.Wire(rb)


def prizma(kuski, z0, h):
    w = provoloka(kuski, z0); f = Part.Face(w); return f.extrude(V(0, 0, h))


def poluprostranstvo(Pt, n, z0=-120.0, h=240.0, R=600.0):
    """большая призма по ту сторону вертикальной плоскости (точка Pt, нормаль n в плане), куда смотрит n"""
    Pt = np.asarray(Pt, float); n = np.asarray(n, float); n = n / np.linalg.norm(n); t = np.array([-n[1], n[0]]); q = [Pt + t * R, Pt - t * R, Pt - t * R + n * R, Pt + t * R + n * R]
    return prizma([np.array([q[i], q[(i + 1) % 4]]) for i in range(4)], z0, h)


def kontur(D, name):
    return [D["kontur_%s_%d" % (name, i)] for i in range(int(D["kontur_%s_n" % name]))]


def odno(sh, name):
    """после вырезания должно остаться одно тело; мелкие обрезки (если есть) отбросить и записать"""
    ss = sorted(((obem(s, 0.3)[0], s) for s in sh.Solids), key=lambda q: -abs(q[0]))
    if not ss: raise RuntimeError("«%s»: после вырезания тел не осталось" % name)
    if len(ss) > 1: P("    «%s»: кроме основного тела отброшены обрезки: %s мм³" % (name, ", ".join("%.2f" % abs(q[0]) for q in ss[1:])))
    ob, s = ss[0]
    if ob < 0: s = s.copy(); s.reverse()                                       # тело вывернуто наизнанку — развернуть
    return s


def otchet(name, s):
    """объём и габариты — по мелкой сетке тела (свойства Volume и BoundBox у обрезанных сплайновых граней считаются грубо)"""
    ob, g = obem(s); OBEM[name] = ob; P("ТЕЛО «%s»: годное %s, объём %.0f мм³ (%.0f г PETG; свойство Volume даёт %.0f), граней %d, габариты %.1f × %.1f × %.1f мм" % (name, s.isValid(), ob, ob * 1.27e-3, s.Volume, len(s.Faces), g[0], g[1], g[2]))


TELA = {}; OBEM = {}
try:
    t00 = time.time(); D = np.load(os.path.join(H, "gladkie_dannye.npz")); ZAZOR = float(D["ZAZOR"]); ZER = lambda s: s.mirror(V(0, 0, 0), V(1, 0, 0))
    # ---------------------------------------------------------------- резаки пояса
    t0 = time.time(); rez_v = prizma(kontur(D, "rez_verh"), -8.0, 70.0); rez_n = prizma(kontur(D, "rez_dno"), -80.0, 70.0); P("резаки пояса: верх годен %s, низ годен %s, %.1f с" % (rez_v.isValid(), rez_n.isValid(), time.time() - t0))
    tP, tn = D["torec_P"], D["torec_n"]; uP, un = D["ugol_P"], D["ugol_n"]
    # ---------------------------------------------------------------- боковая накладка (сторона кнопок)
    t0 = time.time(); b = telo(D, "bok", "боковая"); b = odno(b.cut(poluprostranstvo(tP, -tn)), "боковая: передний торец"); b = odno(b.cut(poluprostranstvo(uP - un * ZAZOR / 2, un)), "боковая: шов с задней крышкой")
    P("  торцы: %.1f с" % (time.time() - t0)); t0 = time.time(); b = odno(b.cut(rez_v), "боковая: губа на верху"); P("  рез губы на верху: %.1f с" % (time.time() - t0)); t0 = time.time(); b = odno(b.cut(rez_n), "боковая: край на дне"); P("  рез края на дне: %.1f с" % (time.time() - t0))
    TELA["Bokovaya"] = b; TELA["Bokovaya_zerk"] = ZER(b)
    # ---------------------------------------------------------------- задняя крышка
    t0 = time.time(); z = telo(D, "zad", "задняя крышка"); z = odno(z.cut(poluprostranstvo(uP + un * ZAZOR / 2, -un)), "крышка: шов слева"); z = odno(z.cut(poluprostranstvo((uP + un * ZAZOR / 2) * [-1, 1], -un * [-1, 1])), "крышка: шов справа")
    z = odno(z.cut(rez_v), "крышка: губа на верху"); z = odno(z.cut(rez_n), "крышка: край на дне"); P("  резы задней крышки: %.1f с" % (time.time() - t0)); TELA["Zadnyaya_kryshka"] = z
    # ---------------------------------------------------------------- верх и дно: плита ∩ призма по контуру
    for key, name in (("verhnyaya", "Verhnyaya"), ("nizhnyaya", "Nizhnyaya"), ("vstavka", "Vstavka"), ("dno", "Dno")):
        t0 = time.time(); pl = telo(D, "plita_%s" % key, key); pr = prizma(kontur(D, key), -70.0, 140.0); s = odno(pl.common(pr), key); P("  «%s»: вырез по контуру %.1f с" % (key, time.time() - t0)); TELA[name] = s
        if key in ("verhnyaya", "nizhnyaya"): TELA[name + "_zerk"] = ZER(s)
    for k, s in TELA.items(): otchet(k, s)
    P("все тела: %.0f г PETG; сборка заняла %.0f с" % (sum(OBEM.values()) * 1.27e-3, time.time() - t00))
    # ---------------------------------------------------------------- документ
    NAZV = {"Verhnyaya": "Верхняя накладка — сторона кнопок", "Nizhnyaya": "Нижняя накладка — сторона кнопок", "Bokovaya": "Боковая накладка — сторона кнопок", "Verhnyaya_zerk": "Верхняя накладка — зеркальная",
            "Nizhnyaya_zerk": "Нижняя накладка — зеркальная", "Bokovaya_zerk": "Боковая накладка — зеркальная", "Zadnyaya_kryshka": "Задняя крышка", "Dno": "Дно", "Vstavka": "Вставка (плита под струны) — эскиз"}
    CV = {"Verhnyaya": (0.95, 0.55, 0.15), "Nizhnyaya": (0.20, 0.72, 0.35), "Bokovaya": (0.25, 0.50, 0.95), "Zadnyaya_kryshka": (0.80, 0.25, 0.30), "Dno": (0.75, 0.70, 0.30), "Vstavka": (0.30, 0.30, 0.33), "Korob": (0.82, 0.82, 0.84)}
    if "nakladki_gladkie" in App.listDocuments(): App.closeDocument("nakladki_gladkie")
    doc = App.newDocument("nakladki_gladkie"); gr = {}
    for gk, gl in (("Storona_knopok", "Гладкие накладки: сторона кнопок"), ("Zerkalnye", "Гладкие накладки: зеркальные"), ("Obshchie", "Общие: задняя крышка, дно, вставка, короб")): gr[gk] = doc.addObject("App::DocumentObjectGroup", gk); gr[gk].Label = gl
    for k in ("Verhnyaya", "Nizhnyaya", "Bokovaya", "Verhnyaya_zerk", "Nizhnyaya_zerk", "Bokovaya_zerk", "Zadnyaya_kryshka", "Dno", "Vstavka"):
        o = doc.addObject("Part::Feature", k); o.Label = NAZV[k]; o.Shape = TELA[k]; (gr["Zerkalnye"] if k.endswith("_zerk") else gr["Storona_knopok"] if k in ("Verhnyaya", "Nizhnyaya", "Bokovaya") else gr["Obshchie"]).addObject(o)
    kb = doc.addObject("Part::Box", "Korob"); kb.Label = "Короб (несущий): механика, электроника"; kb.Length, kb.Width, kb.Height = 145.0, 349.0, 44.4; kb.Placement.Base = V(-72.5, 516.0, -26.5); gr["Obshchie"].addObject(kb); doc.recompute()
    for o in doc.Objects:
        try: o.Visibility = True
        except Exception: pass
    if App.GuiUp:
        import FreeCADGui as Gui
        for o in doc.Objects:
            k = next((k for k in CV if o.Name.startswith(k)), None)
            if k and o.ViewObject is not None:
                c = CV[k] if not o.Name.endswith("_zerk") else tuple(min(1.0, x * 0.75 + 0.2) for x in CV[k]); o.ViewObject.ShapeColor = c; o.ViewObject.Visibility = True
                try: o.ViewObject.Deviation = 0.05; o.ViewObject.AngularDeflection = 6.0
                except Exception: pass
        try: v = Gui.getDocument(doc.Name).ActiveView; v.viewIsometric(); v.fitAll()
        except Exception: pass
    doc.saveAs(os.path.join(H, "nakladki_gladkie.FCStd")); t0 = time.time(); Part.makeCompound([TELA[k] for k in NAZV]).exportStep(os.path.join(H, "nakladki_gladkie.step"))
    P("сохранено: nakladki_gladkie.FCStd (%.1f МБ), nakladki_gladkie.step (%.1f МБ, %.0f с)" % (os.path.getsize(os.path.join(H, "nakladki_gladkie.FCStd")) / 1e6, os.path.getsize(os.path.join(H, "nakladki_gladkie.step")) / 1e6, time.time() - t0))
    # сетки для проверок и картинок
    import MeshPart
    os.makedirs(os.path.join(H, "stl_gladkie"), exist_ok=True); t0 = time.time()
    for k in NAZV:
        m = MeshPart.meshFromShape(Shape=TELA[k], LinearDeflection=0.04, AngularDeflection=0.12, Relative=False); m.write(os.path.join(H, "stl_gladkie", k + ".stl"))
    P("stl_gladkie: %d файлов, %.0f с" % (len(NAZV), time.time() - t0)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
