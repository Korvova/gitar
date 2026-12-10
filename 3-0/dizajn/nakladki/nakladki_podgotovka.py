# -*- coding: utf-8 -*-
# НАКЛАДКИ ДЛЯ FREECAD — ПОДГОТОВКА (10.12.2026).
# Владелец сам нарисовал в Blender три накладки на одну половину деки (файл «накладки.blend» в Загрузках):
# «Верхняя» (крыло у грифа), «нижняя» (крыло к хвосту) и «Боковая» (стенка со скосом к тылу) — тонкие гранёные пластины,
# лежащие на поверхности деки. И попросил: сделать их во FreeCAD, а по тому же принципу — ещё дно и заднюю крышку.
# Его сетки как тела не замкнуты (лишние внутренние грани), поэтому у каждой берётся НАРУЖНАЯ поверхность и ей заново даётся толщина.
# Дно и задняя крышка построены мной тем же способом: наружная гранёная поверхность по замерам деки + толщина внутрь.
# Вход: nakladki_vladelca.json (его сетки как есть), замеры деки — числа ниже (сняты лучами с его файла, см. dannye_dlya_freecad.json).
# Выход: tela.json — замкнутые тела треугольниками, их превращает в твёрдые тела nakladki_freecad.py.
# Запуск: python nakladki_podgotovka.py   (нужны numpy, trimesh)
import os, json, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); T = 3.0                    # толщина всех накладок, мм
SRC = json.load(open(os.path.join(H, "nakladki_vladelca.json"), encoding="utf-8"))


def normal(p):
    n = np.zeros(3)
    for i in range(len(p)): n += np.cross(p[i], p[(i + 1) % len(p)])
    return n / (np.linalg.norm(n) or 1.0)


def svarit(V, F, dop=0.6):
    """слить совпавшие вершины"""
    V = np.asarray(V, float); kuda = np.arange(len(V)); nov = []
    for i in range(len(V)):
        for j, k in enumerate(nov):
            if np.linalg.norm(V[i] - V[k]) < dop: kuda[i] = j; break
        else: kuda[i] = len(nov); nov.append(i)
    return V[nov], [[int(kuda[i]) for i in f] for f in F]


# Наружные грани каждой накладки владельца — списком номеров его вершин (после сварки совпавших). Взяты из его сетки, стыки исправлены:
# у верхней вершина 1 лежала на чужом ребре (вставлена в грань); у нижней пятиугольник заменён четырёхугольником, убраны два обрывка
# по 13 и 112 мм²; у боковой слиты две вершины низа (44 → 42). Формы и координаты — его.
NARUZHU = {
    "Верхняя накладка": [[7, 3, 1, 5], [3, 7, 11, 8], [8, 11, 15, 12], [12, 15, 19, 16], [8, 12, 24, 22], [3, 8, 22, 20], [3, 20, 27, 5, 1]],
    "нижняя накладка": [[7, 3, 1, 5], [5, 1, 9, 10], [10, 9, 13, 14], [14, 13, 17, 18], [1, 3, 23, 22], [1, 22, 27, 9], [13, 9, 27], [23, 3, 38, 40], [3, 7, 34, 38], [7, 32, 36, 34], [7, 5, 28, 32], [5, 10, 28]],
    "Боковая накладка": [[7, 3, 1, 5], [7, 5, 11, 8], [8, 11, 15, 12], [12, 15, 19, 16], [16, 19, 23, 20], [20, 23, 27, 24], [24, 27, 31, 28], [28, 31, 35, 32],
                         [5, 1, 37, 38], [11, 5, 38, 40], [15, 11, 40, 42], [19, 15, 42, 45], [23, 19, 45, 47], [27, 23, 47, 49], [31, 27, 49, 51], [35, 31, 51, 53]]}
VL = {name: svarit(SRC[name]["v"], SRC[name]["f"])[0] for name in NARUZHU}       # вершины владельца: VL[имя][номер] → (x, y, z)


def list_naruzhu(name):
    """наружная поверхность накладки владельца"""
    V = VL[name]; tri = []
    for f in NARUZHU[name]: tri += [[f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1)]
    isp = sorted(set(i for t in tri for i in t)); nom = {v: k for k, v in enumerate(isp)}
    return V[isp], [[nom[i] for i in t] for t in tri]


def proverka_lista(name, V, F):
    rb = {}
    for t in F:
        for k in range(3): e = tuple(sorted((t[k], t[(k + 1) % 3]))); rb[e] = rb.get(e, 0) + 1
    m = trimesh.Trimesh(V, F, process=False); kus = len(trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(F))))
    print("  лист «%s»: вершин %d, треугольников %d, кусков %d; рёбер с 3+ гранями %d; площадь %.0f мм²" % (name, len(V), len(F), kus, sum(1 for c in rb.values() if c > 2), m.area))


