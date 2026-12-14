# -*- coding: utf-8 -*-
# СБОРКА БЛОКА ПО ШАГАМ, КАК ЕЁ ДЕЛАЛ БЫ ЧЕЛОВЕК (14.12.2026). Владелец: «пройдёшься сам, как будто ты человек, … соберёшь полностью блок,
# пощёлкаешь, покрутишь? … вдруг найдёшь решение, как упростить сборку, или … сделать сборными, чтобы печатать без поддержки».
# Здесь — ПУТЬ КАЖДОЙ ДЕТАЛИ: деталь вынимается из собранного блока по прямой (сборка — то же движение назад), по дороге считается пересечение
# с каждой другой деталью по настоящим сеткам. Кто мешает — тот должен ставиться ПОЗЖЕ этой детали (или путь надо менять). Так же проверен
# подход отвёртки к каждому винту. Это геометрия, а не физика: щелчок и ход тележки в движке — platforma_15_mujoco.py.
# Гибкое (ленты, провода) не двигается: лента считается надетой, её ушки — на месте.
# Вход: stl_platforma/blok_klavishi_x2.npz (platforma_9_klavishi.py). Выход: текст.   Запуск: python platforma_13_sborka.py [подробно]
import os, sys, numpy as np, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); POD = "подробно" in sys.argv
Z = np.load(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
GIBKOE = [n for n in IM if n.startswith(("zhgut", "provod", "lenta"))]                      # провода и ленты: человек их отгибает
TVERD = [n for n in IM if n not in GIBKOE] + [n for n in IM if n.startswith("lenta_flazhok")]   # ушки ленты — жёсткие, стоят на месте
def gab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
G = {n: gab(M[n]) for n in IM}
def uzel(n):
    for s in ("2_zerk", "1_zerk", "1", "2"):
        if n.endswith(s): return s
    return ""
PERED = {"1": 1, "2": -1, "2_zerk": 1, "1_zerk": -1}                                        # куда смотрит перёд доски (к соседней доске пары)
EPS = 0.004                                                                                   # мм3: меньше — касание, а не врезание

def put(dvig, d, L=60.0, krome=(), shag=0.25):
    """Вынуть детали dvig (едут вместе) по направлению d на L мм. Возвращает {помеха: (путь до первого врезания, наибольший объём)}."""
    d = np.asarray(d, float); P = m3.Manifold.compose([M[n] for n in dvig]) if len(dvig) > 1 else M[dvig[0]]; lo, hi = gab(P)
    lo2, hi2 = np.minimum(lo, lo + d * L), np.maximum(hi, hi + d * L); kand = [q for q in TVERD if q not in dvig and q not in krome and np.all(G[q][0] < hi2 + 0.05) and np.all(G[q][1] > lo2 - 0.05)]
    baza = {q: (P ^ M[q]).volume() for q in kand}; res = {}
    for s in np.concatenate([np.arange(0.05, 2.0, 0.05), np.arange(2.0, 12.0, shag), np.arange(12.0, L + 0.01, 1.0)]):
        T = P.translate(list(d * s)); tl, th = lo + d * s, hi + d * s
        for q in kand:
            if np.any(G[q][0] > th + 0.05) or np.any(G[q][1] < tl - 0.05): continue
            v = (T ^ M[q]).volume()
            if v > baza[q] + EPS: res[q] = (res[q][0], max(res[q][1], v)) if q in res else (float(s), v)
    return res

def otvertka(n, d, L=70.0, D=3.2):
    """Стержень отвёртки Ø D вдоль d от головки винта n наружу. Возвращает {помеха: расстояние от головки}."""
    d = np.asarray(d, float); lo, hi = G[n]; c = (lo + hi) / 2; k = int(np.argmax(np.abs(d))); t0 = (hi[k] if d[k] > 0 else lo[k]) + 0.3 * d[k]
    cyl = m3.Manifold.cylinder(L, D / 2, D / 2, 32)                                           # вдоль +z от 0
    if k == 1: cyl = cyl.rotate([-90.0 if d[1] > 0 else 90.0, 0, 0])
    if k == 0: cyl = cyl.rotate([0, 90.0 if d[0] > 0 else -90.0, 0])
    if k == 2 and d[2] < 0: cyl = cyl.rotate([180.0, 0, 0])
    p = c.copy(); p[k] = t0; cyl = cyl.translate(list(p)); res = {}
    for q in TVERD:
        if q == n: continue
        x = cyl ^ M[q]
        if x.volume() > EPS: ql, qh = gab(x); res[q] = float((ql[k] - t0) if d[k] > 0 else (t0 - qh[k]))
    return res

def stroka(r, n=7): return "свободно" if not r else "; ".join("%s (через %.2f мм%s)" % (q, s, "" if v < 0 else ", %.2f мм3" % v) for q, (s, v) in sorted(r.items(), key=lambda t: t[1][0])[:n]) + (" … ещё %d" % (len(r) - n) if len(r) > n else "")
def stroka_o(r, n=6): return "свободно на 70 мм" if not r else "; ".join("%s (в %.1f мм от головки)" % (q, s) for q, s in sorted(r.items(), key=lambda t: t[1])[:n]) + (" … ещё %d" % (len(r) - n) if len(r) > n else "")

if __name__ == "__main__":
    print("деталей в блоке %d, из них гибких (ленты, провода) %d" % (len(IM), len(GIBKOE)))
    UZ = ["1", "2", "2_zerk", "1_zerk"]; ZAV = {}                                             # ZAV[деталь] = кто ей мешает (ставится позже неё)
    print("\n=== 1. ТЕЛЕЖКА НА ДОСКЕ: надевается с торца, пока доска в руках")
    for u in UZ[:1]:
        for sx in (1, -1):
            r = put(["telezhka" + u], (sx, 0, 0), L=40.0, krome=[n for n in TVERD if n != "klavisha" + u])
            print("   тележка %s вдоль доски в сторону %+d, рядом только доска: %s" % (u, sx, stroka(r)))
        r = put(["telezhka" + u], (0, 0, 1), L=8.0, krome=[n for n in TVERD if n != "klavisha" + u]); print("   тележка %s вверх с доски (рядом только доска): %s" % (u, stroka(r)))
    print("\n=== 2. ТЕЛЕЖКА В СОБРАННОМ БЛОКЕ: можно ли снять или надеть её, не вынимая доску (планка и винт сняты)")
    for u in UZ:
        for sx in (1, -1):
            r = put(["telezhka" + u], (sx, 0, 0), L=45.0, krome=["planka" + u, "vint_telezhki" + u]); print("   тележка %s в сторону x %+d: %s" % (u, sx, stroka(r, 4)))
    print("\n=== 3. ДОСКА С ТЕЛЕЖКОЙ: вверх из гнёзд (втулка, болт, планка и винт тележки сняты)")
    for u in UZ:
        sn = ["vtulka" + u, "bolt_doski" + u, "planka" + u, "vint_telezhki" + u]
        r = put(["klavisha" + u, "telezhka" + u], (0, 0, 1), L=14.0, krome=sn); print("   доска %s вверх: %s" % (u, stroka(r))); ZAV["klavisha" + u] = r
        r = put(["klavisha" + u, "telezhka" + u], (0, 0, 1), L=14.0); print("      то же, если втулка с болтом и планка с винтом стоят: %s" % stroka(r, 5))
    print("\n=== 4. КНОПКА: из стенки держателя вперёд (к доске)")
    for u in UZ:
        r = put(["knopka" + u, "shtok" + u], (0, PERED[u], 0), L=12.0); print("   кнопка %s: %s" % (u, stroka(r))); ZAV["knopka" + u] = r
    print("\n=== 5. ВТУЛКА И БОЛТ ДОСКИ: вдоль болта вперёд; подход отвёртки")
    for u in UZ:
        r = put(["vtulka" + u, "bolt_doski" + u], (0, PERED[u], 0), L=30.0); print("   болт со втулкой %s наружу: %s" % (u, stroka(r))); ZAV["bolt_doski" + u] = r
        o = otvertka("bolt_doski" + u, (0, PERED[u], 0)); print("      отвёртка Ø3,2 к болту %s: %s" % (u, stroka_o(o))); ZAV["otv_bolt" + u] = {q: (s, -1) for q, s in o.items()}
    print("\n=== 6. ПЛАНКА: из кармана тележки вперёд")
    for u in UZ:
        r = put(["planka" + u], (0, PERED[u], 0), L=14.0, krome=["vint_telezhki" + u]); print("   планка %s (винт снят): %s" % (u, stroka(r))); ZAV["planka" + u] = r
    print("\n=== 7. ВИНТ ТЕЛЕЖКИ: вверх; подход отвёртки сверху")
    for u in UZ:
        r = put(["vint_telezhki" + u], (0, 0, 1), L=14.0); print("   винт %s: %s" % (u, stroka(r))); o = otvertka("vint_telezhki" + u, (0, 0, 1)); print("      отвёртка сверху: %s" % stroka_o(o))
    print("\n=== 8. ДЕРЖАТЕЛИ И БОКОВИНЫ: вверх от пола (кнопки, доски и всё, что на них, сняты)")
    sn = [n for n in TVERD if n.startswith(("klavisha", "telezhka", "planka", "vint_telezhki", "vtulka", "bolt_doski", "knopka", "shtok"))]
    for n in ("derzhatel_kraj1", "derzhatel_para", "derzhatel_kraj1_zerk", "bokovina_L", "bokovina_P"):
        r = put([n], (0, 0, 1), L=26.0, krome=sn); print("   %s вверх: %s" % (n, stroka(r))); ZAV[n] = r
    for n, sx in (("bokovina_L", -1), ("bokovina_P", 1)):
        r = put([n], (sx, 0, 0), L=12.0, krome=sn); print("   %s вбок наружу: %s" % (n, stroka(r)))
        r = put([n], (sx, 0, 0), L=12.0); print("      то же при стоящих досках: %s" % stroka(r, 5))
    print("\n=== 9. ПРИВОД ЛЕНТ (детали домашнего узла, расставлены условно): ролики, звёздочки, столбики")
    for u in UZ:
        for n, dd in (("rolik" + u, (0, PERED[u], 0)), ("rolik" + u, (0, -PERED[u], 0)), ("zvezdochka" + u, (0, PERED[u], 0)), ("zvezdochka" + u, (0, -PERED[u], 0)),
                      ("stolbik_rolika" + u, (0, 0, 1)), ("stolbik_pered" + u, (0, 0, 1))):
            r = put([n], dd, L=30.0); print("   %-22s по (%+d, %+d, %+d): %s" % (n, dd[0], dd[1], dd[2], stroka(r, 5)))
        o = otvertka("vint_zvezdochki" + u, (0, PERED[u], 0)); o2 = otvertka("vint_zvezdochki" + u, (0, -PERED[u], 0))
        print("      отвёртка к винту звёздочки %s спереди: %s | сзади: %s" % (u, stroka_o(o, 3), stroka_o(o2, 3)))
