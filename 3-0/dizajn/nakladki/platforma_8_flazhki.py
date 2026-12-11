# -*- coding: utf-8 -*-
# УСЛОВНАЯ ПЛАТФОРМА НА 4 ТЕЛЕЖКИ из стенда с мотором под ленту с флажками (3-0/remni/lenta_kanat/motor_flazhki.py).
# Что делает:
#   1) в КОПИИ генераторов (не в репозитории!) запускает цепочку lenta_kanat.py → ruchnoj_stend.py → ruchnoj_ushki.py → motor_flazhki.py
#      с толщиной пола KL_TB (klepka.py в копии читает её из окружения; без переменной — прежние 2.5), потом сцену Blender
#      blender_lenta_kanat.py -- mflazhki (лента намотана на звёздочку и ролик) и снимает собранные сетки стенда при тележке на −21 / 0 / +21;
#   2) собирает из сеток (не CAD) блок на 2 ленты по раскладке klepka6: лента 1 — стенд как есть (мотор А лежит сзади, x > 0);
#      лента 2 — тот же узел, повёрнутый на 180° вокруг вертикали и сдвинутый на шаг вдоль грифа; мотор Б — копия мотора А,
#      отражённая по x (лежит рядом с А у того же края), его платформа срезана по торцу (y −8.95), к звёздочке ленты 2 — условный
#      длинный штык-цилиндр Ø5.4 сквозь трубку столбика ролика ленты 1; плюс зеркальная пара блока (суффикс _zerk) → 4 тележки с ровным шагом;
#      дно — условная плита (стендовое дно с пазами не берётся);
#   3) проверяет пересечения сеток (manifold) между деталями разных лент: неподвижные между собой и с подвижными (тележка, флажки,
#      винт, лента) при тележках на −21 / 0 / +21; шаг начинается с SHAG и растёт по 0.25 до первого чистого;
#   4) пишет npz в формате blok_lenta_x2.npz (imena, cveta, kols, vN, fN; x поперёк грифа, y вдоль, z вверх, низ дна z = 0) и картинки.
# Вход: путь к копии генераторов (папка, в которой лежит 3-0/remni/lenta_kanat). Выход: stl_platforma/blok_flazhki_x2.npz,
#       img/platforma_flazhki_uzel.png, img/platforma_flazhki_x2.png, отчёт в консоль (и stl_platforma/blok_flazhki_x2_otchet.txt).
# Запуск: python platforma_8_flazhki.py <копия> [--tb 1.0] [--shag 11.25] [--bez-gen]
#   --bez-gen — не перезапускать генераторы и Blender (взять уже снятые сетки из <копия>/3-0/remni/lenta_kanat/_uzel/).
import os, sys, json, subprocess, itertools, numpy as np, trimesh, manifold3d as m3

HERE = os.path.dirname(os.path.abspath(__file__))
ARGV = sys.argv[1:]
ROOT = ARGV[0]; TB = 1.0; SHAG0 = 11.25; GEN = "--bez-gen" not in ARGV
if "--tb" in ARGV: TB = float(ARGV[ARGV.index("--tb") + 1])
if "--shag" in ARGV: SHAG0 = float(ARGV[ARGV.index("--shag") + 1])
G = os.path.join(ROOT, "3-0", "remni", "lenta_kanat"); U = os.path.join(G, "_uzel"); os.makedirs(U, exist_ok=True)
PY = sys.executable; BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
XS = (-21.0, 0.0, 21.0)
LOG = []
CUT = set()
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)

