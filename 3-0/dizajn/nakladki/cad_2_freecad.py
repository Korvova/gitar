# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 2 (10.12.2026): собрать во FreeCAD твёрдое тело «плавно и остро».
# Заготовка — «стакан»: плавный обвод деки (один сплайн), вытянутый по высоте; это вертикальная стенка. Дальше из заготовки
# вычитается всё лишнее, и каждая вычитаемая поверхность становится гранью тела, а их пересечения — острыми рёбрами:
#   снизу — плоскости дна и заднего ската, тоннель у хвоста, прямые грани у пятки, нижняя фаска (плавная поверхность),
#           лента нижней фаски хвоста;
#   сверху — плоскость плато, крыло (плавная поверхность на сторону), язык вставки с обрывом «клыка» (плавная поверхность),
#            лента фаски плеча и фаски хвоста, канавки-швы (контур вставки и линия соединения).
# Вход: cad_dannye.npz (cad_1_linii.py). Выход: deka_cad.FCStd, deka_cad.step, stl_cad/, cad_freecad_log.txt.
# Запуск без окна:  set NAKL_DIR=<эта папка> & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_2_freecad.py
# В открытом FreeCAD:  NAKL_DIR = r"<эта папка>"; exec(open(NAKL_DIR + r"\cad_2_freecad.py", encoding="utf-8").read())
import os, time, traceback
import FreeCAD as App, Part
import numpy as np
H = os.environ.get("NAKL_DIR") or globals().get("NAKL_DIR"); V = App.Vector
LOG = open(os.path.join(H, "cad_freecad_log.txt"), "w", encoding="utf-8")


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def vv(p): return V(float(p[0]), float(p[1]), float(p[2]))


def obem(s, d=0.05):
    """объём и сетка тела (свойство Volume у обрезанных сплайновых граней врёт)"""
    m = s.tessellate(d); q = np.array([[p.x, p.y, p.z] for p in m[0]]); f = np.array(m[1]); a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0), q, f


def gab(s):
    ob, q, f = obem(s, 0.5); return "объём %.0f см³, x %.1f…%.1f, y %.1f…%.1f, z %.1f…%.1f" % (ob / 1000, q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max())


def yashchik(n, d, snaruzhi, L=1600.0):
    """большой ящик по одну сторону плоскости n·p = d: снаружи (куда смотрит n) или внутри"""
    nv = V(float(n[0]), float(n[1]), float(n[2])); nv.normalize(); rot = App.Rotation(V(0, 0, 1), nv); c0 = V(0.0, 690.0, -10.0); p0 = c0 - nv * (nv.dot(c0) - float(d)); b = Part.makeBox(L, L, L)      # ящик ставится напротив середины деки
    b.Placement = App.Placement(p0 + rot.multVec(V(-L / 2, -L / 2, 0.0 if snaruzhi else -L)), rot); return b


def odno(sh, name):
    ss = sorted(((obem(s, 0.3)[0], s) for s in sh.Solids), key=lambda q: -abs(q[0]))
    if not ss: raise RuntimeError("«%s»: тел не осталось" % name)
    if len(ss) > 1: P("    «%s»: отброшены обрезки: %s мм³" % (name, ", ".join("%.2f" % abs(q[0]) for q in ss[1:])))
    ob, s = ss[0]
    if ob < 0: s = s.copy(); s.reverse()
    return s


def klin(D, nm, sdvig=None):
    """клин-резак вдоль обвода: три линейчатые грани между тремя кривыми (общие узлы) и два треугольных торца; sdvig = (a, b, c) — опустить его на a·x + b·y + c (кромка хвоста)"""
    Pp = D["klin_%s_P" % nm].copy(); kn = [float(x) for x in D["klin_%s_k" % nm]]; km = [int(x) for x in D["klin_%s_m" % nm]]; gr = []
    if sdvig is not None: Pp[..., 2] -= float(sdvig[0]) * Pp[..., 0] + float(sdvig[1]) * Pp[..., 1] + float(sdvig[2])
    for i, j in ((0, 1), (1, 2), (2, 0)):
        s = Part.BSplineSurface(); s.buildFromPolesMultsKnots([[vv(Pp[k, i]), vv(Pp[k, j])] for k in range(len(Pp))], km, [2, 2], kn, [0.0, 1.0], False, False, 3, 1); gr.append(s.toShape())
    for k in (0, len(Pp) - 1): gr.append(Part.Face(Part.makePolygon([vv(Pp[k, 0]), vv(Pp[k, 1]), vv(Pp[k, 2]), vv(Pp[k, 0])])))
    sh = Part.makeShell(gr)
    if not (sh.isValid() and sh.isClosed()):
        sw = Part.Compound(gr).copy(); sw.sewShape(); sh = sw.Shells[0]
    t = Part.Solid(sh)
    if obem(t, 0.5)[0] < 0: t.reverse()
    P("  клин «%s»: оболочка замкнута %s, годен %s; %s" % (nm, sh.isClosed(), t.isValid(), gab(t))); return t


