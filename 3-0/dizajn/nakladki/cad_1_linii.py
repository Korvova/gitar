# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 1 (10.12.2026): всё, что снимается с лепной деки, — линии и поверхности для твёрдого тела.
# Владелец выбрал вариант «плавно и остро»: поверхности и линии рёбер плавные, сами рёбра острые.
# Как устроена лепная дека (это видно на карте её рёбер, img/cad_karta_verh.png и cad_karta_niz.png) и как это повторено здесь:
#   стенка       — вертикальная, по плавному обводу (один сплайн);
#   плато        — плоскость z = 23,85 от грифа до линии y = 748; дальше язык вставки (плоскости из granyonye_2_telo.py);
#   крыло        — ОДНА плавная поверхность от стенки до плато. У грифа это узкая фаска 42°, у талии она круче и с полочкой,
#                  дальше разворачивается в пологое крыло и поднимается гребнем над «клыком». Подогнана к лепной деке без
#                  полосок у рёбер, поэтому рёбра выходят острыми сами: граница плато — линия, где крыло пересекает плато;
#   «клык»       — обрыв от гребня крыла к языку вставки: тоже плавная поверхность; начинается из острия у края плато;
#   фаска плеча  — лента от стенки до линии C. Линия C продолжает стенку талии почти по прямой к хвосту, а обвод уходит
#                  наружу: фаска вырастает из острия у талии, расширяется до 23 мм и сужается к углу хвоста. В сечении — прямая;
#   фаска хвоста — узкая (3–4 мм) лента вдоль хвоста, сверху и снизу;
#   низ          — плоское дно, задний скат и тоннель у хвоста (плоскости, подогнанные по лепной деке) и нижняя фаска —
#                  одна плавная поверхность вдоль боков; у пятки грифа она расширяется до 40 мм и идёт дугой через ось.
# Вход: deka_polnaya.npz, granyonye_ploskosti.npz. Выход: cad_dannye.npz (всё для FreeCAD), cad_linii.npz, cad_linii.txt, img/cad_*.png.
# Запуск: python cad_1_linii.py   (сечения деки вдоль обвода считаются ~1 мин и запоминаются в cad_kesh.pkl)
import os, time, pickle, numpy as np, trimesh, shapely
from shapely.geometry import Polygon, LineString
from scipy.ndimage import gaussian_filter, gaussian_filter1d, binary_erosion, distance_transform_edt, label
from scipy import sparse
from scipy.sparse.linalg import splu, spsolve
from scipy.interpolate import make_interp_spline, LinearNDInterpolator, RegularGridInterpolator
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import granyonye_2_telo as g2
from gladkie_splajn import splajn, znachenie
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); t00 = time.time(); mesh = g2.deka; ZER = np.array([-1.0, 1.0, 1.0]); OTCH = []
SHAG = 2.0        # шаг станций вдоль обвода, мм
LAM_O = 3.0       # сглаживание обвода (шаг 1 мм): мельче ~8 мм всё уходит
SIG_N = 18.0      # сглаживание направления станций вдоль обвода, мм
PLATO = 23.85     # высота плато
Y_PL = 748.0      # на языке вставки плато кончается на этой линии: дальше скат
HK = 0.4          # шаг карты высот лепной деки, мм
HG, L_SGL = 2.0, 1.5      # крыло: шаг сетки узлов и сглаживание (волны короче ~9 мм уходят)
HGK, L_SGK = 2.0, 3.0     # обрыв «клыка»
HGD, L_SGD = 3.0, 2.0     # нижняя фаска
DM0, DM1 = 0.35, 0.10   # у талии фаска плеча круче полочки крыла: у самого острия на DM0 (тангенс), дальше на DM1 — поэтому ребро C начинается остриём от стенки
S_L1 = 250.0      # до этой длины по обводу (мм) фаска плеча идёт по полочке самого крыла,
S_L2 = 266.0      # а отсюда — прямая по своим точкам лепной деки; между ними плавный переход
S_UG = 418.0      # начало угла хвоста: конец фаски плеча и боковой нижней фаски
S_HV = 448.0      # отсюда — фаски хвоста; вокруг угла (он кончается на 429 мм) фаска плеча плавно сужается и переходит в фаску хвоста
C_OPORA = ([690.0, 785.0, 845.0], [-114.0, -122.0, -119.0])     # где искать линию C (прочитано с карты рёбер): y и x
SHOV = ((-74.0, 755.17), (-50.0, 735.17))                        # шов у начала «клыка»: до него плато, за ним подъём гребня (на лепной деке он там же)
PL_KONTUR = [(-200, 400), (200, 400), (200, 700), (110, 700), (74, 755.17), (50, 735.17), (50, 748), (-50, 748), (-50, 735.17), (-74, 755.17), (-110, 700), (-200, 700)]   # где действует плоскость плато
BRAK = [Polygon([(-90, 753), (-70, 744), (-57, 739), (-52, 749), (-60, 758), (-86, 764)]), LineString([(-109, 807), (-73, 824)]).buffer(2.0)]   # брак лепки на верху: волнистый шов у начала «клыка» и царапина на крыле


def P_(*a):
    s = " ".join(str(x) for x in a); print(s); OTCH.append(s)


def luchi(seg, C, phis):
    """самое дальнее от точки C пересечение лучей (углы phis) с отрезками seg (n,2,2); нет пересечения — NaN"""
    a = seg[:, 0] - C; e = seg[:, 1] - seg[:, 0]; out = np.full((len(phis), 2), np.nan)
    for i0 in range(0, len(phis), 256):
        ph = phis[i0:i0 + 256]; u = np.column_stack([np.cos(ph), np.sin(ph)])
        den = u[:, 0, None] * e[None, :, 1] - u[:, 1, None] * e[None, :, 0]; num = a[None, :, 0] * u[:, 1, None] - a[None, :, 1] * u[:, 0, None]
        with np.errstate(divide="ignore", invalid="ignore"): t = num / den
        r = (a[None, :, 0] + t * e[None, :, 0]) * u[:, 0, None] + (a[None, :, 1] + t * e[None, :, 1]) * u[:, 1, None]
        ok = (t >= -1e-9) & (t <= 1 + 1e-9) & (r > 1e-6) & np.isfinite(t); r = np.where(ok, r, -1.0); j = r.argmax(1); rm = r[np.arange(len(ph)), j]; g = rm > 0
        o = out[i0:i0 + 256]; o[g] = C + rm[g, None] * u[g]
    return out


def po_dline(p, h):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / h))); l = np.linspace(0, s[-1], n + 1)
    return np.column_stack([np.interp(l, s, p[:, k]) for k in range(p.shape[1])]), l


def whit(Y, lam):
    Y = np.asarray(Y, float); n = Y.shape[0]; D = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n)); return splu((sparse.identity(n) + lam * (D.T @ D)).tocsc()).solve(Y.reshape(n, -1)).reshape(Y.shape)


def simm(v, lam):
    """сгладить величину вдоль половины обвода так, чтобы у оси (последняя точка) она была симметрична"""
    v = np.asarray(v, float); return whit(np.r_[v, v[-2::-1]], lam)[:len(v)]


