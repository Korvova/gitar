# Блок из двух тележек со стоячими моторами, два этажа лент, и его зеркальный блок (blok_stoja.py → asm/b1_*.stl, asm/b2_*.stl, развёртки лент).
# blender -b --factory-startup -P blender_blok_stoja.py [-- render check]  →  lenta_kanat_blok_stoja.blend
#   render — картинки img/b_*.png и кадры движения img/b_kadry/k*.png (из них blok_gif.py собирает GIF для вики);
#   check  — каждая лента против всех деталей в 9 положениях тележек (в том числе «зубья звёздочки попадают в дырки»).
# Оси: x — поперёк грифа (52 мм), y — вдоль грифа. Сцена С ДВИЖЕНИЕМ: пробел — все четыре тележки ездят сами (240 кадров);
# ленту наматывает этот скрипт из развёртки (ключи формы через каждые 1.5 мм хода), лента и звёздочка идут за своей тележкой через драйверы.
# Подвигать тележку рукой: выделить её, G — едет только по X (поперёк грифа), упоры ±21; при смене кадра она вернётся на дорожку анимации.
import bpy, bmesh, os, sys, math, json, mathutils
import numpy as np
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "asm"); IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
prm = json.load(open(os.path.join(H, "params_b.json")))
RN, T, P, TRAVEL, X_RO, Y_MIR = prm["RN"], prm["T"], prm["P"], prm["TRAVEL"], prm["X_RO"], prm["Y_MIR"]
STEP, DS, FR = 1.5, P / 8, 240                   # шаг положений тележки для ключей формы ленты; шаг нарезки ленты; кадров в цикле
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def imp(n, name, c, parent=None):
    bpy.ops.wm.stl_import(filepath=os.path.join(A, n + ".stl")); o = bpy.context.selected_objects[0]; o.name = name; o.data.name = n
    m = bpy.data.materials.new(name); m.diffuse_color = c; o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def na_os(o, x, y):                               # начало координат детали — на ось вращения
    o.data.transform(mathutils.Matrix.Translation((-x, -y, 0))); o.location = (x, y, 0); return o


def drv(fc, tel, expr):
    d = fc.driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = "x"; v.type = 'TRANSFORMS'
    v.targets[0].id = tel; v.targets[0].transform_type = 'LOC_X'; v.targets[0].transform_space = 'WORLD_SPACE'; d.expression = expr


def razv(q):
    """развёртка ленты (x = s вдоль, y поперёк, z — толщина) → нарезана поперёк через DS: массивы вершин и грани"""
    bpy.ops.wm.stl_import(filepath=os.path.join(A, "b_lenta_%s_razv.stl" % q)); src = bpy.context.selected_objects[0]
    bm = bmesh.new(); bm.from_mesh(src.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    lo = min(v.co.x for v in bm.verts); hi = max(v.co.x for v in bm.verts)
    for i in range(int(math.ceil(lo / DS)) + 1, int(math.floor(hi / DS))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(i * DS, 0, 0), plane_no=(1, 0, 0))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    S = np.array([v.co.x for v in bm.verts]); Yf = np.array([v.co.y for v in bm.verts]); Zf = np.array([v.co.z for v in bm.verts])
    faces = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); bpy.data.objects.remove(src)
    return S, Yf, Zf, faces


def tape_xyz(lp, S, Yf, Zf, xc):
    """положения вершин ленты при тележке в xc: от середины стыка по рабочей ветви к левому ролику, вокруг него, к звёздочке, вокруг неё, к правому ролику и обратно к стыку"""
    pts = [(lp["xs"], lp["ys"]), (X_RO, lp["yr"]), (-X_RO, lp["yr"])]; runs = []
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]; ln = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); runs.append((ln, u, (u[1], -u[0])))
    ang = lambda n: math.atan2(n[1], n[0])
    def arc(i):
        a0 = ang(runs[(i - 1) % 3][2]); return ("arc", pts[i], a0, (ang(runs[i][2]) - a0) % (2 * math.pi))
    line = lambda i: ("line", (pts[i][0] + runs[i][2][0] * RN, pts[i][1] + runs[i][2][1] * RN), runs[i][1], runs[i][0])
    segs = [("line", (xc, lp["yr"] + RN), (-1.0, 0.0), xc + X_RO), arc(2), line(2), arc(0), line(0), arc(1), ("line", (X_RO, lp["yr"] + RN), (-1.0, 0.0), X_RO - xc + 10.0)]
    px = np.zeros(len(S)); py = np.zeros(len(S)); nx = np.zeros(len(S)); ny = np.zeros(len(S)); u0 = 0.0
    for k, s in enumerate(segs):
        ln = s[3] if s[0] == "line" else s[3] * RN
        m = (S > u0) & (S <= u0 + ln) if k else (S <= u0 + ln)
        w = S[m] - u0
        if s[0] == "line":
            px[m] = s[1][0] + s[2][0] * w; py[m] = s[1][1] + s[2][1] * w; nx[m] = s[2][1]; ny[m] = -s[2][0]
        else:
            a = s[2] + w / RN; px[m] = s[1][0] + RN * np.cos(a); py[m] = s[1][1] + RN * np.sin(a); nx[m] = np.cos(a); ny[m] = np.sin(a)
        u0 += ln
    off = Zf - T / 2
    return np.stack([px + nx * off, py + ny * off, (lp["z0"] + lp["z1"]) / 2 + Yf], 1)


