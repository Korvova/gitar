# -*- coding: utf-8 -*-
# ГРАНЁНЫЕ НАКЛАДКИ, шаг 2 (10.12.2026): собрать гранёное тело деки из плоскостей и сверить с лепной декой.
# Тело задано формулой из полупространств (каждая плоскость — грань): выпуклая передняя часть ∪ выпуклая задняя часть,
# минус выемки (язык вставки между «клыками» на верху, выемка под пяткой грифа, тоннель на дне у хвоста). Рёбра и вершины
# получаются сами — как пересечения плоскостей, поэтому все грани строго плоские, а рёбра — точные прямые.
# Этот файл — и модуль (его подключает granyonye_3_nakladki.py), и скрипт сверки.
# Вход: granyonye_ploskosti.npz, deka_polnaya.npz. Выход: granyonye_telo.npz, stl_granyonye/telo.stl, img/gr_telo_*.png.
# Запуск: python granyonye_2_telo.py
import os, time, itertools, numpy as np, trimesh, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img")
dd = np.load(os.path.join(H, "deka_polnaya.npz")); deka = trimesh.Trimesh(dd["v"], dd["f"], process=False); fn, fc, fa = deka.face_normals, deka.triangles_center, deka.area_faces
Q = np.load(os.path.join(H, "granyonye_ploskosti.npz")); PN, PD = Q["n"], Q["d"]
ZER = np.array([-1.0, 1.0, 1.0])


def podgon(maska):
    """плоскость по граням лепной деки, выбранным маской (главные оси, вес — площадь); нормаль наружу"""
    w = fa[maska]; c0 = (fc[maska] * w[:, None]).sum(0) / w.sum(); X = (fc[maska] - c0) * np.sqrt(w)[:, None]; n = np.linalg.eigh(X.T @ X)[1][:, 0]
    n = n if n @ (fn[maska] * w[:, None]).sum(0) > 0 else -n; return n, float(n @ c0)


def v_plane(x0, x1, y0, y1): return (fc[:, 0] > x0) & (fc[:, 0] < x1) & (fc[:, 1] > y0) & (fc[:, 1] < y1)


def simm(p):
    """плоскость, которая должна быть симметричной (нормаль почти без x): убрать x, иначе она и её отражение дают две почти одинаковые грани"""
    n, d = p; c0 = n * d; n2 = np.array([0.0, n[1], n[2]]); n2 /= np.linalg.norm(n2); return n2, float(n2 @ c0)


# ---- плоскости: номера — из granyonye_1_ploskosti.py (см. img/gr_ploskosti_*.png); именованные — заданы или подогнаны здесь
PLOSK = {i: (PN[i], float(PD[i])) for i in range(len(PD))}
for _k in list(PLOSK):
    if abs(PLOSK[_k][0][0]) < 0.03: PLOSK[_k] = simm(PLOSK[_k])
