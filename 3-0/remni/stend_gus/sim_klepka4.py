# -*- coding: utf-8 -*-
r"""Физическая проверка «клёпки» v8 (тросовый привод) в MuJoCo (01.12.2026).
Модель: тележка — свободное тело (сдвиг x/y/z + поворот) в зазорах планок, козырьков, стенок и упоров (как в klepka4.py);
трос — две ветви-пружины (Dyneema 0.4, натяг 5 Н), тянут тележку в точках колодки снизу (как в железе), обратный момент — на барабан;
мотор GB1806 — момент ±0.06 Н·м, ротор ~1.2e-6 кг·м².
Тесты: (1) переезд с 1-й на 6-ю струну, (2) то же с пальцем, давящим на край крышки 1 Н, (3) режим ученика — сила сдвига пальцем,
(4) натяжение троса. Потом окно: тележка ходит по струнам, мышью (Ctrl + правая кнопка) можно толкать.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python sim_klepka4.py [--view]
"""
import os, sys, math
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "asm_k4")
mm = 0.001
X_R, Z_M, R_DR = 20.2, 14.0, 5.0                # барабан и ролик Ø10 гладкие
TZ0, TZ1, TX, TY = 20.0, 22.5, 4.25, 6.2
RY0, LIP0, YW = 4.7, 6.35, 7.95
RZ0, RZ1 = 18.8, 20.0
CAPY0, CAPZ0, CAPZ1 = 5.4, 22.65, 23.45
PX0, PX1, PY0, LIPZ = 25.3, 26.0, 5.1, 21.2
Z_CORD, BLK_X = 19.7, -1.5                   # концы троса крестом: правая ветвь крепится в x = −1.5, левая в +1.5
CART_M = 0.0025                              # тележка + крышка + кнопка + таблетка + винты ≈ 2.5 г
MU = 0.3                                     # PLA по PLA
STRINGS = [-21.0 + 8.4 * i for i in range(6)]


def box(name, x0, x1, y0, y1, z0, z1, rgba="0.7 0.72 0.76 0.25", extra=""):
    return '<geom name="%s" type="box" pos="%g %g %g" size="%g %g %g" rgba="%s" %s/>' % (
        name, (x0 + x1) / 2 * mm, (y0 + y1) / 2 * mm, (z0 + z1) / 2 * mm, abs(x1 - x0) / 2 * mm, abs(y1 - y0) / 2 * mm, abs(z1 - z0) / 2 * mm, rgba, extra)