tels, kr, dk, lenty = {}, {}, {}, {}
xs_k = [round(-TRAVEL + STEP * i, 3) for i in range(int(round(2 * TRAVEL / STEP)) + 1)]
dev = {q: razv(q) for q in ("up", "lo")}
for b, bn, zerk in (("1", "блок 1", False), ("2", "блок 2 (зеркальный)", True)):
    imp("b%s_pol" % b, "ПОЛ, " + bn + ": штыри нижних роликов, опоры палубы, паз под шип дальней тележки", (0.6, 0.62, 0.66, 1))
    dk[b] = imp("b%s_paluba" % b, "ПАЛУБА, " + bn + ": над нижней лентой; по ней едет ближняя тележка, на ней штыри верхних роликов", (0.45, 0.5, 0.6, 1))
    kr[b] = imp("b%s_kronshtejn" % b, "КРОНШТЕЙН-НАВЕС, " + bn + ": оба мотора привинчены статорами сверху; спереди щиток между роторами и пальцами", (0.85, 0.55, 0.25, 1))
    for q, et, gde in (("up", "верхний этаж", "ближняя"), ("lo", "нижний этаж", "дальняя")):
        s = "b%s_%s_" % (b, q); t = ", " + bn + ", " + et; lp = prm["loops"][q]
        tel = imp(s + "tel", "ТЕЛЕЖКА " + gde + t + " — ДВИГАТЬ ПО X (поперёк грифа): брусок снаружи от ленты, сверху площадка под палец", (0.1, 0.62, 0.2, 1)); tels[b + q] = tel
        imp(s + "flagA", "флажок конца А ленты" + t + " (тонкий), смотрит вверх", (0.95, 0.5, 0.1, 1), tel)
        imp(s + "flagB", "флажок конца Б ленты" + t + " с колышком — колышек в гнезде тележки", (0.75, 0.22, 0.3, 1), tel)
        imp(s + "vint", "винт М2 × 6 потай" + t + ": сбоку сквозь брусок тележки в колышек и оба флажка", (0.8, 0.8, 0.82, 1), tel)
        tel.lock_location = (False, True, True); tel.lock_rotation = (True, True, True); tel.lock_scale = (True, True, True)
        c = tel.constraints.new('LIMIT_LOCATION'); c.use_min_x = c.use_max_x = True; c.min_x, c.max_x = -TRAVEL, TRAVEL; c.use_transform_limit = True
        imp(s + "motor", "мотор GB1806" + t + " — стоит, ротором вниз", (0.12, 0.12, 0.14, 1))
        imp(s + "roliki", "угловые ролики" + t + " — у краёв грифа, на штырях", (0.85, 0.85, 0.87, 1))
        ym = 2 * Y_MIR - lp["ys"] if zerk else lp["ys"]
        for n_, nm, col in (("perehodnik", "переходник Ø22", (0.3, 0.55, 0.95, 1)), ("platforma", "платформа со штыком" + (": короткий штык" if q == "up" else ": длинная шейка до нижней ленты"), (0.95, 0.8, 0.2, 1)),
                            ("venec", "зубчатый венец — тот же, 8 зубьев", (0.55, 0.8, 0.25, 1)), ("vinty", "винты привода", (0.8, 0.8, 0.82, 1))):
            o = na_os(imp(s + n_, nm + t, col), lp["xs"], ym)
            drv(o.driver_add("rotation_euler", 2), tel, "%sx / %.6f" % ("" if zerk else "-", RN))        # звёздочка крутится вслед за тележкой
        S, Yf, Zf, faces = dev[q]
        def co(xc):
            v = tape_xyz(lp, S, Yf, Zf, xc)
            if zerk: v[:, 1] = 2 * Y_MIR - v[:, 1]
            return v
        me = bpy.data.meshes.new("lenta " + s); me.from_pydata(co(0.0).tolist(), [], [f[::-1] for f in faces] if zerk else faces); me.update()
        ln = bpy.data.objects.new("ЛЕНТА НА РЕБРЕ" + t + ": петля-треугольник, рабочая ветвь поперёк грифа; идёт за тележкой", me); sc.collection.objects.link(ln)
        m = bpy.data.materials.new("лента " + s); m.diffuse_color = (0.95, 0.35, 0.1, 1) if q == "up" else (0.8, 0.45, 0.75, 1); me.materials.append(m)
        ln.shape_key_add(name="Basis")
        for xk in xs_k:
            kb = ln.shape_key_add(name="x %+.1f" % xk); kb.data.foreach_set("co", co(xk).ravel())
            drv(kb.driver_add("value"), tel, "max(0, 1 - abs(x - (%s)) / %s)" % (xk, STEP))
        lenty[b + q] = ln