def tolshchina(name, V, F, t=T):
    """лист → замкнутое тело: вторая поверхность на t внутрь (против нормалей), по краю — стенка"""
    V = np.asarray(V, float); F = np.asarray(F, int); m = trimesh.Trimesh(V, F, process=False); fn = m.face_normals; vn = np.zeros_like(V)
    for k in range(3): np.add.at(vn, F[:, k], fn * m.face_angles[:, k][:, None])
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; mind = np.ones(len(V)); cs = (fn[:, None, :] * vn[F]).sum(-1)
    np.minimum.at(mind, F.ravel(), cs.ravel()); V2 = V - vn * (t / np.clip(mind, 0.55, 1.0))[:, None]           # чтобы толщина по каждой грани была не меньше t
    n = len(V); G = [list(f) for f in F] + [[f[0] + n, f[2] + n, f[1] + n] for f in F]; cnt = {}
    for f in F:
        for k in range(3): a, b = int(f[k]), int(f[(k + 1) % 3]); cnt[(a, b)] = cnt.get((a, b), 0) + 1
    for (a, b) in list(cnt):
        if (b, a) not in cnt: G += [[a + n, b + n, b], [a + n, b, a]]                                             # край листа: стенка
    r = trimesh.Trimesh(np.vstack([V, V2]), np.array(G), process=False); trimesh.repair.fix_normals(r)
    print("  тело «%s»: вершин %d, треугольников %d; замкнуто: %s; объём %.0f мм³ (%.1f г PETG)" % (name, len(r.vertices), len(r.faces), r.is_watertight, r.volume, r.volume * 1.27e-3))
    return r


def lenta(P, Q):
    """полоса треугольников между двумя ломаными"""
    def dl(a):
        s = [0.0]
        for i in range(1, len(a)): s.append(s[-1] + float(np.hypot(a[i][0] - a[i - 1][0], a[i][1] - a[i - 1][1])))
        return [v / (s[-1] or 1.0) for v in s]
    tp, tq = dl(P), dl(Q); out = []; i = j = 0
    while i < len(P) - 1 or j < len(Q) - 1:
        if j >= len(Q) - 1 or (i < len(P) - 1 and tp[i + 1] <= tq[j + 1]): out.append([P[i], P[i + 1], Q[j]]); i += 1
        else: out.append([P[i], Q[j + 1], Q[j]]); j += 1
    return out


def iz_treugolnikov(tris, vverh=None):
    """список треугольников точками → вершины и грани; vverh=True/False — развернуть нормалями вверх/вниз (для поверхностей-«крыш»)"""
    V, F, nom = [], [], {}
    for t in tris:
        f = []
        for p in t:
            k = tuple(round(float(c), 3) for c in p)
            if k not in nom: nom[k] = len(V); V.append(k)
            f.append(nom[k])
        if len(set(f)) < 3: continue
        if vverh is not None:
            a, b, c = (np.array(V[i]) for i in f)
            if (np.cross(b - a, c - a)[2] > 0) != vverh: f = [f[0], f[2], f[1]]
        F.append(f)
    return np.array(V, float), F


def zerk(p): return (-p[0], p[1], p[2])


tela = {}
# ===================================================================  1. ТРИ НАКЛАДКИ ВЛАДЕЛЬЦА (сторона кнопок, x < 0)
print("Накладки владельца: наружная поверхность + толщина %.0f мм" % T)
for name in NARUZHU:
    V, F = list_naruzhu(name); proverka_lista(name, V, F); tela[name] = tolshchina(name, V, F)
bk, nz = VL["Боковая накладка"], VL["нижняя накладка"]; tp = lambda a: tuple(float(c) for c in a)
# ===================================================================  2. ЗАДНЯЯ КРЫШКА — по тому же принципу
# Станции вдоль хвоста от конца боковой накладки к оси. Замеры деки (сторона x < 0): где стенка в плане, куда она смотрит,
# высота верха деки в 4 мм от стенки, низ деки в 14 мм от стенки. Наружная поверхность крышки — на 3 мм снаружи деки.
#        x_ст   y_ст    нормаль стенки   верх_4   низ_14
ST = [(-127.0, 854.3, (-0.71, 0.70), 8.8, -31.7), (-120.0, 857.2, (-0.36, 0.93), 15.0, -36.5), (-105.0, 863.0, (-0.36, 0.93), 17.3, -37.7), (-90.0, 868.9, (-0.36, 0.93), 19.4, -38.2),
      (-75.0, 874.7, (-0.36, 0.93), 21.6, -38.7), (-62.0, 879.5, (-0.18, 0.98), 23.5, -39.1), (-50.0, 880.0, (0.0, 1.0), 21.1, -33.8), (-25.0, 880.0, (0.0, 1.0), 20.9, -30.9), (0.0, 880.0, (0.0, 1.0), 20.9, -30.9)]
