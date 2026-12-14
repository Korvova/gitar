# -*- coding: utf-8 -*-
# ФИЗИКА УЗЛА «ДОСКА + ТЕЛЕЖКА + КНОПКА + ЛЕНТА» В MuJoCo (14.12.2026). Владелец: «в физическом движке соберёшь полностью блок, пощёлкаешь,
# покрутишь?». Здесь один узел (дорожка 1) блока: доска лежит ребром в угловых гнёздах боковин и на опорах держателя, палка давит на шток
# кнопки (пружина), тележка лежит на доске, узел ленты (планка с винтом и ушками) ходит вдоль грифа и возит тележку, сверху давит «палец».
# ГЕОМЕТРИЯ — НАСТОЯЩИЕ СЕТКИ блока, разрезанные на выпуклые куски (движок сталкивает только выпуклое): разрез точный, проверяется объёмом.
# Упрощено и названо в отчёте: круглый конец прорези тележки спрямлён; лента не моделируется — её узел подвешен на пружинах (податливость
# натянутой ленты — допущение); кнопка — пружина до щелчка и упор, без «провала» после щелчка; палец — шарик, податливый на сдвиг.
# Единицы: мм, кг, с; сила в мН (в отчёте переведена в Н).
# Вход: stl_platforma/blok_klavishi_x2.npz, stl_platforma/kreplenie/{klavisha.stl, param.json}. Выход: текст, img/mujoco_*.png.
# Запуск: python platforma_15_mujoco.py
import os, sys, json, math, time, numpy as np, manifold3d as m3, trimesh, mujoco
H = os.path.dirname(os.path.abspath(__file__)); sys.setrecursionlimit(5000)
Z = np.load(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]
P = json.load(open(os.path.join(H, "stl_platforma", "kreplenie", "param.json"), encoding="utf-8")); C = np.array([0.0, P["Y_OS"], P["Z_OS"]]); A0 = P["A0"]
F_KN, KN_HOD, KN_MAX = 1.6, 0.25, 0.35                                # кнопка: усилие щелчка (Н, типовая тактовая 160 гс — допущение), ход до щелчка и полный
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
def kub(lo, hi): return m3.Manifold.cube([hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]]).translate(list(lo))
def gab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
# ---------- точное разбиение многогранника на выпуклые куски: резать плоскостями граней у вогнутых рёбер, сначала самыми большими
def tm(m): me = m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3].astype(float), np.asarray(me.tri_verts), process=False)
def klyuch(n, d):
    i0 = int(np.argmax(np.abs(n)))
    if n[i0] < 0: n, d = -n, -d
    return (round(float(n[0]), 4), round(float(n[1]), 4), round(float(n[2]), 4), round(float(d), 3))
def vyp(m, tol=3e-4, glub=0):
    v = m.volume()
    if v < 2e-5: return []
    chasti = m.decompose()
    if len(chasti) > 1: return [k for c in chasti for k in vyp(c, tol, glub + 1)]
    if m.hull().volume() - v <= max(tol, 3e-5 * v) or glub > 300: return [m]
    t = tm(m); adj = t.face_adjacency; idx = np.where((~t.face_adjacency_convex) & (t.face_adjacency_angles > 0.02))[0]
    if len(idx) == 0: return [m]
    pl = {}
    for f in range(len(t.faces)):
        k = klyuch(t.face_normals[f], float(t.face_normals[f] @ t.triangles_center[f])); pl[k] = pl.get(k, 0.0) + float(t.area_faces[f])
    kand = {}
    for e in idx:
        for f in adj[e]:
            n = t.face_normals[f]; d = float(n @ t.triangles_center[f]); k = klyuch(n, d)
            if k not in kand: kand[k] = (pl.get(k, 0.0), n, d)
    for k in sorted(kand, key=lambda q: -kand[q][0]):
        _, n, d = kand[k]; a, b = m.split_by_plane([float(n[0]), float(n[1]), float(n[2])], float(d))
        if a.volume() > 2e-5 and b.volume() > 2e-5 and a.volume() + b.volume() > 0.999 * v: return vyp(a, tol, glub + 1) + vyp(b, tol, glub + 1)
    return [m]
