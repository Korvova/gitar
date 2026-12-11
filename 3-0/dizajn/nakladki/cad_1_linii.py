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
#                  наружу: фаска вырастает из острия у талии и расширяется до 22 мм. В сечении — прямая. У хвоста она плоская
#                  и идёт прямо, сквозь стенку хвоста: угол хвоста не огибает (веер вокруг угла торчал «рогом» — правка владельца);
#   кромка хвоста — узкая фаска вдоль всей стенки хвоста, сверху и снизу: это сам верх (низ), сдвинутый на «пандус» от стенки;
#   низ          — плоское дно, задний скат и тоннель у хвоста (плоскости, подогнанные по лепной деке); у пятки грифа — трапеция
#                  из плоских граней; вдоль боков — нижняя фаска, одна плавная поверхность (у хвоста она плоская и тоже идёт прямо).
# Вход: deka_polnaya.npz, granyonye_ploskosti.npz. Выход: cad_dannye.npz (всё для FreeCAD), cad_linii.npz, cad_linii.txt, img/cad_*.png.
# Запуск: python cad_1_linii.py   (сечения деки вдоль обвода считаются ~1 мин и запоминаются в cad_kesh.pkl)
import os, time, pickle, numpy as np, trimesh, shapely
from shapely.geometry import Polygon, LineString
from scipy.ndimage import gaussian_filter, gaussian_filter1d, binary_erosion, distance_transform_edt, label
from scipy import sparse
from scipy.sparse.linalg import splu, spsolve
from scipy.interpolate import make_interp_spline, LinearNDInterpolator, RegularGridInterpolator, RectBivariateSpline, BSpline
from scipy.optimize import least_squares
from shapely.ops import unary_union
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
B_PRYAMO_Y = 665.0                                               # с этой линии граница плато идёт к узлу у «клыка» по прямой (правка владельца: «сходиться должна, где три сходятся»)
V_UPR = (-95.0, 709.0)                                          # линия соединения (от острия у талии к узлу у «клыка», её нарисовал владелец): управляющая точка плавной дуги
KAN_X, KAN_Y = (-40.25, -53.0), (577.1, 601.8)                  # канавка по контуру вставки («бутылка»): прямая у грифа, излом, прямая до узла. Горлышко у грифа — шириной с короб, 80,5 мм (решение владельца 11.12; у лепной деки было 71 мм = −35,5, но тогда боковые блоки накрывают короб губой и не печатаются плашмя)
KAN_SH, KAN_GL, KAN_R = 1.4, 0.8, 6.0                           # канавки-швы: ширина, глубина, скругление излома
KARMAN = Polygon([(-93, 600), (-93, 563), (-88, 553), (-74, 540), (-59, 530), (-44, 522), (-31, 517.5), (-29, 580), (-45, 592), (-90, 603)])   # брак лепки на дне у пятки: мелкий «карман» с волнистым краем (владелец: не нужен)
S_N0, S_T0 = 404.0, 438.0                                       # углы хвоста (правки владельца: «плавный переход без рогов», «убрать рога»). У лепной деки фаска плеча (верх) и боковая фаска (низ) у хвоста — плоскости: идут прямо и упираются в узкую кромку хвоста, угол не огибают. Здесь так же: лента верха за последней станцией идёт прямо, с S_N0 нижняя фаска продолжена плоскостью; с S_T0 стенка хвоста прямая
S_GR, W_C0 = 0.15, 0.5                                          # линии рёбер — заданные плавные кривые (правка владельца: «везде линии должны быть плавные и чёткие, не должно быть корявости»): наклон крыла поперёк границы плато у узла (иначе линия пересечения «гуляет»); с какой ширины фаски плеча лента ведётся через линию C
GUB_V, GUB_N = (4.4, 3.2), (3.8, 3.0)                           # кромка хвоста — узкая фаска вдоль всей стенки хвоста, сверху и снизу: (высота на стенке, ширина в плане), мм; это медианы по лепной деке
X_UGL_PYAT = -21.3                                              # угол трапеции на дне у пятки — где сходятся три шва (по рисунку владельца: «тут должны так соединиться швы»)
U_PL = 1.22                                                     # у плеча грань у пятки кончается на своей образующей U_PL (в долях длины наклонной стенки): ребро между ней и боковой фаской — прямая
S_PYAT = 116.0                                                  # до этой длины по обводу низ у пятки — прямые грани, дальше нижняя фаска — плавная поверхность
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
# ---- скосы дна у пятки (правка владельца: линии там должны быть прямые). Поперёк у грифа — плоскость. Вдоль каждой наклонной стенки —
#      «скрученная» грань между двумя прямыми: нижним ребром стенки и прямой на дне. Её первая образующая — прямое ребро-стык с
#      поперечной плоскостью (от нижнего угла торца к углу трапеции на дне), последняя — поперёк стенки у плеча
PYF, o6 = ploskost(vnb & (X > -16) & (Y > 475.0) & (Y < 500.0) & (ZB > Z_DNO + 2.2), ZB, simmetr=True); kar_ = shapely.contains_xy(KARMAN, X, Y); Y_PYF = float((PYF[1] - PYF[0][2] * Z_DNO) / PYF[0][1])      # линия поперечного скоса на дне
kw_ = np.nonzero((la > 15) & (la < 100))[0]; W0 = Wst[kw_].mean(0); tW = np.linalg.svd(Wst[kw_] - W0)[2][0]; tW = tW if tW[1] > 0 else -tW; nW = np.array([tW[1], -tW[0]]); nW = nW if nW[0] > 0 else -nW      # наклонная стенка: направление от грифа к плечу и нормаль внутрь
A_w = W0 + ((Wst[0] - W0) @ tW) * tW; B_w = W0 + ((Wst[ks_(104)] - W0) @ tW) * tW; zA_ = float(zpl(*PYF, A_w[None])[0])                 # на прямой стенки: нижний угол торца и точка у плеча; высота поперечной плоскости в углу торца
mD = vnb & ~kar_ & (sbl > 8) & (sbl < 104) & (dst > 3.0) & (ZB > Z_DNO + 0.7) & (ZB - zpl(*PYF, XY).reshape(X.shape) > 0.4); pD = np.column_stack([X[mD], Y[mD]]); zD_ = ZB[mD]
kr2 = lambda u_, v_: u_[..., 0] * v_[..., 1] - u_[..., 1] * v_[..., 0]


def skos_ut(q, pp):
    """параметры (u вдоль стенки, t поперёк) точки плана на грани с углами: торец A_w, плечо B_w, на дне (q0, Y_PYF) и B_w + q2·nW"""
    a_ = A_w; b_ = B_w - A_w; c_ = np.array([q[0], Y_PYF]) - A_w; d_ = (B_w + q[2] * nW - np.array([q[0], Y_PYF])) - b_; qq = pp - a_; k2 = -kr2(b_, d_); k1 = kr2(qq, d_[None]) - kr2(b_, c_); k0 = kr2(qq, c_[None])
    with np.errstate(all="ignore"):
        dsk = np.sqrt(np.maximum(k1 * k1 - 4 * k2 * k0, 0.0)); kor = [(-k1 + dsk) / (2 * k2), (-k1 - dsk) / (2 * k2)] if abs(k2) > 1e-9 else [-k0 / k1, -k0 / k1]; luch = []
        for u in kor:                                                                               # из двух решений — то, что на «своём» листе поверхности (где она не вывернута) и над которым точка действительно лежит
            w_ = c_[None] + u[:, None] * d_[None]; t = ((qq - u[:, None] * b_[None]) * w_).sum(1) / (w_ * w_).sum(1); yak = kr2(b_[None] + t[:, None] * d_[None], w_); luch.append((u, t, (yak * kr2(b_, c_ + 0.5 * d_) > 0) & (dsk > 0) | (abs(k2) <= 1e-9)))
    vyb = luch[0][2] | ~luch[1][2]; u = np.where(vyb, luch[0][0], luch[1][0]); t = np.where(vyb, luch[0][1], luch[1][1]); ok = np.where(vyb, luch[0][2], luch[1][2]); return np.where(ok, u, np.nan), np.where(ok, t, np.nan)


def skos_z(q, pp):
    u, t = skos_ut(q, pp); return (1 - t) * (zA_ + u * (q[1] - zA_)) + t * Z_DNO, u, t