# ---------- 1. генераторы и сцена ----------
CHITAT = r'''
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; xs = [float(s) for s in a[1:]]
sc = bpy.context.scene
tel = [o for o in sc.objects if o.type == 'MESH' and o.data.name == "m_tel"][0]
tel.animation_data_clear()                       # в сцене тележка анимирована — ключи убрать, ставить руками
for xc in xs:
    tel.location.x = xc; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    arr = {}; dn = []
    for ob in sc.objects:
        if ob.type != 'MESH' or not ob.visible_get(): continue
        e = ob.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        v = np.array([e.matrix_world @ p.co for p in me.vertices]); f = np.array([t.vertices[:] for t in me.loop_triangles]); e.to_mesh_clear()
        if not len(v): continue
        i = len(dn); arr["v%d" % i] = v; arr["f%d" % i] = f; dn.append(ob.data.name)
    arr["data"] = np.array(dn); np.savez_compressed(out.replace(".npz", "_x%+.0f.npz" % xc), **arr)
    print("снято: тележка x = %+.2f, объектов %d" % (tel.matrix_world.translation.x, len(dn)))
'''
if GEN:
    env = dict(os.environ, KL_TB=str(TB), PYTHONIOENCODING="utf-8")
    for f in ("lenta_kanat", "ruchnoj_stend", "ruchnoj_ushki", "motor_flazhki"):
        r = subprocess.run([PY, "-X", "utf8", f + ".py"], cwd=G, env=env, capture_output=True, text=True, encoding="utf-8", timeout=1200)
        assert r.returncode == 0, f + ": " + r.stderr[-1500:]
        for l in r.stdout.splitlines():
            if "ЧИСТО" in l or "проблем" in l: say("  генератор %s: %s" % (f, l[:200]))
    r = subprocess.run([BL, "-b", "--factory-startup", "-P", "blender_lenta_kanat.py", "--", "mflazhki"], cwd=G, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1200)
    assert "saved" in r.stdout, r.stdout[-1500:] + r.stderr[-1500:]
    for l in r.stdout.splitlines():
        if "путь ленты" in l: say("  сцена:", l.strip())
    sp = os.path.join(U, "chitat.py"); open(sp, "w", encoding="utf-8").write(CHITAT)
    r = subprocess.run([BL, "-b", os.path.join(G, "lenta_kanat_motor_flazhki.blend"), "--factory-startup", "-P", sp, "--", os.path.join(U, "uzel.npz")] + ["%g" % x for x in XS],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1200)
    for l in r.stdout.splitlines():
        if "снято" in l: say("  " + l)

def load(xc):
    d = np.load(os.path.join(U, "uzel_x%+.0f.npz" % xc))
    return {str(n): trimesh.Trimesh(d["v%d" % i], d["f%d" % i], process=True) for i, n in enumerate(d["data"])}
UZ = {xc: load(xc) for xc in XS}

# ---------- 2. роли деталей стенда ----------
STAT = {"m_ugolki": "ugolok", "vinty_ug": "vint_ugolka", "m_rejka": "doska", "stolbik": "stolbik_rolika", "m_stolbik_p": "stolbik_pered",
        "vinty_st": "vint_stolbika", "rolik": "rolik"}
ZV = {"venec": "zvezdochka", "vint_venca": "vint_zvezdochki"}
MOT = {"salazki": "salazki", "motor": "motor", "perehodnik": "perehodnik", "vinty_m2": "vint_motora", "platforma": "shtyk_platforma"}
MOV = {"m_tel": "telezhka", "m_ushkoA": "lenta_flazhok_A", "m_ushkoB": "lenta_flazhok_B", "m_vint": "vint_telezhki", "lenta": "lenta"}
COL = {"ugolok": (0.85, 0.55, 0.25), "vint": (0.8, 0.8, 0.82), "doska": (0.25, 0.3, 0.85), "stolbik": (0.85, 0.55, 0.25), "rolik": (0.85, 0.85, 0.87),
       "zvezdochka": (0.55, 0.8, 0.25), "salazki": (0.55, 0.45, 0.75), "motor": (0.12, 0.12, 0.14), "perehodnik": (0.3, 0.55, 0.95),
       "shtyk": (0.95, 0.8, 0.2), "platforma": (0.95, 0.8, 0.2), "telezhka": (0.1, 0.62, 0.2), "lenta": (0.95, 0.35, 0.1), "dno": (0.6, 0.62, 0.66)}
def cvet(nm):
    for k_, c in COL.items():
        if nm.startswith(k_): return c
    return (0.5, 0.5, 0.5)

Y_PLAT = -8.95; R_SHT = 2.7                         # торец платформы мотора (lenta_kanat / klepka); штык Б Ø5.4 (klepka6: R_SH = TB_RI − 0.15)
X_R = json.load(open(os.path.join(G, "params_m.json")))["X_R"]
ZM = (UZ[0.0]["rolik"].bounds[0][2] + UZ[0.0]["rolik"].bounds[1][2]) / 2   # ось звёздочки и ролика

