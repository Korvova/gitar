# -*- coding: utf-8 -*-
# ФИЗИКА УЗЛА БЛОКА НА ДВЕ ТЕЛЕЖКИ В MuJoCo (15.12.2026): доска качается на круглых кончиках балки в дырках щёчек (заход 23). Дорожка 1.
# Тот же стенд, что platforma_15_mujoco.py (палец, кнопка-пружина, узел ленты на пружинах, тележка), но детали — из stl_blok2/blok2.npz, а вместо
# углового гнезда — настоящая посадка: кончик Ø3,3 (капсула) в дырке Ø3,6 (24 плоские грани по кругу).
# Упрощено: тела жёсткие — прогиб доски посчитан отдельно, балкой на двух опорах; лента не моделируется; кнопка — пружина до щелчка и упор.
# Вход: stl_blok2/blok2.npz, stl_blok2/param.json.  Выход: текст, img/blok2_mujoco.png.   Запуск: python blok2_5_mujoco.py
import os, sys, json, math, time, numpy as np, manifold3d as m3, mujoco
import platforma_15_mujoco as u
H = os.path.dirname(os.path.abspath(__file__)); STAR = dict(P=u.P)
Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
M = {str(n): u.mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(Z["imena"])}; kub, gab = u.kub, u.gab
u.P, u.M, u.C, u.A0 = P, M, np.array([0.0, P["Y_OS"], P["Z_OS"]]), P["A0"]; Y0, Z0, A0 = P["Y_OS"], P["Z_OS"], P["A0"]
F_KN, KN_HOD, KN_MAX = u.F_KN, u.KN_HOD, u.KN_MAX; N_GR = 24

def prizma(pts, x0, x1): return m3.Manifold.extrude(m3.CrossSection([[(float(y), float(z)) for y, z in pts]]), x1 - x0).rotate([90.0, 0.0, 90.0]).translate([x0, 0.0, 0.0])
def profil(R, y_per):
    """Кусок доски: балка радиуса R до паза и плиты (выпуклый): круг снизу, плоскость 45° сзади сверху, вверх до дна паза и низа плиты"""
    k = P["K_DOS"]; pts = []
    for i in range(0, 181):                                                                                      # снизу по кругу: от передней точки через низ к точке касания плоскости 45°
        a = math.radians(-i * 1.25); y, z = Y0 + R * math.cos(a), Z0 + R * math.sin(a)
        if y <= y_per + 1e-9 and z - y <= k + 1e-9: pts.append((y, z))
    pts = pts[::4]; return ([(y_per, 18.72)] + pts + [(-4.2, k - 4.2)])[::-1]                                    # против часовой стрелки
def kuski_doski():
    X, XK, ys, yk = P["X_PLECH"], P["X_KON"], Y0 + P["R_BAL"], Y0 + P["R_KON"]; zp = P["Z_PALKI"]
    ch = [prizma([(-5.0, 20.55), (-4.2, 20.55), (-4.2, 21.15), (-4.8, 21.15), (-5.0, 20.95)], -X, X), prizma([(-4.2, 18.65), (ys, 18.65), (2.3, 19.55), (2.3, 20.85), (2.0, 21.15), (-4.2, 21.15)], -X, X),
          prizma(profil(P["R_BAL"], ys), -X, X), prizma(profil(P["R_KON"], yk), -X, -XK), prizma(profil(P["R_KON"], yk), XK, X), prizma([(-4.3, zp), (-3.1, zp), (-3.1, 17.5), (-5.0, 17.5), (-5.0, zp + 0.7)], P["PAL_X0"], P["PAL_X1"])]
    k = [u.pov(m3.Manifold.hull(c), math.degrees(A0)) for c in ch]; ob = m3.Manifold.batch_boolean(k, m3.OpType.Add)
    return k, "доска: кусков %d; лишнего %.2f, не хватает %.2f мм3 из %.0f (лишнее — мелкие фаски; не хватает — кончики, они заданы отдельно)" % (len(k), (ob - M["doska1"]).volume(), (M["doska1"] - ob).volume(), M["doska1"].volume())