print("ленты: %d и %d вершин, ключей формы на ленту %d" % (len(dev["up"][0]), len(dev["lo"][0]), len(xs_k)))

if "check" in ARGS:                              # каждая лента против всех деталей: точки внутри ленты не должны попадать в чужой объём (зуб мимо дырки — тоже сюда)
    dg = bpy.context.evaluated_depsgraph_get(); dirs = [mathutils.Vector(d).normalized() for d in ((0.3713, 0.5477, 0.7497), (-0.6131, 0.2903, -0.7347), (0.1909, -0.8811, 0.4327))]
    tot = 0; npts = 0; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for x in (-21.0, -19.0, -14.3, -7.1, 0.0, 7.1, 14.3, 19.0, 21.0):
        for t_ in tels.values(): t_.location.x = x
        dg.update(); cache = {}
        for o in meshes:
            ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); mw = ev.matrix_world
            vs = [mw @ v.co for v in m.vertices]; tris = [tuple(t.vertices) for t in m.loop_triangles]; ev.to_mesh_clear(); va = np.array(vs)
            cache[o.name] = (BVHTree.FromPolygons(vs, tris), va.min(0), va.max(0))
        for key, ln in lenty.items():
            q = key[1:]; lp = prm["loops"][q]; S, Yf, Zf, _ = dev[q]
            se = np.arange(prm["X_F"] + 0.1, lp["n"] * P - prm["X_F"], 0.2); S2 = np.repeat(se, 3); Y2 = np.tile([-0.7, 0.0, 0.7], len(se))   # точки на перемычках между дырками
            web = np.abs(S2 - (np.floor(S2 / P) + 0.5) * P) >= prm["HOLE_S"] / 2 + 0.02; S2, Y2 = S2[web], Y2[web]
            pts = np.concatenate([tape_xyz(lp, S, Yf, np.full(len(S), T / 2 + 0.1), x)[::2], tape_xyz(lp, S, Yf, np.full(len(S), T / 2 - 0.1), x)[1::2],
                                  tape_xyz(lp, S2, Y2, np.full(len(S2), T / 2), x)])
            if key[0] == "2": pts[:, 1] = 2 * Y_MIR - pts[:, 1]
            lo, hi = pts.min(0) - 0.01, pts.max(0) + 0.01; npts = max(npts, len(pts))
            for o in meshes:
                if o is ln: continue
                bvh, bl, bh = cache[o.name]
                if (bl > hi).any() or (bh < lo).any(): continue
                n_in = 0; deep = 0.0
                for p in pts[((pts > bl - 0.01) & (pts < bh + 0.01)).all(1)]:
                    pq = mathutils.Vector(p); odd = 0
                    for dv in dirs:                              # три луча в разные стороны: «внутри», если так считают хотя бы два
                        hits = 0; org = pq.copy()
                        while True:
                            loc, nor, idx, dist = bvh.ray_cast(org, dv)
                            if loc is None: break
                            hits += 1; org = loc + dv * 1e-4
                        odd += hits % 2
                    if odd >= 2:
                        dd = bvh.find_nearest(pq)[3]
                        if dd > 0.05: n_in += 1; deep = max(deep, dd)
                if n_in: tot += n_in; print("  x=%+5.1f %s × %s: %d точек внутри, до %.2f мм" % (x, ln.name[:38], o.name[:44], n_in, deep))
    for t_ in tels.values(): t_.location.x = 0.0
    dg.update()
    print("ПРОВЕРКА ЛЕНТ (4 ленты, 9 положений тележек, до %d точек на ленту): %s" % (npts, "ЧИСТО" if not tot else "%d точек в чужом объёме" % tot))