qS = least_squares(lambda q: skos_z(q, pD)[0] - zD_, [-18.0, -23.0, 29.0], loss="soft_l1", f_scale=0.3).x; o7s = float(np.abs(skos_z(qS, pD)[0] - zD_).mean())      # свободная подгонка: где лежит прямая грани на дне
# угол трапеции — на этой прямой, в точке X_UGL_PYAT (как нарисовал владелец); поперечная плоскость проводится от нижнего ребра торца через этот угол
E1_ = B_w + qS[2] * nW; Y_SV = Y_PYF; Y_PYF = float(Y_PYF + (X_UGL_PYAT - qS[0]) * (E1_[1] - Y_PYF) / (E1_[0] - qS[0])); zf_ = float(zpl(*PYF, np.array([[0.0, 470.0]]))[0]); kf_ = (Z_DNO - zf_) / (Y_PYF - 470.0)
nf_ = np.array([0.0, kf_, -1.0]); PYF = (nf_ / np.linalg.norm(nf_), float((kf_ * 470.0 - zf_) / np.linalg.norm(nf_))); zA_ = float(zpl(*PYF, A_w[None])[0]); qS[0] = X_UGL_PYAT
mF_ = vnb & (X > -16) & (Y > 475.0) & (Y < 500.0) & (ZB > Z_DNO + 2.2); o6 = float(np.abs(zpl(*PYF, np.column_stack([X[mF_], Y[mF_]])) - ZB[mF_]).mean()); o7 = float(np.abs(skos_z(qS, pD)[0] - zD_).mean())
Lw_ = float(np.linalg.norm(B_w - A_w)); SK_U = (-0.35, U_PL); SK_T = (-0.3, 1.5)                             # грань тянется: за ребро-стык у торца; у плеча — до образующей U_PL (там она обрезана вертикальной плоскостью); за стенку и под дно                 # грань тянется: за ребро-стык у торца; у плеча — пока её ширина не сойдёт к 2,5 мм; за стенку и под дно


def skos_f(xy, zerk=False):
    """высота «скрученной» грани у пятки в точках плана (вне грани — глубоко внизу)"""
    with np.errstate(invalid="ignore"): z, u, t = skos_z(qS, np.atleast_2d(xy) * ([-1.0, 1.0] if zerk else [1.0, 1.0])); return np.where((u >= 0.0) & (u <= SK_U[1]) & (t >= SK_T[0]) & (t <= SK_T[1]) & np.isfinite(z), z, -999.0)      # перед ребром-стыком грань не действует (во FreeCAD резак обрезан вертикальной плоскостью через это ребро)


def skos_t(u, t):
    d0 = A_w + u * (B_w - A_w); e0 = np.array([qS[0], Y_PYF]) + u * (B_w + qS[2] * nW - np.array([qS[0], Y_PYF])); return np.r_[(1 - t) * d0 + t * e0, (1 - t) * (zA_ + u * (qS[1] - zA_)) + t * Z_DNO]


PYAT_P = np.array([[skos_t(SK_U[0], SK_T[0]), skos_t(SK_U[0], SK_T[1])], [skos_t(SK_U[1], SK_T[0]), skos_t(SK_U[1], SK_T[1])]])                # четыре угла грани: во FreeCAD это линейчатая поверхность 1×1
_h = np.array([qS[0], Y_PYF]) - A_w; STYK_N = np.array([_h[1], -_h[0], 0.0]) / np.linalg.norm(_h); STYK_N = STYK_N if STYK_N[:2] @ (B_w - A_w) > 0 else -STYK_N; STYK_D = float(STYK_N[:2] @ A_w)      # вертикальная плоскость через ребро-стык: нормаль — в сторону плеча
_b, _c = B_w - A_w, np.array([qS[0], Y_PYF]) - A_w; _d = (B_w + qS[2] * nW - np.array([qS[0], Y_PYF])) - _b; _yak = [float(kr2(_b + t_ * _d, _c + u_ * _d)) for u_ in SK_U for t_ in SK_T]; assert min(_yak) * max(_yak) > 0, "грань у пятки вывернута на краях: сузить SK_U / SK_T"
with np.errstate(invalid="ignore"): zg_, ug_, tg_ = skos_z(qS, XY); pf_ = zpl(*PYF, XY); vt_ = vnb.ravel() & (tg_ > 0.03) & (tg_ < 0.97) & (pf_ > Z_DNO + 0.3)
P_("низ у пятки: поперечный скос — плоскость (точки лепной отходят в среднем на %.2f мм), её линия на дне y = %.1f; скосы вдоль наклонных стенок — грани между двумя прямыми (в среднем %.2f мм), линия на дне от угла трапеции (%.1f, %.1f) до (%.0f, %.0f) у плеча; ребро-стык с поперечным скосом прямое: перед ним грань ниже плоскости (не выше чем на %.3f мм), за ним — выше (не ниже чем на %.3f мм)" % (o6, Y_PYF, o7, qS[0], Y_PYF, (B_w + qS[2] * nW)[0], (B_w + qS[2] * nW)[1], max(0.0, float((zg_ - pf_)[vt_ & (ug_ < -0.02) & (ug_ > SK_U[0])].max(initial=0.0))), max(0.0, float((pf_ - zg_)[vt_ & (ug_ > 0.02) & (ug_ < 0.6)].max(initial=0.0)))))
NB = [DNO, SKZ, (SKZ[0] * ZER, SKZ[1]), PYF]; TON = [SVOD, SKOS, (SKOS[0] * ZER, SKOS[1])]; assert all(n[2] < 0 for n, d in NB + TON)
P_("плоскости по лепной деке: скат языка (точки отходят в среднем на %.2f мм), язык у хвоста (%.2f мм), задний скат дна (%.2f мм), свод тоннеля (%.2f мм), скос тоннеля (%.2f мм); дно на высоте %.2f" % (o4, o5, o1, o2, o3, Z_DNO))
niz0_f = lambda xy: np.maximum(np.maximum(np.max([zpl(n, d, np.atleast_2d(xy)) for n, d in NB], axis=0), np.min([zpl(n, d, np.atleast_2d(xy)) for n, d in TON], axis=0)), np.maximum(skos_f(xy), skos_f(xy, True)))      # низ из прямых граней (без плавной фаски)
# ===================================================================  4. линии верха, снятые с карты рёбер
yC = np.arange(692.0, 844.1, 1.0); xo = np.interp(yC, *C_OPORA); xC = greben(yC, xo - 4.5, xo + 4.5); pc = np.polyfit(yC - 770.0, xC, 3); xCk = lambda y: np.polyval(pc, np.asarray(y, float) - 770.0); Y_C1 = 844.0; kC1 = float(np.polyval(np.polyder(pc), Y_C1 - 770.0)); xCf = lambda y: np.where(np.asarray(y, float) <= Y_C1, xCk(np.minimum(np.asarray(y, float), Y_C1)), xCk(Y_C1) + kC1 * (np.asarray(y, float) - Y_C1))      # C: ребро между фаской плеча и крылом
P_("линия C (ребро фаски плеча): кубическая кривая; точки ребра лепной деки отходят от неё в среднем на %.2f мм, самое большое на %.2f мм" % (np.abs(xC - xCf(yC)).mean(), np.abs(xC - xCf(yC)).max()))
yR = np.arange(754.0, 866.1, 1.0); xR = greben(yR, np.full(len(yR), -66.0), np.full(len(yR), -52.5)); pr_ = np.linalg.lstsq(np.column_stack([yR - Y_PL, (yR - Y_PL) ** 2]), xR - KAN_X[1], rcond=None)[0]; xRf = lambda y: KAN_X[1] + pr_[0] * (np.asarray(y, float) - Y_PL) + pr_[1] * (np.asarray(y, float) - Y_PL) ** 2     # R: гребень крыла над «клыком»
yT = np.arange(758.0, 828.1, 1.0); xo = np.interp(yT, [748.0, 832.0], [-52.0, -42.0]); pt_ = np.polyfit(yT - 790.0, greben(yT, xo - 4.0, xo + 4.0, -1.0), 1); xTf = lambda y: np.polyval(pt_, np.asarray(y, float) - 790.0)   # T: край языка (подножие «клыка»)
yV = np.arange(840.0, 866.1, 1.0); xo = np.interp(yV, [836.0, 870.0], [-43.0, -48.0]); pv2 = np.polyfit(yV - 853.0, greben(yV, xo - 4.0, xo + 4.0, -1.0), 1); xVf = lambda y: np.polyval(pv2, np.asarray(y, float) - 853.0)   # ложбина за остриём «клыка»
xNa = lambda y: xTf(y) + (KAN_X[1] - xTf(Y_PL)) * np.exp(-(np.asarray(y, float) - Y_PL) / 15.0)      # подножие «клыка» от узла до его острия: край языка (так же идёт канавка контура вставки)
_x0, _k0, _x1, _k1 = float(xNa(830.0)), float(xNa(830.5) - xNa(829.5)), float(xVf(880.0)), float(pv2[0])


def x_vn(y):
    """подножие обрыва — одна плавная линия: край языка до y = 830, дальше плавной дугой к ложбине у хвоста (раньше — ломаная из двух прямых)"""
    y = np.asarray(y, float); t = np.clip((y - 830.0) / 50.0, 0.0, 1.0); h = (2 * t ** 3 - 3 * t ** 2 + 1) * _x0 + (t ** 3 - 2 * t ** 2 + t) * _k0 * 50.0 + (-2 * t ** 3 + 3 * t ** 2) * _x1 + (t ** 3 - t ** 2) * _k1 * 50.0
    return np.where(y <= 830.0, xNa(np.minimum(y, 830.0)), np.where(y >= 880.0, _x1 + _k1 * (y - 880.0), h))


