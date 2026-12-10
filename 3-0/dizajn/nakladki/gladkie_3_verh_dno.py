# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 3 (10.12.2026): верх и дно деки гладкими поверхностями и контуры всех накладок в плане.
# Верх и дно — «карты высот»: высота лепной деки на сетке 1 мм, сглаженная (канавка по краю вставки убрана, мелкая рябь тоже),
# за краем данных поверхность плавно продолжена — из таких «плит» FreeCAD потом вырезает накладки по контурам.
# Контуры: шов с поясом — линия губы пояса (gladkie_poyas.npz); вставка, диагональный шов верхней и нижней накладок —
# по вершинам накладок владельца, углы скруглены. Между соседними накладками зазор ZAZOR.
# Вход: deka_polnaya.npz, gladkie_poyas.npz, nakladki_vladelca.json. Выход: gladkie_dannye.npz (всё для FreeCAD), img/gl_kontury.png.
# Запуск: python gladkie_3_verh_dno.py
import os, json, time, numpy as np, trimesh
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.ndimage import grey_closing, grey_opening, distance_transform_edt
from scipy.interpolate import LinearNDInterpolator, CubicSpline, RegularGridInterpolator
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from matplotlib.path import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from gladkie_splajn import splajn, proverka

H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); t00 = time.time()
T = 3.0; ZAZOR = 0.5
LAM_V, LAM_N = 6.0, 10.0          # сглаживание верха и дна (сетка 1 мм): мельче ~10 и ~11 мм всё сглаживается
SHAG_PL = 2.0                     # шаг точек плит для FreeCAD
dd_ = np.load(os.path.join(H, "deka_polnaya.npz")); mesh = trimesh.Trimesh(dd_["v"], dd_["f"], process=False)
PO = np.load(os.path.join(H, "gladkie_poyas.npz")); G, Gi = PO["G"], PO["Gi"]; K_PERED, K_UGOL, K_OS = int(PO["K_PERED"]), int(PO["K_UGOL"]), int(PO["K_OS"]); GUBA = PO["guba"]
ST_P, ST_e, ST_D = PO["ST_P"], PO["ST_e"], PO["ST_D"]; iE, i1 = int(PO["iE"]), int(PO["i1"])
SRC = json.load(open(os.path.join(H, "nakladki_vladelca.json"), encoding="utf-8"))
ZX = np.array([-1.0, 1.0])


def gusto(p, h=0.5):
    """плавная кривая через точки (кубический сплайн по длине хорды), точки через h"""
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / h))); return CubicSpline(s, p)(np.linspace(0, s[-1], n + 1))