kr = lambda u, v: u[0] * v[1] - u[1] * v[0]; ss_ = lambda t: t * t * (3 - 2 * t); zpl = lambda n, d, xy: (d - xy @ n[:2]) / n[2]
# ===================================================================  1. обвод в плане (сечение деки на высоте z = −5), сторона кнопок; станции
sg = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, -5.0])[:, :, :2]
ob = luchi(sg, np.array([0.0, 690.0]), np.radians(np.linspace(263.5, 90.0, 9000))); ob = ob[np.isfinite(ob[:, 0])]; ob[-1, 0] = 0.0
i0 = int(np.nonzero(ob[:, 1] > 470.6)[0][0]); ob = ob[i0:]; ob, _ = po_dline(ob, 1.0)                 # от угла у тоннеля грифа (стенка пятки) до оси у хвоста
obz = np.vstack([ob, (ob * [-1, 1])[-2::-1]]); obs = whit(obz, LAM_O)[:len(ob)]; obs[-1, 0] = 0.0
P_("обвод: половина %.0f мм; сглаживание сдвинуло его не больше чем на %.2f мм" % (np.linalg.norm(np.diff(obs, axis=0), axis=1).sum(), np.linalg.norm(obs - ob, axis=1).max()))
t0 = obs[4] - obs[0]; t0 /= np.linalg.norm(t0); nach = obs[0] - t0 * (obs[0][1] - 470.0) / t0[1]; obs = np.vstack([nach, obs]); obs, la = po_dline(obs, SHAG); obs[-1, 0] = 0.0; NS = len(obs)     # начало — ровно на переднем торце (y = 470)
tz = np.gradient(np.vstack([obs, (obs * [-1, 1])[-2::-1]]), axis=0); ug = np.unwrap(np.arctan2(tz[:, 1], tz[:, 0])); psi = (gaussian_filter1d(ug, SIG_N / SHAG, mode="nearest") - np.pi / 2)[:NS]; psi[-1] = -np.pi / 2
E2 = np.column_stack([np.cos(psi), np.sin(psi)])                                                    # направление станции: внутрь тела, по (сглаженной) нормали к обводу
ks_ = lambda s: int(np.argmin(np.abs(la - s)))                                                      # номер станции по длине вдоль обвода
kesh = os.path.join(H, "cad_kesh.pkl"); klyuch = (SHAG, LAM_O, SIG_N, NS, round(float(obs.sum()), 6), len(mesh.faces)); PRF = None      # сечения деки на станциях (долго; запоминаются)
if os.path.exists(kesh):
    kk, pp = pickle.load(open(kesh, "rb")); PRF = pp if kk == klyuch else None
if PRF is None:
    PRF = []
    for k in range(NS):
        Pk, e = obs[k], E2[k]; s3 = trimesh.intersections.mesh_plane(mesh, [-e[1], e[0], 0.0], [Pk[0], Pk[1], 0.0])
        dq = (s3[:, :, 0] - Pk[0]) * e[0] + (s3[:, :, 1] - Pk[1]) * e[1]; s2 = np.stack([dq, s3[:, :, 2]], axis=2); s2 = s2[(dq.min(1) < 90) & (dq.max(1) > -15)]
        p = luchi(s2, np.array([16.0, -8.0]), np.linspace(np.arctan2(53.0, 40.0), 2 * np.pi + np.arctan2(-22.0, 60.0), 2000)); p = p[np.isfinite(p[:, 0])]; PRF.append(po_dline(p, 0.2)[0])
    pickle.dump((klyuch, PRF), open(kesh, "wb"))
IW = np.array([int(np.argmin(np.abs(q[:, 1] + 5.0))) for q in PRF]); DW = np.array([float(np.median(q[np.abs(q[:, 1] + 5.0) < 9.0, 0])) for q in PRF]); DW[:4] = DW[4]
dw = simm(DW, 1.0); Wst = obs + E2 * dw[:, None]; P_("станций на половину %d (шаг %.1f мм)" % (NS, SHAG))      # Wst — стенка в плане
# ===================================================================  2. карты высот верха и низа лепной деки (половина) и их рёбра
fnr = mesh.face_normals; vnr = np.zeros_like(mesh.vertices)
for j in range(3): np.add.at(vnr, mesh.faces[:, j], fnr)
vnr /= np.linalg.norm(vnr, axis=1)[:, None] + 1e-12; pv_ = mesh.vertices[vnr[:, 2] > 0.25]; pn_ = mesh.vertices[vnr[:, 2] < -0.25]
xs = np.arange(-152.0, 4.01, HK); ys = np.arange(464.0, 886.01, HK); X, Y = np.meshgrid(xs, ys); XY = np.column_stack([X.ravel(), Y.ravel()])
Z = LinearNDInterpolator(pv_[:, :2], pv_[:, 2])(X, Y); ZB = LinearNDInterpolator(pn_[:, :2], pn_[:, 2])(X, Y)
pol = Polygon(np.vstack([Wst, (Wst * [-1, 1])[-2::-1]])); vob = shapely.contains_xy(pol, X, Y); vn = vob & np.isfinite(Z); vnb = vob & np.isfinite(ZB)
KRUG = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0; RED = (np.arange(X.shape[0])[:, None] % 5 == 0) & (np.arange(X.shape[1])[None, :] % 5 == 0)       # круг 1,6 мм для отступа от рёбер; прореживание точек «подсказок»


def krivizna(Zm, sig=0.5):
    """кривизна поля высот, град/мм, со знаком: плюс — выпуклое вверх ребро (гребень), минус — вогнутое"""
    Zf = gaussian_filter(np.nan_to_num(Zm, nan=float(np.nanmean(Zm))), sig / HK); gy, gx = np.gradient(Zf, HK); nr = np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx / nr, -gy / nr
    k = np.degrees(np.sqrt(np.gradient(nx, HK, axis=1) ** 2 + np.gradient(ny, HK, axis=0) ** 2 + 2 * np.gradient(nx, HK, axis=0) ** 2)); return np.where(np.gradient(gx, HK, axis=1) + np.gradient(gy, HK, axis=0) < 0, 1.0, -1.0) * k


ZN = krivizna(Z); ix = lambda x: int(round((x - xs[0]) / HK)); iy = lambda y: int(round((y - ys[0]) / HK))
sd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Wst, axis=0), axis=1))]; sf = np.arange(0, sd[-1], 0.25); Wf = np.column_stack([np.interp(sf, sd, Wst[:, 0]), np.interp(sf, sd, Wst[:, 1])])
dst, jn = cKDTree(Wf).query(XY); dst = dst.reshape(X.shape); sbl = np.interp(sf, sd, la)[jn].reshape(X.shape)        # расстояние до стенки и длина по обводу ближайшей её точки


def greben(yy, x_a, x_b, znak=1.0):
    """в каждой строке карты — где между x_a(y) и x_b(y) самое выпуклое (znak = −1: самое вогнутое) место"""
    out = np.zeros(len(yy))
    for i, y in enumerate(yy):
        j = iy(y); a, b = ix(x_a[i]), ix(x_b[i]); out[i] = xs[a + int(np.argmax(znak * gaussian_filter1d(ZN[j - 2:j + 3, a:b + 1].mean(0), 1.0)))]
    return out