P_("линии рёбер — заданные кривые: гребень над «клыком» — дуга из узла (точки гребня лепной деки отходят от неё в среднем на %.2f мм, самое большое на %.2f мм); линия C за y = %.0f продолжена по касательной" % (np.abs(xR - xRf(yR)).mean(), np.abs(xR - xRf(yR)).max(), Y_C1))
P_("гребень над «клыком»: x = %.1f (y = 760) … %.1f (y = 860); край языка: x = %.1f (y = 760) … %.1f (y = 830); сходятся в остриё на y ≈ %.0f" % (xRf(760), xRf(860), xTf(760), xTf(830), float(np.arange(700, 760, 0.5)[np.argmin(np.abs(xRf(np.arange(700, 760, 0.5)) - xTf(np.arange(700, 760, 0.5))))])))
wC = np.full(NS, np.nan)                                                                            # ширина фаски плеча на станциях: где станция пересекает линию C (до острия — отрицательная)
for k in range(NS):
    if not (150.0 <= la[k] <= S_UG + 30): continue
    dd = np.arange(-12.0, 40.0, 0.05); P2 = Wst[k] + np.outer(dd, E2[k]); f = P2[:, 0] - xCf(P2[:, 1]); j = np.nonzero(f[:-1] * f[1:] <= 0)[0]
    if len(j): wC[k] = dd[j[0]] + 0.05 * f[j[0]] / (f[j[0]] - f[j[0] + 1])
k_os = [k for k in range(NS) if np.isfinite(wC[k]) and wC[k] > 0][0]; S_OS = float(la[k_os]); P_("фаска плеча: линия C выходит из стенки (остриё) на длине по обводу %d мм (y = %.0f), самая большая ширина %.1f мм, у угла хвоста %.1f мм" % (S_OS, Wst[k_os][1], np.nanmax(wC), wC[ks_(S_UG)]))
# ===================================================================  5. крыло и обрыв «клыка»: плавные поверхности высот по точкам лепной деки
UZEL = np.array([KAN_X[1], Y_PL]); v_pl = lambda p: np.atleast_2d(p)[:, 1] <= Y_PL                # узел у начала «клыка»: здесь сходятся граница плато, контур вставки, линия соединения, излом языка и сам «клык»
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
KR0 = setka(np.arange(-154.0, -27.9, HG), np.arange(460.0, 890.1, HG), [(X[M], Y[M], Z[M], 1.0), (X[vnut], Y[vnut], z_vn, 0.25)], L_SGL); F0f, _ = na_karte(KR0, 999.0)        # первый проход: крыло только по точкам лепной деки — чтобы узнать, где и под каким углом идёт граница плато выше узла


def gran_plato(y):
    r = F0f[iy(y)] - PLATO; j = [j for j in range(ix(-100.0), ix(-55.0)) if r[j] < 0 <= r[j + 1]][-1]; return xs[j] + HK * (-r[j]) / (r[j + 1] - r[j])


yb_ = np.arange(B_PRYAMO_Y - 55.0, B_PRYAMO_Y - 9.9, 1.0); pb_ = np.polyfit(yb_, [gran_plato(y_) for y_ in yb_], 1); B0 = np.array([np.polyval(pb_, B_PRYAMO_Y - 10.0), B_PRYAMO_Y - 10.0]); k0_ = np.array([pb_[0], 1.0]); k0_ /= np.linalg.norm(k0_);      # выше по ходу граница плато у лепной деки прямая: заданная кривая продолжает эту прямую и одной дугой уходит к узлу
LB = float(np.linalg.norm(UZEL - B0)); k1_ = (UZEL - B0) / LB
tb_ = np.linspace(0, 1, 61)[:, None]; B_KR = (2 * tb_ ** 3 - 3 * tb_ ** 2 + 1) * B0 + (tb_ ** 3 - 2 * tb_ ** 2 + tb_) * k0_ * LB + (-2 * tb_ ** 3 + 3 * tb_ ** 2) * UZEL + (tb_ ** 3 - tb_ ** 2) * k1_ * LB      # конец границы плато: плавная, почти прямая кривая от её хода у талии к узлу
bl = LineString(B_KR); r_b = shapely.distance(shapely.points(XY), bl).reshape(X.shape); r_u = np.hypot(X - UZEL[0], Y - UZEL[1]); snar = shapely.contains_xy(bl.buffer(7.5, single_sided=True), X, Y); vnu = shapely.contains_xy(bl.buffer(-7.5, single_sided=True), X, Y)
if not snar[iy(float(B_KR[30][1]) + 3.0), ix(float(B_KR[30][0]) - 3.0)]: snar, vnu = vnu, snar                                              # какая сторона кривой наружная (к стенке и хвосту)
u1 = r_b <= 0.6                                                                                     # на самой кривой крыло на высоте плато,
u2 = snar & (r_b >= 2.6) & (r_b <= 7.0) & (r_u <= 28.0) & (Y < 750.0)                                # у самого узла снаружи от неё — полого вниз (выше наклон задают точки лепной деки),
u3 = vnu & (r_b >= 2.5) & (r_b <= 7.0) & (Y < 747.0) & (r_u <= 28.0)                                                 # внутри (над плато) — выше плато,
u4 = (np.abs(Y - Y_PL - 0.25) <= 1.25) & (X >= -75.0) & (X <= UZEL[0] - 2.0)                          # перед линией конца плато крыло ещё ниже плато: гребень начинает расти только от узла,
u5 = r_u <= 1.0                                                                                      # в самом узле — на волос ниже плато (чтобы не осталось ступеньки-крошки)
# у самой кривой крыло пересекает плато с заданным наклоном (у талии — как у лепной деки, к узлу — S_GR): при пологом пересечении линия границы «гуляет» от сотых долей миллиметра по высоте
xb_ = gran_plato(B_PRYAMO_Y - 10.0); s0_ = float(np.clip((PLATO - F0f[iy(B_PRYAMO_Y - 10.0), ix(xb_ - 2.0)]) / 2.0, S_GR, 0.8)); us = snar & (r_b > 0.6) & (r_b <= 1.6) & (Y < Y_PL - 0.5) & (r_u > 2.0); ui = vnu & (r_b > 0.6) & (r_b <= 1.6) & (Y < Y_PL - 0.5) & (r_u > 2.0)
nak_ = lambda m_: s0_ + (S_GR - s0_) * shapely.line_locate_point(bl, shapely.points(X[m_], Y[m_]), normalized=True)
dl_ = shapely.line_locate_point(bl, shapely.points(XY)).reshape(X.shape); gr3 = []                 # в начале кривой условия включаются постепенно (на первых 15 мм): иначе там, где кончается «естественная» граница и начинается заданная, остаётся излом
for l0_, l1_, kf_ in ((0.0, 3.0, 0.03), (3.0, 6.0, 0.12), (6.0, 9.0, 0.3), (9.0, 12.0, 0.55), (12.0, 15.0, 0.8), (15.0, 999.0, 1.0)):
    pol_ = (dl_ >= l0_) & (dl_ < l1_)
    for m_, zn_, w_ in ((u1, 0.0, 10.0), (us, -1.0, 6.0), (ui, 1.0, 6.0)):
        mm_ = m_ & pol_
        if mm_.any(): gr3.append((X[mm_], Y[mm_], PLATO + zn_ * nak_(mm_) * r_b[mm_], w_ * kf_))
KRL = setka(np.arange(-154.0, -27.9, HG), np.arange(460.0, 890.1, HG), [(X[M], Y[M], Z[M], 1.0), (X[vnut], Y[vnut], z_vn, 0.25)] + gr3 + [(X[u2], Y[u2], PLATO - S_GR * 2.6 - 0.07 * (r_b[u2] - 2.6), 1.0), (X[u3], Y[u3], PLATO + 0.4, 1.0),
                                                                        (X[u4], Y[u4], PLATO - 0.05 - 0.03 * (UZEL[0] - X[u4]), 2.0), (X[u5], Y[u5], PLATO - 0.06, 8.0)], L_SGL)