def vyp(m, tol=3e-4, glub=0):
    """Разбиение на выпуклые куски — как platforma_15.vyp, но умеет срезать плёнки нулевой толщины (остаются, когда две грани детали почти совпадают)"""
    v = m.volume()
    if v < 2e-5: return []
    ch = m.decompose()
    if len(ch) > 1: return [k for c in ch for k in vyp(c, tol, glub + 1)]
    ob = m.hull().volume()
    if ob - v <= max(tol, 3e-5 * v) or glub > 300: return [m]
    t = u.tm(m); idx = np.where((~t.face_adjacency_convex) & (t.face_adjacency_angles > 0.02))[0]; pl, kand = {}, {}
    for f in range(len(t.faces)): k = u.klyuch(t.face_normals[f], float(t.face_normals[f] @ t.triangles_center[f])); pl[k] = pl.get(k, 0.0) + float(t.area_faces[f])
    for e in idx:
        for f in t.face_adjacency[e]: n = t.face_normals[f]; d = float(n @ t.triangles_center[f]); k = u.klyuch(n, d); kand.setdefault(k, (pl.get(k, 0.0), n, d))
    plenka = None
    for k in sorted(kand, key=lambda q: -kand[q][0]):
        _, n, d = kand[k]; a, b = m.split_by_plane([float(n[0]), float(n[1]), float(n[2])], float(d)); va, vb = a.volume(), b.volume()
        if va > 2e-3 and vb > 2e-3 and va + vb > 0.999 * v: return vyp(a, tol, glub + 1) + vyp(b, tol, glub + 1)
        bol = a if va > vb else b
        if bol.hull().volume() < ob - 1e-3 and (plenka is None or bol.hull().volume() < plenka.hull().volume()): plenka = bol          # плоскость отрезает только плёнку
    return [m] if plenka is None else vyp(plenka, tol, glub + 1)
def kuski_telezhki():
    yv = 4.6 - P["DY_PR"]; t = M["telezhka1"] - kub((-P["D_OTV"] / 2, yv - P["D_OTV"] / 2, P["Z_PLV"] + 0.3), (P["D_OTV"] / 2, yv + 0.01, 30)); k = vyp(t); l, n = u.tochnost(t, k)
    return k, "тележка: кусков %d; лишнего %.4f, не хватает %.4f мм3 (круглый конец прорези спрямлён: −%.2f мм3)" % (len(k), l, n, M["telezhka1"].volume() - t.volume())
def kuski_bokovin():
    """Пластины боковин у дорожки 1 без места вокруг дырки (само место — кольцо из плоских граней, см. model)"""
    r = []; s = []
    for n in ("bokovina_L", "bokovina_P"):
        b = (M[n] ^ kub((-40, -9, 12.0), (40, 7.0, 30))) - m3.Manifold.cylinder(60.0, 2.0 / math.cos(math.pi / 8), 2.0 / math.cos(math.pi / 8), 8).rotate([0, 0, 22.5]).rotate([0, 90.0, 0]).translate([-30.0, Y0, Z0])
        k = vyp(b); l, nn = u.tochnost(b, k); r += k; s.append("%s %d (лишнего %.4f)" % (n, len(k), l))
    return r, "боковины: " + ", ".join(s)