PLOSK["plato"] = (np.array([0.0, 0.0, 1.0]), 23.85)                                                     # плато (вставка и крылья у грифа)
_s = np.array([0.0, 0.0383, 1.0]); _s /= np.linalg.norm(_s); PLOSK["skat"] = (_s, float(_s @ [0.0, 748.0, 23.85]))   # скат с плато на язык: начинается на y = 748, к y = 795 опускается на 1,8 мм (как на лепной деке)
PLOSK["yazyk"] = simm(podgon(v_plane(-38, 0.5, 800, 868) & (fn[:, 2] > 0.9)))                           # язык вставки у хвоста
PLOSK["krylo_a"] = podgon(v_plane(-112, -60, 752, 800) & (fn[:, 2] > 0.9))                              # главная грань нижнего крыла: передняя часть (подъём к гребню)
PLOSK["krylo_b"] = podgon(v_plane(-112, -62, 806, 858) & (fn[:, 2] > 0.9))                              # задняя часть (спуск к хвосту)
PLOSK["ogr_p"] = (np.array([0.0, 1.0, 0.0]), 795.0); PLOSK["ogr_z"] = (np.array([0.0, -1.0, 0.0]), -600.0)   # границы частей (внутри тела, наружу не выходят)
PERED = ["plato", 27, 41, 18, 40, 36, 4, 38, 16, 30, 26, 12, 0, "ogr_p"]                                # передняя часть: всё, что ограничивает её снаружи (40 — грань-переход у талии)
ZAD = ["krylo_a", "krylo_b", 22, 31, 43, 44, 8, 35, 17, 10, 15, 14, 28, 42, 9, 0, "ogr_z"]              # задняя часть
# Не взяты: 39 (короткая стенка в самой талии — обвод там вогнут, плоскость режет обе части; талия получается острым внутренним углом стенок 16 и 8),
# скос низа средней стенки хвоста (режет низ под «фонарями»), мелкие полоски на скруглённых рёбрах и на выпуклом нижнем крыле (5, 6, 19, 20, 21, 24, 25 — вместо них krylo_a и krylo_b).
# Выемки — выпуклые клинья «снаружи от каждой из плоскостей» (имя, отражённая ли):
VYEMKI = []
for _a, _b in itertools.product((37, 32), repeat=2):                                                    # язык вставки: выше ската и языка (или выше плато) и выше «клыка» с каждой стороны; клык — две грани (37 и 32)
    VYEMKI.append([("skat", False), ("yazyk", False), (_a, False), (_b, True)]); VYEMKI.append([("plato", False), (_a, False), (_b, True)])
VYEMKI += [[(23, False), (33, False)], [(23, True), (33, True)]]                                        # выемка под пяткой грифа: её свод (23) и задний скат (33), с каждой стороны своя
VYEMKI.append([(11, False), (34, False), (34, True)])                                                   # тоннель на дне у хвоста: ниже его свода (11) и между его скосами (34)
ISPOLZ = sorted(set(str(k) for k in PERED + ZAD) | set(str(k) for v in VYEMKI for k, _ in v))           # имена плоскостей, которые участвуют в формуле


def zerk(p): return (p[0] * ZER, p[1])


def _sd(sdvig, k): return float(sdvig(k)) if callable(sdvig) else float(sdvig.get(str(k), 0.0)) if isinstance(sdvig, dict) else float(sdvig)


def chast(spisok, sdvig=0.0):
    """плоскости выпуклой части: половина + отражения; каждая сдвинута внутрь тела на sdvig(имя)"""
    out = []
    for k in spisok:
        n, d = PLOSK[k]; s = 0.0 if str(k).startswith("ogr") else _sd(sdvig, k); out.append((n, d - s))
        if abs(n[0]) > 1e-9: out.append((n * ZER, d - s))
    return out


def klin(v, sdvig=0.0): return [((PLOSK[k][0] * ZER if z else PLOSK[k][0]), PLOSK[k][1] - _sd(sdvig, k)) for k, z in v]


def telo_f(P, sdvig=0.0):
    """неявная функция гранёного тела: плюс — внутри, ноль — на поверхности"""
    g = np.maximum(np.min([d - P @ n for n, d in chast(PERED, sdvig)], axis=0), np.min([d - P @ n for n, d in chast(ZAD, sdvig)], axis=0))
    for v in VYEMKI: g = np.minimum(g, -np.min([P @ n - d for n, d in klin(v, sdvig)], axis=0))
    return g


KUB = m3.Manifold.cube([440.0, 520.0, 160.0]).translate([-220.0, 420.0, -90.0])


def vypukloe(ps, vnutr=True):
    """выпуклое тело: куб, обрезанный плоскостями (vnutr — оставить сторону «внутри», иначе «снаружи» — для выемок)"""
    t = KUB
    for n, d in ps: t = t.trim_by_plane(tuple(float(x) for x in (-n if vnutr else n)), float(-d if vnutr else d))
    return t


def telo_m(sdvig=0.0):
    """тело; sdvig — на сколько каждая грань сдвинута внутрь: число (все грани), словарь «имя → мм» или функция от имени"""
    t = vypukloe(chast(PERED, sdvig)) + vypukloe(chast(ZAD, sdvig))
    for v in VYEMKI: t = t - vypukloe(klin(v, sdvig), vnutr=False)
    return t