def ploskost(maska, Zm, simmetr=False):
    """плоскость по точкам карты (нормаль наружу — вниз); два прохода с отбросом выбросов. Возвращает (n, d) и среднее отклонение точек"""
    px, py, pz = X[maska], Y[maska], Zm[maska]; A = np.column_stack([np.ones(len(px)), py] if simmetr else [np.ones(len(px)), px, py])
    for _ in range(3):
        kf, *_ = np.linalg.lstsq(A, pz, rcond=None); r = A @ kf - pz; ok = np.abs(r) < max(0.25, 2.0 * float(np.std(r)))
        if ok.all(): break
        A, pz = A[ok], pz[ok]
    a, b, c = (kf[0], 0.0, kf[1]) if simmetr else kf; n = np.array([b, c, -1.0]); L = np.linalg.norm(n); return (n / L, float(-a / L)), float(np.abs(A @ kf - pz).mean())


def setka(xg, yg, gruppy, lsgl):
    """плавная поверхность высот: высоты в узлах сетки по точкам gruppy = [(x, y, z, вес)] + жёсткость тонкой пластины (длина сглаживания lsgl);
    возвращает бикубический сплайн через узлы — он и идёт во FreeCAD"""
    nxg, nyg = len(xg), len(yg); hg = xg[1] - xg[0]; NU = nxg * nyg; idn = lambda i, j: i * nyg + j; Iu, Ju = np.meshgrid(np.arange(nxg), np.arange(nyg), indexing="ij")

    def bil(px, py):
        u = (px - xg[0]) / hg; v = (py - yg[0]) / hg; i = np.clip(np.floor(u).astype(int), 0, nxg - 2); j = np.clip(np.floor(v).astype(int), 0, nyg - 2); a = u - i; b = v - j; r = np.arange(len(px))
        return sparse.csr_matrix((np.r_[(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b], (np.r_[r, r, r, r], np.r_[idn(i, j), idn(i + 1, j), idn(i, j + 1), idn(i + 1, j + 1)])), shape=(len(px), NU))

    def razn(sel, offs, koef):
        i, j = Iu[sel].ravel(), Ju[sel].ravel(); r = np.arange(len(i)); return sparse.csr_matrix((np.concatenate([np.full(len(i), c) for c in koef]), (np.concatenate([r] * len(offs)), np.concatenate([idn(i + di, j + dj) for di, dj in offs]))), shape=(len(i), NU))

    Dxx = razn((Iu > 0) & (Iu < nxg - 1), [(-1, 0), (0, 0), (1, 0)], [1, -2, 1]); Dyy = razn((Ju > 0) & (Ju < nyg - 1), [(0, -1), (0, 0), (0, 1)], [1, -2, 1]); Dxy = razn((Iu > 0) & (Iu < nxg - 1) & (Ju > 0) & (Ju < nyg - 1), [(1, 1), (1, -1), (-1, 1), (-1, -1)], [0.25, -0.25, -0.25, 0.25])
    A = (1.0 / HK ** 2) * lsgl ** 4 / hg ** 2 * (Dxx.T @ Dxx + Dyy.T @ Dyy + 2 * Dxy.T @ Dxy); b = np.zeros(NU)
    for px, py, pz, w in gruppy:
        B = bil(np.asarray(px, float), np.asarray(py, float)); A = A + w * (B.T @ B); b = b + w * (B.T @ np.broadcast_to(np.asarray(pz, float), (B.shape[0],)))
    c = spsolve(A.tocsc(), b).reshape(nxg, nyg); return splajn(np.stack([np.repeat(xg[:, None], nyg, 1), np.repeat(yg[None, :], nxg, 0), c], axis=2), xg, yg)


def na_karte(S, zap):
    """поверхность в точках карты высот (вне её сетки — zap) и функция «высота в точках плана»"""
    okx = (xs >= S["xu"][0]) & (xs <= S["xu"][-1]); oky = (ys >= S["xv"][0]) & (ys <= S["xv"][-1]); M_ = np.full(X.shape, float(zap)); M_[np.ix_(oky, okx)] = znachenie(S, xs[okx], ys[oky])[:, :, 2].T
    fi = RegularGridInterpolator((ys, xs), M_, bounds_error=False, fill_value=float(zap)); return M_, (lambda p: fi(np.atleast_2d(p)[:, ::-1]))


def bolshoj(M_):
    lab, _ = label(M_); cnt = np.bincount(lab.ravel()); cnt[0] = 0; return lab == int(np.argmax(cnt))


# ===================================================================  3. плоскости: язык вставки (из гранёной модели), дно, задний скат и тоннель у хвоста (подогнаны по карте низа)
PG = g2.PLOSK; vverh = lambda q: (-q[0], -q[1]); (SKAT, o4), (YAZK, o5) = ploskost(vn & (X > -38) & (Y > 754) & (Y < 820), Z, simmetr=True), ploskost(vn & (X > -36) & (Y > 836) & (Y < 866), Z, simmetr=True)
YAZ = [[vverh(SKAT), vverh(YAZK)], [PG["plato"]]]                                                    # язык вставки: срезается всё, что выше ската и языка, и всё, что выше плато
yaz_f = lambda xy: np.min([np.max([zpl(n, d, np.atleast_2d(xy)) for n, d in v], axis=0) for v in YAZ], axis=0)
DNO = PG[0]; Z_DNO = float(zpl(*DNO, np.array([[0.0, 690.0]]))[0]); assert DNO[0][2] < 0
SKZ, o1 = ploskost(vnb & (X > -112) & (X < -68) & (Y > 806) & (Y < 846), ZB)                          # задний скат дна (к хвосту дно поднимается)
xt_in = lambda y: -27.0 - 13.0 * (y - 800.0) / 70.0; xt_out = lambda y: -45.0 - 15.0 * (y - 820.0) / 50.0   # тоннель у хвоста: линии его скоса (прочитаны с карты рёбер низа)
SVOD, o2 = ploskost(vnb & (X > -20) & (Y > 814) & (Y < 862), ZB, simmetr=True); SKOS, o3 = ploskost(vnb & (Y > 828) & (Y < 862) & (X > xt_out(Y) + 2.5) & (X < xt_in(Y) - 2.5), ZB)
NB = [DNO, SKZ, (SKZ[0] * ZER, SKZ[1])]; TON = [SVOD, SKOS, (SKOS[0] * ZER, SKOS[1])]; assert all(n[2] < 0 for n, d in NB + TON)
P_("плоскости по лепной деке: скат языка (точки отходят в среднем на %.2f мм), язык у хвоста (%.2f мм), задний скат дна (%.2f мм), свод тоннеля (%.2f мм), скос тоннеля (%.2f мм); дно на высоте %.2f" % (o4, o5, o1, o2, o3, Z_DNO))
niz0_f = lambda xy: np.maximum(np.max([zpl(n, d, np.atleast_2d(xy)) for n, d in NB], axis=0), np.min([zpl(n, d, np.atleast_2d(xy)) for n, d in TON], axis=0))      # низ из одних плоскостей (без фасок)
# ===================================================================  4. линии верха, снятые с карты рёбер
yC = np.arange(692.0, 844.1, 1.0); xo = np.interp(yC, *C_OPORA); xC = greben(yC, xo - 4.5, xo + 4.5); pc = np.polyfit(yC - 770.0, xC, 3); xCf = lambda y: np.polyval(pc, np.asarray(y, float) - 770.0)      # C: ребро между фаской плеча и крылом
P_("линия C (ребро фаски плеча): кубическая кривая; точки ребра лепной деки отходят от неё в среднем на %.2f мм, самое большое на %.2f мм" % (np.abs(xC - xCf(yC)).mean(), np.abs(xC - xCf(yC)).max()))
yR = np.arange(754.0, 866.1, 1.0); xR = greben(yR, np.full(len(yR), -66.0), np.full(len(yR), -52.5)); pr_ = np.polyfit(yR - 810.0, xR, 2); xRf = lambda y: np.polyval(pr_, np.asarray(y, float) - 810.0)     # R: гребень крыла над «клыком»
yT = np.arange(758.0, 828.1, 1.0); xo = np.interp(yT, [748.0, 832.0], [-52.0, -42.0]); pt_ = np.polyfit(yT - 790.0, greben(yT, xo - 4.0, xo + 4.0, -1.0), 1); xTf = lambda y: np.polyval(pt_, np.asarray(y, float) - 790.0)   # T: край языка (подножие «клыка»)
yV = np.arange(840.0, 866.1, 1.0); xo = np.interp(yV, [836.0, 870.0], [-43.0, -48.0]); pv2 = np.polyfit(yV - 853.0, greben(yV, xo - 4.0, xo + 4.0, -1.0), 1); xVf = lambda y: np.polyval(pv2, np.asarray(y, float) - 853.0)   # ложбина за остриём «клыка»
x_vn = lambda y: np.where(np.asarray(y) <= 830.0, xTf(y), np.where(np.asarray(y) >= 840.0, xVf(y), xTf(830.0) + (xVf(840.0) - xTf(830.0)) * (np.asarray(y) - 830.0) / 10.0))                              # подножие обрыва: край языка, дальше ложбина
P_("гребень над «клыком»: x = %.1f (y = 760) … %.1f (y = 860); край языка: x = %.1f (y = 760) … %.1f (y = 830); сходятся в остриё на y ≈ %.0f" % (xRf(760), xRf(860), xTf(760), xTf(830), float(np.arange(700, 760, 0.5)[np.argmin(np.abs(xRf(np.arange(700, 760, 0.5)) - xTf(np.arange(700, 760, 0.5))))])))
wC = np.full(NS, np.nan)                                                                            # ширина фаски плеча на станциях: где станция пересекает линию C (до острия — отрицательная)
for k in range(NS):
    if not (150.0 <= la[k] <= S_UG + 30): continue
    dd = np.arange(-12.0, 40.0, 0.05); P2 = Wst[k] + np.outer(dd, E2[k]); f = P2[:, 0] - xCf(P2[:, 1]); j = np.nonzero(f[:-1] * f[1:] <= 0)[0]
    if len(j): wC[k] = dd[j[0]] + 0.05 * f[j[0]] / (f[j[0]] - f[j[0] + 1])
k_os = [k for k in range(NS) if np.isfinite(wC[k]) and wC[k] > 0][0]; S_OS = float(la[k_os]); P_("фаска плеча: линия C выходит из стенки (остриё) на длине по обводу %d мм (y = %.0f), самая большая ширина %.1f мм, у угла хвоста %.1f мм" % (S_OS, Wst[k_os][1], np.nanmax(wC), wC[ks_(S_UG)]))
# ===================================================================  5. крыло и обрыв «клыка»: плавные поверхности высот по точкам лепной деки
PLg = Polygon(PL_KONTUR); v_pl = lambda p: shapely.contains_xy(PLg, np.atleast_2d(p)[:, 0], np.atleast_2d(p)[:, 1])
S1, S2 = S_L1, S_L1 + 12.0                                                                          # до S1 крыло идёт от самой стенки (с полочкой у талии), после S2 — только изнутри от линии C
dlim = np.where(la <= S1, 2.5, np.where(la >= S2, np.nan_to_num(wC, nan=0.0) + 2.0, 2.5 + (wC[ks_(S2)] + 2.0 - 2.5) * (la - S1) / (S2 - S1)))
kx_ = np.nonzero(la <= S_UG + 26.0)[0]; isk = Polygon(np.vstack([Wst[kx_], (Wst[kx_] + E2[kx_] * dlim[kx_, None])[::-1]])).buffer(0)      # у стенки не брать: скруглённую кромку и всю фаску плеча
m_out = shapely.contains_xy(isk, X, Y) | (dst < 2.5); m_hv = (sbl > S_UG + 4.5) & (dst < 9.5)                                            # вдоль хвоста не брать полосу: мелкая фаска, полочка, канавка
er = binary_erosion((Z < PLATO - 0.35) & vn, structure=KRUG)                                                                             # у грифа и талии — всё, что заметно ниже плато, без 1,6 мм у его границы (и без канавок)
m_br = np.zeros_like(vn)
for a in BRAK: m_br |= shapely.contains_xy(a, X, Y)
M = bolshoj(vn & (X < -29.0) & np.where(Y < 750.0, er, X < xRf(Y) - 2.5) & ~m_out & ~m_hv & ~m_br)                                        # у хвоста — снаружи от гребня над «клыком»
rM, (jy, jx) = distance_transform_edt(~M, return_indices=True); rM = rM * HK; Zbl = Z[jy, jx]                                            # расстояние до данных крыла и высота ближайшей их точки
vnut = vn & ~M & ~m_out & ~m_hv & ~m_br & (rM > 5.0) & (X < -29.0) & RED
z_vn = np.where(Y < Y_PL, PLATO + 0.5 + 0.45 * rM, Zbl + 0.3 + 0.2 * rM)[vnut]                        # над плато и языком продолжение крыла тянется вверх: срезать его там должны плато и «клык», а не наоборот
shl = LineString([(SHOV[0][0] - 2.0, SHOV[0][1] + 1.667), (-53.3, SHOV[1][1] + (SHOV[0][1] - SHOV[1][1]) * (-53.3 - SHOV[1][0]) / (SHOV[0][0] - SHOV[1][0]))]); sh_ = shapely.contains_xy(shl.buffer(0.8), X, Y)                    # шов у начала «клыка»: здесь крыло проходит на волос ниже плато (иначе на шве остаётся ступенька-крошка),
sp_ = shapely.contains_xy(shl.buffer(6.0).difference(shl.buffer(2.5)).intersection(PLg), X, Y) & vn & (Z > PLATO - 0.06)                                         # а в 2,5 мм перед швом его продолжение уже выше плато: плато доходит почти до самого шва
KRL = setka(np.arange(-154.0, -27.9, HG), np.arange(460.0, 890.1, HG), [(X[M], Y[M], Z[M], 1.0), (X[vnut], Y[vnut], z_vn, 0.25), (X[sh_], Y[sh_], PLATO - 0.08, 5.0), (X[sp_], Y[sp_], PLATO + 0.3, 1.0)], L_SGL)
Ff, F_ = na_karte(KRL, 999.0); e_ = (Ff - Z)[M]                                                       # правее сетки (середина деки) крыла нет
P_("крыло: %d×%d узлов через %.0f мм; от точек лепной деки (%.0f см² на половину) отходит в среднем на %.3f мм, 95 %% ближе %.2f мм, самое большое %.2f мм" % (KRL["P"].shape[0], KRL["P"].shape[1], HG, M.sum() * HK * HK / 100, np.abs(e_).mean(), np.percentile(np.abs(e_), 95), np.abs(e_).max()))
v_pl_k = v_pl(XY).reshape(X.shape); sv_ = vn & v_pl_k & (X < -29.5) & (Z > PLATO - 0.06) & (rM > 3.0); sn_ = vn & ~v_pl_k & (X < -30) & ((Y < 734.0) | ((X < -67.0) & (Y < 748.0))) & (Ff < 900)
P_("  продолжение крыла над плато: самое низкое место на %.2f мм выше плато (должно быть выше); вне плато перед швом крыло нигде не выше плато больше чем на %.2f мм" % (float((Ff - PLATO)[sv_].min()), max(0.0, float((Ff - PLATO)[sn_].max()))))
# ---- обрыв «клыка»: от гребня крыла вниз к языку вставки; за остриём «клыка» — к ложбине
MG = vn & (Y >= 758.0) & (Y <= 868.0) & (X > xRf(Y) + 2.0) & (X < x_vn(Y) - 2.0) & ~m_br
gv = vn & (X > x_vn(Y) + 5.0) & (X <= 1.5) & (Y >= 729.0) & RED; gs = (X < xRf(Y) - 5.0) & (X >= -73.0) & (Y >= 729.0) & (Ff < 900) & RED          # подсказки: внутри — ниже языка, снаружи — выше крыла
KLK = setka(np.arange(-74.0, 2.1, HGK), np.arange(728.0, 892.1, HGK), [(X[MG], Y[MG], Z[MG], 1.0), (X[gv], Y[gv], yaz_f(np.column_stack([X[gv], Y[gv]])) - 0.4 * (X[gv] - x_vn(Y[gv])), 0.25), (X[gs], Y[gs], Ff[gs] + 0.4 * (xRf(Y[gs]) - X[gs]), 0.25)], L_SGK)
Gf, G_ = na_karte(KLK, 999.0); e_ = (Gf - Z)[MG]; P_("обрыв «клыка»: %d×%d узлов; от точек лепной деки (%.1f см²) отходит в среднем на %.3f мм, самое большое %.2f мм" % (KLK["P"].shape[0], KLK["P"].shape[1], MG.sum() * HK * HK / 100, np.abs(e_).mean(), np.abs(e_).max()))
verh0 = lambda p: np.minimum(np.minimum(F_(p), np.where(v_pl(p), PLATO, 999.0)), np.maximum(yaz_f(p), G_(p)))                              # верх без лент фасок: крыло, плато, язык с «клыком»
# ===================================================================  6. фаска плеча и фаска хвоста (верх): лента вдоль обвода, в сечении прямая z = zw + m·d (d — от стенки внутрь)
zL = np.full(NS, np.nan); mL = np.full(NS, np.nan); ostL = []
for k in range(NS):                                                                                 # фаска плеча: прямая по её собственным точкам (без 2,5 мм у стенки и 2 мм у линии C)
    if not (np.isfinite(wC[k]) and S_L2 - 6.0 <= la[k] <= S_UG - 10.0): continue
    qq = PRF[k][:IW[k] + 1]; d = qq[:, 0] - dw[k]; sel = (d > 2.5) & (d < wC[k] - 2.0) & (qq[:, 1] > 0)
    if sel.sum() < 8: continue
    Aq = np.column_stack([np.ones(sel.sum()), d[sel]]); (a, b), *_ = np.linalg.lstsq(Aq, qq[sel, 1], rcond=None); zL[k] = a; mL[k] = b; ostL.append(np.abs(Aq @ [a, b] - qq[sel, 1]).max())
okL = np.nonzero(np.isfinite(zL))[0]; ka, kb = okL[0], okL[-1]; zLs = whit(zL[ka:kb + 1], 10.0); mLs = whit(mL[ka:kb + 1], 10.0)
P_("фаска плеча: в сечении прямая; точки лепной деки отходят от неё в среднем на %.2f мм, самое большое на %.2f мм; наклон %.0f…%.0f°" % (np.mean(ostL), np.max(ostL), np.degrees(np.arctan(mLs.min())), np.degrees(np.arctan(mLs.max()))))
kh = ks_(S_HV); ku = ks_(S_UG); zT = np.full(NS, np.nan); mT = np.full(NS, np.nan)
for k in range(kh, NS):                                                                             # фаска хвоста: секущая через середину узкой грани между стенкой и полочкой
    qq = PRF[k][:IW[k] + 1][::-1]; d = qq[:, 0] - dw[k]; z = qq[:, 1]; zp = float(np.median(z[(d > 4.3) & (d < 5.3)])); i1 = int(np.nonzero(z >= zp - 3.4)[0][0]); i2 = int(np.nonzero(z >= zp - 1.2)[0][0])
    mT[k] = 2.2 / max(d[i2] - d[i1], 0.3); zT[k] = zp - 3.4 - mT[k] * d[i1]
zTs = simm(zT[kh:], 20.0); mTs = simm(mT[kh:], 20.0); k1 = ks_(S_L1); k2 = ks_(S_L2); K0 = ks_(S_OS - 10.0); zw = np.zeros(NS); mw = np.zeros(NS)      # лента идёт от станции K0 (чуть раньше острия) до оси хвоста
for k in range(K0, k1 + 1):                                                                         # у талии лента идёт по полочке самого крыла, но круче неё на dm: пересекает крыло по линии C. До острия (wC < 0) она поэтому выше тела
    w = float(wC[k]); dm = DM1 + (DM0 - DM1) * float(np.exp(-max(w, 0.0) / 3.0)); d2 = max(w, 2.0); f1, f2, f0 = F_(Wst[k] + E2[k] * 0.3)[0], F_(Wst[k] + E2[k] * d2)[0], F_(Wst[k])[0]
    mw[k] = (f2 - f1) / (d2 - 0.3) + dm; zw[k] = f0 - dm * w + 0.03 * max(0.0, S_OS - la[k])
for k in range(k1 + 1, NS):
    if k >= kh: zw[k] = zTs[k - kh]; mw[k] = mTs[k - kh]
    elif k > ku: t = ss_((la[k] - la[ku]) / (la[kh] - la[ku])); zw[k] = zw[ku] + (zTs[0] - zw[ku]) * t; mw[k] = mw[ku] + (mTs[0] - mw[ku]) * t          # на углу хвоста фаска плеча переходит в фаску хвоста
    elif k > kb: zw[k] = zLs[-1] + (zLs[-1] - zLs[-9]) / 8.0 * (k - kb); mw[k] = mLs[-1] + (mLs[-1] - mLs[-9]) / 8.0 * (k - kb)                           # последние миллиметры до угла — продолжение по прямой
    elif k >= k2: zw[k] = zLs[k - ka]; mw[k] = mLs[k - ka]
    else: t = ss_((la[k] - la[k1]) / (la[k2] - la[k1])); zw[k] = zw[k1] + (zLs[k2 - ka] - zw[k1]) * t; mw[k] = mw[k1] + (mLs[k2 - ka] - mw[k1]) * t
dkon = np.zeros(NS); wCx = np.full(NS, np.nan)
for k in range(K0, NS):                                                                             # где лента встречает верх (это ребро C или ребро фаски хвоста) и докуда её вести
    dd = np.arange(-0.5, 45.0, 0.1); f = zw[k] + mw[k] * dd - verh0(Wst[k] + np.outer(dd, E2[k]))
    if k <= k1 and wC[k] <= 0.0:                                                                    # до острия: вся короткая лента должна быть над телом
        sel = dd <= 1.2; zw[k] += max(0.0, 0.1 - float(f[sel].min())); dkon[k] = 1.2; continue
    j = np.nonzero((f[:-1] < 0) & (f[1:] >= 0) & (dd[1:] > 0.05))[0]
    if len(j): wCx[k] = dd[j[0]] + 0.1 * (-f[j[0]]) / (f[j[0] + 1] - f[j[0]])
    zap = float(np.clip(1.5 + 1.5 * (la[k] - (S_L1 - 14.0)) / 14.0, 1.5, 3.0)) if la[k] <= S_L1 else float(np.clip(3.0 + 5.0 * (la[k] - S_L1) / (S_L2 - S_L1), 3.0, 8.0)) if la[k] <= S_UG else 5.0
    w0 = wCx[k] if np.isfinite(wCx[k]) else max(float(np.nan_to_num(wC[k], nan=0.0)), 0.0); nizhe = np.nonzero((dd > w0 + 0.4) & (f < 0.05))[0]; dkon[k] = min(w0 + zap, (dd[nizhe[0]] - 0.2) if len(nizhe) else 99.0)      # за ребром лента должна оставаться над телом
kn0 = [k for k in range(K0, NS) if np.isfinite(wCx[k])][0]; dd_ = np.arange(-0.5, dkon[K0], 0.1)
P_("лента верхних фасок: ребро C начинается на длине по обводу %d мм; ширина фаски плеча до %.1f мм, фаски хвоста %.1f…%.1f мм; ребро на стенке на высоте %.1f…%.1f мм; в начале лента выше тела на %.2f мм" % (la[kn0], np.nanmax(wCx[:ku]), np.nanmin(wCx[kh:]), np.nanmax(wCx[kh:]), zw[kn0:].min(), zw[kn0:].max(), float((zw[K0] + mw[K0] * dd_ - verh0(Wst[K0] + np.outer(dd_, E2[K0]))).min())))
# ===================================================================  7. нижняя фаска: плавная поверхность вдоль боков и у пятки; у хвоста — узкая лента
REZ = np.zeros((NS, 2))                                                                             # где нижняя фаска встречает плоское дно (по сечениям): нужна ширина фаски у нижнего крыла и фаска хвоста
for k in range(NS):
    q, Pk, e = PRF[k], obs[k], E2[k]; idx = np.arange(IW[k], len(q)); vb = niz0_f(Pk + np.outer(q[idx, 0], e)); zaz = q[idx, 1] - vb; ot_st = q[idx, 0] - DW[k]
    a = np.nonzero(ot_st > 0.4)[0]; a = int(a[0]) if len(a) else len(idx) - 1; b = a
    while b < len(idx) - 1 and (zaz[b] > 0.4 or not np.isfinite(zaz[b])) and ot_st[b] < 58.0: b += 1
    ug_ = q[idx[a:b + 1]]
    if len(ug_) >= 8 and np.ptp(ug_[:, 0]) + np.ptp(ug_[:, 1]) > 2.0:
        c0 = ug_.mean(0); v = np.linalg.svd(ug_ - c0)[2][0]; v = v if v[0] > 0 else -v
        if abs(v[0]) < 0.05: v = np.array([0.05, np.sign(v[1]) * 0.9987])
        zc = c0[1] + (DW[k] - c0[0]) * v[1] / v[0]; dd = np.arange(DW[k], DW[k] + 60.0, 0.2); zl = zc + (dd - DW[k]) * v[1] / v[0]; pr = np.nonzero(zl <= niz0_f(Pk + np.outer(dd, e)))[0]; w = float(dd[pr[0]] - DW[k]) if len(pr) else 3.0
    else: zc = float(vb[a]) + 3.0; w = 3.0
    REZ[k] = [zc, w]
wE = whit(np.clip(REZ[:, 1], 3.0, 55.0), 20.0)
from scipy.ndimage import binary_dilation
karman = shapely.contains_xy(Polygon([(-93, 600), (-93, 563), (-88, 553), (-74, 540), (-59, 530), (-44, 522), (-31, 517.5), (-29, 580), (-45, 592), (-90, 603)]), X, Y)      # брак лепки на дне у пятки: мелкий «карман» с волнистым краем (владелец: не нужен) — фаска продолжается до плоского дна
mb = binary_erosion(vnb & (ZB > Z_DNO + 0.7) & (dst >= 2.5) & (Y > 472.5) & (sbl <= S_UG + 12.0) & (X <= 0.2) & ~karman, structure=KRUG); mb &= ~((Y > 790.0) & (dst > np.interp(sbl, la, wE) - 2.0)); lab_, _ = label(mb); MB = np.isin(lab_, np.nonzero(np.bincount(lab_.ravel()) > 1500)[0][1:])      # точки фаски: выше дна, без кромок; у заднего ската — только сама фаска
rB = distance_transform_edt(~MB) * HK; gb = vnb & ~MB & (rB > 5.0) & (X <= 0.2) & RED; gz = niz0_f(np.column_stack([X[gb], Y[gb]])) - 0.5 - 0.45 * rB[gb]                                                # подсказки: под плоским дном и у хвоста поверхность фаски уходит ниже тела
zer2 = lambda a: np.r_[a, -a]; dv2 = lambda a: np.r_[a, a]
DNF = setka(np.arange(-156.0, 156.1, HGD), np.arange(458.0, 890.1, HGD), [(zer2(X[MB]), dv2(Y[MB]), dv2(ZB[MB]), 1.0), (zer2(X[gb]), dv2(Y[gb]), dv2(gz), 0.25)], L_SGD)
Bf, B_ = na_karte(DNF, -999.0); e_ = (Bf - ZB)[MB]; niz1 = lambda p: np.maximum(niz0_f(p), B_(p))                                                                                                        # низ без ленты хвоста
P_("нижняя фаска: %d×%d узлов через %.0f мм; от точек лепной деки (%.0f см² на половину) отходит в среднем на %.3f мм, 95 %% ближе %.2f мм, самое большое %.2f мм; под дном её продолжение ниже дна не меньше чем на %.2f мм" % (DNF["P"].shape[0], DNF["P"].shape[1], HGD, MB.sum() * HK * HK / 100, np.abs(e_).mean(), np.percentile(np.abs(e_), 95), np.abs(e_).max(), float((niz0_f(np.column_stack([X[gb], Y[gb]])) - Bf[gb]).min())))
KB0 = ks_(S_UG + 4.0); zn_ = np.zeros(NS); mn_ = np.zeros(NS); dkn = np.zeros(NS); z3t = np.zeros(NS); mt_ = np.zeros(NS)
for k in range(kh, NS):                                                                             # фаска хвоста снизу: от стенки (высота из сечения) до дна
    z3t[k] = max(REZ[k, 0], niz1(Wst[k] + E2[k] * 0.05)[0] + 3.0); w = float(np.clip(REZ[k, 1], 3.0, 12.0)); mt_[k] = (niz1(Wst[k] + E2[k] * w)[0] - z3t[k]) / w
z3ts = simm(z3t[kh:], 20.0); mts = simm(mt_[kh:], 20.0)
for k in range(KB0, NS):
    if k >= kh: zn_[k] = z3ts[k - kh]; mn_[k] = mts[k - kh]
    else:                                                                                           # перед углом хвоста лента идёт под телом (на 2,5 мм ниже боковой фаски) и на углу плавно выходит на фаску хвоста
        b0, b1 = B_(Wst[k] + E2[k] * 0.6)[0], B_(Wst[k] + E2[k] * 4.0)[0]; mb_ = (b1 - b0) / 3.4; t = ss_((la[k] - la[KB0]) / (la[kh] - la[KB0])); zn_[k] = (b0 - 0.6 * mb_ - 2.5) * (1 - t) + z3ts[0] * t; mn_[k] = mb_ * (1 - t) + mts[0] * t
    dd = np.arange(0.2, 30.0, 0.1); f = zn_[k] + mn_[k] * dd - niz1(Wst[k] + np.outer(dd, E2[k])); j = np.nonzero((f[:-1] > 0) & (f[1:] <= 0))[0]; dkn[k] = (dd[j[0]] if len(j) else 2.0) + 4.0
    while dkn[k] > 1.0 and zn_[k] + mn_[k] * dkn[k] > niz1(Wst[k] + E2[k] * dkn[k])[0] - 0.05: dkn[k] -= 0.2
dd_ = np.arange(-0.5, dkn[KB0], 0.2); P_("лента нижней фаски хвоста: от длины по обводу %d мм; в начале она ниже тела на %.2f мм; ширина фаски хвоста %.1f…%.1f мм" % (la[KB0], float((niz1(Wst[KB0] + np.outer(dd_, E2[KB0])) - zn_[KB0] - mn_[KB0] * dd_).min()), (dkn[kh:] - 4.0).min(), (dkn[kh:] - 4.0).max()))
per2 = 0
for w_, k0_ in ((dkon + 2.0, K0), (dkn + 2.0, KB0)):
    for k in range(k0_, NS - 1):
        a_, b_, c_, d_ = Wst[k] - E2[k] * 4, Wst[k] + E2[k] * w_[k], Wst[k + 1] - E2[k + 1] * 4, Wst[k + 1] + E2[k + 1] * w_[k + 1]; per2 += int(kr(b_ - a_, c_ - a_) * kr(b_ - a_, d_ - a_) < 0 and kr(d_ - c_, a_ - c_) * kr(d_ - c_, b_ - c_) < 0)
if per2: raise RuntimeError("станции пересекаются на ширине лент фасок (%d раз) — увеличить SIG_N" % per2)
# ===================================================================  8. резаки-клинья лент для FreeCAD: в каждой станции треугольник «всё, что снаружи фаски»; всё для FreeCAD — в файл


def klin(k0, z0, m, dk, verh):
    T = np.zeros((NS - k0, 3, 3))
    for i, k in enumerate(range(k0, NS)):
        a = np.array([-2.0, z0[k] - 2.0 * m[k]]); b = np.array([dk[k], z0[k] + m[k] * dk[k]]); c = np.array([-3.0, (max(a[1], b[1]) + 6.0) if verh else (min(a[1], b[1]) - 6.0)])
        for j, pt in enumerate((a, b, c)): T[i, j] = [Wst[k][0] + pt[0] * E2[k][0], Wst[k][1] + pt[0] * E2[k][1], pt[1]]
    return np.vstack([T, (T * ZER)[-2::-1]])                                                        # у оси хвоста — отразить


def krivye(T):
    """три кривые клина как сплайны с общими узлами (параметр — длина первой кривой): полюса и узлы"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T[:, 0], axis=0), axis=1))]; s /= s[-1]; sp = [make_interp_spline(s, T[:, j], k=3) for j in range(3)]
    kn, km = np.unique(np.round(sp[0].t, 13), return_counts=True); return np.stack([q.c for q in sp], axis=1), kn, km.astype(int)


KV, KN = klin(K0, zw, mw, dkon, True), klin(KB0, zn_, mn_, dkn, False); out = dict(obvod=np.vstack([Wst, (Wst * [-1, 1])[-2::-1]]), SHAG=SHAG, PLATO=PLATO, Y_PL=Y_PL, plato_kontur=np.array(PL_KONTUR, float))
for nm, T in (("verh", KV), ("niz", KN)):
    Pp, kn, km = krivye(T); out["klin_%s_P" % nm] = Pp; out["klin_%s_k" % nm] = kn; out["klin_%s_m" % nm] = km
for nm, S in (("krylo", KRL), ("klyk", KLK), ("fdno", DNF)): out.update({nm + "_P": S["P"], nm + "_uk": S["uk"], nm + "_um": S["um"], nm + "_vk": S["vk"], nm + "_vm": S["vm"]})
for nm, sp in (("dno", NB), ("tonnel", TON), ("yaz_0", YAZ[0]), ("yaz_1", YAZ[1])): out[nm + "_n"] = np.array([n for n, d in sp]); out[nm + "_d"] = np.array([d for n, d in sp])
np.savez_compressed(os.path.join(H, "cad_dannye.npz"), **out)
# ===================================================================  9. проверка до FreeCAD: верх и низ, собранные из этих поверхностей, против лепной деки


def lenta_na_karte(T, zap):
    n_ = len(T); tri = []
    for i in range(n_ - 1): tri += [[i, i + 1, n_ + i + 1], [i, n_ + i + 1, n_ + i]]
    return mtri.LinearTriInterpolator(mtri.Triangulation(np.r_[T[:, 0, 0], T[:, 1, 0]], np.r_[T[:, 0, 1], T[:, 1, 1]], np.array(tri)), np.r_[T[:, 0, 2], T[:, 1, 2]])(X, Y).filled(zap)


VERH = np.minimum(verh0(XY).reshape(X.shape), lenta_na_karte(KV[:NS - K0], 999.0)); VERH[~vn] = np.nan; otv = vn & (VERH - Z > 6.0); dv = (VERH - Z)[vn & ~otv]        # otv — отверстия в лепной деке (их в модели нет)
NIZ = np.maximum(niz1(XY).reshape(X.shape), lenta_na_karte(KN[:NS - KB0], -999.0)); NIZ[~vnb] = np.nan; otn = vnb & (ZB - NIZ > 6.0); dn = (NIZ - ZB)[vnb & ~otn]
P_("ВЕРХ против лепной деки (по всей половине, вместе со скруглёнными кромками лепной): в среднем %.2f мм; 90 %% ближе %.2f мм, 99 %% ближе %.2f мм; выступает до %.2f мм, врезается до %.2f мм" % (np.abs(dv).mean(), np.percentile(np.abs(dv), 90), np.percentile(np.abs(dv), 99), dv.max(), -dv.min()))
P_("НИЗ против лепной деки: в среднем %.2f мм; 90 %% ближе %.2f мм, 99 %% ближе %.2f мм; выступает до %.2f мм, врезается до %.2f мм" % (np.abs(dn).mean(), np.percentile(np.abs(dn), 90), np.percentile(np.abs(dn), 99), -dn.min(), dn.max()))
zA = np.array([min(verh0(Wst[k] + E2[k] * 0.05)[0], (zw[k] + 0.05 * mw[k]) if k >= K0 else 999.0) for k in range(NS)]); zD = np.array([max(niz1(Wst[k] + E2[k] * 0.05)[0], (zn_[k] + 0.05 * mn_[k]) if k >= KB0 else -999.0) for k in range(NS)])
Cx = np.array([np.r_[Wst[k] + E2[k] * wCx[k], zw[k] + mw[k] * wCx[k]] for k in range(K0, NS) if np.isfinite(wCx[k])])
np.savez_compressed(os.path.join(H, "cad_linii.npz"), stenka=Wst, la=la, zA=zA, zD=zD, C=Cx, xs=xs, ys=ys, verh=VERH, niz=NIZ, lepnaya_verh=np.where(vn, Z, np.nan), lepnaya_niz=np.where(vnb, ZB, np.nan))
open(os.path.join(H, "cad_linii.txt"), "w", encoding="utf-8").write("\n".join(OTCH) + "\n")
# ===================================================================  10. картинки
ext = [xs[0], xs[-1], ys[-1], ys[0]]


def svet(Zm, maska, niz=False):
    """вид сверху (низ — как бы сквозь деку) с боковым светом"""
    gy, gx = np.gradient(np.nan_to_num(Zm, nan=0.0), HK); n = np.stack([-gx, -gy, np.ones_like(gx)], axis=2) * (-1.0 if niz else 1.0); n /= np.linalg.norm(n, axis=2)[:, :, None]; L = np.array([-0.55, -0.6, -0.58 if niz else 0.58]); L /= np.linalg.norm(L); s = np.clip(n @ L, 0, 1); s[~maska] = np.nan; return s


for nm, Zl, Zc, mk, zn_k, ttl in (("verh", Z, VERH, vn, 1.0, "верх"), ("niz", ZB, NIZ, vnb, -1.0, "низ (вид сквозь деку)")):
    fig, ax = plt.subplots(1, 5, figsize=(56, 31))
    ax[0].imshow(np.where(mk, zn_k * krivizna(Zl), np.nan), origin="upper", extent=ext, cmap="seismic", vmin=-8, vmax=8); ax[0].set_title("лепная дека, %s: рёбра (красное — выпуклое наружу, синее — вогнутое)" % ttl); ax[0].contour(xs, ys, (M if nm == "verh" else MB).astype(float), levels=[0.5], colors="lime", linewidths=0.7)
    ax[1].imshow(zn_k * krivizna(np.where(mk, Zc, np.nan), 0.3), origin="upper", extent=ext, cmap="seismic", vmin=-8, vmax=8); ax[1].set_title("CAD-модель, %s: рёбра" % ttl)
    ax[2].imshow(svet(np.where(mk, Zl, np.nan), mk, nm == "niz"), origin="upper", extent=ext, cmap="gray", vmin=0.25, vmax=1.0); ax[2].set_title("лепная дека: боковой свет")
    ax[3].imshow(svet(Zc, mk, nm == "niz"), origin="upper", extent=ext, cmap="gray", vmin=0.25, vmax=1.0); ax[3].set_title("CAD-модель: боковой свет")
    im = ax[4].imshow(zn_k * (Zc - np.where(mk, Zl, np.nan)), origin="upper", extent=ext, cmap="bwr", vmin=-1.5, vmax=1.5); ax[4].set_title("CAD минус лепная, мм: красное — CAD выступает, синее — врезается (шкала ±1,5)")
    if nm == "verh": ax[1].plot(*np.array(PL_KONTUR)[[10, 9, 8]].T, "-", color="lime", lw=0.6)
    for a in ax: a.set_xlim(-150, 2); a.set_ylim(884, 466); a.set_aspect("equal"); a.set_xticks(np.arange(-150, 1, 10)); a.set_yticks(np.arange(470, 885, 10)); a.grid(alpha=0.2, lw=0.3)
    plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_karta_%s.png" % nm), dpi=40); plt.close()
fig, a = plt.subplots(1, 1, figsize=(26, 6)); a.plot(Wst[:, 1], zA, "-", color="tab:red", lw=1.6, label="верхнее ребро стенки"); a.plot(Cx[:, 1], Cx[:, 2], "-", color="tab:orange", lw=1.2, label="ребро фаски плеча (линия C) и фаски хвоста"); a.plot(Wst[:, 1], zD, "-", color="tab:blue", lw=1.6, label="нижнее ребро стенки")
a.set_aspect("equal"); a.grid(alpha=0.3); a.legend(loc="center left", fontsize=8); a.set_title("вид сбоку (гриф слева, хвост справа): линии рёбер стенки"); plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_linii_sboku.png"), dpi=60); plt.close()
ks = [10, 30, 55, 80, 95, 106, 112, 118, 124, 130, 136, 145, 160, 175, 190, 205, 212, 218, 226, 240, 255, 265, 272, NS - 1]; fig, ax = plt.subplots(4, 6, figsize=(42, 26))
for a, k in zip(ax.ravel(), ks):
    q = PRF[k]; a.plot(q[:, 0] - dw[k], q[:, 1], "-", color="0.5", lw=2.4, label="лепная дека"); dd = np.arange(0.0, 62.0, 0.1); Pq = Wst[k] + np.outer(dd, E2[k]); zv = verh0(Pq); zb_ = niz1(Pq)
    if k >= K0: zv = np.minimum(zv, np.where(dd <= dkon[k], zw[k] + mw[k] * dd, 999.0))
    if k >= KB0: zb_ = np.maximum(zb_, np.where(dd <= dkn[k], zn_[k] + mn_[k] * dd, -999.0))
    a.plot(np.r_[dd[::-1], dd], np.r_[zb_[::-1], zv], "-", color="tab:red", lw=1.0, label="CAD-модель"); a.set_xlim(-4, 62); a.set_ylim(-48, 32); a.set_aspect("equal"); a.grid(alpha=0.3); a.set_title("станция %d: длина по обводу %d мм, точка (%.0f, %.0f)" % (k, la[k], obs[k][0], obs[k][1]))
ax[0, 0].legend(); plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_linii_secheniya.png"), dpi=42); plt.close()
P_("готово: cad_dannye.npz, %.0f с" % (time.time() - t00)); open(os.path.join(H, "cad_linii.txt"), "w", encoding="utf-8").write("\n".join(OTCH) + "\n")