def pov_rezak(D, nm, vys):
    """плавная поверхность высот (полюса и узлы из cad_1_linii.py) → тело «всё выше неё» (vys > 0) или «всё ниже» (vys < 0)"""
    Pk = D[nm + "_P"]; pov = Part.BSplineSurface()
    pov.buildFromPolesMultsKnots([[vv(p) for p in row] for row in Pk], [int(x) for x in D[nm + "_um"]], [int(x) for x in D[nm + "_vm"]], [float(x) for x in D[nm + "_uk"]], [float(x) for x in D[nm + "_vk"]], False, False, 3, 3)
    rez = pov.toShape().extrude(V(0, 0, vys))
    if obem(rez, 1.0)[0] < 0: rez.reverse()
    return rez, Pk.shape


def shag(telo, rezak, name, t0):
    r = odno(telo.cut(rezak), name); P("%s: годно %s, граней %d, %.1f с; %s" % (name, r.isValid(), len(r.Faces), time.time() - t0, gab(r))); return r


def zerk(s): return s.mirror(V(0, 0, 0), V(1, 0, 0))


def para(telo, rezak, name):
    """срезать резаком и его зеркальной копией (левая и правая половины деки)"""
    t0 = time.time(); telo = shag(telo, rezak, name + " слева", t0); t0 = time.time(); return shag(telo, zerk(rezak), name + " справа", t0)