def v_trimesh(t):
    me = t.to_mesh64() if hasattr(t, "to_mesh64") else t.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)


def ch_grani(tm, dop=0.02, sdvigi=(0.0,)):
    """какой плоскости формулы принадлежит каждый треугольник сетки: имена (со штрихом — отражённая), '?' — никакой.
    sdvigi — на какие расстояния плоскости могли быть сдвинуты внутрь (у накладок внутренние грани лежат на сдвинутых плоскостях)"""
    imena, vse = [], []
    for k in ISPOLZ:
        kk = int(k) if k.isdigit() else k; pq = PLOSK[kk]
        for s in sdvigi:
            vse.append((pq[0], pq[1] - s)); imena.append(k)
            if abs(pq[0][0]) > 1e-9: vse.append((pq[0] * ZER, pq[1] - s)); imena.append(k + "'")
    VN = np.array([q[0] for q in vse]); VD = np.array([q[1] for q in vse]); ok = (np.abs(tm.face_normals @ VN.T) > 0.99995) & (np.abs(tm.triangles_center @ VN.T - VD) < dop)
    return np.array([imena[int(np.argmax(r))] if r.any() else "?" for r in ok])


if __name__ == "__main__":
    import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    t00 = time.time()
    # ---- сверка: точки поверхности лепной деки (половина, без тоннеля под гриф) подставить в формулу
    tn = (np.abs(fc[:, 0]) < 26.75) & (fc[:, 2] > -4.2) & (fc[:, 2] < 13.2) & (fc[:, 1] < 808.5) & (fc[:, 1] > 470.5); pol = (fc[:, 0] < 0.5) & ~tn; g = telo_f(fc[pol]); w = fa[pol]
    o = np.argsort(np.abs(g)); cw = np.cumsum(w[o]) / w.sum(); pr = lambda q: float(np.abs(g)[o][np.searchsorted(cw, q)])
    print("гранёное тело против лепной деки: в среднем %.2f мм; 90 %% поверхности ближе %.2f мм, 99 %% — ближе %.2f мм; тело выступает за деку до %.1f мм, врезается в неё до %.1f мм" % (float((np.abs(g) * w).sum() / w.sum()), pr(0.90), pr(0.99), g.max(), -g.min()))
    T0 = telo_m(); tm = v_trimesh(T0); os.makedirs(os.path.join(H, "stl_granyonye"), exist_ok=True); tm.export(os.path.join(H, "stl_granyonye", "telo.stl")); gran = ch_grani(tm)
    print("гранёное тело: объём %.0f см³ (лепная дека с тоннелем под гриф %.0f см³), плоских граней %d, замкнуто %s; треугольников без своей плоскости %d" % (T0.volume() / 1000, abs(deka.volume) / 1000 + 53.2 * 338.0 * 17.2 / 1000, len(set(gran)), tm.is_watertight, int((gran == "?").sum())))
    np.savez_compressed(os.path.join(H, "granyonye_telo.npz"), v=tm.vertices, f=tm.faces, gran=gran)
    # ---- картинка сверки: где тело выступает (красное) и где врезается (синее)
    T3 = deka.triangles[pol]; N3 = fn[pol]; fig, ax = plt.subplots(1, 3, figsize=(34, 16))
    for a, mk, oo, ttl, ix in ((ax[0], N3[:, 2] > 0.25, (0, 1), "верх: отклонение гранёного тела от лепной деки, мм (красное — выступает, синее — врезается)", False), (ax[1], N3[:, 2] < -0.25, (0, 1), "низ (зеркально)", True), (ax[2], (np.abs(N3[:, 2]) <= 0.6) & (N3[:, 0] < -0.2), (1, 2), "бок", False)):
        pc = PolyCollection(T3[mk][:, :, list(oo)], array=g[mk], cmap="bwr", edgecolors="none"); pc.set_clim(-3, 3); a.add_collection(pc); a.autoscale(); a.set_aspect("equal"); a.set_title(ttl); plt.colorbar(pc, ax=a, shrink=0.5)
        if oo == (0, 1): a.invert_yaxis()
        if ix: a.invert_xaxis()
    plt.tight_layout(); plt.savefig(os.path.join(IMG, "gr_telo_sverka.png"), dpi=55); plt.close()
    # ---- грани тела в плане с именами плоскостей и линиями накладок владельца (по ним выбираются швы)
    SRC = json.load(open(os.path.join(H, "nakladki_vladelca.json"), encoding="utf-8")); fig, ax = plt.subplots(1, 2, figsize=(30, 20)); cm2 = plt.get_cmap("tab20"); un = sorted(set(gran))
    for a, mk, ttl, ix in ((ax[0], tm.face_normals[:, 2] > 0.2, "верх гранёного тела: имена плоскостей (тонкие цветные линии — накладки владельца)", False), (ax[1], tm.face_normals[:, 2] < -0.2, "низ (зеркально)", True)):
        a.add_collection(PolyCollection(tm.triangles[mk][:, :, :2], facecolors=[cm2(un.index(q) % 20) for q in gran[mk]], edgecolors="none", alpha=0.75))
        for q in un:
            m2 = mk & (gran == q)
            if m2.any(): c = (tm.triangles_center[m2] * tm.area_faces[m2][:, None]).sum(0) / tm.area_faces[m2].sum(); a.text(c[0], c[1], q, fontsize=9, ha="center", va="center")
        fa2 = tm.face_adjacency; ed = tm.face_adjacency_edges[(gran[fa2[:, 0]] != gran[fa2[:, 1]]) & (mk[fa2[:, 0]] | mk[fa2[:, 1]])]
        for e in ed: a.plot(tm.vertices[e, 0], tm.vertices[e, 1], "-", color="k", lw=1.0)
        if not ix:
            for nm, col in (("Верхняя накладка", "tab:red"), ("нижняя накладка", "tab:green"), ("Боковая накладка", "tab:blue")):
                Vv = np.array(SRC[nm]["v"])
                for f in SRC[nm]["f"]: pp = Vv[f + [f[0]]]; a.plot(pp[:, 0], pp[:, 1], "-", color=col, lw=0.7, alpha=0.8)
        a.set_xlim(-155, 155); a.set_ylim(890, 462); a.set_aspect("equal"); a.set_title(ttl); a.grid(alpha=0.3)
        if ix: a.invert_xaxis()
    plt.tight_layout(); plt.savefig(os.path.join(IMG, "gr_telo_grani.png"), dpi=55); plt.close()
    # ---- вид тела: плоская заливка, рёбра граней
    import pyvista as pv

    def kadr(name, pos, foc, up, massh, size=(1900, 1250)):
        p = pv.Plotter(off_screen=True, window_size=size); p.set_background("white"); pd = pv.wrap(tm)
        p.add_mesh(pd, color=(0.62, 0.64, 0.68), smooth_shading=False, specular=0.3, ambient=0.25, diffuse=0.8); ed = pd.extract_feature_edges(feature_angle=1.0, boundary_edges=False, non_manifold_edges=False, manifold_edges=False); p.add_mesh(ed, color="black", line_width=2)
        p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); p.show(screenshot=os.path.join(IMG, name)); p.close()

    kadr("gr_telo_hvost34.png", (-650, 1650, 420), (0, 680, -8), (0, 0, 1), 215.0); kadr("gr_telo_pered34.png", (-620, -330, 430), (0, 690, -8), (0, 0, 1), 215.0)
    kadr("gr_telo_sverhu.png", (0, 675, 1500), (0, 675, 0), (0, -1, 0), 225.0, size=(1300, 1800)); kadr("gr_telo_snizu34.png", (-650, 1450, -560), (0, 680, -5), (0, 0, -1), 230.0)
    print("готово, %.0f с" % (time.time() - t00))