def model(mu=0.3, mu_p=0.8, k_lz=300.0, dt=5e-5, d_sch=None):
    d_sch = P["D_SCH"] if d_sch is None else d_sch; rs, rv = d_sch / 2, P["R_KON"]; kd, sd = kuski_doski(); kt, st = kuski_telezhki(); kb, sb_ = kuski_bokovin(); A, G = [], {"mir": [], "doska": [], "tel": []}
    def setka(imya, m, kuda):
        v = u.versh(m)
        if len(v) < 4 or m.volume() < 1e-3: return
        A.append('<mesh name="%s" vertex="%s"/>' % (imya, " ".join("%.5f" % x for x in v.ravel()))); G[kuda].append('<geom type="mesh" mesh="%s" class="pl"/>' % imya)
    for i, m in enumerate(kb): setka("b%d" % i, m, "mir")
    for i, m in enumerate(kd): setka("d%d" % i, m, "doska")
    for i, m in enumerate(kt): setka("t%d" % i, m, "tel")
    for s in (-1, 1):                                                                                            # дырка щёчки: плоские грани по кругу; кончик балки: капсула, её прямая часть — там, где он касается дырки
        for i in range(N_GR):
            a = 2 * math.pi * i / N_GR; rc = rs + 0.4; G["mir"].append('<geom type="box" pos="%.4f %.5f %.5f" size="0.75 %.4f 0.4" euler="%.6f 0 0" class="vt"/>' % (s * 25.25, Y0 + rc * math.sin(a), Z0 - rc * math.cos(a), (rs + 0.1) * math.tan(math.pi / N_GR), a))
        G["doska"].append('<geom type="capsule" fromto="%.3f %.4f %.4f %.3f %.4f %.4f" size="%.4f" class="vt"/>' % (s * 24.7, Y0, Z0, s * (P["X_KC"] - 0.35), Y0, Z0, rv))
    for n, dr in (("zvezdochka1", 0.0), ("rolik1", 0.4)):
        lo, hi = gab(M[n]); G["mir"].append('<geom type="cylinder" fromto="%.3f %.3f %.3f %.3f %.3f %.3f" size="%.3f" class="pl"/>' % ((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2, (lo[0] + hi[0]) / 2, hi[1], (lo[2] + hi[2]) / 2, (hi[2] - lo[2]) / 2 + dr))
    def yashchik(lo, hi): return '<geom type="box" pos="%.4f %.4f %.4f" size="%.4f %.4f %.4f" class="pl"/>' % (*((lo + hi) / 2), *((hi - lo) / 2))
    pb = yashchik(*gab(M["planka1"])) + '<geom type="cylinder" fromto="0 4.6 21.3 0 4.6 22.09" size="1.9" class="pl"/>'                       # планка и головка винта
    bb = yashchik(*gab(M["ushko_B1"] ^ kub((-5, 2.6, 18.4), (5, 10, 30)))); sl, sh = gab(M["shtok1"])
    x = """<mujoco model="uzel_na_konchikah">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="%g" gravity="0 0 -9810" integrator="implicitfast" cone="elliptic" impratio="10" iterations="100" tolerance="1e-10"><flag multiccd="enable"/></option>
  <size memory="300M"/>
  <visual><global offwidth="1280" offheight="800"/><quality shadowsize="2048"/></visual>
  <default>
    <default class="pl"><geom condim="3" friction="%g 0.005 0.0001" solref="1e-4 1" solimp="0.99 0.999 0.001" density="1.24e-6" margin="0" rgba="0.55 0.6 0.65 1"/></default>
    <default class="vt"><geom contype="2" conaffinity="2" condim="3" friction="%g 0.005 0.0001" solref="1e-4 1" solimp="0.99 0.999 0.001" density="1.24e-6" rgba="0.8 0.66 0.36 1"/></default>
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
</mujoco>""" % (dt, mu, mu, mu_p, "".join(A), "".join(G["mir"]), "".join(G["doska"]), "".join(G["tel"]), k_lz, pb, bb, *((sl + sh) / 2), KN_MAX, F_KN * 1000.0 / KN_HOD, yashchik(sl, sh), P["Z_VERH"] + 6.0 + 0.05)
    return mujoco.MjModel.from_xml_string(x), (sd, st, sb_)
u.model = model

def hod(S, f_pal, yf=0.3, v=60.0):
    """Лента возит тележку 0 → +21,1 → −21,1 → 0 с плавным разгоном и торможением (средняя скорость v мм/с, наибольшая в 1,9 раза выше). Уставка ленты меняется на каждом
    шаге расчёта: ступеньки по 1 мс и мгновенный разворот (так было в заходе 20) дают ложные рывки. Возвращает по миллисекундам: x, сила на ленте (Н), отставание, перекос в плане (°), ход штока"""
    S.sbros(xt=0.0, yf=yf, palec=f_pal is not None, px_svobodno=True); S.shag(0.03)
    if f_pal is not None: S.d.ctrl[1] = -f_pal * 1000.0; S.shag(0.05)
    zap = []; ns = int(round(1e-3 / S.dt)); T = [0.0, 21.1, -21.1, 0.0]
    for a_, b_ in zip(T[:-1], T[1:]):
        n = int(abs(b_ - a_) / v / 1e-3)
        for i in range(n):
            F = 0.0
            for k in range(ns): s = (i * ns + k + 1) / (n * ns); x = a_ + (b_ - a_) * s ** 3 * (10 - 15 * s + 6 * s * s); S.d.ctrl[0] = x; mujoco.mj_step(S.m, S.d); F += float(S.d.actuator_force[0]) / 1000.0 / ns
            q, nk, pv = S.tel(); zap.append((x, F, q[0] - x, math.degrees(pv), float(S.d.qpos[S.q["kn"]])))
    return np.array(zap)

def lozhnyj(h):
    """сколько миллисекунд подряд шток за порогом щелчка: 1–2 мс — дребезг, прошивка его отсеивает; дольше — ложный щелчок"""
    dl = mx = 0
    for q in h >= KN_HOD: dl = dl + 1 if q else 0; mx = max(mx, dl)
    return "" if mx == 0 else (" (за порогом щелчка %d мс — дребезг)" % mx if mx <= 3 else " — ЩЁЛКНУЛА САМА на %d мс" % mx)

def progib():
    """Прогиб доски под пальцем: балка на двух опорах (середины щёчек, 50,5 мм), сила посередине; сечение — плита с балкой, PLA 2700 МПа"""
    d = M["doska1"].transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).slice(14.0); pol = [np.asarray(q) for q in d.to_polygons()]; S = Sz = Szz = 0.0
    for q in pol:
        y, z = q[:, 0], q[:, 1]; y2, z2 = np.roll(y, -1), np.roll(z, -1); k = y * z2 - y2 * z; S += k.sum() / 2; Sz += ((z + z2) * k).sum() / 6; Szz += ((z * z + z * z2 + z2 * z2) * k).sum() / 12
    J = Szz - Sz * Sz / S; return S, J, lambda F: F * 50.5 ** 3 / (48 * 2700.0 * J)