def tf(m, rot=False, dy=0.0, mirx=False):
    m = m.copy(); M = np.eye(4)
    if rot: M = np.diag([-1, -1, 1, 1]) @ M
    if mirx: M = np.diag([-1, 1, 1, 1]) @ M
    M[1, 3] += dy; m.apply_transform(M)               # trimesh сам переворачивает грани при отражении
    assert m.volume > 0
    return m

def mirror_y(m, ym):
    m = m.copy(); m.apply_transform(np.diag([1, -1, 1, 1])); m.vertices[:, 1] += 2 * ym
    assert m.volume > 0; return m

def blok(p, xc_loc=(0.0, 0.0)):
    """блок на 2 ленты: {имя: (сетка, роль-группа)}; группа: 'S1','S2' — неподвижное ленты 1/2, 'M1','M2' — подвижное, 'D' — привод"""
    u = UZ[0.0]; out = {}
    for k_, nm in STAT.items():
        out[nm + "1"] = (u[k_], "S1"); out[nm + "2"] = (tf(u[k_], rot=True, dy=p), "S2")
    for k_, nm in ZV.items():
        out[nm + "1"] = (u[k_], "S1"); out[nm + "2"] = (tf(u[k_], rot=True, dy=p), "S2")
    for k_, nm in MOT.items():
        out[nm + "_A"] = (u[k_], "DA")
    for k_, nm in MOT.items():                                  # мотор Б — копия А, отражённая по x
        m = tf(u[k_], mirx=True)
        if k_ == "platforma":
            m = m.slice_plane([0, Y_PLAT, 0], [0, -1, 0], cap=True); nm = "platforma"   # только диск платформы, штык — отдельно
        out[nm + "_B"] = (m, "DB")
    # УСЛОВНО (как общий столбик klepka7): задние столбики роликов лент 2 и 3 (оба на x = +20.2) при зеркале заходят друг в друга —
    # столбик ленты 2 режется плоскостью зеркала y = 1.5·шаг (с зеркальным получается один общий), его винты за плоскостью убираются
    ym = 1.5 * p; st = out["stolbik_rolika2"][0]
    if st.bounds[1][1] > ym:
        CUT.add("stolbik_rolika2: срезан по y = %.2f (было до %.2f)" % (ym, st.bounds[1][1]))
        out["stolbik_rolika2"] = (st.slice_plane([0, ym, 0], [0, -1, 0], cap=True), "S2")
        vs = out["vint_stolbika2"][0].split(only_watertight=False); keep = [v for v in vs if v.bounds[1][1] <= ym]
        if len(keep) < len(vs): CUT.add("vint_stolbika2: убрано винтов %d из %d (за плоскостью зеркала)" % (len(vs) - len(keep), len(vs)))
        out["vint_stolbika2"] = (trimesh.util.concatenate(keep), "S2")
    y_end = p + 0.8                                             # до наружного торца звёздочки ленты 2 (повёрнута: y p−2.5…p+0.8)
    sh = trimesh.creation.cylinder(radius=R_SHT, segment=[[-X_R, Y_PLAT, ZM], [-X_R, y_end, ZM]], sections=48)
    out["shtyk_dlinnyj_B"] = (sh, "DB")
    for i, (rot, dy, xl) in enumerate(((False, 0.0, xc_loc[0]), (True, p, xc_loc[1])), 1):
        for k_, nm in MOV.items():
            out[nm + str(i)] = (tf(UZ[xl][k_], rot=rot, dy=dy), "M%d" % i)
    return out

def mf(m): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))