Ff, F_ = na_karte(KRL, 999.0); e_ = (Ff - Z)[M]                                                       # правее сетки (середина деки) крыла нет
P_("крыло: %d×%d узлов через %.0f мм; от точек лепной деки (%.0f см² на половину) отходит в среднем на %.3f мм, 95 %% ближе %.2f мм, самое большое %.2f мм" % (KRL["P"].shape[0], KRL["P"].shape[1], HG, M.sum() * HK * HK / 100, np.abs(e_).mean(), np.percentile(np.abs(e_), 95), np.abs(e_).max()))
P_("  в узле у «клыка» крыло на %.3f мм от плато" % float(F_(UZEL)[0] - PLATO))
# ---- обрыв «клыка»: от гребня крыла вниз к языку вставки; за остриём «клыка» — к ложбине
MG = vn & (Y >= 758.0) & (Y <= 868.0) & (X > xRf(Y) + 2.0) & (X < x_vn(Y) - 2.0) & ~m_br
gv = vn & (X > x_vn(Y) + 5.0) & (X <= 1.5) & (Y >= 729.0) & RED; gs = (X < xRf(Y) - 5.0) & (X >= -73.0) & (Y >= 729.0) & (Ff < 900) & RED          # подсказки: внутри — ниже языка, снаружи — выше крыла
yg_ = np.arange(Y_PL + 3.0, 885.6, 0.5); gr_ = np.column_stack([xRf(yg_), yg_]); pd_ = np.column_stack([x_vn(yg_), yg_])      # обрыв проходит через гребень на самом крыле и через подножие на самом языке: рёбра «клыка» в плане — точно заданные кривые
KLK = setka(np.arange(-74.0, 2.1, HGK), np.arange(728.0, 892.1, HGK), [(X[MG], Y[MG], Z[MG], 1.0), (X[u5], Y[u5], PLATO, 5.0), (gr_[:, 0], gr_[:, 1], F_(gr_), 20.0), (pd_[:, 0], pd_[:, 1], yaz_f(pd_), 20.0), (gr_[:, 0] - 1.5, gr_[:, 1], F_(gr_ - [1.5, 0.0]) + 0.6, 2.0), (pd_[:, 0] + 1.5, pd_[:, 1], yaz_f(pd_ + [1.5, 0.0]) - 0.6, 2.0), (X[gv], Y[gv], yaz_f(np.column_stack([X[gv], Y[gv]])) - 0.4 * (X[gv] - x_vn(Y[gv])), 0.25), (X[gs], Y[gs], Ff[gs] + 0.4 * (xRf(Y[gs]) - X[gs]), 0.25)], L_SGK)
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
k1 = ks_(S_L1); k2 = ks_(S_L2); K0 = ks_(S_OS - 10.0); zw = np.zeros(NS); mw = np.zeros(NS)      # лента идёт от станции K0 (чуть раньше острия) к хвосту
for k in range(K0, k1 + 1):                                                                         # у талии лента идёт по полочке самого крыла, но круче неё на dm: пересекает крыло по линии C. До острия (wC < 0) она поэтому выше тела
    w = float(wC[k]); dm = DM1 + (DM0 - DM1) * float(np.exp(-max(w, 0.0) / 3.0)); d2 = max(w, 2.0); f1, f2, f0 = F_(Wst[k] + E2[k] * 0.3)[0], F_(Wst[k] + E2[k] * d2)[0], F_(Wst[k])[0]
    mw[k] = (f2 - f1) / (d2 - 0.3) + dm; zw[k] = f0 - dm * w + 0.03 * max(0.0, S_OS - la[k])
# ---- лента проходит через линию C на самом крыле: ребро фаски плеча в плане — точно заданная кривая (кубическая, у хвоста — её касательная), без извилин от стыковки кусков.
#      У хвоста лента идёт прямо, сквозь стенку хвоста: угол хвоста она не огибает (веер вокруг угла торчал «рогом»)
tb = Wst[kb + 1] - Wst[kb - 1]; tb /= np.linalg.norm(tb); NV = 32                                 # за последней станцией лента продолжена по прямой вдоль стенки бока: NV шагов
WL = np.vstack([Wst[K0:kb + 1], Wst[kb] + np.outer(SHAG * np.arange(1, NV + 1), tb)]); EL = np.vstack([E2[K0:kb + 1], np.repeat(E2[kb][None], NV, 0)]); sL = np.r_[la[K0:kb + 1], la[kb] + SHAG * np.arange(1, NV + 1)]; NL = len(WL); zst = np.zeros(NL); mst = np.zeros(NL); ikb = kb - K0; wCs = np.full(NL, np.nan)
for i in range(NL):                                                                                 # ширина до линии C на каждой станции ленты
    k = K0 + i
    if k <= kb: wCs[i] = wC[k]; continue
    dd = np.arange(-12.0, 40.0, 0.05); P2 = WL[i] + np.outer(dd, EL[i]); f = P2[:, 0] - xCf(P2[:, 1]); j = np.nonzero(f[:-1] * f[1:] <= 0)[0]
    if len(j): wCs[i] = dd[j[0]] + 0.05 * f[j[0]] / (f[j[0]] - f[j[0] + 1])
nak_z = (zLs[-1] - zLs[-9]) / (la[kb] - la[kb - 8]); zC_ = np.full(NL, np.nan)
for i in range(NL):
    k = K0 + i                                                                                      # высота ребра на стенке: у талии — по полочке крыла, дальше — по лепной деке (сглажено), за последней станцией — по прямой
    if k <= k1: zst[i] = zw[k]
    elif k < k2: t = ss_((la[k] - la[k1]) / (la[k2] - la[k1])); zst[i] = zw[k1] + (zLs[k2 - ka] - zw[k1]) * t
    elif k <= kb: zst[i] = zLs[k - ka]
    else: zst[i] = zLs[-1] + nak_z * (sL[i] - la[kb])
    if np.isfinite(wCs[i]) and wCs[i] > W_C0:                                                       # наклон: через точку линии C на крыле
        zc = float(F_(WL[i] + EL[i] * wCs[i])[0]); zc = zc if zc < 900.0 else 2 * zC_[i - 1] - zC_[i - 2]; zC_[i] = zc; mst[i] = (zc - zst[i]) / wCs[i]
    else: mst[i] = mw[k]                                                                            # у самого острия — по полочке крыла, чуть круче неё
dkl = np.zeros(NL); wCl = np.full(NL, np.nan)
for i in range(NL):                                                                                 # где лента встречает верх (это ребро C) и докуда её вести
    k = K0 + i; dd = np.arange(-0.5, 45.0, 0.1); v0 = verh0(WL[i] + np.outer(dd, EL[i])); f = zst[i] + mst[i] * dd - v0; est = v0 < 900.0
    if k <= k1 and wC[k] <= 0.0:                                                                    # до острия: вся короткая лента должна быть над телом
        sel = dd <= 1.2; zst[i] += max(0.0, 0.1 - float(f[sel].min())); dkl[i] = 1.2; continue
    j = np.nonzero((f[:-1] < 0) & (f[1:] >= 0) & (dd[1:] > 0.05) & est[:-1] & est[1:])[0]
    if len(j): wCl[i] = dd[j[0]] + 0.1 * (-f[j[0]]) / (f[j[0] + 1] - f[j[0]])
    zap = float(np.clip(1.5 + 1.5 * (sL[i] - (S_L1 - 14.0)) / 14.0, 1.5, 3.0)) if sL[i] <= S_L1 else float(np.clip(3.0 + 5.0 * (sL[i] - S_L1) / (S_L2 - S_L1), 3.0, 8.0))
    w0 = wCl[i] if np.isfinite(wCl[i]) else (max(float(np.nan_to_num(wC[k], nan=0.0)), 0.0) if k <= kb else float(dkl[i - 1] - zap)); nizhe = np.nonzero((dd > w0 + 0.4) & (f < 0.05) & est)[0]; dkl[i] = min(w0 + zap, (dd[nizhe[0]] - 0.2) if len(nizhe) else 99.0)      # за ребром лента должна оставаться над телом
per2 = 0
for i in range(NL - 1):
    a_, b_, c_, d_ = WL[i] - EL[i] * 4, WL[i] + EL[i] * (dkl[i] + 2.0), WL[i + 1] - EL[i + 1] * 4, WL[i + 1] + EL[i + 1] * (dkl[i + 1] + 2.0); per2 += int(kr(b_ - a_, c_ - a_) * kr(b_ - a_, d_ - a_) < 0 and kr(d_ - c_, a_ - c_) * kr(d_ - c_, b_ - c_) < 0)
if per2: raise RuntimeError("станции пересекаются на ширине ленты фаски плеча (%d раз) — увеличить SIG_N" % per2)


def klin(Wk, Ek, z0, m, dk, verh):
    """резак-клин ленты для FreeCAD: в каждой станции треугольник «всё, что снаружи фаски»"""
    T = np.zeros((len(Wk), 3, 3))
    for i in range(len(Wk)):
        a = np.array([-2.0, z0[i] - 2.0 * m[i]]); b = np.array([dk[i], z0[i] + m[i] * dk[i]]); c = np.array([-3.0, (max(a[1], b[1]) + 6.0) if verh else (min(a[1], b[1]) - 6.0)])
        for j, pt in enumerate((a, b, c)): T[i, j] = [Wk[i][0] + pt[0] * Ek[i][0], Wk[i][1] + pt[0] * Ek[i][1], pt[1]]
    return T


def lenta_tri(T):
    """лента по её станциям — как функция высоты в плане (вне ленты — маска)"""
    n_ = len(T); tri = []
    for i in range(n_ - 1): tri += [[i, i + 1, n_ + i + 1], [i, n_ + i + 1, n_ + i]]
    return mtri.LinearTriInterpolator(mtri.Triangulation(np.r_[T[:, 0, 0], T[:, 1, 0]], np.r_[T[:, 0, 1], T[:, 1, 1]], np.array(tri)), np.r_[T[:, 0, 2], T[:, 1, 2]])