def skruglit(p, R, h=0.5):
    """ломаная со скруглёнными углами (радиус R в каждой внутренней вершине), точки через h"""
    p = np.asarray(p, float); R = np.broadcast_to(R, (len(p) - 2,)); out = [p[0]]
    for i in range(1, len(p) - 1):
        u = p[i] - p[i - 1]; v = p[i + 1] - p[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; th = np.arccos(np.clip(u @ v, -1, 1))
        if th < 1e-3: out.append(p[i]); continue
        t = min(R[i - 1] * np.tan(th / 2), 0.45 * lu, 0.45 * lv); r = t / np.tan(th / 2); a, b = p[i] - u * t, p[i] + v * t; zn = np.sign(u[0] * v[1] - u[1] * v[0]); c = a + r * zn * np.array([-u[1], u[0]])
        f0 = np.arctan2(*(a - c)[::-1]); n = max(2, int(np.ceil(r * th / h))); ff = f0 + zn * th * np.arange(n + 1) / n; out += list(c + r * np.column_stack([np.cos(ff), np.sin(ff)]))
    out.append(p[-1]); q = np.array(out); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(round(s[-1] / h)); l = np.linspace(0, s[-1], n + 1)
    return np.column_stack([np.interp(l, s, q[:, 0]), np.interp(l, s, q[:, 1])])


def svarit(V, F, dop=0.6):
    V = np.asarray(V, float); kuda = np.arange(len(V)); nov = []
    for i in range(len(V)):
        for j, k in enumerate(nov):
            if np.linalg.norm(V[i] - V[k]) < dop: kuda[i] = j; break
        else: kuda[i] = len(nov); nov.append(i)
    return V[nov], [[int(kuda[i]) for i in f] for f in F]


VL = {k: svarit(v["v"], v["f"])[0] for k, v in SRC.items()}; vr, nz = VL["Верхняя накладка"], VL["нижняя накладка"]
# ===================================================================  1. линии швов в плане
guba = gusto(GUBA[:K_OS + 1, :2]); guba[-1, 0] = 0.0                                           # линия губы пояса на верху, сторона кнопок: от запасной станции у грифа до оси у хвоста
k1 = int(np.argmin(np.linalg.norm(guba - GUBA[K_PERED, :2], axis=1)))                           # где на ней первая рабочая станция
dno_l = ST_P + ST_e * ST_D[:, None]; dno = gusto(dno_l[:K_OS + 1]); dno[-1, 0] = 0.0; kd1 = int(np.argmin(np.linalg.norm(dno - dno_l[K_PERED], axis=1)))
Pe, ee = ST_P[K_PERED], ST_e[K_PERED]; ne = np.array([-ee[1], ee[0]])                                # плоскость переднего торца боковой накладки (первая станция): точка, направление вдоль, нормаль (от тоннеля грифа)
if ne[0] > 0: ne = -ne
dE = float((G[K_PERED, iE, :2] - Pe) @ ee); d1_ = float((G[K_PERED, i1, :2] - Pe) @ ee); cP = 1.0 / abs(float(np.cos(np.arctan2(ee[1], ee[0]) - np.pi / 4)))
Y_PER = 474.5                                                                                        # передний край вставки и дна: сразу за скруглением переднего торца деки
A_v = Pe + ee * (dE + 5.5); B_v = np.array([-24.0, Y_PER]); A_n = Pe + ee * (d1_ + 6.5); B_n = np.array([-24.0, Y_PER])
# верх: область, которую закрывают верхние накладки и вставка (до линии губы пояса); у грифа — вдоль торцов боковых накладок и по прямой
kontur_v = np.vstack([guba[k1:], (guba[k1:] * ZX)[-2::-1], A_v * ZX, B_v * ZX, B_v, A_v]); R_VERH = Polygon(kontur_v)
kontur_n = np.vstack([dno[kd1:], (dno[kd1:] * ZX)[-2::-1], A_n * ZX, B_n * ZX, B_n, A_n]); R_DNO = Polygon(kontur_n)
# резаки пояса: всё, что внутри линии губы (на верху) и внутри дальней линии (на дне); спереди продлены за торец
ext = lambda q: q[0] + (q[0] - q[6]) / np.linalg.norm(q[0] - q[6]) * 10.0; gk, dk = guba[k1:], dno[kd1:]
rez_v = np.vstack([ext(gk), gk, (gk * ZX)[-2::-1], ext(gk) * ZX]); rez_n = np.vstack([ext(dk), dk, (dk * ZX)[-2::-1], ext(dk) * ZX])
# шов вставки (сторона кнопок) — по вершинам накладок владельца, углы скруглены
I_v = np.array([vr[5][:2], vr[7][:2], vr[11][:2], vr[15][:2], vr[19][:2], nz[28][:2], nz[32][:2], nz[36][:2]])
I_v = np.vstack([I_v[0] + (I_v[0] - I_v[1]) / np.linalg.norm(I_v[0] - I_v[1]) * 25.0, I_v, I_v[-1] + (I_v[-1] - I_v[-2]) / np.linalg.norm(I_v[-1] - I_v[-2]) * 20.0])
shov_vst = skruglit(I_v, [200, 18, 18, 60, 60, 40, 40, 200])
# диагональный шов между верхней и нижней накладками — плавная дуга через его вершины
D0, D2 = vr[22][:2], vr[19][:2]; u0 = np.array([np.sin(np.radians(12.0)), np.cos(np.radians(12.0))]); u2 = np.array([np.sin(np.radians(31.0)), np.cos(np.radians(31.0))])
ab = np.linalg.solve(np.column_stack([u0, u2]), D2 - D0); Cc = D0 + u0 * ab[0]; tt = np.linspace(0, 1, 200)[:, None]; diag = (1 - tt) ** 2 * D0 + 2 * tt * (1 - tt) * Cc + tt ** 2 * D2
diag = np.vstack([D0 - u0 * 25.0, diag, D2 + u2 * 20.0]); otkl = [float(Polygon(np.vstack([diag, [[0, 900], [0, 400]]])).exterior.distance(Point(*p[:2]))) for p in (vr[24], vr[12], vr[16])]
print("диагональный шов: дуга проходит от вершин владельца на %.1f, %.1f и %.1f мм" % tuple(otkl))
VST0 = Polygon(np.vstack([shov_vst, (shov_vst * ZX)[::-1]])); PERED = Polygon(np.vstack([[[-300, 380], [100, 380], [100, diag[-1][1]]], diag[::-1], [[-300, diag[0][1]]]]))
mi = dict(join_style="mitre", mitre_limit=4.0); R_in = R_VERH.buffer(-ZAZOR, **mi)
bolsh = lambda g: max(g.geoms, key=lambda q: q.area) if isinstance(g, MultiPolygon) else g
VSTAVKA = bolsh(R_in.intersection(VST0.buffer(-ZAZOR / 2, **mi))); KR = R_in.difference(VST0.buffer(ZAZOR / 2, **mi)); KRYLO = [q for q in KR.geoms if q.centroid.x < 0][0]
VERHN = bolsh(KRYLO.intersection(PERED.buffer(-ZAZOR / 2, **mi))); NIZHN = bolsh(KRYLO.difference(PERED.buffer(ZAZOR / 2, **mi))); DNO = bolsh(R_DNO.buffer(-ZAZOR, **mi))
OBL = {"vstavka": VSTAVKA, "verhnyaya": VERHN, "nizhnyaya": NIZHN, "dno": DNO}
for k, q in OBL.items(): print("  область «%s»: площадь %.0f мм², габариты x %.1f…%.1f, y %.1f…%.1f" % ((k, q.area) + (q.bounds[0], q.bounds[2], q.bounds[1], q.bounds[3])))


def kuski(poly, ugol=9.0):
    """контур области → куски между изломами (каждый кусок — плавная кривая для сплайна)"""
    p = np.array(poly.exterior.coords)[:-1]; d = np.linalg.norm(np.roll(p, -1, axis=0) - p, axis=1); p = p[d > 1e-6]; n = len(p)
    a = p - np.roll(p, 1, axis=0); b = np.roll(p, -1, axis=0) - p; an = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))); ug = np.nonzero(an > ugol)[0]
    if len(ug) < 2: return [np.vstack([p, p[:1]])]
    out = []
    for i, j in zip(ug, np.r_[ug[1:], ug[0] + n]): out.append(p[np.arange(i, j + 1) % n])
    return out