def proverka(p):
    """пересечения между деталями РАЗНЫХ лент/приводов; возвращает {(a, b): [объём, {положения}]}.
    Неподвижное: дважды блок (лента 1, 2, привод А, Б) + зеркальный (4, 3, А', Б'). Подвижное — тележка, флажки, винт, лента при −21/0/+21."""
    ym = 1.5 * p; S = {}; Mv = {}
    LN = {"S1": 1, "M1": 1, "S2": 2, "M2": 2, "DA": "A", "DB": "B"}; LZ = {"S1": 4, "M1": 4, "S2": 3, "M2": 3, "DA": "A'", "DB": "B'"}
    for xc in XS:
        b = blok(p, (xc, xc))
        for n, (m, g) in b.items():
            for zerk in (False, True):
                nn = n + ("_zerk" if zerk else ""); ln = (LZ if zerk else LN)[g]; mm = mirror_y(m, ym) if zerk else m
                if g[0] == "M": Mv.setdefault(nn, {})[xc] = (mm, ln)
                elif xc == 0.0: S[nn] = (mm, ln)
    cache = {}
    def M_(key, m):
        if key not in cache: cache[key] = mf(m)
        return cache[key]
    def v2(ka, a, kb, b_):
        if (a.bounds[1] < b_.bounds[0]).any() or (b_.bounds[1] < a.bounds[0]).any(): return 0.0
        return (M_(ka, a) ^ M_(kb, b_)).volume()
    skip = {frozenset((1, "A")), frozenset((4, "A'"))}           # мотор А — привод ленты 1 (проверено генератором)
    def ok(na, la, nb, lb):
        if la == lb or frozenset((la, lb)) in skip: return True
        if "shtyk_dlinnyj_B" in na + nb and "zvezdochk" in na + nb and {la, lb} in ({"B", 2}, {"B'", 3}): return True
        # ↑ штык Б входит в звёздочку ленты 2 и в него вкручен её винт (vint_zvezdochki) — так же, как у ленты 1 штык платформы А (генератор это разрешает)
        return False
    bad = {}
    def put(a, b_, v, pos):
        if v > 0.005: bad.setdefault((a, b_), [0.0, set()]); bad[(a, b_)][0] = max(bad[(a, b_)][0], v); bad[(a, b_)][1].add(pos)
    sn = list(S)
    for i in range(len(sn)):
        for j in range(i + 1, len(sn)):
            (ma, la), (mb, lb) = S[sn[i]], S[sn[j]]
            if not ok(sn[i], la, sn[j], lb): put(sn[i], sn[j], v2(sn[i], ma, sn[j], mb), "неподв.")
    for nm_, d in Mv.items():
        for xc, (mm, lm) in d.items():
            for n2, (m2, l2) in S.items():
                if not ok(nm_, lm, n2, l2): put(nm_, n2, v2((nm_, xc), mm, n2, m2), "%s@%+.0f" % (nm_, xc))
    mv = list(Mv)
    for i in range(len(mv)):
        for j in range(i + 1, len(mv)):
            for xa in XS:
                for xb in XS:
                    (ma, la), (mb, lb) = Mv[mv[i]][xa], Mv[mv[j]][xb]
                    if not ok(mv[i], la, mv[j], lb): put(mv[i], mv[j], v2((mv[i], xa), ma, (mv[j], xb), mb), "%+.0f/%+.0f" % (xa, xb))
    return bad

# ---------- 3. шаг ----------
p = SHAG0; first = None
while True:
    bad = proverka(p)
    say("шаг %.2f: %s" % (p, "ЧИСТО" if not bad else "%d пар пересекаются" % len(bad)))
    if p == SHAG0 and bad:
        first = bad
        for (a, b), (v, cs) in sorted(bad.items(), key=lambda t: -t[1][0])[:25]:
            say("   %s × %s: до %.2f мм³ (%s)" % (a, b, v, ", ".join(sorted(cs))[:120]))
    if not bad: break
    p = round(p + 0.25, 2)
    assert p < 25, "шаг не нашёлся до 25 мм"
SHAG = p

# ---------- 4. сборка и npz ----------
CUT.clear()
YM = 1.5 * SHAG
b1 = blok(SHAG); b2 = blok(SHAG)
arr = {}; im = []; cv = []; kols = []
def add(nm, m, kol):
    i = len(im); arr["v%d" % i] = np.asarray(m.vertices, float); arr["f%d" % i] = np.asarray(m.faces, np.int64); im.append(nm); cv.append(cvet(nm)); kols.append(kol)
for n, (m, g) in b1.items(): add(n, m, "blok1")
for n, (m, g) in b2.items(): add(n + "_zerk", mirror_y(m, YM), "blok2_zerkalnyj")
V = np.vstack([arr["v%d" % i] for i in range(len(im))])
# условное дно: плита z 0…TB; в зоне моторов — по салазкам, в области пальцев — ±26
sal = np.vstack([arr["v%d" % i] for i, n in enumerate(im) if n.startswith("salazki")])
y_m1 = max(arr["v%d" % i][:, 1].max() for i, n in enumerate(im) if n.startswith(("salazki", "motor", "perehodnik", "platforma")) and not n.endswith("_zerk"))
y_m2 = min(arr["v%d" % i][:, 1].min() for i, n in enumerate(im) if n.startswith(("salazki", "motor", "perehodnik", "platforma")) and n.endswith("_zerk"))
xm = np.abs(sal[:, 0]).max()
dno = trimesh.util.concatenate([trimesh.creation.box(bounds=[[-xm, V[:, 1].min(), 0], [xm, y_m1, TB]]),
                                trimesh.creation.box(bounds=[[-26, y_m1, 0], [26, y_m2, TB]]),
                                trimesh.creation.box(bounds=[[-xm, y_m2, 0], [xm, V[:, 1].max(), TB]])])
