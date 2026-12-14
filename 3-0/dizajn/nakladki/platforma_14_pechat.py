# -*- coding: utf-8 -*-
# ПЛАТФОРМА, шаг 14: можно ли печатать детали крепления (stl_platforma/kreplenie) на FDM без поддержек и как класть их на стол.
# Для каждой детали и каждого из 6 положений («вниз смотрит −x … +z детали») считается: высота печати, опора на стол,
# нависающие участки (мост / консоль / мелочь), итог «проходит / не проходит». Отдельно — толщина стенок лучом внутрь.
# Вход: stl_platforma/kreplenie/*.stl (bolt и vint — покупные, пропускаются). Выход: печать в консоль + img/pechat_<имя>.png.
# Запуск: .venv-b123d\Scripts\python.exe -X utf8 platforma_14_pechat.py
import os, numpy as np, trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch

H = os.path.dirname(os.path.abspath(__file__)); PAP = os.path.join(H, "stl_platforma", "kreplenie"); IMG = os.path.join(H, "img")
DETALI = ["klavisha", "telezhka", "planka", "derzhatel_kraj", "derzhatel_para", "bokovina_L", "bokovina_P", "vtulka"]
TOL_STOL = 0.02          # грань «на столе», мм
COS45 = 0.707            # нависание: n·вниз > 0.707
UGOL_PLOSK = 20.0        # соседние нависающие грани с разницей нормалей меньше — один участок
MEL_PL, MEL_VYL = 0.3, 0.6   # мелочь: площадь < 0.3 мм² или вылет консоли < 0.6 мм
MOST_MAX = 10.0
TONK = 1.0               # список мест тоньше 1.0 мм
POL = [("-x", np.array([-1., 0, 0])), ("+x", np.array([1., 0, 0])), ("-y", np.array([0, -1., 0])),
       ("+y", np.array([0, 1., 0])), ("-z", np.array([0, 0, -1.])), ("+z", np.array([0, 0, 1.]))]

def basis(u):
    a = np.array([1., 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1., 0])
    e1 = np.cross(u, a); e1 /= np.linalg.norm(e1); return e1, np.cross(u, e1)

def tochki_treug(tri, s):
    """Точки внутри треугольников с шагом ~s (барицентрическая сетка)."""
    out = []
    for t in tri:
        L = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[1]), np.linalg.norm(t[0] - t[2]))
        k = max(1, int(np.ceil(L / s)))
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); msk = i + j <= k
        a = i[msk] / k; b = j[msk] / k; out.append(t[0] + a[:, None] * (t[1] - t[0]) + b[:, None] * (t[2] - t[0]))
    return np.vstack(out)

def tochki_otrezki(seg, s):
    out = []
    for p, q in seg:
        k = max(1, int(np.ceil(np.linalg.norm(q - p) / s)))
        out.append(p + np.linspace(0, 1, k + 1)[:, None] * (q - p))
    return np.vstack(out) if out else np.zeros((0, 3))