TL0, TL1 = np.array(nz[38]), np.array(nz[34])                              # край нижней накладки владельца у хвоста (его вершины 38 и 34): крышка начинается от него
Z_SER = float(bk[1][2])                                                    # где у боковой накладки стенка переходит в скос к тылу
# конец боковой накладки владельца — первая станция крышки (его вершины): угол нижней накладки, верх стенки, середина стенки, низ скоса
kol = [[tp(nz[40]), tp(bk[3]), tp(bk[1]), tp(bk[37])]]
for x, y, (nx, ny), v4, n14 in ST:
    w = (x + nx * T, y + ny * T)                                           # стенка крышки: на 3 мм снаружи деки
    if x <= -127.0: tt = tp(TL0)
    elif x >= -50.0: tt = tp(nz[36]) if x == -50.0 else (x, float(nz[36][1]), float(nz[36][2]))               # у оси крышка упирается в «язык» вставки, вровень с ним
    elif x == -62.0: tt = tp(TL1)
    else: xt = x - nx * 7.6; k = (xt - TL0[0]) / (TL1[0] - TL0[0]); tt = tp(TL0 + (TL1 - TL0) * k)          # вдоль края его накладки
    zv = (v4 + T - 2.0) if x < -50.0 else (v4 - 1.5)
    bn = tp(bk[37]) if x <= -120.0 else (x - nx * 14.0, y - ny * 14.0, n14 - 2.5)                           # у угла низ скоса сходится в одну точку
    kol.append([tt, (w[0], w[1], zv), (w[0], w[1], Z_SER), bn])
kol = kol + [[zerk(p) for p in r] for r in kol[-2::-1]]                    # вторая половина зеркально; вдоль хвоста от стороны кнопок к другой
tr = []
for a, b in zip(kol[:-1], kol[1:]):
    for k in range(3): tr += [[a[k], b[k], b[k + 1]], [a[k], b[k + 1], a[k + 1]]]
V, F = iz_treugolnikov(tr); proverka_lista("Задняя крышка", V, F); tela["Задняя крышка"] = tolshchina("Задняя крышка", V, F)
NIZ_HV = [r[3] for r in kol[:len(ST) + 1]]                                 # низ скоса крышки (сторона x ≤ 0): по нему же идёт край дна
# ===================================================================  3. ДНО — по тому же принципу
# Край дна — низ скоса боковой накладки владельца (его точки) и низ задней крышки. Середина плоская на уровне тыла деки,
# к хвосту дно поднимается (тоннель «машины»), у грифа — подъём к пятке. Точки (x, y, z), сторона x ≤ 0.
ZT = -43.34
A = [tp(bk[i]) for i in (35, 53, 51, 49, 47, 45, 42, 40, 38)]              # низ скоса боковой накладки владельца, от грифа к хвосту (его вершины)
PL = [(-44.0, 570.0, ZT), (-62.0, 584.0, ZT), (-86.0, 600.0, ZT)]                                             # край плоской части там, где у деки на тыле выемка
F7, F8 = (-124.0, 786.0, ZT), (-116.0, 800.0, ZT); LIN = [F8, (-80.0, 802.0, ZT), (-40.0, 803.0, ZT), (0.0, 803.0, ZT)]   # за этой линией дно поднимается к хвосту
H0, C0 = (0.0, A[1][1], ZT), (0.0, A[0][1], A[0][2])
tr = [[A[0], C0, H0], [A[0], H0, A[1]]]                                                                        # подъём к пятке грифа
tr += lenta([A[1], A[2], A[3], A[4]], [A[1]] + PL + [A[4]])                                                    # выемка на тыле
tr += lenta([A[6], A[7], A[8]], [A[6], F7, F8])
tr += lenta([A[8]] + NIZ_HV, LIN)                                                                              # подъём к хвосту
plosk = [H0, A[1]] + PL + [A[4], A[5], A[6], F7] + LIN; cz = (0.0, 660.0, ZT)
tr += [[cz, plosk[i], plosk[i + 1]] for i in range(len(plosk) - 1)]                                            # плоская середина веером от центра
tr = tr + [[zerk(p) for p in t] for t in tr]
V, F = iz_treugolnikov(tr, vverh=False); proverka_lista("Дно", V, F); tela["Дно"] = tolshchina("Дно", V, F)
# ===================================================================  4. зеркальные накладки на вторую сторону
for name in ("Верхняя накладка", "нижняя накладка", "Боковая накладка"):
    m = tela[name].copy(); m.vertices = m.vertices * np.array([-1.0, 1.0, 1.0]); m.faces = m.faces[:, ::-1]; tela[name + " (зеркальная)"] = m
json.dump({k: {"v": np.round(m.vertices, 4).tolist(), "f": m.faces.tolist(), "obem": float(m.volume), "zamknuto": bool(m.is_watertight)} for k, m in tela.items()}, open(os.path.join(H, "tela.json"), "w", encoding="utf-8"), ensure_ascii=False)
os.makedirs(os.path.join(H, "stl"), exist_ok=True)
for k, m in tela.items(): m.export(os.path.join(H, "stl", k.replace(" ", "_").replace("(", "").replace(")", "") + ".stl"))
print("готово: tela.json, stl/ — тел %d, вместе %.0f г PETG" % (len(tela), sum(m.volume for m in tela.values()) * 1.27e-3))