try:
    t00 = time.time(); D = np.load(os.path.join(H, "cad_dannye.npz")); KUB = Part.makeBox(440.0, 520.0, 160.0, V(-220.0, 420.0, -90.0)); PLATO = float(D["PLATO"]); Y_PL = float(D["Y_PL"])
    # ---------------------------------------------------------------- 1. стакан: плавный обвод, вытянутый по высоте
    t0 = time.time(); ob = D["obvod"]; kr = Part.BSplineCurve(); kr.interpolate([V(float(x), float(y), -70.0) for x, y in ob]); zam = Part.LineSegment(V(float(ob[-1][0]), float(ob[-1][1]), -70.0), V(float(ob[0][0]), float(ob[0][1]), -70.0))
    telo = Part.Face(Part.Wire([kr.toShape(), zam.toShape()])).extrude(V(0, 0, 120.0)); P("стакан по обводу: годен %s, обвод — один сплайн из %d полюсов, длина %.0f мм, %.1f с" % (telo.isValid(), kr.NbPoles, kr.length(), time.time() - t0))
    # ---------------------------------------------------------------- 2. низ: дно и задний скат, тоннель у хвоста, нижняя фаска (плавная поверхность), лента фаски хвоста
    t0 = time.time()
    for n, d in zip(D["dno_n"], D["dno_d"]): telo = telo.cut(yashchik(n, d, True))
    telo = odno(telo, "дно"); P("дно и задний скат: годно %s, граней %d, %.1f с; %s" % (telo.isValid(), len(telo.Faces), time.time() - t0, gab(telo)))
    t0 = time.time(); w = KUB
    for n, d in zip(D["tonnel_n"], D["tonnel_d"]): w = w.cut(yashchik(n, d, False))
    telo = shag(telo, w, "тоннель у хвоста", t0)
    t0 = time.time(); R0, R1 = D["pyatka_R0"], D["pyatka_R1"]; pv = Part.BSplineSurface(); pv.buildFromPolesMultsKnots([[vv(R0[i]), vv(R1[i])] for i in range(len(R0))], [int(x) for x in D["pyatka_m"]], [2, 2], [float(x) for x in D["pyatka_k"]], [0.0, 1.0], False, False, 3, 1)
    rez = pv.toShape().extrude(V(0, 0, -90.0))                                                       # скос дна вдоль наклонной стенки у пятки: линейчатая грань между прямым ребром-стыком и линией на боковой фаске; всё ниже неё срезается
    if obem(rez, 1.0)[0] < 0: rez.reverse()
    rez = odno(rez.common(yashchik(D["styk_n"], float(D["styk_d"]), True)).common(yashchik(D["plecho_n"], float(D["plecho_d"]), True)), "скос у пятки")      # перед ребром-стыком с поперечным скосом и за ребром у плеча грань не действует: резак обрезан вертикальными плоскостями через эти рёбра
    telo = shag(telo, rez, "скос дна у пятки слева", t0); t0 = time.time(); telo = shag(telo, rez.mirror(V(0, 0, 0), V(1, 0, 0)), "скос дна у пятки справа", t0)
    t0 = time.time(); rez, sh_ = pov_rezak(D, "fdno", -90.0); P("резак «ниже нижней фаски»: поверхность %d×%d полюсов, годен %s, %.1f с" % (sh_[0], sh_[1], rez.isValid(), time.time() - t0)); t0 = time.time(); telo = shag(telo, rez, "нижняя фаска вдоль боков", t0)
    # кромка хвоста снизу: низ, сдвинутый вверх на «пандус» от стенки хвоста (поверхности и плоскости посчитаны в cad_1_linii.py)
    rez, sh_ = pov_rezak(D, "guba_dno", -90.0); telo = para(telo, rez, "кромка хвоста на заднем скате")
    rez, sh_ = pov_rezak(D, "guba_fdno", -90.0); telo = para(telo, rez, "кромка хвоста на боковой фаске")
    t0 = time.time(); rez, sh_ = pov_rezak(D, "guba_ton", -90.0); svd, sh_ = pov_rezak(D, "guba_svod", -90.0); w = odno(svd.common(rez).common(zerk(rez)), "кромка в тоннеле"); telo = shag(telo, w, "кромка хвоста в тоннеле", t0)
    # ---------------------------------------------------------------- 3. верх: плато, крыло, язык вставки с «клыком», лента фаски плеча и фаски хвоста
    t0 = time.time(); telo = shag(telo, Part.makeBox(440.0, Y_PL - 420.0, 80.0, V(-220.0, 420.0, PLATO)), "плато (плоскость z = %.2f до y = %.0f)" % (PLATO, Y_PL), t0)
    t0 = time.time(); rez, sh_ = pov_rezak(D, "krylo", 90.0); nad_krylom = rez; P("резак «выше крыла»: поверхность %d×%d полюсов, годен %s, %.1f с" % (sh_[0], sh_[1], rez.isValid(), time.time() - t0))
    t0 = time.time(); telo = shag(telo, rez, "крыло слева", t0); t0 = time.time(); telo = shag(telo, rez.mirror(V(0, 0, 0), V(1, 0, 0)), "крыло справа", t0)
    t0 = time.time(); nadk, sh_ = pov_rezak(D, "klyk", 90.0); P("резак «выше обрыва клыка»: поверхность %d×%d полюсов, годен %s, %.1f с" % (sh_[0], sh_[1], nadk.isValid(), time.time() - t0))
    for i in (0, 1):                                                                                # язык вставки: выше ската и языка у хвоста; выше плато — и всё это только выше обрыва «клыка»
        t0 = time.time(); w = KUB
        for n, d in zip(D["yaz_%d_n" % i], D["yaz_%d_d" % i]): w = w.cut(yashchik(n, d, False))
        w = odno(w.common(nadk), "клык"); telo = shag(telo, w, "язык вставки %d слева" % i, t0); t0 = time.time(); telo = shag(telo, w.mirror(V(0, 0, 0), V(1, 0, 0)), "язык вставки %d справа" % i, t0)
    telo = para(telo, klin(D, "verh"), "фаска плеча")
    # кромка хвоста сверху: верх, сдвинутый вниз на «пандус» от стенки хвоста
    rez, sh_ = pov_rezak(D, "guba_krylo", 90.0); telo = para(telo, rez, "кромка хвоста на крыле")
    x0, x1, y0, y1 = [float(v) for v in D["guba_lenta_yashchik"]]; rez = odno(klin(D, "verh", D["guba_lenta_sdvig"]).common(Part.makeBox(x1 - x0, y1 - y0, 90.0, V(x0, y0, -20.0))), "кромка на фаске плеча"); telo = para(telo, rez, "кромка хвоста на фаске плеча")
    yz, sh_ = pov_rezak(D, "guba_yaz", 90.0); rez, sh_ = pov_rezak(D, "guba_klyk", 90.0); lev = Part.makeBox(220.0, 520.0, 160.0, V(-220.0, 420.0, -90.0))      # язык — одна поверхность на обе половины: левый и правый резаки встречаются на оси и не накладываются
    t0 = time.time(); w = odno(yz.common(rez).common(lev), "кромка на языке слева"); telo = shag(telo, w, "кромка хвоста на языке и «клыке» слева", t0)
    t0 = time.time(); w = odno(yz.common(zerk(rez)).common(zerk(lev)), "кромка на языке справа"); telo = shag(telo, w, "кромка хвоста на языке и «клыке» справа", t0)
    # ---------------------------------------------------------------- 4. канавки-швы: контур вставки (по плато и языку) и линия соединения (по крылу); глубина — от самой поверхности
    gl = float(D["kan_gl"]); ml = [telo.Faces[i].Area for i in range(len(telo.Faces))]; P("до канавок: граней %d, самая маленькая %.1f мм², самое короткое ребро %.2f мм, годно %s" % (len(ml), min(ml), min(e.Length for e in telo.Edges), telo.isValid()))

    def stolb(kn):
        """столбик над канавкой: два берега — плавные кривые, торцы — отрезки"""
        a, b = kn[0], kn[1]; c1 = Part.BSplineCurve(); c1.interpolate([V(float(x), float(y), -20.0) for x, y in a]); c2 = Part.BSplineCurve(); c2.interpolate([V(float(x), float(y), -20.0) for x, y in b[::-1]])
        t1 = Part.LineSegment(V(float(a[-1][0]), float(a[-1][1]), -20.0), V(float(b[-1][0]), float(b[-1][1]), -20.0)); t2 = Part.LineSegment(V(float(b[0][0]), float(b[0][1]), -20.0), V(float(a[0][0]), float(a[0][1]), -20.0))
        return Part.Face(Part.Wire([c1.toShape(), t1.toShape(), c2.toShape(), t2.toShape()])).extrude(V(0, 0, 90.0))

    t0 = time.time(); st = stolb(D["kan_vst"])
    for i in (0, 1):
        w = KUB
        for n, d in zip(D["yaz_%d_n" % i], D["yaz_%d_d" % i]): w = w.cut(yashchik(n, float(d) - gl * float(n[2]), False))
        w = w.common(st)
        if w.Solids: telo = telo.cut(w); telo = telo.cut(w.mirror(V(0, 0, 0), V(1, 0, 0)))
    telo = odno(telo, "канавка вставки"); P("канавка по контуру вставки: годно %s, граней %d, %.1f с; %s" % (telo.isValid(), len(telo.Faces), time.time() - t0, gab(telo)))
    t0 = time.time(); nk = nad_krylom.copy(); nk.translate(V(0, 0, -gl)); w = odno(nk.common(stolb(D["kan_soed"])), "канавка соединения"); telo = shag(telo, w, "канавка линии соединения слева", t0); t0 = time.time(); telo = shag(telo, w.mirror(V(0, 0, 0), V(1, 0, 0)), "канавка линии соединения справа", t0)
    try:
        t0 = time.time(); r = telo.removeSplitter()
        dob = abs(obem(r, 0.1)[0] - obem(telo, 0.1)[0]) if r.isValid() and len(r.Solids) == 1 else 1e9                       # объём по сетке: у слитых граней сетка другая, на 5,7 дм³ расхождение в доли см³ — это шум
        if dob < 800.0: P("лишние швы на гранях убраны: граней %d → %d, %.1f с" % (len(telo.Faces), len(r.Faces), time.time() - t0)); telo = odno(r, "швы")
        else: P("лишние швы на гранях НЕ убраны: после слияния годное %s, тел %d, объём по сетке ушёл на %.0f мм³" % (r.isValid(), len(r.Solids), dob))
    except Exception as e: P("швы не убраны: %s" % e)
    try: telo.limitTolerance(5e-4); P("допуски рёбер и вершин не меньше 0,0005 мм (линии пересечения плавных поверхностей посчитаны с точностью ~0,0001 мм)")
    except Exception as e: P("допуски не изменены: %s" % e)
    ob_, q, f = obem(telo); g = q.max(0) - q.min(0); tipy = {}
    for fc in telo.Faces: tn = type(fc.Surface).__name__; tipy[tn] = tipy.get(tn, 0) + 1
    P("ТЕЛО: годное %s, тел %d, оболочка замкнута %s, объём %.0f см³, габариты %.1f × %.1f × %.1f мм, граней %d (%s), рёбер %d" % (telo.isValid(), len(telo.Solids), telo.Shells[0].isClosed(), ob_ / 1000, g[0], g[1], g[2], len(telo.Faces), ", ".join("%s %d" % kv for kv in sorted(tipy.items())), len(telo.Edges)))
    mel = sorted(fc.Area for fc in telo.Faces)[:5]; P("самые маленькие грани, мм²: %s; самые короткие рёбра, мм: %s" % (", ".join("%.2f" % a for a in mel), ", ".join("%.2f" % l for l in sorted(e.Length for e in telo.Edges)[:5])))
    try: telo.check(True); P("проверка на самопересечения: без замечаний")
    except Exception as e: P("проверка на самопересечения: %d замечаний: %s" % (str(e).count("Error"), ("; ".join(l.strip() for l in str(e).splitlines() if "Error" in l) or str(e))[:600]))
    # ---------------------------------------------------------------- документ и файлы
    if "deka_cad" in App.listDocuments(): App.closeDocument("deka_cad")
    doc = App.newDocument("deka_cad"); o = doc.addObject("Part::Feature", "Deka"); o.Label = "Дека: плавные поверхности, острые рёбра"; o.Shape = telo; doc.recompute(); o.Visibility = True
    if App.GuiUp:
        import FreeCADGui as Gui
        o.ViewObject.ShapeColor = (0.16, 0.17, 0.19); o.ViewObject.LineColor = (0.85, 0.85, 0.85); o.ViewObject.LineWidth = 1.5
        try: o.ViewObject.Deviation = 0.05; o.ViewObject.AngularDeflection = 5.0
        except Exception: pass
        try: v = Gui.getDocument(doc.Name).ActiveView; v.viewIsometric(); v.fitAll()
        except Exception: pass
    doc.saveAs(os.path.join(H, "deka_cad.FCStd")); telo.exportStep(os.path.join(H, "deka_cad.step")); os.makedirs(os.path.join(H, "stl_cad"), exist_ok=True)
    np.savez_compressed(os.path.join(H, "stl_cad", "deka_setka.npz"), v=q, f=f)
    import MeshPart
    MeshPart.meshFromShape(Shape=telo, LinearDeflection=0.03, AngularDeflection=0.08, Relative=False).write(os.path.join(H, "stl_cad", "deka.stl"))
    # грани по отдельности (у каждой свои вершины) — чтобы на картинках рёбра были острыми, а грани гладкими; и рёбра точками
    vs, fs, gi, n0 = [], [], [], 0
    for i, fc in enumerate(telo.Faces):
        m = fc.tessellate(0.03); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
        if not len(tf): continue
        if fc.Orientation == "Reversed": tf = tf[:, ::-1]
        vs.append(pv_); fs.append(tf + n0); gi.append(np.full(len(tf), i)); n0 += len(pv_)
    np.savez_compressed(os.path.join(H, "stl_cad", "deka_grani.npz"), v=np.vstack(vs), f=np.vstack(fs), gran=np.concatenate(gi), ploskaya=np.array([type(fc.Surface).__name__ == "Plane" for fc in telo.Faces]))
    rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.05)]) for e in telo.Edges]; np.savez_compressed(os.path.join(H, "stl_cad", "rebra.npz"), **{"r%d" % i: r for i, r in enumerate(rb)})
    P("сохранено: deka_cad.FCStd (%.1f МБ), deka_cad.step (%.1f МБ); всего %.0f с" % (os.path.getsize(os.path.join(H, "deka_cad.FCStd")) / 1e6, os.path.getsize(os.path.join(H, "deka_cad.step")) / 1e6, time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