def build(finger=False):
    assets = {}
    vis = []
    for n, c in (("osnova", "0.6 0.62 0.66 1"), ("salazki", "0.55 0.45 0.75 1"), ("motor", "0.12 0.12 0.14 1"), ("korob", "0.75 0.76 0.8 0.35")):
        assets[n + ".stl"] = open(os.path.join(A, n + ".stl"), "rb").read()
        vis.append('<geom type="mesh" mesh="%s" rgba="%s" contype="0" conaffinity="0"/>' % (n, c))
    for n in ("baraban", "rolik", "tel", "kryshka", "tabletka", "knopka", "vinty", "perehodnik", "platforma", "fiksator"):
        assets[n + ".stl"] = open(os.path.join(A, n + ".stl"), "rb").read()
    meshes = "".join('<mesh name="%s" file="%s" scale="0.001 0.001 0.001"/>' % (n[:-4], n) for n in assets)
    col = []                                  # неподвижные упоры тележки — примитивами (как в klepka4.napravl)
    for s in (-1, 1):
        col.append(box("planka%+d" % s, -PX1, PX1, *sorted((s * RY0, s * LIP0)), RZ0, RZ1))
        col.append(box("stenka%+d" % s, -PX1, PX1, *sorted((s * LIP0, s * YW)), RZ0, CAPZ1))
        col.append(box("kozyrek%+d" % s, -PX1, PX1, *sorted((s * CAPY0, s * LIP0)), CAPZ0, CAPZ1))
        for sy in (-1, 1):
            col.append(box("tor%+d%+d" % (s, sy), *sorted((s * PX0, s * PX1)), *sorted((sy * PY0, sy * YW)), RZ0, LIPZ))
    cx = lambda v: v * mm
    xml = f'''
<mujoco model="klepka4">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="0.00005" integrator="implicitfast" gravity="0 0 -9.81" cone="elliptic" impratio="5"/>
  <asset>{meshes}</asset>
  <default>
    <geom friction="{MU} 0.005 0.0001" solref="0.0005 1" solimp="0.95 0.99 0.0001" margin="0.00002"/>
  </default>
  <visual><global offwidth="1400" offheight="900"/><scale framelength="0.005" framewidth="0.0003" contactwidth="0.001" contactheight="0.0003" forcewidth="0.0005"/></visual>
  <worldbody>
    <light pos="0 -0.1 0.2" dir="0 0.4 -1" diffuse="0.9 0.9 0.9"/>
    <light pos="0.05 0.1 0.15" dir="-0.2 -0.5 -1" diffuse="0.5 0.5 0.5"/>
    {''.join(vis)}
    {''.join(col)}
    <site name="drum_bot" pos="{cx(X_R)} 0 {cx(Z_M - R_DR - 0.02)}" size="0.0002"/>
    <site name="pul_bot" pos="{cx(-X_R)} 0 {cx(Z_M - R_DR - 0.02)}" size="0.0002"/>
    <site name="side_drum" pos="{cx(X_R + 8)} 0 {cx(Z_M)}" size="0.0002"/>
    <site name="side_pul" pos="{cx(-X_R - 8)} 0 {cx(Z_M)}" size="0.0002"/>
    <body name="drum" pos="{cx(X_R)} 0 {cx(Z_M)}">
      <joint name="drum" type="hinge" axis="0 1 0" armature="1.2e-6" damping="2e-6"/>
      <geom name="drum_cyl" type="cylinder" size="{cx(R_DR)} {cx(1.7)}" euler="1.5708 0 0" contype="0" conaffinity="0" rgba="0.95 0.8 0.2 0.0"/>
      <geom type="mesh" mesh="baraban" pos="{cx(-X_R)} 0 {cx(-Z_M)}" contype="0" conaffinity="0" rgba="0.95 0.8 0.2 1"/>
      <geom type="mesh" mesh="platforma" pos="{cx(-X_R)} 0 {cx(-Z_M)}" contype="0" conaffinity="0" rgba="0.2 0.75 0.4 1"/>
      <geom type="mesh" mesh="perehodnik" pos="{cx(-X_R)} 0 {cx(-Z_M)}" contype="0" conaffinity="0" rgba="0.3 0.55 0.95 1"/>
      <geom type="mesh" mesh="fiksator" pos="{cx(-X_R)} 0 {cx(-Z_M)}" contype="0" conaffinity="0" rgba="0.85 0.3 0.25 1"/>
    </body>
    <body name="pulley" pos="{cx(-X_R)} 0 {cx(Z_M)}">
      <joint name="pulley" type="hinge" axis="0 1 0" armature="2e-8" damping="1e-7"/>
      <geom name="pul_cyl" type="cylinder" size="{cx(R_DR)} {cx(1.7)}" euler="1.5708 0 0" contype="0" conaffinity="0" rgba="0.85 0.85 0.87 0.0"/>
      <geom type="mesh" mesh="rolik" pos="{cx(X_R)} 0 {cx(-Z_M)}" contype="0" conaffinity="0" rgba="0.85 0.85 0.87 1"/>
    </body>
    <body name="cart" pos="0 0 0">
      <joint name="cart_x" type="slide" axis="1 0 0" damping="0.0005"/>
      <joint name="cart_y" type="slide" axis="0 1 0"/>
      <joint name="cart_z" type="slide" axis="0 0 1"/>
      <joint name="cart_r" type="ball"/>
      <inertial pos="0 0 {cx(22.5)}" mass="{CART_M}" diaginertia="4e-8 2.3e-8 4.7e-8"/>
      {box("cart_plate", -TX, TX, -TY, TY, TZ0, TZ1, "0.1 0.62 0.2 0.0")}
      <geom type="mesh" mesh="tel" contype="0" conaffinity="0" rgba="0.1 0.62 0.2 1"/>
      <geom type="mesh" mesh="kryshka" contype="0" conaffinity="0" rgba="0.2 0.75 0.4 1"/>
      <geom type="mesh" mesh="tabletka" contype="0" conaffinity="0" rgba="0.8 0.8 0.83 1"/>
      <geom type="mesh" mesh="knopka" contype="0" conaffinity="0" rgba="0.15 0.15 0.15 1"/>
      <geom type="mesh" mesh="vinty" contype="0" conaffinity="0" rgba="0.75 0.75 0.78 1"/>
      <site name="cR" pos="{cx(BLK_X)} 0 {cx(Z_CORD)}" size="0.0002"/>
      <site name="cL" pos="{cx(-BLK_X)} 0 {cx(Z_CORD)}" size="0.0002"/>
      <site name="finger" pos="0 {cx(5.5)} {cx(27.9)}" size="0.0004" rgba="1 0.3 0.3 1"/>
    </body>
  </worldbody>
  <tendon>
    <spatial name="vis_R" width="0.0002" rgba="1 0.45 0.1 1"><site site="cR"/><geom geom="drum_cyl" sidesite="side_drum"/><site site="drum_bot"/></spatial>
    <spatial name="vis_L" width="0.0002" rgba="1 0.45 0.1 1"><site site="cL"/><geom geom="pul_cyl" sidesite="side_pul"/><site site="pul_bot"/></spatial>
    <spatial name="vis_bot" width="0.0002" rgba="1 0.45 0.1 1"><site site="drum_bot"/><site site="pul_bot"/></spatial>
  </tendon>
  <actuator><motor name="gb1806" joint="drum" ctrlrange="-0.06 0.06" ctrllimited="true"/></actuator>
</mujoco>'''
    return mujoco.MjModel.from_xml_string(xml, assets)