def analiz_uchastka(m, fidx, oporn_rebra, e1, e2):
    """Вылет консоли / пролёт моста по точкам участка в проекции на стол."""
    A = m.area_faces[fidx].sum(); s = float(np.clip(np.sqrt(A / 3000.0), 0.04, 0.25))
    P3 = tochki_treug(m.triangles[fidx], s); P = np.c_[P3 @ e1, P3 @ e2]
    if not oporn_rebra:   # опоры нет вовсе — «остров», вылет = размах участка
        d = np.linalg.norm(P[:, None] - P[None, ::max(1, len(P) // 300)], axis=2).max() if len(P) > 1 else 0.0
        return dict(tip="консоль", vylet=d, most=0.0, tochka=P3[0], bez_opory=True)
    Q3 = tochki_otrezki(oporn_rebra, s / 2); Q = np.c_[Q3 @ e1, Q3 @ e2]
    d1, i1 = cKDTree(Q).query(P); most = np.zeros(len(P)); ok = np.zeros(len(P), bool)
    ch = max(1, int(2e7 // max(1, len(Q))))
    for a in range(0, len(P), ch):
        b = min(len(P), a + ch); V = Q[i1[a:b]] - P[a:b]; D = Q[None] - P[a:b, None]; nd = np.linalg.norm(D, axis=2)
        nv = np.linalg.norm(V, axis=1); cs = np.einsum("pqk,pk->pq", D, V) / (nd * nv[:, None] + 1e-12)
        nd2 = np.where(cs < -0.7, nd, np.inf); d2 = nd2.min(axis=1)
        mal = nv < 1e-3; ok[a:b] = np.isfinite(d2) | mal; most[a:b] = np.where(np.isfinite(d2), d1[a:b] + d2, 0.0)
    vyl = np.where(ok, 0.0, d1)
    k = int(np.argmax(vyl)) if vyl.max() > 0 else int(np.argmax(most))
    return dict(tip="консоль" if vyl.max() > 0 else "мост", vylet=float(vyl.max()), most=float(most.max()), tochka=P3[k], bez_opory=False)

def polozhenie(m, nav_name, d):
    u = -d; e1, e2 = basis(u); n = m.face_normals; ar = m.area_faces
    hv = m.vertices @ u; h0 = hv.min(); hf = hv[m.faces] - h0
    na_stole = (hf.max(axis=1) < TOL_STOL) & (n @ d > 0.99)
    nav = (n @ d > COS45) & ~na_stole
    # участки: соседние нависающие грани с близкими нормалями
    adj = m.face_adjacency; ae = m.face_adjacency_edges
    cosang = np.einsum("ij,ij->i", n[adj[:, 0]], n[adj[:, 1]])
    sv = nav[adj[:, 0]] & nav[adj[:, 1]] & (cosang > np.cos(np.radians(UGOL_PLOSK)))
    nF = len(m.faces); g = coo_matrix((np.ones(sv.sum()), (adj[sv, 0], adj[sv, 1])), shape=(nF, nF))
    _, lab = connected_components(g, directed=False)
    sosedi = {}
    for (f1, f2), e in zip(adj, ae):
        sosedi.setdefault(f1, []).append((f2, e)); sosedi.setdefault(f2, []).append((f1, e))
    uch = []
    for L in np.unique(lab[nav]):
        fidx = np.where((lab == L) & nav)[0]; fs = set(fidx.tolist()); opora = []
        for f in fidx:
            for f2, e in sosedi.get(f, []):
                if f2 in fs: continue
                he = hv[e].mean(); tret = [v for v in m.faces[f2] if v not in e]
                if nav[f2] or (n[f2] @ u) > 0.3: continue                      # сосед — тоже нависание или смотрит вверх
                if tret and hv[tret[0]] < he - 0.01: opora.append(m.vertices[e])  # стенка идёт от края вниз
        A = ar[fidx].sum(); r = analiz_uchastka(m, fidx, opora, e1, e2); r["pl"] = A; r["fidx"] = fidx
        bb = m.vertices[np.unique(m.faces[fidx])]; r["bb"] = (bb.min(0), bb.max(0))
        r["mel"] = A < MEL_PL or (r["tip"] == "консоль" and r["vylet"] < MEL_VYL)
        uch.append(r)
    kons = [r for r in uch if not r["mel"] and r["tip"] == "консоль"]; mosty = [r for r in uch if not r["mel"] and r["tip"] == "мост"]
    mostmax = max([r["most"] for r in mosty], default=0.0)
    res = dict(imya=nav_name, d=d, vys=hv.max() - h0, opora=ar[na_stole].sum(), uch=uch, kons=kons, mosty=mosty,
               kons_pl=sum(r["pl"] for r in kons), kons_vyl=max([r["vylet"] for r in kons], default=0.0), most=mostmax,
               mel_pl=sum(r["pl"] for r in uch if r["mel"]), na_stole=na_stole)
    res["ok"] = (not kons) and mostmax <= MOST_MAX and res["opora"] > 0
    return res

def tolshina(m):
    """Толщина стенки: луч внутрь от центров граней (сетка измельчена до рёбер ≤ 1 мм)."""
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=1.0)
    ms = trimesh.Trimesh(v, f, process=False); c = ms.triangles_center; nn = ms.face_normals
    org = c - nn * 1e-4; dr = -nn
    loc, ir, it = ms.ray.intersects_location(org, dr, multiple_hits=True)
    dist = np.linalg.norm(loc - org[ir], axis=1); keep = dist > 1e-3; ir, it, dist = ir[keep], it[keep], dist[keep]
    # первое попадание каждого луча; считаем стенкой только если вышли через «встречную» грань (нормали почти противоположны),
    # иначе луч вышел через соседнюю грань у острого ребра/скругления — это не толщина стенки, точку пропускаем
    o = np.lexsort((dist, ir)); ir, it, dist = ir[o], it[o], dist[o]; first = np.r_[True, ir[1:] != ir[:-1]]
    ir, it, dist = ir[first], it[first], dist[first]
    vstr = np.einsum("ij,ij->i", nn[ir], nn[it]) < -0.5
    t = np.full(len(c), np.inf); t[ir[vstr]] = dist[vstr]
    return ms, t

def gruppy_tonkih(ms, t):
    idx = np.where(t < TONK)[0]
    if not len(idx): return []
    c = ms.triangles_center[idx]; pr = np.array(list(cKDTree(c).query_pairs(1.0)))
    if len(pr): g = coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(idx), len(idx)))
    else: g = coo_matrix((len(idx), len(idx)))
    _, lab = connected_components(g, directed=False); out = []
    for L in np.unique(lab):
        k = idx[lab == L]; vv = ms.vertices[np.unique(ms.faces[k])]
        out.append(dict(lo=vv.min(0), hi=vv.max(0), t=float(t[k].min()), tmed=float(np.median(t[k])), pl=float(ms.area_faces[k].sum()), fidx=k))
    return sorted(out, key=lambda g: g["t"])

def otsenka_t(x): return "плохо" if x < 0.8 else ("тонко" if x < 1.2 else "норма")
def fv(a): return "(%.2f, %.2f, %.2f)" % tuple(a)
def fbb(lo, hi): return "x %.2f…%.2f, y %.2f…%.2f, z %.2f…%.2f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])

def kartinka(m, r, ms, gt, put, nm):
    R = trimesh.geometry.align_vectors(r["d"], [0, 0, -1])[:3, :3]
    def tr(X): Y = X @ R.T; return Y
    V = tr(m.vertices); z0 = V[:, 2].min(); V[:, 2] -= z0; sh = -V[:, :2].mean(0); V[:, :2] += sh
    def trX(X): Y = tr(X); Y[..., 2] -= z0; Y[..., :2] += sh; return Y
    kr = set(); zh = set()
    for u in r["uch"]:
        if u["mel"]: continue
        (kr if u["tip"] == "консоль" else zh).update(u["fidx"].tolist())
    fig = plt.figure(figsize=(14, 9), dpi=100)
    fig.suptitle("%s — печать: вниз смотрит %s детали; высота %.1f мм, опора %.1f мм², %s" %
                 (nm, r["imya"], r["vys"], r["opora"], "без поддержек ПРОХОДИТ" if r["ok"] else "НЕ проходит"), fontsize=13)
    lim = np.ptp(V, axis=0).max() * 0.5 + 0.3
    for k, (el, az, ttl) in enumerate([(25, -60, "вид сверху-сбоку"), (-25, -60, "вид снизу-сбоку (нависания смотрят вниз)")]):
        ax = fig.add_subplot(1, 2, k + 1, projection="3d"); ax.set_title(ttl)
        col = []
        for i in range(len(m.faces)):
            col.append("#d62728" if i in kr else ("#f2c200" if i in zh else ("#7f7f7f" if r["na_stole"][i] else "#cfcfcf")))
        ax.add_collection3d(Poly3DCollection(V[m.faces], facecolors=col, edgecolors="#555555", linewidths=0.15, alpha=0.85))
        for g in gt:
            ax.add_collection3d(Poly3DCollection(trX(ms.triangles[g["fidx"]]), facecolors="#1f5fd6", edgecolors="none", alpha=0.95))
        L = lim * 1.1; ax.add_collection3d(Poly3DCollection([[(-L, -L, 0), (L, -L, 0), (L, L, 0), (-L, L, 0)]], facecolors="#9ecae1", alpha=0.25))
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(0, 2 * lim); ax.view_init(el, az)
        ax.set_xlabel("мм"); ax.set_ylabel("мм"); ax.set_zlabel("высота, мм")
        try: ax.set_box_aspect((1, 1, 1))
        except Exception: pass
    fig.legend(handles=[Patch(color="#d62728", label="консоль (вылет > 0,6 мм)"), Patch(color="#f2c200", label="мост"),
                        Patch(color="#1f5fd6", label="стенка тоньше 1,0 мм"), Patch(color="#7f7f7f", label="опора на стол"),
                        Patch(color="#9ecae1", label="стол")], loc="lower center", ncol=5, fontsize=11)
    fig.savefig(put); plt.close(fig)

def zadumano():
    """Печать в ЗАДУМАННЫХ положениях. Доска и тележка кладутся на заднюю грань; в файле они стоят в покое, то есть задняя грань наклонена на A0 —
    «вниз» берётся по её нормали. Скосы 45° задуманы, поэтому нависанием считается грань круче 46° к вертикали (скалярное произведение > 0,72)."""
    import json, math, networkx as nx
    a = json.load(open(os.path.join(PAP, "param.json"), encoding="utf-8"))["A0"]; zad = (0.0, -math.cos(a), -math.sin(a))
    print("=== ЗАДУМАННЫЕ ПОЛОЖЕНИЯ (нависание — грань круче 46°, не на столе)")
    for imya, vniz, kak in (("telezhka", zad, "на задней грани"), ("klavisha", zad, "на задней грани"), ("planka", (0, 0, -1), "плашмя"), ("vtulka", (0, 1, 0), "буртиком на стол"),
                            ("bokovina_L", (-1, 0, 0), "плашмя"), ("derzhatel_kraj", (0, 0, -1), "стоя, как в блоке"), ("derzhatel_para", (0, 0, -1), "стоя, как в блоке")):
        t = trimesh.load(os.path.join(PAP, imya + ".stl")); t.merge_vertices(); d = np.array(vniz, float); d /= np.linalg.norm(d); h = t.vertices @ d; stol = h.max(); k = t.face_normals @ d
        na_stole = (np.abs((t.triangles_center @ d) - stol) < 0.03) & (k > 0.995); nav = (k > 0.72) & ~na_stole; idx = np.where(nav)[0]; uch = []
        g = nx.Graph(); g.add_nodes_from(idx.tolist()); g.add_edges_from(t.face_adjacency[np.isin(t.face_adjacency, idx).all(axis=1)].tolist()); u = np.cross(d, [1.0, 0, 0]); u = u / max(1e-9, np.linalg.norm(u)) if abs(d[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        for comp in nx.connected_components(g):
            c = list(comp); pts = t.triangles[c].reshape(-1, 3); ar = float(t.area_faces[c].sum())
            if ar >= 0.05: uch.append((ar, float(np.ptp(pts[:, 0])) if abs(d[0]) < 0.9 else float(np.ptp(pts[:, 2])), float(np.ptp(pts @ u)), float((stol - pts @ d).min())))
        bol = [x for x in uch if min(x[1], x[2]) > 1.5]                                                      # участок уже 1,5 мм перекрывается мостиком
        print("   %-15s %-18s высота %5.1f мм, на столе %6.1f мм2; потолков %d (%.1f мм2), из них шире 1,5 мм: %s → %s" % (imya, kak, np.ptp(h), float(t.area_faces[na_stole].sum()), len(uch), sum(x[0] for x in uch),
              "; ".join("%.1f × %.1f мм на высоте %.1f" % (x[1], x[2], x[3]) for x in sorted(bol, key=lambda q: -q[0])[:3]) or "нет", "БЕЗ ПОДДЕРЖЕК НЕ ВЫЙДЕТ" if bol else "печатается без поддержек"))

if __name__ == "__main__":
    import sys
    zadumano()
    if "быстро" in sys.argv: sys.exit(0)
    print("\n=== ПЕРЕБОР ШЕСТИ ПОЛОЖЕНИЙ ВДОЛЬ ОСЕЙ (правило строже: 45° и ровно по осям — доска и тележка на задней грани сюда не попадают)")
    os.makedirs(IMG, exist_ok=True); itog = []
    for nm in DETALI:
        m = trimesh.load(os.path.join(PAP, nm + ".stl"))
        print("\n=== %s  (граней %d, габарит %s мм)" % (nm, len(m.faces), " × ".join("%.2f" % x for x in m.extents)))
        print("  вниз   высота  опора мм²  консоли мм² / макс.вылет  макс.мост  мелочь мм²  итог")
        rs = []
        for pn, d in POL:
            r = polozhenie(m, pn, d); rs.append(r)
            print("  %-4s  %6.2f  %9.2f  %11.2f / %5.2f мм   %6.2f мм  %8.2f    %s" % (pn, r["vys"], r["opora"], r["kons_pl"], r["kons_vyl"], r["most"], r["mel_pl"],
                  "проходит" if r["ok"] else "не проходит"))
        prosh = [r for r in rs if r["ok"]]
        best = max(prosh, key=lambda r: (round(r["opora"], 1), -r["vys"])) if prosh else min(rs, key=lambda r: (r["kons_vyl"], r["kons_pl"], -r["opora"]))
        print("  ЛУЧШЕЕ: вниз %s (%s)" % (best["imya"], "проходит" if best["ok"] else "ни одно не проходит — наименьший вылет консоли"))
        for r in rs:
            for u in r["kons"]:
                if r is best or not prosh:
                    print("    [%s] консоль: площадь %.2f мм², вылет %.2f мм%s, худшая точка %s, участок %s" % (r["imya"], u["pl"], u["vylet"], " (без опоры!)" if u["bez_opory"] else "", fv(u["tochka"]), fbb(*u["bb"])))
            if r is best:
                for u in r["mosty"]:
                    print("    [%s] мост: пролёт %.2f мм, площадь %.2f мм², участок %s" % (r["imya"], u["most"], u["pl"], fbb(*u["bb"])))
        ms, t = tolshina(m); gt = gruppy_tonkih(ms, t); tmin = t[np.isfinite(t)].min()
        print("  ТОЛЩИНА: минимум %.2f мм (%s); мест тоньше %.1f мм: %d" % (tmin, otsenka_t(tmin), TONK, len(gt)))
        for g in gt:
            print("    %.2f мм (медиана %.2f, %s), площадь ~%.2f мм², %s" % (g["t"], g["tmed"], otsenka_t(g["t"]), g["pl"], fbb(g["lo"], g["hi"])))
        kartinka(m, best, ms, gt, os.path.join(IMG, "pechat_%s.png" % nm), nm)
        itog.append((nm, best, tmin, len(gt)))
    print("\nИТОГ (лучшее положение):")
    print("  деталь           вниз  высота  опора мм²  консоли/вылет    мост     толщина мин  итог")
    for nm, r, tmin, ng in itog:
        print("  %-16s %-4s %6.2f %9.2f  %6.2f / %4.2f  %6.2f    %5.2f (%d мест)  %s" % (nm, r["imya"], r["vys"], r["opora"], r["kons_pl"], r["kons_vyl"], r["most"], tmin, ng,
              "проходит" if r["ok"] else "НЕ проходит"))