if __name__ == "__main__":
    t0 = time.time(); S = u.Stend(); print("MuJoCo %s; шаг %.0f мкс; кусков-геометрий %d" % (mujoco.__version__, S.dt * 1e6, S.m.ngeom)); [print("   " + x) for x in S.opis]
    print("   массы: доска %.2f г, тележка %.2f г" % tuple(S.m.body_mass[S.b[n]] * 1000 for n in ("doska", "tel")))
    s_, J, pr = progib(); print("   сечение доски %.1f мм2, момент инерции %.1f мм4; прогиб посередине: %.2f мм при 3 Н, %.2f мм при 6 Н (под балкой опоры основания в %.2f мм — при сильном нажатии она ложится на них)" % (s_, J, pr(3.0), pr(6.0), P["ZAZ_LOZH"]))
    im = {v: n for n, v in S.b.items()}; im[0] = "щёчки"
    print("\n=== 1. ПОЛОЖИЛ И ОТПУСТИЛ (0,2 с без пальца)")
    S.sbros(palec=False); S.shag(0.2); os_ = S.os_doski(); p_, nk, pv = S.tel(); k = S.kasaniya()
    print("   доска: повернулась на %+.3f°, ось ушла на x %+.3f, y %+.3f, z %+.3f мм (люфт кончика в дырке ±0,15); ход штока %.3f мм" % (math.degrees(S.ugol_doski()), *os_, S.d.qpos[S.q["kn"]]))
    print("   тележка: сдвиг x %+.3f, y %+.3f, z %+.3f мм; поворот в плане %+.2f°" % (*p_, math.degrees(pv))); print("   кто на кого опирается (мН): " + "; ".join("%s–%s %.1f" % (im[a], im[b], f) for (a, b), f in sorted(k.items())))
    rasch = lambda y: F_KN * P["PLECHO"] / (y - Y0) if y > Y0 + 0.3 else float("inf"); YF = (-5.5, -4.0, -3.0, -2.0, -1.0, 0.3, 2.0, 3.5, 5.0, 6.2)
    print("\n=== 2. ЖМУ ПАЛЬЦЕМ (кнопка %.1f Н; ось качания y %.2f): сила пальца до щелчка, Н" % (F_KN, Y0)); REZ = {}
    for xt in (0.0, 21.1, -21.1):
        r = []
        for yf in YF:
            S.sbros(xt=xt, yf=yf); S.shag(0.03); fk, fu, hm, zap = S.nazhat(); REZ[(xt, yf)] = (fk, fu, hm, zap); r.append("y %+.1f: %s" % (yf, ("%.2f" % (fk + 0.05)) if fk is not None else "нет до 6 Н"))
        print("   тележка на x %+5.1f: %s   (%.0f с)" % (xt, "; ".join(r), time.time() - t0), flush=True)
    print("   по плечам, без трения: " + "; ".join("y %+.1f: %s" % (y, ("%.2f" % rasch(y)) if rasch(y) < 50 else "—") for y in YF))
    z = REZ[(0.0, 0.3)][3]; zk = next(q for q in z if q[1] >= KN_HOD); print("   посередине: доска при щелчке повернулась на %+.2f°, тележка относительно доски %+.2f°" % (math.degrees(zk[2]), math.degrees(zk[3] - zk[2])))
    for dx in (3.0, -3.0): S.sbros(xt=0.0, xf=dx, yf=0.3); S.shag(0.03); fk = S.nazhat()[0]; print("   палец в стороне от оси тележки, x %+.0f: %s" % (dx, ("%.2f Н" % (fk + 0.05)) if fk is not None else "нет"))
    for nm, kw in (("трение пластика 0,15", dict(mu=0.15)), ("трение пластика 0,5", dict(mu=0.5)), ("дырка щёчки разболтана до Ø3,9", dict(d_sch=3.9))):
        S2 = u.Stend(**kw); r = []
        for yf in (-2.0, 0.3, 3.5): S2.sbros(xt=0.0, yf=yf); S2.shag(0.03); fk = S2.nazhat()[0]; r.append("y %+.1f: %s" % (yf, ("%.2f Н" % (fk + 0.05)) if fk is not None else "нет"))
        print("   %s — %s" % (nm, "; ".join(r)), flush=True)
    print("\n=== 3. КАЧУ ТЕЛЕЖКУ ЛЕНТОЙ по всему ходу (±21,1 мм, 60 мм/с)")
    for nm, f_pal in (("без пальца", None), ("палец лежит с силой 0,5 Н", 0.5), ("палец лежит с силой 1,2 Н", 1.2)):
        z = hod(S, f_pal); print("   %-28s сила на ленте до %.2f Н (в среднем %.2f); отстаёт от ленты до %.2f мм; перекос в плане до %.1f°; шток до %.3f мм%s" % (nm + ":", np.abs(z[:, 1]).max(), np.abs(z[:, 1]).mean(), np.abs(z[:, 2]).max(), np.abs(z[:, 3]).max(), z[:, 4].max(), lozhnyj(z[:, 4])), flush=True)
        if f_pal == 1.2: HOD = z
    print("   (%.0f с)" % (time.time() - t0))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14.5, 5.4), dpi=110)
    for xt, cv, mk in ((0.0, "#333333", "o"), (21.1, "#2f5fa8", "s"), (-21.1, "#b04a3a", "^")): ax[0].plot(YF, [(REZ[(xt, y)][0] + 0.05) if REZ[(xt, y)][0] is not None else np.nan for y in YF], color=cv, marker=mk, lw=1.6, label="тележка на x = %+.1f" % xt)
    ys = [-1.0, 0.3, 2.0, 3.5, 5.0, 6.2]; ax[0].plot(ys, [5.29, 3.15, 2.07, 1.81, 1.49, 1.21], color="#999", ls="--", marker=".", lw=1.2, label="было: ребро в гнезде (заход 20)")
    ax[0].axvline(Y0, color="#2f7d4f", lw=1.2, ls=":"); ax[0].text(Y0 - 0.1, 5.5, "ось сейчас", fontsize=9, color="#2f7d4f", ha="right"); ax[0].axvline(STAR["P"]["Y_OS"], color="#999", lw=1.2, ls=":"); ax[0].text(STAR["P"]["Y_OS"] + 0.1, 5.75, "ось была", fontsize=9, color="#777")
    ax[0].axvspan(P["TY0"], P["TY1"], color="#999", alpha=0.06); ax[0].set_xlabel("где палец на тележке, y вдоль грифа, мм (слева — задний край)"); ax[0].set_ylabel("сила пальца до щелчка, Н"); ax[0].set_title("Где и с какой силой щёлкает"); ax[0].set_ylim(0, 6); ax[0].legend(fontsize=9); ax[0].grid(alpha=0.3)
    ax[1].plot(HOD[:, 0], HOD[:, 1], color="#2f5fa8", lw=1.2); ax[1].set_xlabel("положение тележки, мм"); ax[1].set_ylabel("сила на ленте, Н"); ax[1].set_title("Ход тележки под лежащим пальцем (1,2 Н)"); ax[1].grid(alpha=0.3)
    fig.suptitle("Доска на кончиках балки в щёчках: узел в MuJoCo, кнопка %.1f Н" % F_KN, fontsize=12); fig.tight_layout(); fig.savefig(os.path.join(H, "img", "blok2_mujoco.png")); print("картинка: img/blok2_mujoco.png")