def tochnost(m, kuski):
    ob = [k.hull() for k in kuski]; u = m3.Manifold.batch_boolean(ob, m3.OpType.Add) if len(ob) > 1 else ob[0]; return (u - m).volume(), (m - u).volume()
def versh(m):
    me = m.hull().to_mesh(); return np.unique(np.round(np.asarray(me.vert_properties)[:, :3].astype(float), 5), axis=0)
def pov(m, grad): return m.translate(list(-C)).rotate([grad, 0.0, 0.0]).translate(list(C))          # вокруг оси качания доски; + — передним краем вверх
# ---------- куски деталей (все — в координатах блока, в покое)
def kuski_doski():
    t = trimesh.load(os.path.join(H, "stl_platforma", "kreplenie", "klavisha.stl")); t.merge_vertices(); c, s = math.cos(-A0), math.sin(-A0)
    rov = mf(np.round((t.vertices - C) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T + C, 4), t.faces)      # доска «ровно»: в этом положении её грани точные
    def prizma(pts): return m3.Manifold.extrude(m3.CrossSection([[(float(y), float(z)) for y, z in pts]]), 52.0).rotate([90.0, 0.0, 90.0]).translate([-26.0, 0.0, 0.0])
    PR = [[(-5.0, 17.15), (-3.1, 17.15), (-3.1, 19.44), (-5.0, 19.44)], [(-5.0, 19.44), (-4.2, 19.44), (-4.2, 20.0)], [(-4.2, 19.44), (-3.1, 19.44), (-3.1, 21.15), (-4.2, 21.15)],
          [(-5.0, 20.55), (-4.2, 20.55), (-4.2, 21.15), (-5.0, 21.15)], [(-3.1, 18.65), (2.3, 19.55), (2.3, 21.15), (-3.1, 21.15)]]       # верх доски: ребро, паз под зуб, губа над пазом, плита со скосом низа
    verh = [prizma(p) for p in PR]; niz = vyp(rov ^ kub((-30, -10, 0), (30, 10, 17.15)))                       # низ (палка, язычок с щелью) — автоматически
    l1, n1 = tochnost(rov ^ kub((-30, -10, 17.15), (30, 10, 30)), verh); l2, n2 = tochnost(rov ^ kub((-30, -10, 0), (30, 10, 17.15)), niz)
    k = [pov(x, math.degrees(A0)) for x in verh + niz]; l3 = (m3.Manifold.batch_boolean([x.hull() for x in k], m3.OpType.Add) - M["klavisha1"]).volume()
    return k, "доска: кусков %d (верх %d призм, низ %d); лишнего в верхе %.3f, в низу %.3f мм3 (низ язычка, не рабочее место), не хватает %.4f; против доски блока лишнего %.3f мм3" % (len(k), len(verh), len(niz), l1, l2, n1 + n2, l3)
def kuski_telezhki():
    tel = M["telezhka1"] - kub((-P["D_OTV"] / 2, 4.6 - P["D_OTV"] / 2 - 0.01, P["Z_PLV"] + 0.3), (P["D_OTV"] / 2, 4.6 + 0.01, 30)); k = vyp(tel); l, n = tochnost(tel, k)
    return k, "тележка: кусков %d; лишнего %.4f, не хватает %.4f мм3 (круглый конец прорези спрямлён: −%.2f мм3)" % (len(k), l, n, M["telezhka1"].volume() - tel.volume())
def kuski_nepodv():
    r = []; s = []
    for n, m in (("bokL", M["bokovina_L"]), ("bokP", M["bokovina_P"]), ("derzh", M["derzhatel_kraj1"] ^ kub((-14, -10.2, 15.0), (4.5, -2.4, 18)))):
        k = vyp(m); l, nn = tochnost(m, k); r += [(n, x) for x in k]; s.append("%s %d (лишнего %.4f)" % (n, len(k), l))
    bob = (M["derzhatel_kraj1"] ^ kub((P["BOB_X0"] - 0.05, -9.7, 8.6), (P["BOB_X1"] + 0.05, P["BOB_Y"] + 0.05, P["BOB_Z"] + 0.05))).hull(); r.append(("bob", bob))
    return r, "неподвижное: " + ", ".join(s) + ", бобышка втулки — одним куском"