# ===================================================================  2. карты высот верха и дна
vn = mesh.vertex_normals; V = mesh.vertices; XS = np.arange(-152.0, 152.01, 1.0); YS = np.arange(462.0, 888.01, 1.0); XX, YY = np.meshgrid(XS, YS, indexing="ij"); pts = np.column_stack([XX.ravel(), YY.ravel()])


def karta(maska, oblast_dannyh, lam, zakr):
    """высота деки на сетке: данные только внутри oblast_dannyh, дальше — плавное продолжение; сглаживание по вторым разностям"""
    Z = LinearNDInterpolator(V[maska][:, :2], V[maska][:, 2])(pts).reshape(XX.shape); vnut = Path(np.array(oblast_dannyh.exterior.coords)).contains_points(pts).reshape(XX.shape) & np.isfinite(Z)
    idx = distance_transform_edt(~vnut, return_distances=False, return_indices=True); Zf = Z[tuple(idx)]                     # пустые места временно заполнить ближайшим значением
    Zm = zakr(Zf); izm = float(np.abs(Zm - Zf)[vnut].max()); nx, ny = Z.shape; n = nx * ny
    d2 = lambda m: sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(m - 2, m)); Dx = sparse.kron(d2(nx), sparse.identity(ny)); Dy = sparse.kron(sparse.identity(nx), d2(ny))
    d1 = lambda m: sparse.diags([-1.0, 1.0], [0, 1], shape=(m - 1, m)); Dxy = sparse.kron(d1(nx), d1(ny)); w = vnut.ravel().astype(float)
    A = sparse.diags(w) + lam * (Dx.T @ Dx + Dy.T @ Dy + 2.0 * (Dxy.T @ Dxy)) + 1e-9 * sparse.identity(n); Zs = splu(A.tocsc()).solve(w * Zm.ravel()).reshape(nx, ny)
    return Zs, vnut, float(np.abs(Zs - Z)[vnut].mean()), float(np.percentile(np.abs(Zs - Z)[vnut], 99)), izm