KV = klin(WL, EL, zst, mst, dkl, True); LENi = lenta_tri(KV); lenta_f = lambda p: LENi(np.atleast_2d(p)[:, 0], np.atleast_2d(p)[:, 1]).filled(999.0); V1 = np.minimum(verh0(XY), lenta_f(XY)).reshape(X.shape)      # верх с фаской плеча, ещё без кромки хвоста
iC = [i for i in range(NL) if np.isfinite(wCl[i])]; dd_ = np.arange(-0.5, dkl[0], 0.1)
P_("лента фаски плеча: ребро C начинается на длине по обводу %d мм; ширина фаски до %.1f мм; ребро на стенке на высоте %.1f…%.1f мм; в начале лента выше тела на %.2f мм" % (sL[iC[0]], np.nanmax(wCl[:ikb + 1]), zst[iC[0]:ikb + 1].min(), zst[iC[0]:ikb + 1].max(), float((zst[0] + mst[0] * dd_ - verh0(WL[0] + np.outer(dd_, EL[0]))).min())))
iv_ = [i for i in iC if np.isfinite(wCs[i]) and wCs[i] > W_C0 and (WL[i] + EL[i] * wCs[i])[1] < 858.0]; P_("ребро фаски плеча: лента ведётся через заданную линию C на крыле — в плане ребро идёт точно по ней (настоящее пересечение ленты с крылом отходит от линии не больше чем на %.3f мм); наклон ленты %.0f…%.0f°; у хвоста лента идёт прямо, сквозь стенку хвоста" % (max(abs(wCl[i] - wCs[i]) for i in iv_), np.degrees(np.arctan(min(mst[i] for i in iv_))), np.degrees(np.arctan(max(mst[i] for i in iv_)))))
# ===================================================================  6а. канавки-швы на верху: контур вставки и линия соединения (где встречаются детали; глубина — от самой поверхности)


def skruglit(pts, r):
    """ломаная со скруглёнными углами (дуги радиуса r)"""
    pts = [np.array(q, float) for q in pts]; out = [pts[0]]
    for a_, b_, c_ in zip(pts[:-2], pts[1:-1], pts[2:]):
        u, v = (a_ - b_) / np.linalg.norm(a_ - b_), (c_ - b_) / np.linalg.norm(c_ - b_); fi = np.arccos(np.clip(u @ v, -1, 1)); tl = r / np.tan(fi / 2); cen = b_ + (u + v) / np.linalg.norm(u + v) * r / np.sin(fi / 2)
        a0, a1 = np.arctan2(*(b_ + u * tl - cen)[::-1]), np.arctan2(*(b_ + v * tl - cen)[::-1]); da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        out += [cen + r * np.array([np.cos(a0 + da * t), np.sin(a0 + da * t)]) for t in np.linspace(0, 1, 9)]
    return np.array(out + [pts[-1]])


yk = np.arange(Y_PL + 4.0, 830.1, 6.0); KAN_VST = np.vstack([skruglit([(KAN_X[0], 462.0), (KAN_X[0], KAN_Y[0]), (KAN_X[1], KAN_Y[1]), tuple(UZEL)], KAN_R), np.column_stack([xTf(yk) + (UZEL[0] - xTf(Y_PL)) * np.exp(-(yk - Y_PL) / 15.0), yk])])   # контур вставки: от грифа с изломом до узла и дальше по подножию «клыка» до его острия
W_OS = Wst[k_os]; tb_ = np.linspace(0, 1, 41)[:, None]; KAN_SOED = (1 - tb_) ** 2 * W_OS + 2 * tb_ * (1 - tb_) * np.array(V_UPR, float) + tb_ ** 2 * UZEL; KAN_SOED = np.vstack([KAN_SOED[0] + (KAN_SOED[0] - KAN_SOED[1]) / np.linalg.norm(KAN_SOED[0] - KAN_SOED[1]) * 3.0, KAN_SOED])   # линия соединения: плавная дуга от острия фаски плеча у талии к узлу (начало — чуть за стенкой)


def berega(linia, h, shag=1.5):
    """два «берега» канавки: осевая линия, пересчитанная через shag мм и сдвинутая на ±h по нормали (во FreeCAD каждый берег — одна плавная кривая)"""
    q, _ = po_dline(np.asarray(linia, float), shag); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]]); return q + n * h, q - n * h


pol_vst = LineString(KAN_VST).buffer(KAN_SH / 2, cap_style=2, join_style=1, resolution=6); pol_soed = LineString(KAN_SOED).buffer(KAN_SH / 2, cap_style=2, join_style=1, resolution=6)
k_vst = shapely.contains_xy(pol_vst, X, Y); k_soed = shapely.contains_xy(pol_soed, X, Y)
P_("канавки-швы %.1f × %.1f мм: контур вставки %.0f мм на сторону (у грифа x = %.1f, излом на y = %.0f…%.0f, дальше x = %.1f до узла и по подножию «клыка»); линия соединения %.0f мм — от острия у талии (%.0f, %.0f) к узлу (%.1f, %.0f)" % (KAN_SH, KAN_GL, LineString(KAN_VST).length, KAN_X[0], KAN_Y[0], KAN_Y[1], KAN_X[1], LineString(KAN_SOED).length, W_OS[0], W_OS[1], UZEL[0], UZEL[1]))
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
mb = binary_erosion(vnb & (ZB > Z_DNO + 0.7) & (dst >= 2.5) & (Y > 472.5) & (sbl >= S_PYAT) & (sbl <= S_N0) & (X <= 0.2) & ~kar_, structure=KRUG); mb &= ~((Y > 790.0) & (dst > np.interp(sbl, la, wE) - 2.0)); lab_, _ = label(mb); MB = np.isin(lab_, np.nonzero(np.bincount(lab_.ravel()) > 1500)[0][1:])      # точки боковой фаски: выше дна, без кромок; у заднего ската — только сама фаска
# ---- у хвоста боковая фаска — плоскость (у лепной деки она плоская с точностью до сотых): за длиной S_N0 поверхность продолжена этой плоскостью прямо, сквозь стенку хвоста. Угол хвоста она не огибает — веер вокруг угла и торчал «рогом»
kq = ks_(S_N0); mq = MB & (sbl >= S_N0 - 20.0); Aq = np.column_stack([X[mq], Y[mq], np.ones(mq.sum())]); PLN = np.linalg.lstsq(Aq, ZB[mq], rcond=None)[0]; ostN = np.abs(Aq @ PLN - ZB[mq]); pln_f = lambda p: np.atleast_2d(p) @ PLN[:2] + PLN[2]
tq = Wst[kq + 1] - Wst[kq - 1]; tq /= np.linalg.norm(tq); nq = np.array([tq[1], -tq[0]]); aa, dq2 = np.meshgrid(np.arange(0.0, 66.1, 1.5), np.arange(-5.0, 30.1, 1.5), indexing="ij"); pu = Wst[kq] + aa.ravel()[:, None] * tq + dq2.ravel()[:, None] * nq
pu = pu[(pu[:, 1] <= 888.0) & (pu[:, 0] >= -154.0)]; uz = pln_f(pu); pol_pr = Polygon([Wst[kq] + a * tq + d * nq for a, d in ((-1.0, -7.0), (68.0, -7.0), (68.0, 32.0), (-1.0, 32.0))])      # опорные точки продолжения лежат на плоскости
# ---- ребро у плеча (где грань у пятки встречает боковую фаску) — в плане точная прямая. Грань у пятки обрезана вертикальной плоскостью через свою образующую U_PL и кончается
#      на линии, по которой эта плоскость режет боковую фаску: линия лежит на самой фаске, стык точный. До плоскости фаска идёт ниже грани, сама проходит рядом с образующей
hp = []
for du_, wt_ in ((0.0, 8.0), (-1.5, 6.0), (-3.0, 6.0), (-4.5, 6.0)):
    for t_ in np.arange(-0.12, 1.2001, 0.02): q3 = skos_t(U_PL + du_ / Lw_, t_); hp.append([q3[0], q3[1], q3[2] + 0.3 * du_, wt_])