add("dno", dno, "dno_uslovnoe")
arr["imena"] = np.array(im); arr["cveta"] = np.array(cv, float); arr["kols"] = np.array(kols)
OUTD = os.path.join(HERE, "stl_platforma"); os.makedirs(OUTD, exist_ok=True)
np.savez_compressed(os.path.join(OUTD, "blok_flazhki_x2.npz"), **arr)

# ---------- 5. числа ----------
def bb(prefix, zerk=None):
    vs = [arr["v%d" % i] for i, n in enumerate(im) if n.startswith(prefix) and (zerk is None or n.endswith("_zerk") == zerk)]
    v = np.vstack(vs); return v.min(0), v.max(0)
V = np.vstack([arr["v%d" % i] for i in range(len(im))])
say("ШАГ %.2f, зеркало y = %.3f; объектов %d; габарит x %.2f…%.2f, y %.2f…%.2f (длина %.2f), z %.2f…%.2f" % (SHAG, YM, len(im), V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), np.ptp(V[:, 1]), V[:, 2].min(), V[:, 2].max()))
for n in sorted(im, key=lambda s: (s.endswith("_zerk"), s)):
    i = im.index(n); v = arr["v%d" % i]
    say("  %-26s x %7.2f…%7.2f  y %7.2f…%7.2f  z %6.2f…%6.2f" % (n, v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
for c in sorted(CUT): say("УСЛОВНО:", c)
open(os.path.join(OUTD, "blok_flazhki_x2_otchet.txt"), "w", encoding="utf-8").write("\n".join(LOG))

# ---------- 6. картинки ----------
import pyvista as pv
IMG = os.path.join(HERE, "img"); os.makedirs(IMG, exist_ok=True)
def risuj(fn, items, cams, titles):
    pl = pv.Plotter(off_screen=True, shape=(1, len(cams)), window_size=(700 * len(cams), 650), border=False); pl.set_background("white")
    for k_, (cam, t) in enumerate(zip(cams, titles)):
        pl.subplot(0, k_)
        for m, c in items:
            pl.add_mesh(pv.PolyData(m.vertices, np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()), color=c, smooth_shading=False)
        pl.camera_position = cam[:3]
        if cam[3]: pl.enable_parallel_projection()
        pl.add_text(t, font_size=11, color="black")
    pl.screenshot(fn); pl.close()
u0 = UZ[0.0]; cols0 = {"osnova": COL["dno"]}
uz_items = [(m, cols0.get(n, cvet((STAT.get(n) or ZV.get(n) or MOT.get(n) or MOV.get(n) or n)))) for n, m in u0.items()]
c0 = np.array([0, -20, 12])
risuj(os.path.join(IMG, "platforma_flazhki_uzel.png"), uz_items,
      [((-95, -130, 95), tuple(c0), (0, 0, 1), False), ((0, -160, 14), tuple(c0), (0, 0, 1), True), ((0, -20, 170), tuple(c0), (0, 1, 0), True)],
      ["stend: tri chetverti", "sboku (vdol' y)", "sverhu"])
itm = [(trimesh.Trimesh(arr["v%d" % i], arr["f%d" % i], process=False), tuple(arr["cveta"][i])) for i in range(len(im))]
cy = (V[:, 1].min() + V[:, 1].max()) / 2
risuj(os.path.join(IMG, "platforma_flazhki_x2.png"), itm,
      [((-150, cy - 150, 140), (0, cy, 10), (0, 0, 1), False), ((0, cy, 260), (0, cy, 10), (0, 1, 0), True),
       ((-260, cy, 14), (0, cy, 14), (0, 0, 1), True), ((0, V[:, 1].min() - 200, 14), (0, cy, 14), (0, 0, 1), True)],
      ["tri chetverti", "sverhu", "sboku (s -x)", "s torca (s -y)"])
say("готово:", os.path.join(OUTD, "blok_flazhki_x2.npz"))