def settle(m, d, t=0.05):
    for _ in range(int(t / m.opt.timestep)): mujoco.mj_step(m, d)


K_CORD, C_CORD, T0 = 3.0e4, 2.0, 5.0         # жёсткость ветви (Н/м), демпфирование, натяг (Н)


class Cable:                                 # трос: правая ветвь колодка -> верх барабана, левая колодка -> ролик -> низ -> низ барабана
    def __init__(s, m, d):
        s.m = m; s.cart = m.body("cart").id; s.sR = m.site("cR").id; s.sL = m.site("cL").id
        s.jd = m.jnt_qposadr[m.joint("drum").id]; s.vd = m.jnt_dofadr[m.joint("drum").id]
        s.jp = m.jnt_qposadr[m.joint("pulley").id]
        mujoco.mj_forward(m, d)
        s.LR0 = (X_R * mm - d.site_xpos[s.sR][0]) + R_DR * mm * d.qpos[s.jd]
        s.LL0 = (d.site_xpos[s.sL][0] + X_R * mm) - R_DR * mm * d.qpos[s.jd]
        s.prev = None; s.TR = s.TL = T0

    def __call__(s, d):
        th = d.qpos[s.jd]; R = R_DR * mm
        pR, pL = d.site_xpos[s.sR].copy(), d.site_xpos[s.sL].copy()
        eR = (X_R * mm - pR[0]) + R * th - s.LR0          # удлинение правой ветви (барабан + наматывает её)
        eL = (pL[0] + X_R * mm) - R * th - s.LL0
        if s.prev is not None and d.time > s.prev[2]:
            dt = d.time - s.prev[2]; deR, deL = (eR - s.prev[0]) / dt, (eL - s.prev[1]) / dt
        else:
            deR = deL = 0.0
        s.prev = (eR, eL, d.time)
        s.TR = max(0.0, T0 + K_CORD * eR + C_CORD * deR); s.TL = max(0.0, T0 + K_CORD * eL + C_CORD * deL)
        aR = np.array([X_R * mm, 0, (Z_M + R_DR) * mm]) - pR; aR /= np.linalg.norm(aR)
        aL = np.array([-X_R * mm, 0, (Z_M + R_DR) * mm]) - pL; aL /= np.linalg.norm(aL)
        c = d.xipos[s.cart]
        d.xfrc_applied[s.cart, :3] += s.TR * aR + s.TL * aL
        d.xfrc_applied[s.cart, 3:] += np.cross(pR - c, s.TR * aR) + np.cross(pL - c, s.TL * aL)
        d.qfrc_applied[s.vd] = R * (s.TL - s.TR)
        d.qpos[s.jp] = th                                  # свободный ролик — кинематически


class PD:                                    # позиционный регулятор на угле барабана (как FOC с энкодером)
    def __init__(s, kp=0.9, kd=0.0035): s.kp, s.kd = kp, kd
    def __call__(s, m, d, x_target_mm):
        th_t = x_target_mm / R_DR
        return float(np.clip(s.kp * (th_t - d.qpos[m.jnt_qposadr[m.joint("drum").id]]) - s.kd * d.qvel[m.jnt_dofadr[m.joint("drum").id]], -0.06, 0.06))