def model(mu=0.3, mu_p=0.8, k_lz=300.0, dt=5e-5):
    """Собрать сцену. mu — трение пластик–пластик, mu_p — палец–тележка, k_lz — жёсткость подвеса узла ленты по вертикали, мН/мм."""
    kd, sd = kuski_doski(); kt, st = kuski_telezhki(); kn, sn = kuski_nepodv(); A, G = [], {"mir": [], "doska": [], "tel": []}
    def setka(imya, m, kuda, cls="pl"):
        v = versh(m)
        if len(v) < 4 or m.volume() < 1e-3: return
        A.append('<mesh name="%s" vertex="%s"/>' % (imya, " ".join("%.5f" % x for x in v.ravel()))); G[kuda].append('<geom type="mesh" mesh="%s" class="%s"/>' % (imya, cls))
    for i, (n, m) in enumerate(kn): setka("n%d_%s" % (i, n), m, "mir")
    for i, m in enumerate(kd): setka("d%d" % i, m, "doska")
    for i, m in enumerate(kt): setka("t%d" % i, m, "tel")
    lo, hi = gab(M["vtulka1"]); xv, zv = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2                                # втулка: цилиндр и буртик вдоль грифа
    G["mir"] += ['<geom type="cylinder" fromto="%.3f %.3f %.3f %.3f %.3f %.3f" size="%.3f" class="pl"/>' % (xv, lo[1], zv, xv, P["Y_G3"], zv, P["R_VT"]),
                 '<geom type="cylinder" fromto="%.3f %.3f %.3f %.3f %.3f %.3f" size="%.3f" class="pl"/>' % (xv, P["Y_G3"], zv, xv, hi[1], zv, P["R_BT"])]
    for n, dr in (("zvezdochka1", 0.0), ("rolik1", 0.4)):                                                        # звёздочка (по вершинам зубьев) и ролик с лентой — цилиндрами
        lo, hi = gab(M[n]); G["mir"].append('<geom type="cylinder" fromto="%.3f %.3f %.3f %.3f %.3f %.3f" size="%.3f" class="pl"/>' % ((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2, (lo[0] + hi[0]) / 2, hi[1], (lo[2] + hi[2]) / 2, (hi[2] - lo[2]) / 2 + dr))
    lo, hi = gab(M["planka1"]); pb = '<geom type="box" pos="%.4f %.4f %.4f" size="%.4f %.4f %.4f" class="pl"/>' % (*((lo + hi) / 2), *((hi - lo) / 2))
    bl, bh = gab(M["lenta_flazhok_B1"] ^ kub((-5, 2.6, 18.4), (5, 10, 30))); bb = '<geom type="box" pos="%.4f %.4f %.4f" size="%.4f %.4f %.4f" class="pl"/>' % (*((bl + bh) / 2), *((bh - bl) / 2))     # бобышка ушка Б
    sl, sh = gab(M["shtok1"]); sb = '<geom type="box" pos="%.4f %.4f %.4f" size="%.4f %.4f %.4f" class="pl"/>' % (*((sl + sh) / 2), *((sh - sl) / 2))
    x = """<mujoco model="uzel">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="%g" gravity="0 0 -9810" integrator="implicitfast" cone="elliptic" impratio="10" iterations="100" tolerance="1e-10"><flag multiccd="enable"/></option>
  <size memory="300M"/>
  <visual><global offwidth="1280" offheight="800"/><quality shadowsize="2048"/></visual>
  <default>
    <default class="pl"><geom condim="3" friction="%g 0.005 0.0001" solref="1e-4 1" solimp="0.99 0.999 0.001" density="1.24e-6" margin="0" rgba="0.55 0.6 0.65 1"/></default>
    <default class="pal"><geom condim="3" priority="1" friction="%g 0.005 0.0001" solref="2e-4 1" solimp="0.95 0.99 0.01" density="1e-6" rgba="0.9 0.7 0.6 0.6"/></default>
  </default>
  <asset>%s</asset>
  <worldbody>
    <light pos="30 -60 90" dir="-0.3 0.6 -0.8" diffuse="0.9 0.9 0.9"/>
    %s
    <body name="doska"><freejoint name="j_doska"/>%s</body>
    <body name="tel"><freejoint name="j_tel"/>%s</body>
    <body name="uzel"><inertial pos="0 4.6 20" mass="2e-4" diaginertia="1e-3 1e-3 1e-3"/>
      <joint name="ux" type="slide" axis="1 0 0" damping="0.5"/><joint name="uy" type="slide" axis="0 1 0" stiffness="3000" damping="1.5"/>
      <joint name="uz" type="slide" axis="0 0 1" stiffness="%g" damping="0.5"/><joint name="ukr" type="hinge" axis="1 0 0" pos="0 0 17.64" stiffness="2000" damping="0.3"/>
      %s %s</body>
    <body name="shtok"><inertial pos="%.3f %.3f %.3f" mass="1e-4" diaginertia="1e-4 1e-4 1e-4"/>
      <joint name="kn" type="slide" axis="0 -1 0" range="0 %g" stiffness="%g" damping="1.6" solreflimit="1e-4 1" solimplimit="0.99 0.999 0.001"/>%s</body>
    <body name="palec" pos="0 0 %.3f"><inertial pos="0 0 0" mass="5e-3" diaginertia="0.1 0.1 0.1"/>
      <joint name="px" type="slide" axis="1 0 0" stiffness="1000" damping="4.5"/><joint name="py" type="slide" axis="0 1 0" stiffness="1000" damping="4.5"/><joint name="pz" type="slide" axis="0 0 1" damping="6"/>
      <geom type="sphere" size="6" class="pal"/></body>
  </worldbody>
  <actuator><position name="lenta" joint="ux" kp="50000" kv="6"/><motor name="nazhim" joint="pz" gear="1"/></actuator>
</mujoco>""" % (dt, mu, mu_p, "".join(A), "".join(G["mir"]), "".join(g.replace('class="pl"', 'class="pl" rgba="0.15 0.5 0.3 1"') for g in G["doska"]),
                "".join(g.replace('class="pl"', 'class="pl" rgba="0.75 0.65 0.5 1"') for g in G["tel"]), k_lz, pb, bb, *((sl + sh) / 2), KN_MAX, F_KN * 1000.0 / KN_HOD, sb, P["Z_VERH"] + 6.0 + 0.05)
    md = mujoco.MjModel.from_xml_string(x); return md, (sd, st, sn)

class Stend:
    def __init__(s, **kw):
        s.m, s.opis = model(**kw); s.d = mujoco.MjData(s.m); m = s.m; s.dt = m.opt.timestep
        s.q = {n: m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)] for n in ("j_doska", "j_tel", "ux", "uy", "uz", "ukr", "kn", "px", "py", "pz")}
        s.jid = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n) for n in ("px", "py", "pz", "ux")}; s.b = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n) for n in ("doska", "tel", "uzel", "shtok", "palec")}
    def sbros(s, xt=0.0, xf=None, yf=0.3, palec=True, px_svobodno=False):
        m, d = s.m, s.d; mujoco.mj_resetData(m, d); xf = xt if xf is None else xf
        d.qpos[s.q["j_tel"]] = xt; d.qpos[s.q["ux"]] = xt; d.ctrl[0] = xt; d.qpos[s.q["px"]] = xf; d.qpos[s.q["py"]] = yf; m.qpos_spring[s.q["px"]] = xf; m.qpos_spring[s.q["py"]] = yf
        m.jnt_stiffness[s.jid["px"]] = 0.0 if px_svobodno else 1000.0
        if not palec: d.qpos[s.q["pz"]] = 30.0                                                                   # палец убран вверх и там удержан
        s.palec = palec; d.ctrl[1] = 0.0 if palec else 5e-3 * 9810.0; mujoco.mj_forward(m, d)
    def shag(s, t): mujoco.mj_step(s.m, s.d, nstep=max(1, int(round(t / s.dt))))
    def ugol_doski(s): q = s.d.qpos[s.q["j_doska"] + 3: s.q["j_doska"] + 7]; return -2.0 * math.atan2(q[1], q[0])       # + — передним краем вниз, рад
    def os_doski(s):
        R = np.zeros(9); mujoco.mju_quat2Mat(R, s.d.qpos[s.q["j_doska"] + 3: s.q["j_doska"] + 7]); return R.reshape(3, 3) @ C + s.d.qpos[s.q["j_doska"]: s.q["j_doska"] + 3] - C
    def tel(s):
        q = s.d.qpos[s.q["j_tel"]: s.q["j_tel"] + 7]; return q[:3].copy(), -2.0 * math.atan2(q[4], q[3]), 2.0 * math.atan2(q[6], q[3])   # сдвиг, наклон вперёд, поворот в плане
    def kasaniya(s):
        r = {}
        for i in range(s.d.ncon):
            c = s.d.contact[i]; f = np.zeros(6); mujoco.mj_contactForce(s.m, s.d, i, f)
            if f[0] < 1.0: continue
            a, b = sorted((int(s.m.geom_bodyid[c.geom1]), int(s.m.geom_bodyid[c.geom2]))); r[(a, b)] = r.get((a, b), 0.0) + f[0]
        return r
    def nazhat(s, fmax=6.0, t=0.30):
        """Палец давит с ростом силы 0…fmax Н за t с. Возвращает (сила при щелчке или None, сила при упоре кнопки, наибольший ход штока, запись)."""
        n = int(t / 1e-3); zap = []; fk = fu = None; b = s.b
        for i in range(n + 1):
            f = fmax * i / n; s.d.ctrl[1] = -f * 1000.0; s.shag(1e-3); h = float(s.d.qpos[s.q["kn"]]); k = s.kasaniya()
            zap.append((f, h, s.ugol_doski(), s.tel()[1], k.get(tuple(sorted((b["tel"], b["uzel"]))), 0.0) / 1000.0))
            if fk is None and h >= KN_HOD: fk = f
            if fu is None and h >= KN_MAX - 0.003: fu = f
        return fk, fu, max(z[1] for z in zap), zap

