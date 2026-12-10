# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 2 (10.12.2026): «пояс» деки — боковые накладки и задняя крышка одной гладкой лентой.
# Владелец попросил собрать накладки «вектором», как кузов автомобиля: плавные линии и обтекаемые поверхности.
# Форма берётся с лепной деки (deka_polnaya.npz): пояс режется вертикальными плоскостями-станциями, каждое сечение
# сглаживается (рёбра получают радиус не меньше ~3,5 мм), вдоль пояса точки выстраиваются в ряды по ориентирам
# (гребень верхнего ребра, нижнее ребро стенки) — так рёбра остаются чёткими, а поверхность гладкой.
# Пояс загибается на верх деки на GUBA_V мм и заходит на дно на GUBA_N мм за линию владельца — как крыло у машины:
# все рёбра целиком на одной детали, а швы с верхними накладками и дном идут по пологим местам.
# Вход: deka_polnaya.npz (gladkie_1_deka.py), nakladki_vladelca.json. Выход: gladkie_poyas.npz, картинки img/gl_poyas_*.png.
# Запуск: python gladkie_2_poyas.py
import os, json, time, numpy as np, trimesh
from scipy.ndimage import gaussian_filter1d, grey_closing, maximum_filter1d
from scipy import sparse
from scipy.sparse.linalg import splu
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img")
T = 3.0          # толщина накладок, мм
GUBA_V = 7.0     # на сколько пояс загибается на верх: от гребня ребра по поверхности, поперёк ребра
GUBA_N = 5.0     # на сколько пояс заходит на дно за линию низа боковой накладки владельца
ZAPAS = 3.5      # запас «сырой» поверхности за линию реза (лишнее отрезается во FreeCAD)
SHAG = 2.2       # шаг станций вдоль пояса
SIG_UG = 1.8     # сглаживание сечения по углу касательной, мм (радиус ребра 90° выходит не меньше ~2,9 мм)
LAM_S = 0.3      # сглаживание вдоль пояса (Уиттекер по вторым разностям)
LAM_G = 300.0    # сглаживание линии шва на верху в плане (на углах хвоста шов плавно обходит угол, губа там шире)
HP = 0.15        # шаг точек в сечении
SIG_N = 3.0      # сглаживание нормалей вдоль сечения, мм: внутренняя поверхность у тугих рёбер получается округлой, без складок
t00 = time.time()
dd_ = np.load(os.path.join(H, "deka_polnaya.npz")); mesh = trimesh.Trimesh(dd_["v"], dd_["f"], process=False)
SRC = json.load(open(os.path.join(H, "nakladki_vladelca.json"), encoding="utf-8"))