def cart_state(m, d):
    adr = m.jnt_qposadr; q = d.qpos
    x = q[adr[m.joint("cart_x").id]] / mm; z = q[adr[m.joint("cart_z").id]] / mm
    qr = q[adr[m.joint("cart_r").id]: adr[m.joint("cart_r").id] + 4]
    w, a, b, c = qr
    roll = math.degrees(math.atan2(2 * (w * a + b * c), 1 - 2 * (a * a + b * b))); pitch = math.degrees(math.asin(max(-1, min(1, 2 * (w * b - c * a)))))
    return x, z, roll, pitch


def minjerk(a, b, T, t):                     # плавный переезд (как задаёт прошивка): без рывка
    u = min(max(t / T, 0.0), 1.0)
    return a + (b - a) * (10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5)


def test_move(finger_n=0.0, T=0.15):
    m = build(); d = mujoco.MjData(m); pd = PD()
    fid = m.body("cart").id; site = m.site("finger").id
    d.qpos[m.jnt_qposadr[m.joint("cart_x").id]] = STRINGS[0] * mm
    d.qpos[m.jnt_qposadr[m.joint("drum").id]] = STRINGS[0] / R_DR
    cab = Cable(m, d)
    for _ in range(int(0.02 / m.opt.timestep)):
        d.xfrc_applied[:] = 0; d.ctrl[0] = pd(m, d, STRINGS[0]); cab(d); mujoco.mj_step(m, d)
    t_reach, xmax, tmax_f, roll_max, z_min, z_max, tmin = None, -99, 0, 0, 99, -99, 99
    t0 = d.time; err_max = 0.0; tau_max = 0.0
    steps = int(0.6 / m.opt.timestep)
    for i in range(steps):
        xt = minjerk(STRINGS[0], STRINGS[-1], T, d.time - t0)
        d.ctrl[0] = pd(m, d, xt); tau_max = max(tau_max, abs(d.ctrl[0]))
        d.xfrc_applied[:] = 0
        if finger_n:
            p = d.site_xpos[site]; c = d.xipos[fid]; f = np.array([0, 0, -finger_n])
            d.xfrc_applied[fid, :3] = f; d.xfrc_applied[fid, 3:] = np.cross(p - c, f)
        cab(d)
        mujoco.mj_step(m, d)
        x, z, roll, pitch = cart_state(m, d)
        xmax = max(xmax, x); tmax_f = max(tmax_f, cab.TR, cab.TL); tmin = min(tmin, cab.TR, cab.TL); roll_max = max(roll_max, abs(roll), abs(pitch))
        z_min, z_max = min(z_min, z), max(z_max, z); err_max = max(err_max, abs(x - xt))
        if t_reach is None and abs(x - STRINGS[-1]) < 0.2: t_reach = d.time - t0
    return t_reach, xmax - STRINGS[-1], tmax_f, roll_max, z_min, z_max, x, tmin, err_max, tau_max


def test_student(press_n=0.0):
    m = build(); d = mujoco.MjData(m); fid = m.body("cart").id; site = m.site("finger").id
    cab = Cable(m, d)
    for _ in range(int(0.02 / m.opt.timestep)):
        d.xfrc_applied[:] = 0; cab(d); mujoco.mj_step(m, d)
    x0 = cart_state(m, d)[0]
    steps = int(1.0 / m.opt.timestep)
    for i in range(steps):
        d.ctrl[0] = 0.0                                                    # мотор выключен (режим ученика)
        F = 1.0 * d.time                                                   # палец давит вбок, растёт 1 Н/с
        p = d.site_xpos[site]; c = d.xipos[fid]; f = np.array([F, 0, -press_n])
        d.xfrc_applied[:] = 0
        d.xfrc_applied[fid, :3] = f; d.xfrc_applied[fid, 3:] = np.cross(p - c, f)
        cab(d)
        mujoco.mj_step(m, d)
        if cart_state(m, d)[0] - x0 > 0.3: return F, d.time
    return None, None