t0 = time.time()
Zv, mv, ov, ov99, kan = karta((V[:, 2] > 2.0) & (vn[:, 2] > 0.15), R_VERH.buffer(3.5), LAM_V, lambda z: grey_closing(z, footprint=np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2))
print("верх: сглаженная поверхность от лепной деки в среднем %.2f мм, 99%% точек ближе %.2f мм; канавки глубиной до %.1f мм убраны (%.0f с)" % (ov, ov99, kan, time.time() - t0)); t0 = time.time()
Zn, mn, on, on99, _ = karta((V[:, 2] < -20.0) & (vn[:, 2] < -0.15), R_DNO.buffer(3.0), LAM_N, lambda z: z)
print("дно: сглаженная поверхность от лепной деки в среднем %.2f мм, 99%% точек ближе %.2f мм (%.0f с)" % (on, on99, time.time() - t0))
fv = RegularGridInterpolator((XS, YS), Zv, method="cubic"); fn = RegularGridInterpolator((XS, YS), Zn, method="cubic")
# стык с поясом: высота пояса на линии шва против высоты плиты там же
pd = G[K_PERED:K_OS + 1]; dq = np.einsum("krj,kj->kr", pd[:, :, :2] - ST_P[K_PERED:K_OS + 1, None, :], ST_e[K_PERED:K_OS + 1])
zd = np.array([np.interp(ST_D[K_PERED + k], dq[k, i1:], pd[k, i1:, 2]) for k in range(len(pd))])
rv = fv(GUBA[K_PERED:K_OS + 1, :2]) - GUBA[K_PERED:K_OS + 1, 2]; rn = fn(dno_l[K_PERED:K_OS + 1]) - zd; kv, kn = int(np.argmax(np.abs(rv))), int(np.argmax(np.abs(rn)))
print("стык с поясом по высоте (плита минус пояс): на верху в среднем %.2f мм, 95%% длины шва ближе %.2f, самое большое %+.2f мм у точки (%.0f, %.0f); на дне %.2f / %.2f / %+.2f мм у точки (%.0f, %.0f)" % (
    np.abs(rv).mean(), np.percentile(np.abs(rv), 95), rv[kv], GUBA[K_PERED + kv, 0], GUBA[K_PERED + kv, 1], np.abs(rn).mean(), np.percentile(np.abs(rn), 95), rn[kn], dno_l[K_PERED + kn][0], dno_l[K_PERED + kn][1]))
np.save(os.path.join(H, "_styk.npy"), np.column_stack([GUBA[K_PERED:K_OS + 1, :2], rv, dno_l[K_PERED:K_OS + 1], rn]))


def plita(obl, f, verh):
    """сетка точек плиты под область: наружная поверхность и внутренняя (на T внутрь по нормали)"""
    x0, y0, x1, y1 = obl.bounds; xs = np.arange(np.floor(x0) - 6.0, np.ceil(x1) + 6.01, SHAG_PL); ys = np.arange(np.floor(y0) - 6.0, np.ceil(y1) + 6.01, SHAG_PL)
    xs = xs[(xs >= XS[2]) & (xs <= XS[-3])]; ys = ys[(ys >= YS[2]) & (ys <= YS[-3])]; X, Y = np.meshgrid(xs, ys, indexing="ij"); q = np.column_stack([X.ravel(), Y.ravel()]); h = 0.5
    Z = f(q); zx = (f(q + [h, 0]) - f(q - [h, 0])) / (2 * h); zy = (f(q + [0, h]) - f(q - [0, h])) / (2 * h); n = np.column_stack([-zx, -zy, np.ones(len(q))]); n /= np.linalg.norm(n, axis=1)[:, None]
    if not verh: n = -n
    Po = np.column_stack([q, Z]); return Po.reshape(X.shape + (3,)), (Po - T * n).reshape(X.shape + (3,))


out = dict(T=T, ZAZOR=ZAZOR, K_PERED=K_PERED, K_UGOL=K_UGOL, K_OS=K_OS); huzhe = [0.0, 0.0, 1.0]


def upak(name, Go, Gv):
    """сетки наружной и внутренней поверхностей → полюса и общие узлы двух сплайновых поверхностей (их и строит FreeCAD)"""
    So = splajn(Go); Sv = splajn(Gv, So["xu"], So["xv"])
    for Gr, S in ((Go, So), (Gv, Sv)): e0, e1, lr = proverka(Gr, S); huzhe[0] = max(huzhe[0], e0); huzhe[1] = max(huzhe[1], e1); huzhe[2] = max(huzhe[2], lr)
    out[name + "_Po"], out[name + "_Pi"] = So["P"], Sv["P"]
    for k in ("uk", "um", "vk", "vm"): out["%s_%s" % (name, k)] = So[k]