if __name__ == "__main__":
    t0 = time.time(); S = Stend(); print("MuJoCo %s; шаг %.0f мкс; тел %d, кусков-геометрий %d" % (mujoco.__version__, S.dt * 1e6, S.m.nbody - 1, S.m.ngeom)); [print("   " + x) for x in S.opis]
    m1, m2, m3_ = (S.m.body_mass[S.b[n]] * 1000 for n in ("doska", "tel", "uzel")); print("   массы: доска %.2f г, тележка %.2f г" % (m1, m2))
    print("\n=== 1. ПОЛОЖИЛ И ОТПУСТИЛ: детали стоят как в чертеже? (0,2 с без пальца)")
    S.sbros(palec=False); S.shag(0.2); os_ = S.os_doski(); p, nk, pv = S.tel(); k = S.kasaniya(); im = {v: n for n, v in S.b.items()}; im[0] = "опоры"
    print("   доска: повернулась на %+.3f° (плюс — передним краем вниз), ось качания ушла на y %+.4f, z %+.4f мм; ход штока %.4f мм" % (math.degrees(S.ugol_doski()), os_[1], os_[2], S.d.qpos[S.q["kn"]]))
    print("   тележка: сдвиг x %+.4f, y %+.4f, z %+.4f мм; наклон %+.3f°, поворот в плане %+.3f°" % (*p, math.degrees(nk), math.degrees(pv)))
    print("   кто на кого опирается (сила, мН): " + "; ".join("%s–%s %.1f" % (im[a], im[b], f) for (a, b), f in sorted(k.items())))
    print("   (%.0f с)" % (time.time() - t0))
    PL = P["PLECHO"]; rasch = lambda y: F_KN * PL / (y - P["Y_OS"]) if y > P["Y_OS"] + 0.3 else float("inf")
    print("\n=== 2. ЖМУ ПАЛЬЦЕМ: где и с какой силой щёлкает (кнопка %.1f Н; палец — шарик, на сдвиг податлив 1 Н/мм, трение о тележку 0,8)" % F_KN)
    print("   y пальца — вдоль грифа: тележка от %.2f (зад) до %.2f (перёд), ось качания доски y = %.1f; «расчёт» — по плечам, без трения и сдвига пальца" % (P["TY0"], P["TY1"], P["Y_OS"]))
    REZ = {}
    for xt in (0.0, 21.1, -21.1):
        print("   тележка на x = %+.1f:" % xt)
        for yf in (-5.5, -4.0, -2.5, -1.0, 0.3, 2.0, 3.5, 5.0, 6.2):
            S.sbros(xt=xt, yf=yf); S.shag(0.03); fk, fu, hm, zap = S.nazhat(); zk = next((z for z in zap if z[1] >= KN_HOD), zap[-1]); REZ[(xt, yf)] = (fk, fu, hm, zap)
            upor = next((z[0] for z in zap if z[4] > 0.02), None); p_, nk, pv = S.tel()
            print("      y %+.1f: %s; расчёт %s; ход штока до %.2f мм; доска при щелчке %+.2f°, тележка относительно доски %+.2f°; %s" % (
                yf, ("щелчок при %.2f Н" % (fk + 0.05)) if fk is not None else "НЕТ щелчка до 6 Н", ("%.2f Н" % rasch(yf)) if rasch(yf) < 50 else "—", hm, math.degrees(zk[2]), math.degrees(zk[3] - zk[2]),
                ("тележка легла на планку при %.2f Н" % upor) if upor is not None else "планки не касается"))
    print("   то же посередине тележки, но палец в стороне от её оси (x ±3 мм): ", end="")
    for dx in (3.0, -3.0): S.sbros(xt=0.0, xf=dx, yf=0.3); S.shag(0.03); fk, fu, hm, zap = S.nazhat(); print("x %+.0f: %s; " % (dx, ("щелчок при %.2f Н" % (fk + 0.05)) if fk is not None else "нет щелчка"), end="")
    print()
    for nm, kw in (("палец скользкий (трение о тележку 0,02: почти чистая сила вниз)", dict(mu_p=0.02)), ("трение пластика 0,5 вместо 0,3", dict(mu=0.5)), ("трение пластика 0,15", dict(mu=0.15))):
        S2 = Stend(**kw); r = []
        for yf in (-1.0, 0.3, 3.5, 6.2): S2.sbros(xt=0.0, yf=yf); S2.shag(0.03); fk = S2.nazhat()[0]; r.append("y %+.1f: %s" % (yf, ("%.2f Н" % (fk + 0.05)) if fk is not None else "нет"))
        print("   %s — %s" % (nm, "; ".join(r)))
    print("   (%.0f с)" % (time.time() - t0))
    print("\n=== 3. КАЧУ ТЕЛЕЖКУ ЛЕНТОЙ по всему ходу (±21,1 мм, 60 мм/с): сила на ленте, перекос тележки, не щёлкает ли сама")
    def hod(S, f_pal, yf=0.3):
        S.sbros(xt=0.0, yf=yf, palec=f_pal is not None, px_svobodno=True); S.shag(0.03)
        if f_pal is not None: S.d.ctrl[1] = -f_pal * 1000.0; S.shag(0.05)
        put_ = [0.0, 21.1, -21.1, 0.0]; v = 60.0; zap = []; x = 0.0
        for a_, b_ in zip(put_[:-1], put_[1:]):
            n = int(abs(b_ - a_) / v / 1e-3)
            for i in range(1, n + 1):
                x = a_ + (b_ - a_) * i / n; S.d.ctrl[0] = x; S.shag(1e-3); p_, nk, pv = S.tel(); zap.append((x, float(S.d.actuator_force[0]) / 1000.0, p_[0] - x, math.degrees(pv), float(S.d.qpos[S.q["kn"]])))
        z = np.array(zap); return z
    for nm, S3, f_pal in (("без пальца", S, None), ("палец лежит с силой 0,5 Н", S, 0.5), ("палец лежит с силой 1,2 Н", S, 1.2), ("1,2 Н и трение пластика 0,5", Stend(mu=0.5), 1.2)):
        z = hod(S3, f_pal); print("   %-30s сила на ленте до %.2f Н (в среднем %.2f); тележка отстаёт от ленты до %.2f мм; перекос в плане до %.2f°; шток кнопки до %.3f мм%s" % (
            nm + ":", np.abs(z[:, 1]).max(), np.abs(z[:, 1]).mean(), np.abs(z[:, 2]).max(), np.abs(z[:, 3]).max(), z[:, 4].max(), " — ЩЁЛКНУЛА САМА" if z[:, 4].max() >= KN_HOD else ""))
        if f_pal == 1.2 and S3 is S: HOD = z
    print("   (%.0f с)" % (time.time() - t0))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(16.5, 5.0), dpi=110)
    for yf, cv in ((-1.0, "#b04a3a"), (0.3, "#333333"), (3.5, "#2f7d4f"), (6.2, "#2f5fa8")):
        zap = np.array([(z[0], z[1]) for z in REZ[(0.0, yf)][3]]); ax[0].plot(zap[:, 0] + 0.05, zap[:, 1], color=cv, lw=2, label="палец на y = %+.1f мм" % yf)
    ax[0].axhline(KN_HOD, color="#888", ls="--", lw=1); ax[0].text(0.1, KN_HOD + 0.008, "щелчок кнопки (ход 0,25)", fontsize=9, color="#555"); ax[0].axhline(KN_MAX, color="#888", ls=":", lw=1); ax[0].text(0.1, KN_MAX + 0.008, "упор кнопки (0,35)", fontsize=9, color="#555")
    ax[0].set_xlabel("сила пальца, Н"); ax[0].set_ylabel("ход штока кнопки, мм"); ax[0].set_title("Нажатие: тележка посередине хода"); ax[0].legend(fontsize=9, loc="lower right"); ax[0].set_ylim(0, 0.42); ax[0].grid(alpha=0.3)
    ys = [-5.5, -4.0, -2.5, -1.0, 0.3, 2.0, 3.5, 5.0, 6.2]
    for xt, cv, mk in ((0.0, "#333333", "o"), (21.1, "#2f5fa8", "s"), (-21.1, "#b04a3a", "^")):
        ax[1].plot(ys, [(REZ[(xt, y)][0] + 0.05) if REZ[(xt, y)][0] is not None else np.nan for y in ys], color=cv, marker=mk, lw=1.6, label="тележка на x = %+.1f" % xt)
    yy = np.linspace(-2.6, 6.4, 60); ax[1].plot(yy, [rasch(y) for y in yy], color="#999", ls="--", lw=1.2, label="расчёт по плечам")
    ax[1].axvline(P["Y_OS"], color="#b04a3a", lw=1, ls=":"); ax[1].text(P["Y_OS"] + 0.1, 5.4, "ось качания", fontsize=9, color="#b04a3a"); ax[1].axvspan(P["TY0"], P["Y_OS"], color="#b04a3a", alpha=0.08)
    ax[1].set_xlabel("где палец на тележке, y вдоль грифа, мм (слева — задний край)"); ax[1].set_ylabel("сила пальца до щелчка, Н"); ax[1].set_title("Где и с какой силой щёлкает"); ax[1].set_ylim(0, 6); ax[1].legend(fontsize=9); ax[1].grid(alpha=0.3)
    n3 = len(HOD) // 3; ax[2].plot(HOD[:, 0], HOD[:, 1], color="#2f5fa8", lw=1.2); ax[2].set_xlabel("положение тележки, мм"); ax[2].set_ylabel("сила на ленте, Н"); ax[2].set_title("Ход тележки под лежащим пальцем (1,2 Н)"); ax[2].grid(alpha=0.3)
    fig.suptitle("Узел «доска + тележка + кнопка» в MuJoCo: настоящие сетки блока, кнопка %.1f Н" % F_KN, fontsize=12); fig.tight_layout(); fig.savefig(os.path.join(H, "img", "mujoco_uzel.png")); print("картинка: img/mujoco_uzel.png")