hp = np.array(hp); pol_pl = Polygon([skos_t(U_PL + a / Lw_, b)[:2] for a, b in ((-6.0, -0.15), (1.5, -0.15), (1.5, 1.25), (-6.0, 1.25))]); v_pl2 = shapely.contains_xy(pol_pl, X, Y)
with np.errstate(invalid="ignore"): ufa_ = skos_ut(qS, XY)[0]; MB = MB & ~v_pl2 & ~(np.isfinite(ufa_) & (ufa_ < U_PL + 1.5 / Lw_)).reshape(X.shape)      # точки лепной деки — только за этим ребром
MBc = MB | v_pl2 | shapely.contains_xy(pol_pr, X, Y); rB = distance_transform_edt(~MBc) * HK; gb = vnb & ~MBc & (rB > 5.0) & (X <= 0.2) & RED; gz = niz0_f(np.column_stack([X[gb], Y[gb]])) - 0.5 - 0.45 * rB[gb]         # подсказки: под плоским дном поверхность фаски уходит ниже тела
zer2 = lambda a: np.r_[a, -a]; dv2 = lambda a: np.r_[a, a]
DNF = setka(np.arange(-156.0, 156.1, HGD), np.arange(458.0, 890.1, HGD), [(zer2(X[MB]), dv2(Y[MB]), dv2(ZB[MB]), 1.0), (zer2(X[gb]), dv2(Y[gb]), dv2(gz), 0.25), (zer2(pu[:, 0]), dv2(pu[:, 1]), dv2(uz), 15.0), (zer2(hp[hp[:, 3] > 7, 0]), dv2(hp[hp[:, 3] > 7, 1]), dv2(hp[hp[:, 3] > 7, 2]), 8.0), (zer2(hp[hp[:, 3] < 7, 0]), dv2(hp[hp[:, 3] < 7, 1]), dv2(hp[hp[:, 3] < 7, 2]), 6.0)], L_SGD)
Bf, B_ = na_karte(DNF, -999.0); e_ = (Bf - ZB)[MB]; niz1 = lambda p: np.maximum(niz0_f(p), B_(p))                                                                                                        # весь низ


def spl_tochki(S, px, py):
    """значения сплайновой поверхности высот в произвольных точках плана — точно, по самому сплайну (не по карте)"""
    A = BSpline(S["tu"], S["P"][:, :, 2], 3)(np.asarray(px, float)); return np.array([float(BSpline(S["tv"], A[i_], 3)(py[i_])) for i_ in range(len(px))])


Wp, Ep = skos_t(U_PL, 0.0), skos_t(U_PL, 1.0); ep_ = Ep[:2] - Wp[:2]; Lp_ = float(np.linalg.norm(ep_)); ep_ /= Lp_; xi_ = np.arange(-0.4 * Lp_, 1.7 * Lp_, 0.1); zc0 = spl_tochki(DNF, *(Wp[:2] + xi_[:, None] * ep_).T)
jb = np.nonzero((zc0[:-1] > Z_DNO) & (zc0[1:] <= Z_DNO) & (xi_[1:] > 0.5 * Lp_))[0][0]; xib = float(xi_[jb] + 0.1 * (zc0[jb] - Z_DNO) / (zc0[jb] - zc0[jb + 1])); tau_ = np.arange(SK_T[0], SK_T[1] + 1e-9, 0.005)      # где линия на фаске выходит на дно; шаг вдоль неё ~0,12 мм
pct = Wp[:2] + (tau_ * xib)[:, None] * ep_; R1 = np.column_stack([pct, spl_tochki(DNF, pct[:, 0], pct[:, 1])]); A3 = np.r_[A_w, zA_]; K3 = np.array([qS[0], Y_PYF, Z_DNO]); Hh = A3 + tau_[:, None] * (K3 - A3); R0 = Hh + SK_U[0] * (R1 - Hh)
spR = [make_interp_spline(tau_, R_, k=3) for R_ in (R0, R1)]; knR, kmR = np.unique(np.round(spR[0].t, 13), return_counts=True); n_p = np.array([-ep_[1], ep_[0]]); n_p = n_p if (A_w - Wp[:2]) @ n_p > 0 else -n_p; PL_N = np.r_[n_p, 0.0]; PL_D = float(n_p @ Wp[:2])
vn_ = (tau_ >= 0.0) & (tau_ <= 1.0); zr_ = np.array([skos_t(U_PL, t_)[2] for t_ in tau_[vn_]]); pz_ = pct[vn_] + 0.7 * n_p; with_ = spl_tochki(DNF, pz_[:, 0], pz_[:, 1]) - skos_z(qS, pz_)[0]
P_("ребро у плеча на дне: грань у пятки кончается на линии, по которой вертикальная плоскость через её образующую режет боковую фаску, — в плане это точная прямая от стенки до точки (%.1f, %.1f) на дне, длина %.1f мм; по высоте линия отходит от прямой образующей не больше чем на %.2f мм; в 0,7 мм перед ней фаска ниже грани на %.2f…%.2f мм" % (pct[vn_][-1][0], pct[vn_][-1][1], xib, float(np.abs(R1[vn_, 2] - zr_).max()), float(-with_.max()), float(-with_.min())))
P_("нижняя фаска: %d×%d узлов через %.0f мм; от точек лепной деки (%.0f см² на половину) отходит в среднем на %.3f мм, 95 %% ближе %.2f мм, самое большое %.2f мм; под дном её продолжение ниже дна не меньше чем на %.2f мм" % (DNF["P"].shape[0], DNF["P"].shape[1], HGD, MB.sum() * HK * HK / 100, np.abs(e_).mean(), np.percentile(np.abs(e_), 95), np.abs(e_).max(), float((niz0_f(np.column_stack([X[gb], Y[gb]])) - Bf[gb]).min())))
N0 = niz0_f(XY).reshape(X.shape); mpr = vnb & shapely.contains_xy(pol_pr, X, Y) & (Bf > N0 + 0.3); epr = np.abs(Bf - pln_f(XY).reshape(X.shape))[mpr]
P_("боковая фаска у хвоста: с длины по обводу %d мм она плоская (наклон %.1f°; точки лепной деки на последних 20 мм отходят от плоскости в среднем на %.3f мм, самое большое на %.2f мм) и дальше идёт прямо, сквозь стенку хвоста; в теле поверхность отходит от этой плоскости не больше чем на %.3f мм" % (S_N0, np.degrees(np.arctan(np.hypot(PLN[0], PLN[1]))), ostN.mean(), ostN.max(), float(epr.max()) if len(epr) else 0.0))
# ===================================================================  7а. кромка хвоста: узкая фаска вдоль всей стенки хвоста, сверху и снизу (у лепной деки — «рамка» хвоста)
# Кромка — это сам верх (низ), сдвинутый по высоте на «пандус» h·(1 − d/w), где d — расстояние от стенки хвоста в плане: у стенки срезано h, на расстоянии w кромка сходит на нет.
# Поэтому ребро кромки в плане — точная линия на расстоянии w от стенки (без волн на «клыке» и у тоннеля), а все рёбра верха и низа проходят через кромку не ломаясь.
# За углами хвоста стенка для этого счёта продолжена по прямой: на скруглении угла кромка сходит на нет.
kt = ks_(S_T0); selt = np.arange(kt, ks_(S_T0 + 48.0) + 1); c0_ = Wst[selt].mean(0); ts_ = np.linalg.svd(Wst[selt] - c0_)[2][0]; ts_ = ts_ if ts_[0] > 0 else -ts_; ns_ = np.array([ts_[1], -ts_[0]]); ot_ = np.abs((Wst - c0_) @ ns_); otk = float(ot_[selt].max()); YT = float(Wst[-1][1])
# опорная линия кромки: наклонная часть стенки хвоста — точная прямая (и её продолжение за угол), середина хвоста — прямая y = YT, между ними — скругление самой стенки
ks1 = max(k for k in range(kt, NS) if ot_[k] < 0.02 and Wst[k, 1] < YT - 0.5); km0 = min(k for k in range(ks1, NS) if YT - Wst[k, 1] < 2e-3); Qa = c0_ + ts_ * float((Wst[ks1] - c0_) @ ts_); Ma = np.array([Wst[km0, 0], YT])
pp = np.vstack([Qa - np.outer(SHAG * np.arange(6, 0, -1), ts_), Qa[None], Wst[ks1 + 1:km0], Ma[None], Ma + np.outer(SHAG * np.arange(1, 7), [1.0, 0.0])]); sp_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]; spp = make_interp_spline(sp_, pp, k=3)
tp = np.arange(sp_[6], sp_[len(pp) - 7], 0.02); Gp = spp(tp); Gpt = spp(tp, 1); Gpt /= np.linalg.norm(Gpt, axis=1)[:, None]; al = np.arange(125.0, 0.0, -0.02); Gs = Qa - al[:, None] * ts_; xm = np.arange(Ma[0], 0.0, 0.02); Gm = np.column_stack([xm, np.full(len(xm), YT)])
GLv = np.vstack([Gs, Gp, Gm]); GLt = np.vstack([np.repeat(ts_[None], len(Gs), 0), Gpt, np.repeat(np.array([[1.0, 0.0]]), len(Gm), 0)]); GAM = np.vstack([GLv, (GLv * [-1, 1])[::-1]]); GT = np.vstack([GLt, (GLt * [1, -1])[::-1]]); GN = np.column_stack([GT[:, 1], -GT[:, 0]]); derevo = cKDTree(GAM)


def d_tochno(p):
    """расстояние от опорной линии кромки (внутрь тела — плюс)"""
    p = np.atleast_2d(p); i = derevo.query(p)[1]; return np.einsum("ij,ij->i", p - GAM[i], GN[i])