for i, key in enumerate(("1up", "1lo", "2lo", "2up")):                                                   # все четыре тележки ездят сами, каждая со своей фазой
    for f in range(1, FR + 2, 5):
        tels[key].location.x = TRAVEL * math.sin(2 * math.pi * (f - 1) / FR + i * math.pi / 2); tels[key].keyframe_insert("location", index=0, frame=f)
sc.frame_start, sc.frame_end = 1, FR; sc.frame_set(1)

tg = bpy.data.objects.new("цель камеры", None); sc.collection.objects.link(tg); tg.location = (0, 50, 10); tg.hide_viewport = True
cam = bpy.data.objects.new("Камера", bpy.data.cameras.new("Камера")); sc.collection.objects.link(cam); cam.location = (130, -50, 110); cam.data.clip_start = 1; cam.data.clip_end = 3000
cc = cam.constraints.new('TRACK_TO'); cc.target = tg; cc.track_axis = 'TRACK_NEGATIVE_Z'; cc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.92, 0.93, 0.95); sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type != 'VIEW_3D': continue
        sp = ar.spaces[0]; sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'; sp.shading.show_cavity = True
        sp.clip_start, sp.clip_end = 1.0, 3000.0; sp.overlay.show_floor = False; sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
        r3 = sp.region_3d; r3.view_perspective = 'PERSP'; r3.view_location = (0, 50, 12); r3.view_distance = 230
        r3.view_rotation = mathutils.Euler((math.radians(58), 0, math.radians(60))).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "lenta_kanat_blok_stoja.blend"), compress=True); print("saved")
if "render" in ARGS:
    shots = (("b_0_obshij", (150, -40, 120), (0, 50, 10), 50, 16, ()),                                   # кадр 16: тележки на +8.0, +19.4, −8.0, −19.4
             ("b_1_sverhu", (0.1, 50, 330), (0, 50, 0), 85, 16, ()),
             ("b_2_bez_kronshtejnov", (130, -30, 100), (0, 46, 12), 50, 16, (kr["1"], kr["2"])),
             ("b_3_telezhki_blok1", (75, 70, 55), (0, 30, 12), 60, 16, ()),
             ("b_4_nizhnij_etazh", (55, 75, 110), (0, 20, 3), 55, 16, (kr["1"], dk["1"], tels["1up"])),
             ("b_5_sboku", (260, 50, 22), (0, 50, 22), 85, 16, ()),
             ("b_6_uzel_blizhnej", (20, 62, 34), (tels["1up"], 21, 15), 100, 16, (tels["1up"],)),
             ("b_7_verhnij_etazh", (40, -70, 90), (0, 10, 10), 55, 16, (kr["1"],)),
             ("b_8_zvezdochka_verh", (-24, -40, 24), (-11.75, -2, 11), 85, 16, (kr["1"],)),               # зубья в дырках, вид сзади (со стороны моторов)
             ("b_9_rolik_kraj_hoda", (48, 46, 40), (20.2, 18, 11), 90, 61, (kr["1"], tels["1up"])))       # кадр 61: ближняя тележка блока 1 у края хода (+21), сама тележка скрыта
    for name, loc, tl_, lens, fr, hide in shots:
        sc.frame_set(fr)
        for o in hide: o.hide_render = True
        if not isinstance(tl_[0], (int, float)): tl_ = (tl_[0].matrix_world.translation.x, tl_[1], tl_[2]); loc = (tl_[0] + loc[0], loc[1], loc[2])
        cam.location = loc; tg.location = tl_; cam.data.lens = lens; sc.render.filepath = os.path.join(IMG, name + ".png"); bpy.ops.render.render(write_still=True)
        for o in hide: o.hide_render = False
    sc.render.resolution_x, sc.render.resolution_y = 800, 500                                           # кадры движения: без кронштейнов, каждые 6 кадров
    for o in kr.values(): o.hide_render = True
    cam.location = (150, Y_MIR, 150); tg.location = (0, Y_MIR, 10); cam.data.lens = 48; os.makedirs(os.path.join(IMG, "b_kadry"), exist_ok=True)
    for j, fr in enumerate(range(1, FR + 1, 6)):
        sc.frame_set(fr); sc.render.filepath = os.path.join(IMG, "b_kadry", "k%03d.png" % j); bpy.ops.render.render(write_still=True)
    print("rendered")