for k, (obl, f, verh) in {"vstavka": (VSTAVKA, fv, True), "verhnyaya": (VERHN, fv, True), "nizhnyaya": (NIZHN, fv, True), "dno": (DNO, fn, False)}.items():
    Po, Pi = plita(obl, f, verh); upak("plita_%s" % k, Po, Pi); ks = kuski(obl); out["kontur_%s_n" % k] = len(ks)
    for i, c in enumerate(ks): out["kontur_%s_%d" % (k, i)] = c
    print("  плита «%s»: сетка %d × %d, кусков контура %d (точек %s)" % (k, Po.shape[0], Po.shape[1], len(ks), ", ".join(str(len(c)) for c in ks)))
# пояс: сырые сетки боковой накладки (сторона кнопок) и задней крышки, резаки
NS = G.shape[0]; upak("bok", G[:K_UGOL + 4], Gi[:K_UGOL + 4]); upak("zad", G[K_UGOL - 3:NS - (K_UGOL - 3)], Gi[K_UGOL - 3:NS - (K_UGOL - 3)])
print("сплайновые поверхности: через точки сетки проходят с ошибкой до %.0e мм; в серединах ячеек от среднего четырёх углов до %.2f мм; кривые длиннее ломаных не больше чем в %.4f раза" % tuple(huzhe))
for k, q in (("rez_verh", rez_v), ("rez_dno", rez_n)):
    ks = kuski(Polygon(q)); out["kontur_%s_n" % k] = len(ks)
    for i, c in enumerate(ks): out["kontur_%s_%d" % (k, i)] = c
    print("  резак «%s»: кусков контура %d (точек %s)" % (k, len(ks), ", ".join(str(len(c)) for c in ks)))
out["torec_P"], out["torec_n"] = Pe, ne                                   # передний торец боковой: плоскость через torec_P, нормаль torec_n смотрит в сторону накладки
Pu, eu = ST_P[K_UGOL], ST_e[K_UGOL]; nu = np.array([-eu[1], eu[0]]); nu = nu if nu[1] > 0 else -nu; out["ugol_P"], out["ugol_n"] = Pu, nu  # шов боковой и задней крышки: нормаль смотрит к хвосту
np.savez_compressed(os.path.join(H, "gladkie_dannye.npz"), **out)
# ===================================================================  3. картинка: контуры в плане
fig, ax = plt.subplots(1, 3, figsize=(30, 14)); cv = {"vstavka": "0.35", "verhnyaya": "tab:orange", "nizhnyaya": "tab:green", "dno": "goldenrod"}
ob = PO["ob"]
for a, names, ttl in ((ax[0], ("vstavka", "verhnyaya", "nizhnyaya"), "верх: вставка, верхняя и нижняя накладки (сторона кнопок), линия губы пояса"), (ax[1], ("dno",), "дно и дальняя линия пояса"), (ax[2], ("vstavka", "verhnyaya", "nizhnyaya"), "хвост")):
    a.plot(ob[:, 0], ob[:, 1], "-", color="0.6", lw=0.8); a.plot(-ob[:, 0], ob[:, 1], "-", color="0.6", lw=0.8)
    for k in names:
        for c in kuski(OBL[k]): a.plot(c[:, 0], c[:, 1], "-", lw=1.4, color=cv[k]); a.plot(c[[0, -1], 0], c[[0, -1], 1], "o", ms=4, color=cv[k], mfc="none")
    for nm, col in (("Верхняя накладка", "tab:red"), ("нижняя накладка", "tab:olive"), ("Боковая накладка", "tab:cyan")): a.plot(VL[nm][:, 0], VL[nm][:, 1], ".", color=col, ms=4)
    a.set_aspect("equal"); a.grid(alpha=0.3); a.set_title(ttl)
ax[0].set_xlim(-155, 155); ax[0].set_ylim(890, 462); ax[1].set_xlim(-155, 155); ax[1].set_ylim(890, 462); ax[2].set_xlim(-150, -30); ax[2].set_ylim(885, 800)
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gl_kontury.png"), dpi=60); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(22, 15))
for a, Z, m, ttl in ((ax[0], Zv, mv, "верх: высота, мм"), (ax[1], Zn, mn, "дно: высота, мм")):
    zz = np.where(m, Z, np.nan); im = a.imshow(zz.T, extent=(XS[0], XS[-1], YS[-1], YS[0]), cmap="viridis"); a.contour(XS, YS, zz.T, levels=np.arange(-46, 30, 1.0), colors="k", linewidths=0.3); plt.colorbar(im, ax=a, shrink=0.6); a.set_title(ttl)
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gl_vysoty.png"), dpi=55); plt.close()
print("готово: gladkie_dannye.npz (%.1f МБ), всего %.0f с" % (os.path.getsize(os.path.join(H, "gladkie_dannye.npz")) / 1e6, time.time() - t00))