# Расстояние берётся не напрямую, а одним сплайном по узлам через 2 мм (чётные координаты): все поверхности кромки строятся от одной и той же функции, и каждая заплатка
# (узлы через 1 мм) воспроизводит её точно. Тогда рёбра, пересекающие кромку, сходятся с её ребром в одной точке, а не «почти в одной» (иначе FreeCAD делает рёбра длиной в микрон).
xe = np.arange(-142.0, 142.1, 2.0); ye = np.arange(838.0, 892.1, 2.0); Xe, Ye = np.meshgrid(xe, ye, indexing="ij"); DSf = RectBivariateSpline(xe, ye, d_tochno(np.column_stack([Xe.ravel(), Ye.ravel()])).reshape(Xe.shape), kx=3, ky=3, s=0)


def d_hv(p):
    """расстояние от стенки хвоста в плане, мм (внутрь тела — плюс); за углами хвоста стенка продолжена по прямой; далеко от хвоста — 99"""
    p = np.atleast_2d(p); r = np.full(len(p), 99.0); m_ = (p[:, 1] >= 838.0) & (p[:, 1] <= 892.0) & (np.abs(p[:, 0]) <= 142.0)
    if m_.any(): r[m_] = DSf.ev(p[m_, 0], p[m_, 1])
    return r


def zaplata(xa, ya, baza, znak, R):
    """поверхность «база + znak·пандус» через узлы сетки 1 мм — резак кромки для FreeCAD. Границы заплаток — чётные, сетки баз (2 и 3 мм) и сетка расстояния в них укладываются: значения точные не только в узлах"""
    Xg, Yg = np.meshgrid(xa, ya, indexing="ij"); pg = np.column_stack([Xg.ravel(), Yg.ravel()]); return splajn(np.stack([Xg, Yg, (baza(xa, ya, pg) + znak * R(d_hv(pg))).reshape(Xg.shape)], axis=2), xa, ya)


def pl_sdvig(n, d, znak, hw, lin):
    """плоскость n·p = d, сдвинутая по высоте на znak·h·(1 − dl/w), где dl = lin[0]·x + lin[1]·y + lin[2] — расстояние от прямой стенки хвоста: снова плоскость"""
    A1, B1, C1 = -n[0] / n[2], -n[1] / n[2], d / n[2]; h_, w_ = hw; A1 -= znak * h_ / w_ * lin[0]; B1 -= znak * h_ / w_ * lin[1]; C1 += znak * h_ * (1.0 - lin[2] / w_); nn = np.array([-A1 * n[2], -B1 * n[2], n[2]]); L_ = float(np.linalg.norm(nn)); return nn / L_, float(C1 * n[2] / L_)


Rv = lambda d: GUB_V[0] * (1.0 - d / GUB_V[1]); Rn = lambda d: GUB_N[0] * (1.0 - d / GUB_N[1]); Dk = d_hv(XY).reshape(X.shape); Rvk = np.clip(Rv(Dk), 0.0, None); Rnk = np.clip(Rn(Dk), 0.0, None)
spl_z = lambda S: (lambda xa, ya, pg: znachenie(S, xa, ya)[:, :, 2].ravel()); pl_z = lambda n, d: (lambda xa, ya, pg: zpl(n, d, pg))
xa1 = np.arange(-138.0, -49.9, 1.0); ya1 = np.arange(844.0, 888.1, 1.0); GKR = zaplata(xa1, ya1, spl_z(KRL), -1.0, Rv)                     # кромка на крыле
xa2 = np.arange(-74.0, 2.1, 1.0); ya2 = np.arange(864.0, 888.1, 1.0); GKL = zaplata(xa2, ya2, spl_z(KLK), -1.0, Rv)                        # на обрыве «клыка» (над языком идёт его продолжение — оно ниже языка)
xa5 = np.arange(-74.0, 74.1, 1.0); jy = int(np.argmax([zpl(n, d, np.array([[0.0, 878.0]]))[0] for n, d in YAZ[0]])); GYP = zaplata(xa5, ya2, pl_z(*YAZ[0][jy]), -1.0, Rv)      # на языке вставки (у хвоста он — одна плоскость)
il = int(np.argmax([zpl(n, d, np.array([[-100.0, 870.0]]))[0] for n, d in NB])); xa3 = np.arange(-138.0, -39.9, 1.0); GDN = zaplata(xa3, ya1, pl_z(*NB[il]), 1.0, Rn)      # на заднем скате (его левая плоскость)
xa4 = np.arange(-138.0, -83.9, 1.0); ya4 = np.arange(846.0, 878.1, 1.0); GFD = zaplata(xa4, ya4, spl_z(DNF), 1.0, Rn)                       # на боковой фаске у угла
it_ = int(np.argmin([zpl(n, d, np.array([[-55.0, 878.0]]))[0] for n, d in TON])); ir_ = [i for i, (n, d) in enumerate(TON) if abs(n[0]) < 1e-9][0]; GTN = zaplata(xa5, ya2, pl_z(*TON[it_]), 1.0, Rn); GSV = zaplata(xa5, ya2, pl_z(*TON[ir_]), 1.0, Rn)      # на левом скосе тоннеля и на его своде
# на фаске плеча (у угла хвоста) стенка рядом прямая, расстояние до неё линейно: кромка там — та же лента, наклонённая на пандус (резак-клин со сдвинутыми полюсами)
lin_s = np.r_[ns_, -float(Qa @ ns_)]; SDV = np.array([-GUB_V[0] / GUB_V[1] * lin_s[0], -GUB_V[0] / GUB_V[1] * lin_s[1], GUB_V[0] * (1.0 - lin_s[2] / GUB_V[1])])      # пандус как a·x + b·y + c
N1 = niz1(XY).reshape(X.shape); VG = V1 - Rvk; NG = N1 + Rnk                                       # верх и низ с кромкой хвоста
dls = X * lin_s[0] + Y * lin_s[1] + lin_s[2]; LENm = lenta_f(XY).reshape(X.shape); m2 = vn & (Rvk > 0) & (LENm < verh0(XY).reshape(X.shape) - 1e-9) & (X < -90.0); assert m2.any(); e2 = float(np.abs(dls - Dk)[m2].max()); assert e2 < 1e-6, e2      # плоский резак работает только там, где его расстояние совпадает с общим
m5 = vn & (Y >= 864.0) & (X <= 0.0); assert (np.argmax([zpl(n, d, XY) for n, d in YAZ[0]], axis=0).reshape(X.shape)[m5] == jy).all(); m4 = vnb & (Dk < 8.0) & (X < -39.0) & (X > -138.0) & (Y >= 844.0); assert (np.argmax([zpl(n, d, XY) for n, d in NB], axis=0).reshape(X.shape)[m4] == il).all()
assert float(((LENm - Rv(dls)) - VG)[vn & (X <= 0.0) & (LENm < 900.0)].min()) > -1e-6; yy_, xx_ = np.nonzero(m2); ysl = (xs[xx_.min()] - 4.0, xs[xx_.max()] + 4.0, ys[yy_.min()] - 4.0, ys[yy_.max()] + 4.0)      # плоский резак кромки на фаске плеча нигде не опускается ниже верха; ящик вокруг места, где он работает
pr_ = np.column_stack([np.random.default_rng(1).uniform(-136.0, 0.0, 4000), np.random.default_rng(2).uniform(846.0, 886.0, 4000)]); e0 = float(np.abs(d_hv(pr_) - d_tochno(pr_))[np.abs(d_tochno(pr_)) < 8.0].max())      # насколько сплайн расстояния отходит от настоящего расстояния возле стенки
kg0 = ks_(458.0); hvl = np.array([verh0(Wst[k] + E2[k] * 0.05)[0] - zT[k] for k in range(kg0, NS)]); wvl = hvl / mT[kg0:]; hnl = np.array([REZ[k, 0] - niz0_f(Wst[k] + E2[k] * 0.05)[0] for k in range(kg0, NS)]); wnl = REZ[kg0:, 1]
P_("кромка хвоста: сверху %.1f × %.1f мм (высота на стенке × ширина в плане), снизу %.1f × %.1f мм; у лепной деки медианы — сверху %.2f × %.2f, снизу %.2f × %.2f мм. Наклонная часть стенки хвоста прямая с точностью %.3f мм (кромка считается от точной прямой); общий сплайн расстояния отходит от настоящего расстояния до стенки не больше чем на %.4f мм" % (GUB_V[0], GUB_V[1], GUB_N[0], GUB_N[1], np.median(hvl), np.median(wvl), np.median(hnl), np.median(wnl), otk, e0))
Cl = np.array([WL[i] + EL[i] * wCl[i] for i in iC if i >= ikb]); dC = d_hv(Cl); jv = np.nonzero((dC[:-1] > GUB_V[1]) & (dC[1:] <= GUB_V[1]))[0]; pCv = Cl[jv[0]] + (Cl[jv[0] + 1] - Cl[jv[0]]) * (dC[jv[0]] - GUB_V[1]) / (dC[jv[0]] - dC[jv[0] + 1]) if len(jv) else np.array([np.nan, np.nan])
yy = np.arange(830.0, 872.0, 0.05); An, Bn, Cn = PLN[0] + NB[il][0][0] / NB[il][0][2], PLN[1] + NB[il][0][1] / NB[il][0][2], PLN[2] - NB[il][1] / NB[il][0][2]; Nl = np.column_stack([-(Bn * yy + Cn) / An, yy]); dN = d_hv(Nl); jnn = np.nonzero((dN[:-1] > GUB_N[1]) & (dN[1:] <= GUB_N[1]))[0]; pCn = Nl[jnn[0]] if len(jnn) else np.array([np.nan, np.nan])
P_("углы хвоста: ребро фаски плеча (линия C) приходит на ребро кромки хвоста в точке (%.0f, %.0f) — %.0f мм по обводу; ребро боковой нижней фаски на заднем скате — прямая, приходит на ребро кромки в (%.0f, %.0f)" % (pCv[0], pCv[1], la[int(np.argmin(np.linalg.norm(Wst - pCv, axis=1)))] if np.isfinite(pCv[0]) else np.nan, pCn[0], pCn[1]))
# ===================================================================  8. резаки-клинья лент для FreeCAD: в каждой станции треугольник «всё, что снаружи фаски»; всё для FreeCAD — в файл