def svarit(V, F, dop=0.6):
    V = np.asarray(V, float); kuda = np.arange(len(V)); nov = []
    for i in range(len(V)):
        for j, k in enumerate(nov):
            if np.linalg.norm(V[i] - V[k]) < dop: kuda[i] = j; break
        else: kuda[i] = len(nov); nov.append(i)
    return V[nov], [[int(kuda[i]) for i in f] for f in F]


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
    """ломаная → точки с ровным шагом по длине"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / h))); l = np.linspace(0, s[-1], n + 1)
    return np.column_stack([np.interp(l, s, p[:, k]) for k in range(p.shape[1])]), l


def whit(Y, lam, w=None):
    """сглаживание Уиттекера по первой оси (штраф за вторые разности)"""
    Y = np.asarray(Y, float); n = Y.shape[0]; D = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n)); W = np.ones(n) if w is None else np.asarray(w, float)
    lu = splu((sparse.diags(W) + lam * (D.T @ D)).tocsc()); B = (Y.reshape(n, -1) * W[:, None]); return lu.solve(B).reshape(Y.shape)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


VL = {k: svarit(v["v"], v["f"])[0] for k, v in SRC.items()}; bk = VL["Боковая накладка"]
TOP_I = [32, 28, 24, 20, 16, 12, 8, 7, 3]; BOT_I = [53, 51, 49, 47, 45, 42, 40, 38, 37]         # ряды вершин боковой накладки владельца: верх стенки и низ скоса, от грифа к хвосту
Pv = bk[TOP_I][:, :2]; Qv = bk[BOT_I][:, :2]
# ===================================================================  1. обвод деки в плане (на высоте z = −5, посередине стенки), сторона кнопок
sg = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, -5.0])[:, :, :2]
ob = luchi(sg, np.array([0.0, 690.0]), np.radians(np.linspace(263.5, 90.0, 9000))); ob = ob[np.isfinite(ob[:, 0])]; ob[-1, 0] = 0.0
HO = 0.25; ob, la = po_dline(ob, HO); NL = len(ob)
obz = np.vstack([ob, (ob * [-1, 1])[-2::-1]])                                                       # вместе с зеркальной половиной — чтобы сглаживание у оси было симметричным
tz = np.diff(obz, axis=0); ug = np.unwrap(np.arctan2(tz[:, 1], tz[:, 0])); ug = np.r_[ug, ug[-1]]
ugs = gaussian_filter1d(ug, 12.0 / HO, mode="nearest"); psi_n_ = ugs - np.pi / 2                    # нормаль внутрь = касательная, повёрнутая по часовой
psi_n = psi_n_[:NL]; nrm_tochno = (gaussian_filter1d(ug, 3.0 / HO, mode="nearest") - np.pi / 2)[:NL]   # почти точная нормаль стенки (для перекоса станции)


def na_obvode(P, Q):
    """где прямая через P и Q пересекает обвод (ближайшее к P пересечение): длина вдоль обвода"""
    s = (Q[0] - P[0]) * (ob[:, 1] - P[1]) - (Q[1] - P[1]) * (ob[:, 0] - P[0]); k = np.nonzero(s[:-1] * s[1:] <= 0)[0]
    if not len(k): raise RuntimeError("прямая не пересекает обвод")
    c = ob[k] + (ob[k + 1] - ob[k]) * (s[k] / (s[k] - s[k + 1]))[:, None]; j = np.argmin(np.linalg.norm(c - P, axis=1)); return la[k[j]] + HO * s[k[j]] / (s[k[j]] - s[k[j] + 1])


A = [na_obvode(Pv[i], Qv[i]) for i in range(len(Pv))]; a0, a1, a8, ac = A[0], A[1], A[8], la[-1]
print("обвод: длина половины %.1f мм; станции владельца на длине: %s" % (ac, " ".join("%.1f" % v for v in A)))
# ---- направление станций: у пятки — веер, как у боковой накладки владельца (от плоскости вдоль грифа до поперечной), дальше — по нормали к обводу
psi0 = np.arctan2(*(Qv[0] - Pv[0])[::-1]); psi1 = np.arctan2(*(Qv[1] - Pv[1])[::-1]); psi = psi_n.copy(); m = la <= a1
psi[m] = psi0 + (psi1 - psi0) * np.clip((la[m] - a0) / (a1 - a0), 0, 1); m2 = (la > a1) & (la < a1 + 25); w = smoothstep((la[m2] - a1) / 25.0); psi[m2] = psi1 * (1 - w) + psi_n[m2] * w
psiz = np.r_[psi, (-np.pi - psi)[-2::-1]]; psi = gaussian_filter1d(psiz, 6.0 / HO, mode="nearest")[:NL]; psi[-1] = -np.pi / 2
# ---- дальняя линия пояса на дне: низ боковой накладки владельца, сдвинутый внутрь на GUBA_N; вокруг хвоста — на 14 + GUBA_N от стенки


def sdvig_vpravo(p, h):
    """сдвиг ломаной вправо по ходу на h (углы — на пересечении сдвинутых отрезков)"""
    t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.column_stack([t[:, 1], -t[:, 0]]); out = [p[0] + n[0] * h]
    for i in range(1, len(p) - 1):
        b = n[i - 1] + n[i]; b /= np.linalg.norm(b); out.append(p[i] + b * h / max(0.3, float(b @ n[i])))
    out.append(p[-1] + n[-1] * h); return np.array(out)


fq = sdvig_vpravo(Qv, GUBA_N)[:8]; fq = np.vstack([fq[0] - (fq[1] - fq[0]) / np.linalg.norm(fq[1] - fq[0]) * 25.0, fq])          # начало продлено назад — до плоскости первой станции
iz = np.nonzero(la >= A[7] + 14.0)[0]; hv = ob[iz] + (14.0 + GUBA_N) * np.column_stack([np.cos(psi_n[iz]), np.sin(psi_n[iz])]); hv[-1, 0] = 0.0
fc = np.vstack([fq, hv[::8], hv[-1:]]); fc, _ = po_dline(fc, 0.5); nf = len(fc); fcz = np.vstack([fc, (fc * [-1, 1])[-2::-1]])
fc = np.column_stack([gaussian_filter1d(fcz[:, k], 6.0 / 0.5, mode="nearest") for k in range(2)])[:nf]; fc[-1, 0] = 0.0


def do_linii(P, e, line):
    """расстояние от P вдоль e до ломаной line (первое пересечение)"""
    a = line[:-1] - P; b = line[1:] - line[:-1]; den = e[0] * b[:, 1] - e[1] * b[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"): t = (a[:, 0] * e[1] - a[:, 1] * e[0]) / den; r = ((a + t[:, None] * b) @ e)
    ok = (t >= 0) & (t <= 1) & (r > 1.0) & np.isfinite(t); return float(r[ok].min()) if ok.any() else np.nan


# ---- станции
n1 = int(round((a8 - a0) / SHAG)); n2 = int(round((ac - a8) / SHAG)); AS = np.r_[a0 - 1.2, np.linspace(a0, a8, n1 + 1), np.linspace(a8, ac, n2 + 1)[1:]]
K_PERED, K_UGOL, K_OS = 1, 1 + n1, len(AS) - 1
ST_P = np.column_stack([np.interp(AS, la, ob[:, 0]), np.interp(AS, la, ob[:, 1])]); ST_psi = np.interp(AS, la, psi); ST_psi[0] = ST_psi[1]
ST_P[0] = ST_P[1] + 1.2 * np.array([np.sin(ST_psi[1]), -np.cos(ST_psi[1])])                         # запасная станция перед первой: та же плоскость, сдвинутая на 1,2 мм к тоннелю грифа
ST_e = np.column_stack([np.cos(ST_psi), np.sin(ST_psi)]); ST_D = np.array([do_linii(ST_P[k], ST_e[k], fc) for k in range(len(AS))]); ST_D[0] = ST_D[1]; ST_D[-1] = ST_P[-1][1] - fc[-1][1]
if not np.all(np.isfinite(ST_D)): raise RuntimeError("станция не дошла до дальней линии: %s" % np.nonzero(~np.isfinite(ST_D))[0])
ST_c = 1.0 / np.clip(np.cos(ST_psi - np.interp(AS, la, nrm_tochno)), 0.6, 1.0)                      # во сколько раз сечение растянуто из-за перекоса станции к стенке
# соседние станции не должны пересекаться в пределах пояса
kr = lambda u, v: u[0] * v[1] - u[1] * v[0]
Qd = ST_P + ST_e * (ST_D + ZAPAS + 2.0)[:, None]; per = 0
for k in range(len(AS) - 1):
    a_, b_, c_, d_ = ST_P[k] - ST_e[k] * 6, Qd[k], ST_P[k + 1] - ST_e[k + 1] * 6, Qd[k + 1]; x1 = kr(b_ - a_, c_ - a_) * kr(b_ - a_, d_ - a_); x2 = kr(d_ - c_, a_ - c_) * kr(d_ - c_, b_ - c_); per += int(x1 < 0 and x2 < 0)
print("станций на половину %d (первая рабочая %d, угол хвоста %d, ось %d); длина станции %.1f…%.1f мм; перекос до ×%.2f; пересечений соседних станций: %d" % (len(AS), K_PERED, K_UGOL, K_OS, ST_D.min(), ST_D.max(), ST_c.max(), per))
# ===================================================================  2. сечения
# Ряды точек вдоль сечения — три зоны между ориентирами: [край губы → гребень], [гребень → нижнее ребро стенки], [нижнее ребро → дальний край].
# Внутри зоны шаг меняется плавно (мелкий у рёбер, крупный на ровном) и рисунок шага один и тот же на всех станциях —
# иначе сплайн FreeCAD между точками «гуляет» (на первой пробе кривые выходили на 5–10 % длиннее ломаной).
N1, N2, N3 = 14, 30, 28; _x = lambda n: np.arange(n + 1) / float(n)
X1 = np.tanh(1.2 * _x(N1)) / np.tanh(1.2)                                     # мелко у гребня
X2 = 0.5 * (1 + np.tanh(1.6 * (2 * _x(N2) - 1)) / np.tanh(1.6))               # мелко у обоих рёбер
X3 = 1 - (np.tanh(1.5 * _x(N3)) / np.tanh(1.5))[::-1]                         # мелко у нижнего ребра
NR = N1 + N2 + N3 + 1; R_E, R_1 = N1, N1 + N2                                 # номера рядов-ориентиров: гребень и нижнее ребро стенки
# карта высот верха с «закрытыми» канавками (то же делает gladkie_3_verh_dno.py): высота по вершинам сетки на шаге 1 мм, морфологическое закрытие кругом 3,2 мм
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator as _RGI
from scipy.ndimage import distance_transform_edt
_vn = mesh.vertex_normals; _V = mesh.vertices; _m = (_V[:, 2] > 2.0) & (_vn[:, 2] > 0.15); _XS = np.arange(-152.0, 152.01, 1.0); _YS = np.arange(462.0, 888.01, 1.0); _XX, _YY = np.meshgrid(_XS, _YS, indexing="ij")
_Z = LinearNDInterpolator(_V[_m][:, :2], _V[_m][:, 2])(np.column_stack([_XX.ravel(), _YY.ravel()])).reshape(_XX.shape); _i = distance_transform_edt(~np.isfinite(_Z), return_distances=False, return_indices=True); _Z = _Z[tuple(_i)]
F_ZAKR = _RGI((_XS, _YS), grey_closing(_Z, footprint=np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2), bounds_error=False, fill_value=-1e9)
prof = []; t0 = time.time()
for k in range(len(AS)):
    P, e, D = ST_P[k], ST_e[k], ST_D[k]; s3 = trimesh.intersections.mesh_plane(mesh, [-e[1], e[0], 0.0], [P[0], P[1], 0.0])
    dq = (s3[:, :, 0] - P[0]) * e[0] + (s3[:, :, 1] - P[1]) * e[1]; s2 = np.stack([dq, s3[:, :, 2]], axis=2); s2 = s2[(dq.min(1) < D + 40) & (dq.max(1) > -15)]
    dc = float(np.clip(0.5 * (D + 3.0), 12.0, 24.0)); C = np.array([dc, -8.0]); f0 = np.arctan2(53.0, 18.0); f1 = 2 * np.pi + np.arctan2(-17.0, D + 8.0 - dc)
    p = luchi(s2, C, np.linspace(f0, f1, 1600)); p = p[np.isfinite(p[:, 0])]; iw = int(np.argmin(p[:, 0])); j = np.nonzero(p[iw:, 0] >= D + ZAPAS + 1.0)[0]
    if len(j): p = p[:iw + j[0] + 1]
    # канавки на верху (линии панелей лепной деки шириной до 6 мм) убрать: где карта высот с «закрытыми» канавками выше сечения — поднять сечение до неё
    it = np.nonzero(p[:iw, 0] < p[:iw, 0].min() + 5.0)[0]; it = int(it[0]) if len(it) else iw; p_syr = p.copy(); kan_k = 0.0
    if it > 5:
        dz = F_ZAKR(np.column_stack([P[0] + p[:it, 0] * e[0], P[1] + p[:it, 0] * e[1]])) - p[:it, 1]; dz[~(dz > 0.12)] = 0.0; kan_k = float(dz.max()); p[:it, 1] += dz
    # сглаживание по углу касательной: прямые остаются прямыми, рёбра получают ровный радиус, шум сетки уходит
    q, l = po_dline(p, HP); tq = np.diff(q, axis=0); th = np.unwrap(np.arctan2(tq[:, 1], tq[:, 0]))
    if th[0] < 0: th += 2 * np.pi
    ths = gaussian_filter1d(th, SIG_UG / HP, mode="nearest"); hh = l[1] - l[0]; r = np.vstack([[0.0, 0.0], np.cumsum(np.column_stack([np.cos(ths), np.sin(ths)]) * hh, axis=0)])
    v0, v1 = q[-1] - q[0], r[-1]; sc = np.hypot(*v0) / np.hypot(*v1); an = np.arctan2(v0[1], v0[0]) - np.arctan2(v1[1], v1[0]); ca, sa = np.cos(an) * sc, np.sin(an) * sc
    r = r @ np.array([[ca, sa], [-sa, ca]]) + q[0]; ths = ths + an; l = l * sc; el = 270.0 - np.degrees(ths)                    # el — возвышение наружной нормали: верх +90°, стенка 0°, дно −90°
    iE = np.nonzero(el <= 40.0)[0]; iE = int(iE[0]) if len(iE) else -1; i1 = np.nonzero(el[iE:] <= -25.0)[0]; i1 = iE + int(i1[0]) if (iE >= 0 and len(i1)) else -1
    ie = np.nonzero(r[i1:, 0] >= D + ZAPAS)[0]; ie = i1 + int(ie[0]) if (i1 >= 0 and len(ie)) else len(r) - 1
    prof.append(dict(r=r, l=l, el=el, iE=iE, i1=i1, ie=ie, kan=kan_k, syr=p_syr, sdvig=float(np.abs(r - q).max()), kmax=float(np.abs(np.diff(ths)).max() / (hh * sc))))
kk = np.argsort([-p_["kan"] for p_ in prof])[:8]; print("канавки на верху убраны; самые глубокие — на станциях: " + ", ".join("%d (%.2f мм)" % (k, prof[k]["kan"]) for k in kk))
print("сечения: %.1f с; сглаживание сдвинуло точки не больше чем на %.2f мм; самый тугой радиус %.2f мм" % (time.time() - t0, max(p_["sdvig"] for p_ in prof), 1.0 / max(p_["kmax"] for p_ in prof)))
bad = [k for k, p_ in enumerate(prof) if p_["iE"] < 0 or p_["i1"] < 0]
if bad: raise RuntimeError("не найдены ориентиры на станциях %s" % bad)
# ---- ориентиры выровнять вдоль пояса: высота гребня и нижнего ребра меняется плавно
zE = np.array([p_["r"][p_["iE"], 1] for p_ in prof]); z1 = np.array([p_["r"][p_["i1"], 1] for p_ in prof])
zEs = whit(np.r_[zE, zE[-2::-1]], 30.0)[:len(zE)]; z1s = whit(np.r_[z1, z1[-2::-1]], 30.0)[:len(z1)]


def gde_z(p_, i, z):
    """на сечении возле точки i найти длину, где высота равна z (стенка и рёбра идут сверху вниз — высота убывает)"""
    r, l = p_["r"], p_["l"]; a, b = max(0, i - int(6 / HP)), min(len(r) - 1, i + int(6 / HP)); zz = r[a:b + 1, 1]
    if np.any(np.diff(zz) >= 0):                                                                    # не монотонно — сузить окно до монотонного куска вокруг i
        a2, b2 = i, i
        while a2 > a and r[a2 - 1, 1] > r[a2, 1]: a2 -= 1
        while b2 < b and r[b2 + 1, 1] < r[b2, 1]: b2 += 1
        a, b = a2, b2; zz = r[a:b + 1, 1]
    return float(np.interp(-z, -zz, l[a:b + 1]))


lEs = np.array([gde_z(p_, p_["iE"], zEs[k]) for k, p_ in enumerate(prof)]); l1s = np.array([gde_z(p_, p_["i1"], z1s[k]) for k, p_ in enumerate(prof)]); les = np.array([p_["l"][p_["ie"]] for p_ in prof])
# ---- линия шва на верху: не ближе GUBA_V от гребня, а в плане — плавная кривая (угол хвоста она обходит по дуге, губа там шире)
d7 = np.array([np.interp(lEs[k] - GUBA_V * ST_c[k], p_["l"], p_["r"][:, 0]) for k, p_ in enumerate(prof)]); X7 = ST_P + ST_e * d7[:, None]
Xs = whit(np.vstack([X7, (X7 * [-1, 1])[-2::-1]]), LAM_G)[:len(AS)]; WG = np.full(len(AS), GUBA_V)
for k, p_ in enumerate(prof):
    ds = float((Xs[k] - ST_P[k]) @ ST_e[k]); r, l = p_["r"], p_["l"]; i = int(np.searchsorted(l, lEs[k])); dt = r[:i + 1, 0] - ds; j = np.nonzero(dt[:-1] * dt[1:] <= 0)[0]
    if len(j): j = j[-1]; WG[k] = (lEs[k] - (l[j] + (l[j + 1] - l[j]) * dt[j] / (dt[j] - dt[j + 1]))) / ST_c[k]
nd = np.maximum(0.0, GUBA_V - WG); nd = gaussian_filter1d(maximum_filter1d(np.r_[nd, nd[-2::-1]], 25, mode="nearest"), 6.0, mode="nearest")[:len(AS)]            # где плавная линия подошла к гребню ближе GUBA_V — отодвинуть, тоже плавно
WG = np.clip(WG + nd, GUBA_V - 0.4, 12.0); WG = np.minimum(WG, (lEs - 0.3) / ST_c - 0.6)
print("губа на верху: %.1f…%.1f мм от гребня (шире — на углах хвоста)" % (WG.min(), WG.max()))
G = np.zeros((len(AS), NR, 3)); LL = np.zeros((len(AS), NR)); info = []; GUBA = np.zeros((len(AS), 3))
for k, p_ in enumerate(prof):
    r, l, c = p_["r"], p_["l"], ST_c[k]; lE, l1, le = lEs[k], l1s[k], les[k]; w = WG[k]; dost = lE / c - 0.3
    if dost < w + 0.4: raise RuntimeError("станция %d: до гребня всего %.1f мм сечения" % (k, lE))
    ls = lE - (w + min(3.5, dost - w)) * c                                     # начало сырой поверхности: край губы плюс запас
    if l1 - lE < 8.0 or le - l1 < 8.0: raise RuntimeError("станция %d: стенка %.1f мм, низ %.1f мм — слишком коротко" % (k, l1 - lE, le - l1))
    ll = np.r_[ls + (lE - ls) * X1[:-1], lE + (l1 - lE) * X2[:-1], l1 + (le - l1) * X3]
    dv = np.interp(ll, l, r[:, 0]); zv = np.interp(ll, l, r[:, 1]); G[k] = np.column_stack([ST_P[k][0] + dv * ST_e[k][0], ST_P[k][1] + dv * ST_e[k][1], zv]); LL[k] = ll
    dg, zg = np.interp(lE - w * c, l, r[:, 0]), np.interp(lE - w * c, l, r[:, 1]); GUBA[k] = [ST_P[k][0] + dg * ST_e[k][0], ST_P[k][1] + dg * ST_e[k][1], zg]
    info.append((lE, l1 - lE, le - l1))
sh_ = np.linalg.norm(np.diff(G, axis=1), axis=2); print("шаг рядов: %.2f…%.2f мм; соседние шаги отличаются не больше чем в %.2f раза" % (sh_.min(), sh_.max(), np.max(np.maximum(sh_[:, 1:] / sh_[:, :-1], sh_[:, :-1] / sh_[:, 1:]))))
info = np.array(info); print("до гребня %.1f…%.1f мм сечения; стенка (гребень → нижнее ребро) %.1f…%.1f мм; низ (ребро → конец) %.1f…%.1f мм" % (info[:, 0].min(), info[:, 0].max(), info[:, 1].min(), info[:, 1].max(), info[:, 2].min(), info[:, 2].max()))
G[K_OS, :, 0] = 0.0
# ===================================================================  3. сглаживание вдоль пояса, нормали, внутренняя поверхность
ZER = np.array([-1.0, 1.0, 1.0]); Gz = np.vstack([G, (G * ZER)[-2::-1]]); Gs = whit(Gz, LAM_S); Gs[K_OS, :, 0] = 0.0; Gs[K_OS + 1:] = (Gs[:K_OS] * ZER)[::-1]      # вся лента: сторона кнопок → хвост → другая сторона
print("сглаживание вдоль пояса сдвинуло точки: в среднем %.3f мм, самое большое %.2f мм" % (np.linalg.norm(Gs - Gz, axis=2).mean(), np.linalg.norm(Gs - Gz, axis=2).max()))


def normali(Gs):
    ds = np.gradient(Gs, axis=0); dt = np.gradient(Gs, axis=1); n = np.cross(ds, dt); n /= np.linalg.norm(n, axis=2)[:, :, None]
    cen = np.array([0.0, 690.0, -10.0]); zn = np.sign(((Gs - cen) * n).sum(2).mean()); return n * zn


N0 = normali(Gs); Lr = np.cumsum(np.r_[np.zeros((len(Gs), 1)), np.linalg.norm(np.diff(Gs, axis=1), axis=2)], axis=1) if False else np.concatenate([np.zeros((len(Gs), 1)), np.cumsum(np.linalg.norm(np.diff(Gs, axis=1), axis=2), axis=1)], axis=1)
Ns = np.zeros_like(N0)
for k in range(len(Gs)):                                                                           # нормали сгладить вдоль сечения (σ = SIG_N по длине): у тугих рёбер внутренняя поверхность не складывается
    L = Lr[k]; wv = np.gradient(L); W = np.exp(-0.5 * ((L[:, None] - L[None, :]) / SIG_N) ** 2) * wv[None, :]; Ns[k] = (W @ N0[k]) / W.sum(1)[:, None]
Ns = gaussian_filter1d(Ns, 1.0, axis=0, mode="nearest"); Ns /= np.linalg.norm(Ns, axis=2)[:, :, None]
Gi = Gs - T * Ns
# проверки: внутренняя поверхность не вывернута; какая получилась толщина
ni = np.cross(np.gradient(Gi, axis=0), np.gradient(Gi, axis=1)); zn = np.sign(((ni * Ns).sum(2)).mean()); vyv = int((((ni * Ns).sum(2) * zn) <= 0).sum())
from scipy.spatial import cKDTree
# густо засеять наружную поверхность и померить расстояние от внутренних точек
gu = np.linspace(0, Gs.shape[0] - 1, Gs.shape[0] * 3); gv = np.linspace(0, NR - 1, NR * 4)
from scipy.interpolate import RegularGridInterpolator
dense = RegularGridInterpolator((np.arange(Gs.shape[0]), np.arange(NR)), Gs, method="cubic")(np.stack(np.meshgrid(gu, gv, indexing="ij"), axis=-1)).reshape(-1, 3)
tol = cKDTree(dense).query(Gi[:, 2:-2].reshape(-1, 3))[0]
print("внутренняя поверхность: вывернутых ячеек %d; толщина по замеру %.2f…%.2f мм (в среднем %.2f)" % (vyv, tol.min(), tol.max(), tol.mean()))
# насколько гладкая поверхность ушла от лепной деки
from trimesh.proximity import closest_point
smp = Gs[:K_OS + 1:3, 5::2].reshape(-1, 3); otk = closest_point(mesh, smp)[1]
print("наружная поверхность пояса от лепной деки: в среднем %.2f мм, 95%% точек ближе %.2f мм, самое большое %.2f мм" % (otk.mean(), np.percentile(otk, 95), otk.max()))
np.savez_compressed(os.path.join(H, "gladkie_poyas.npz"), G=Gs, Gi=Gi, N=Ns, K_PERED=K_PERED, K_UGOL=K_UGOL, K_OS=K_OS, guba=GUBA, ST_P=ST_P, ST_e=ST_e, ST_D=ST_D, fc=fc, ob=ob, AS=AS, WG=WG, iE=R_E, i1=R_1)
# ===================================================================  4. картинки для сверки
fig, ax = plt.subplots(1, 2, figsize=(22, 17))
for a in ax:
    a.plot(ob[:, 0], ob[:, 1], "-", color="0.55", lw=0.8); a.plot(fc[:, 0], fc[:, 1], "-", color="tab:red", lw=1.0)
    for k in range(0, K_OS + 1, 3): a.plot([ST_P[k][0] - 4 * ST_e[k][0], ST_P[k][0] + (ST_D[k] + ZAPAS) * ST_e[k][0]], [ST_P[k][1] - 4 * ST_e[k][1], ST_P[k][1] + (ST_D[k] + ZAPAS) * ST_e[k][1]], "-", color="tab:blue", lw=0.35)
    a.plot(GUBA[:K_OS + 1, 0], GUBA[:K_OS + 1, 1], "-", color="tab:green", lw=1.4); a.plot(Gs[:K_OS + 1, R_E, 0], Gs[:K_OS + 1, R_E, 1], "-", color="k", lw=0.8)
    for nm, col in (("Верхняя накладка", "tab:orange"), ("нижняя накладка", "tab:olive"), ("Боковая накладка", "tab:cyan")):
        Vv = VL[nm]; a.plot(Vv[:, 0], Vv[:, 1], ".", color=col, ms=4)
    a.set_aspect("equal"); a.grid(alpha=0.3)
ax[0].set_xlim(-155, 5); ax[0].set_ylim(890, 462); ax[0].set_title("пояс в плане: станции (синие), шов на верху (зелёный), гребень (чёрный), дальняя линия на дне (красная)")
ax[1].set_xlim(-150, -95); ax[1].set_ylim(885, 825); ax[1].set_title("угол хвоста")
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gl_poyas_plan.png"), dpi=70); plt.close()
ks = [1, 12, 25, 40, 55, 75, 100, 125, 150, 170, K_UGOL, K_UGOL + 6, K_UGOL + 20, K_UGOL + 38, K_OS]
import os as _os
if _os.environ.get("GL_KS"): ks = [int(v) for v in _os.environ["GL_KS"].split(",")]
fig, ax = plt.subplots(3, 5, figsize=(30, 17))
for a, k in zip(ax.ravel(), ks):
    p_ = prof[k]; r = p_["r"]; a.plot(p_["syr"][:, 0], p_["syr"][:, 1], "-", color="tab:orange", lw=0.8); a.plot(r[:, 0], r[:, 1], "-", color="0.6", lw=0.8); dv = (Gs[k, :, :2] - ST_P[k]) @ ST_e[k]; a.plot(dv, Gs[k, :, 2], ".-", color="tab:blue", ms=3, lw=0.6)
    di = (Gi[k, :, :2] - ST_P[k]) @ ST_e[k]; a.plot(di, Gi[k, :, 2], "-", color="tab:red", lw=0.6); a.plot(dv[[R_E, R_1]], Gs[k, [R_E, R_1], 2], "o", color="k", ms=5, mfc="none"); a.plot((GUBA[k, :2] - ST_P[k]) @ ST_e[k], GUBA[k, 2], "s", color="tab:green", ms=5, mfc="none")
    a.axvline(ST_D[k], color="tab:red", lw=0.5, ls=":"); a.set_aspect("equal"); a.grid(alpha=0.3); a.set_title("станция %d: длина по обводу %.0f мм, перекос ×%.2f" % (k, AS[k], ST_c[k]))
plt.tight_layout(); plt.savefig(os.path.join(IMG, "gl_poyas_secheniya.png"), dpi=55); plt.close()
print("готово: gladkie_poyas.npz, сетка %d × %d точек на всю ленту; всего %.1f с" % (Gs.shape[0], Gs.shape[1], time.time() - t00))