def view():
    import mujoco.viewer, time
    m = build(); d = mujoco.MjData(m); pd = PD()
    seq = [0, 5, 2, 4, 1, 3]; k = 0; t_next = 0.0; target = STRINGS[seq[0]]
    cab = Cable(m, d)
    st = {"ucenik": False, "palec": None, "fmax": 0.0}    # palec — куда палец ведёт тележку (мм), None — палец убран
    fid = m.body("cart").id; fsite = m.site("finger").id
    pert = np.zeros_like(d.xfrc_applied)

    def key(code):                           # ПРОБЕЛ — режим ученика (мотор выключен, тележку двигаешь сам), ещё раз — мотор водит по струнам
        x_now = d.qpos[m.jnt_qposadr[m.joint("cart_x").id]] / mm
        if code in (262, 263):               # стрелки → / ← : палец сдвигает тележку на 1 мм
            st["palec"] = (x_now if st["palec"] is None else st["palec"]) + (1.0 if code == 262 else -1.0)
        if code in (265, 264):               # ↑ / ↓ : палец ведёт на соседнюю струну
            cur = x_now if st["palec"] is None else st["palec"]
            i = min(range(6), key=lambda j: abs(STRINGS[j] - cur)); i = max(0, min(5, i + (1 if code == 265 else -1)))
            st["palec"] = STRINGS[i]
        if code in (262, 263, 265, 264):
            st["palec"] = max(-21.0, min(21.0, st["palec"])); st["fmax"] = 0.0
            print("палец ведёт к x = %+.1f мм" % st["palec"], flush=True)
        if code == 48:
            st["palec"] = None; print("палец убран (сил пальца понадобилось до %.2f Н)" % st["fmax"], flush=True)
        if code == 32:
            st["ucenik"] = not st["ucenik"]
            print("режим ученика: мотор ВЫКЛ — двигай тележку мышью" if st["ucenik"] else "мотор ВКЛ — водит по струнам", flush=True)

    with mujoco.viewer.launch_passive(m, d, key_callback=key) as v:
        v.cam.lookat[:] = [0, 0, 0.018]; v.cam.distance = 0.13; v.cam.azimuth = 120; v.cam.elevation = -25
        v.opt.flags[mujoco.mjtVisFlag.mjVIS_CONTACTPOINT] = True
        while v.is_running():
            t0 = time.time()
            while time.time() - t0 < 1 / 60:
                if d.time > t_next:
                    k = (k + 1) % len(seq); target = STRINGS[seq[k]]; t_next = d.time + 0.9
                for _ in range(10):
                    d.ctrl[0] = 0.0 if st["ucenik"] else pd(m, d, target)
                    d.xfrc_applied[:] = pert
                    if st["palec"] is not None:                              # палец — мягкая «пружина» к цели (0.1 Н/мм, до 1.5 Н), давит на край крышки
                        xx = d.qpos[m.jnt_qposadr[m.joint("cart_x").id]]; vx = d.qvel[m.jnt_dofadr[m.joint("cart_x").id]]
                        F = float(np.clip(100.0 * (st["palec"] * mm - xx) - 2.0 * vx, -1.5, 1.5)); st["fmax"] = max(st["fmax"], abs(F))
                        f = np.array([F, 0, 0]); pp = d.site_xpos[fsite]; c = d.xipos[fid]
                        d.xfrc_applied[fid, :3] += f; d.xfrc_applied[fid, 3:] += np.cross(pp - c, f)
                    cab(d); mujoco.mj_step(m, d)     # толчок мышью (из окна) + трос
                if time.time() - t0 > 1 / 60: break
            d.xfrc_applied[:] = 0
            v.sync()                                              # окно кладёт сюда силу от мыши (Ctrl + правая кнопка)
            pert = d.xfrc_applied.copy() * 40.0                        # окно считает силу мыши от массы тележки (2.5 г) — а тянуть надо ещё ротор мотора (~60 г в пересчёте) и трение: усиливаем


if __name__ == "__main__":
    if "--view" in sys.argv:
        view(); sys.exit()
    m = build(); print("модель: %d тел, шаг %.0f мкс" % (m.nbody, m.opt.timestep * 1e6))
    for T in (0.08, 0.15, 0.3):
        r = test_move(0.0, T)
        print("1) струна 1 → 6 (42 мм) за %.0f мс: доехал (±0.2) через %s мс, отставание до %.2f мм, перелёт %.2f, момент до %.3f Н·м, "
              "натяжение ветвей %.2f…%.2f Н (натяг %.0f), качание %.2f°, z %.3f…%.3f" % (T * 1000, "%.0f" % (r[0] * 1000) if r[0] else "НЕТ",
              r[8], r[1], r[9], r[7], r[2], T0, r[3], r[4], r[5]))
    r = test_move(1.0, 0.15)
    print("2) то же за 150 мс + палец давит на край крышки 1 Н: доехал через %s мс, качание %.2f°, итог x = %.2f" % (
        "%.0f" % (r[0] * 1000) if r[0] else "НЕТ (заклинило?)", r[3], r[6]))
    for press in (0.0, 1.0, 3.0):
        F, t = test_student(press)
        print("3) режим ученика, мотор выкл., палец прижимает %.0f Н: тележка тронулась при боковой силе %s" % (press, "%.2f Н" % F if F else "> 1 Н (не тронулась)"))