def krivye(T):
    """три кривые клина как сплайны с общими узлами (параметр — длина первой кривой): полюса и узлы"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T[:, 0], axis=0), axis=1))]; s /= s[-1]; sp = [make_interp_spline(s, T[:, j], k=3) for j in range(3)]
    kn, km = np.unique(np.round(sp[0].t, 13), return_counts=True); return np.stack([q.c for q in sp], axis=1), kn, km.astype(int)


out = dict(obvod=np.vstack([Wst, (Wst * [-1, 1])[-2::-1]]), SHAG=SHAG, PLATO=PLATO, Y_PL=Y_PL, pyatka_R0=spR[0].c, pyatka_R1=spR[1].c, pyatka_k=knR, pyatka_m=kmR.astype(int), plecho_n=PL_N, plecho_d=PL_D, styk_n=STYK_N, styk_d=STYK_D, kan_gl=KAN_GL, kan_vst=np.stack(berega(KAN_VST, KAN_SH / 2)), kan_soed=np.stack(berega(KAN_SOED, KAN_SH / 2)), uzel=UZEL)
Pp, kn, km = krivye(KV); out["klin_verh_P"] = Pp; out["klin_verh_k"] = kn; out["klin_verh_m"] = km
for nm, S in (("krylo", KRL), ("klyk", KLK), ("fdno", DNF), ("guba_krylo", GKR), ("guba_klyk", GKL), ("guba_dno", GDN), ("guba_fdno", GFD), ("guba_ton", GTN), ("guba_svod", GSV), ("guba_yaz", GYP)): out.update({nm + "_P": S["P"], nm + "_uk": S["uk"], nm + "_um": S["um"], nm + "_vk": S["vk"], nm + "_vm": S["vm"]})
for nm, sp in (("dno", NB), ("tonnel", TON), ("yaz_0", YAZ[0]), ("yaz_1", YAZ[1])): out[nm + "_n"] = np.array([n for n, d in sp]); out[nm + "_d"] = np.array([d for n, d in sp])
out.update(guba_lenta_sdvig=SDV, guba_lenta_yashchik=np.array(ysl), guba_v=np.array(GUB_V), guba_n=np.array(GUB_N))
# ---- швы между деталями (накладки вокруг короба, cad_4_nakladki.py): контур «бутылки» — ось канавки вставки и дальше по подножию обрыва до хвоста; линия соединения — от стенки у талии
#      к узлу и дальше поперёк к коробу. У каждого шва два берега на расстоянии зазора ZAZ_D
ZAZ_D = 0.3; yk2 = np.arange(836.0, 890.1, 6.0); SH_VST = np.vstack([KAN_VST, np.column_stack([x_vn(yk2), yk2])]); SH_SOED = np.vstack([KAN_SOED[0] + (KAN_SOED[0] - KAN_SOED[1]) / np.linalg.norm(KAN_SOED[0] - KAN_SOED[1]) * 70.0, KAN_SOED, [[-36.0, Y_PL]]])
out.update(shov_vst=np.stack(berega(SH_VST, ZAZ_D / 2, 1.0)), shov_soed=np.stack(berega(SH_SOED, ZAZ_D / 2, 1.0)), shov_zaz=ZAZ_D, hvost_y=YT, kan_x=np.array(KAN_X), kan_y=np.array(KAN_Y), z_dno=Z_DNO)
np.savez_compressed(os.path.join(H, "cad_dannye.npz"), **out)
# ===================================================================  9. проверка до FreeCAD: верх и низ, собранные из этих поверхностей, против лепной деки


VERH = VG.copy(); VERH = np.where(k_vst, np.minimum(VERH, yaz_f(XY).reshape(X.shape) - KAN_GL), VERH); VERH = np.where(k_soed, np.minimum(VERH, Ff - KAN_GL), VERH); VERH[~vn] = np.nan; otv = vn & (VERH - Z > 6.0); dv = (VERH - Z)[vn & ~otv]        # otv — отверстия в лепной деке (их в модели нет)
NIZ = NG.copy(); NIZ[~vnb] = np.nan; otn = vnb & (ZB - NIZ > 6.0); dn = (NIZ - ZB)[vnb & ~otn]
P_("ВЕРХ против лепной деки (по всей половине, вместе со скруглёнными кромками лепной): в среднем %.2f мм; 90 %% ближе %.2f мм, 99 %% ближе %.2f мм; выступает до %.2f мм, врезается до %.2f мм" % (np.abs(dv).mean(), np.percentile(np.abs(dv), 90), np.percentile(np.abs(dv), 99), dv.max(), -dv.min()))
P_("НИЗ против лепной деки: в среднем %.2f мм; 90 %% ближе %.2f мм, 99 %% ближе %.2f мм; выступает до %.2f мм, врезается до %.2f мм" % (np.abs(dn).mean(), np.percentile(np.abs(dn), 90), np.percentile(np.abs(dn), 99), -dn.min(), dn.max()))
verh_f = lambda p: np.minimum(verh0(p), lenta_f(p)) - np.clip(Rv(d_hv(p)), 0.0, None); niz_f = lambda p: niz1(p) + np.clip(Rn(d_hv(p)), 0.0, None)      # верх и низ целиком — как функции точки плана
zA = np.array([verh_f(Wst[k] + E2[k] * 0.05)[0] for k in range(NS)]); zD = np.array([niz_f(Wst[k] + E2[k] * 0.05)[0] for k in range(NS)])
Cx = np.array([np.r_[WL[i] + EL[i] * wCl[i], zst[i] + mst[i] * wCl[i]] for i in iC])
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
    for a in ax: a.set_xlim(-150, 2); a.set_ylim(884, 466); a.set_aspect("equal"); a.set_xticks(np.arange(-150, 1, 10)); a.set_yticks(np.arange(470, 885, 10)); a.grid(alpha=0.2, lw=0.3)
    plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_karta_%s.png" % nm), dpi=40); plt.close()
fig, a = plt.subplots(1, 1, figsize=(26, 6)); a.plot(Wst[:, 1], zA, "-", color="tab:red", lw=1.6, label="верхнее ребро стенки"); a.plot(Cx[:, 1], Cx[:, 2], "-", color="tab:orange", lw=1.2, label="ребро фаски плеча (линия C)"); a.plot(Wst[:, 1], zD, "-", color="tab:blue", lw=1.6, label="нижнее ребро стенки")
a.set_aspect("equal"); a.grid(alpha=0.3); a.legend(loc="center left", fontsize=8); a.set_title("вид сбоку (гриф слева, хвост справа): линии рёбер стенки"); plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_linii_sboku.png"), dpi=60); plt.close()
ks = [10, 30, 55, 80, 95, 106, 112, 118, 124, 130, 136, 145, 160, 175, 190, 205, 212, 218, 226, 240, 255, 265, 272, NS - 1]; fig, ax = plt.subplots(4, 6, figsize=(42, 26))
for a, k in zip(ax.ravel(), ks):
    q = PRF[k]; a.plot(q[:, 0] - dw[k], q[:, 1], "-", color="0.5", lw=2.4, label="лепная дека"); dd = np.arange(0.0, 62.0, 0.1); Pq = Wst[k] + np.outer(dd, E2[k]); zv = verh_f(Pq); zb_ = niz_f(Pq)
    a.plot(np.r_[dd[::-1], dd], np.r_[zb_[::-1], zv], "-", color="tab:red", lw=1.0, label="CAD-модель"); a.set_xlim(-4, 62); a.set_ylim(-48, 32); a.set_aspect("equal"); a.grid(alpha=0.3); a.set_title("станция %d: длина по обводу %d мм, точка (%.0f, %.0f)" % (k, la[k], obs[k][0], obs[k][1]))
ax[0, 0].legend(); plt.tight_layout(); plt.savefig(os.path.join(IMG, "cad_linii_secheniya.png"), dpi=42); plt.close()
P_("готово: cad_dannye.npz, %.0f с" % (time.time() - t00)); open(os.path.join(H, "cad_linii.txt"), "w", encoding="utf-8").write("\n".join(OTCH) + "\n")
