# -*- coding: utf-8 -*-
# ПАПКА «ЗАДАНИЕ ДЛЯ ДРУГОГО ИИ» (16.12.2026). Владелец: «можешь описать и подготовить файлы, я другому ИИ скину, может, и он предложит какое-то решение»; «ты можешь прям в
# папке всё создать, я ему скину ссылку на папку, он всё поймёт». Здесь делаются картинки и 3D-файлы папки ../zadanie_dlya_ii; текст README.md там написан руками.
#   python blok2_13_zadanie_ii.py <корень репозитория>       — разрезы, габариты, STL, GLB, STEP, копии ролика и листа шагов
#   blender -b --factory-startup -P blok2_13_zadanie_ii.py -- <эта папка>      — два рендера без подписей (нужны данные blok2_11_sborka.py dannye)
#   python blok2_13_zadanie_ii.py podpisi                    — подписи деталей на рендере
import os, sys, math, json, shutil
import numpy as np
try: import bpy
except ImportError: bpy = None
H = sys.argv[sys.argv.index("--") + 1] if bpy else os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import blok2_11_sborka as sb
OUT = os.path.join(H, "..", "zadanie_dlya_ii"); KART = os.path.join(OUT, "kartinki"); SYR = os.path.join(sb.TMP, "ii")
W_, H_ = 1800, 1150
KAM = {"detali": ((-3.0, -3.0, 17.0), 138.0, 33.0, 138.0), "palcy": ((6.0, 21.0, 30.0), 212.0, 33.0, 200.0)}             # куда смотрит, азимут, наклон, ширина кадра
PODN = {"doska2": 27.0, "telezhka2": 27.0, "planka2": 20.0, "vint_tel2": 40.0}                                             # что приподнято на картинке с названиями
def osi_kamery(k):
    c, az, el, m = KAM[k]; az, el = math.radians(az), math.radians(el); v = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]); pr = np.cross((0, 0, 1.0), v); pr /= np.linalg.norm(pr); return np.array(c), v, pr, np.cross(v, pr), m
def na_kadr(k, p): c, v, pr, vv, m = osi_kamery(k); q = np.asarray(p, float) - c; return W_ / 2 + (q @ pr) / m * W_, H_ / 2 - (q @ vv) / m * W_


# ---------------------------------------------------------------- рендер
def render():
    from mathutils import Matrix, Vector
    S = sb.Sborka(); os.makedirs(SYR, exist_ok=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    def obj(n, v, f, cv, m=np.eye(4)):
        me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(), [], [[int(k) for k in q] for q in f]); me.update(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.color = (*cv, 1.0); o.matrix_world = Matrix(np.asarray(m).tolist()); return o
    def ubrat():
        for o in list(bpy.data.objects):
            if o.type == 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    def blok(sdv, povorot=False, sdvig=None, bez=()):
        G = sb.T4((0, 42.0, 0)) @ sb.R4((0, 0, 1), math.pi) if povorot else np.eye(4)
        for n in S.im:
            k = n.split(".")[0]
            if k in bez: continue
            m = np.eye(4)
            for d, zn in ((1, 1), (2, -1)):
                if k in ("telezhka%d" % d, "planka%d" % d, "vint_tel%d" % d): m = sb.T4((sdv[d - 1], 0, 0))
                if k in (sb.ROT_A if d == 1 else sb.ROT_B): m = sb.vokrug(sb.R4((0, 1, 0), sdv[d - 1] / (sb.R0 + sb.TL / 2)), (sb.XA * zn, 0.0, sb.ZA))
            if sdvig and k in sdvig: m = sb.T4(sdvig[k]) @ m
            obj(n, S.V[n], S.F[n], S.cv[n], G @ m)
        for d in (1, 2): obj("lenta%d" % d, sb.lenta(S.lv, sb.krug(sdv[d - 1] * (1 if d == 1 else -1)), d), S.lf, (0.95, 0.35, 0.10), G)
    cd = bpy.data.cameras.new("k"); cd.type = 'ORTHO'; cd.clip_start = 1.0; cd.clip_end = 3000.0; cam = bpy.data.objects.new("k", cd); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'SCREEN'; sh.show_object_outline = True; sh.object_outline_color = (0.08, 0.08, 0.10); sh.show_shadows = True; sh.shadow_intensity = 0.2
    sc.display.light_direction = (0.35, -0.35, 0.87); sc.display.render_aa = '16'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.45; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.dither_intensity = 0.0
    if sc.world is None: sc.world = bpy.data.worlds.new("w")
    def snimok(k, zmin):
        R_ = 4000.0; obj("stol", [(-R_, -R_, zmin), (R_, -R_, zmin), (R_, R_, zmin), (-R_, R_, zmin)], [(0, 1, 2, 3)], (1.6, 1.61, 1.64)); c, v, pr, vv, m = osi_kamery(k); cam.location = Vector(c + v * 1000.0); cam.rotation_euler = (-Vector(v)).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = m; r.filepath = os.path.join(SYR, k + ".png"); bpy.ops.render.render(write_still=True); ubrat()
    blok((-9.0, 9.0), sdvig={**{k: (0, 0, v) for k, v in PODN.items()}, "bokovina_L": (-17, 0, 0), "vb_L": (-30, 0, 0)}); snimok("detali", -2.05)
    # четыре пальца: блок и такой же, повёрнутый на 180°; под ними плита грифа; пальцы условные
    X = (-13.0, 4.0, -5.0, 12.0); blok((X[0], X[1])); blok((-X[3], -X[2]), povorot=True)
    obj("plita", [(x, y, z) for x in (-26.0, 26.0) for y in (-150.0, 190.0) for z in (-2.02, -0.02)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], (0.30, 0.31, 0.34))
    def palec(c, n=32, m=26):
        """палец — одна гладкая трубка: у подушечки почти отвесно, дальше изгибается к ладони"""
        s_, P, F = np.linspace(0, 1, m), [], []; ug = np.radians(12 + 62 * np.clip((s_ - 0.25) / 0.45, 0, 1) ** 1.2); L = 50.0; q = np.asarray(c, float)
        for i in range(m):
            e = np.array([math.sin(ug[i]), 0, math.cos(ug[i])]); f = np.array([math.cos(ug[i]), 0, -math.sin(ug[i])]); q = q + e * (L / m if i else 0); r_ = (6.6 + 1.0 * s_[i]) * math.sqrt(max(0.0, 1 - max(0.0, 1 - i * (L / m) / 6.6) ** 2)) if i * (L / m) < 6.6 else (6.6 + 1.0 * s_[i]) * (math.sqrt(max(0.02, 1 - ((s_[i] - 0.87) / 0.13) ** 2)) if s_[i] > 0.87 else 1.0)
            P += [q + r_ * (math.cos(a) * f + math.sin(a) * np.array([0, 1.0, 0])) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        for i in range(m - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        return P, F + [tuple(range(n - 1, -1, -1)), tuple((m - 1) * n + k for k in range(n))]
    for d, x in enumerate(X): o = obj("palec", *palec((x, 14.0 * d + (0.3 if d % 2 == 0 else -0.3), 24.0)), (1.22, 0.93, 0.76)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    snimok("palcy", -60.0)


# ---------------------------------------------------------------- подписи на рендере
TOCHKI = [   # (название, точка на рендере detali.png 1800 × 1150, столбец)
    ("Винт тележки М2 × 5", (675, 92), "L"), ("Тележка: на ней лежит палец", (610, 196), "L"), ("Доска-клавиша: качается на кончиках", (760, 330), "L"), ("Палка доски — давит на кнопку сбоку", (612, 372), "L"), ("Кончик доски Ø3,3 — ось качания", (886, 492), "L"),
    ("Ушко ленты с бобышкой — под винт", (676, 560), "L"), ("Ролик на трубке столбика", (578, 606), "L"), ("Кнопка 6 × 3 × 4,3 — щелчок", (634, 706), "L"), ("Опора-ложемент: сюда доску кладут при сборке", (684, 694), "L"), ("Основание: пол, держатели кнопок, передние столбики", (680, 936), "L"),
    ("Мотор GB1806", (958, 269), "R"), ("Переходник на ротор", (1180, 546), "R"), ("Диск мотора: к нему крепится вал", (1163, 654), "R"), ("Салазки мотора", (1440, 740), "R"), ("Планка: ею винт прижимает концы ленты", (852, 618), "R"), ("Лента 0,4 × 5 мм с отверстиями", (1062, 712), "R"),
    ("Задний столбик с трубкой", (1110, 790), "R"), ("Вал мотора Б — сквозь ролик соседней дорожки", (962, 742), "R"), ("Дырка Ø3,6 под кончик доски", (1266, 768), "R"), ("Венец, 8 зубьев", (852, 780), "R"), ("Боковина: держит доски, закрывает ленты", (1180, 884), "R")]
def podpisi():
    from PIL import Image, ImageDraw
    im = Image.open(os.path.join(SYR, "detali.png")).convert("RGB"); P_ = 470; L = Image.new("RGB", (W_ + 2 * P_, H_ + 80), (250, 250, 252)); L.paste(im, (P_, 80)); d = ImageDraw.Draw(L); f = sb.shrift(25); fz = sb.shrift(38, True)
    d.text((24, 18), "Блок на две тележки: что как называется (одна доска приподнята, левая боковина отодвинута)", font=fz, fill=(22, 24, 30)); nom = 0
    for st in "LR":
        q = [(t, p) for t, p, s in TOCHKI if s == st]; q.sort(key=lambda z: z[1][1]); n = len(q); y0, sh = 80 + 30, (H_ - 60) / n
        for i, (t, (x, y)) in enumerate(q):
            nom += 1; x += P_; y += 80; ty = y0 + sh * (i + 0.5); tx = 64 if st == "L" else P_ + W_ + 64; st_ = [""]
            for s in t.split(" "):
                if d.textlength(st_[-1] + " " + s, font=f) > P_ - 84: st_.append(s)
                else: st_[-1] = (st_[-1] + " " + s).strip()
            kx = (P_ - 8) if st == "L" else P_ + W_ + 8; d.line((kx, ty, x, y), fill=(20, 60, 130), width=3); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255), outline=(20, 60, 130), width=3)
            cx = tx - 34; d.ellipse((cx - 20, ty - 20, cx + 20, ty + 20), fill=(40, 110, 200)); w = d.textlength(str(nom), font=sb.shrift(23, True)); d.text((cx - w / 2, ty - 16), str(nom), font=sb.shrift(23, True), fill=(255, 255, 255))
            for j, s in enumerate(st_): d.text((tx, ty - 16 - 15 * (len(st_) - 1) + j * 30), s, font=f, fill=(22, 24, 30))
    L.save(os.path.join(KART, "04_chto_kak_nazyvaetsya.png")); im = Image.open(os.path.join(SYR, "palcy.png")).convert("RGB"); im.save(os.path.join(KART, "02_chetyre_palca.png")); print("подписи готовы", L.size)


# ---------------------------------------------------------------- разрезы, габариты, 3D
def ostalnoe(koren):
    import manifold3d as m3, trimesh; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch
    plt.rcParams["font.family"] = "Segoe UI"; os.makedirs(KART, exist_ok=True); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz")); IM = [str(x) for x in Z["imena"]]; NZ = {n: str(x).replace("Платформа мотора А со штыком", "Диск мотора А с квадратным концом под венец").replace("Платформа мотора Б с гнездом под вал", "Диск мотора Б с гнездом под вал").replace("хвост — в платформу", "хвост — в диск мотора").replace("сзади платформы Б", "сзади диска мотора Б").replace("Венец звёздочки", "Венец").replace("Салазки мотора", "Салазки (кронштейн) мотора") for n, x in zip(IM, Z["nazv"])}; CV = {n: tuple(float(c) for c in Z["cvet"][i]) for i, n in enumerate(IM)}; P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
    def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
    M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
    YZX = [[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]; XZY = [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]]
    def zalit(ax, m, plosk, c, cvet, **k):
        ps = m.transform(YZX if plosk == "x" else XZY).slice(c if plosk == "x" else -c).to_polygons(); vs, cs = [], []
        for p in ps: p = np.asarray(p); vs += list(p) + [p[0]]; cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
        if vs: ax.add_patch(PathPatch(Path(vs, cs), facecolor=cvet, edgecolor="#1a1a1a", lw=0.8, **k))
    def svetlee(c): return tuple(min(1.0, 0.35 + 0.75 * q) for q in c)
    def podpis(ax, t, xy, xt, ha="center"): ax.annotate(t, xy=xy, xytext=xt, ha=ha, va="center", fontsize=12.5, arrowprops=dict(arrowstyle="-", color="#14408a", lw=1.3), bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#14408a", lw=0.9), zorder=20)
    def razmer(ax, a, b, t, sm=(0, 0.8), **k): ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<->", color="#b01818", lw=1.5), zorder=19); ax.text((a[0] + b[0]) / 2 + sm[0], (a[1] + b[1]) / 2 + sm[1], t, color="#b01818", ha="center", va="center", fontsize=13, fontweight="bold", zorder=21, bbox=dict(fc="white", ec="none", pad=1.2), **k)
    c_ = (0.0, P["Y_OS"], P["Z_OS"]); th = P["TH"]
    def nazh(m): return m.translate([-c_[0], -c_[1], -c_[2]]).rotate([-math.degrees(th), 0, 0]).translate(list(c_))
    fig, ax = plt.subplots(2, 2, figsize=(21, 18.5), dpi=100); A, B, C, D = ax.ravel(); SOS = [n for n in IM if not n.startswith(("bokovina", "vinty_bok"))]
    for a, x, nzh in ((A, -3.5, False), (C, -3.5, True), (B, 0.0, False)):
        for n in SOS:
            m = M[n]
            if nzh and n in ("doska1", "telezhka1"): m = nazh(m)
            if nzh and n == "shtok1": m = m.translate([0, -P["PLECHO"] * math.sin(th), 0])
            zalit(a, m, "x", x, svetlee(CV[n]))
        a.plot(*c_[1:], marker="o", ms=9, mfc="#ffd400", mec="black", zorder=22); a.set_xlim(-15.5, 15.5); a.set_ylim(-3, 33); a.set_aspect("equal"); a.set_xlabel("вдоль грифа y, мм"); a.set_ylabel("высота над плитой грифа z, мм"); a.axhspan(-2, 0, color="#d9d9d9", zorder=0, alpha=0.35)
    A.set_title("А. Разрез через кнопку: покой (плоскость x = −3,5)", fontsize=16); podpis(A, "тележка", (3.0, 22.8), (9.5, 27.5)); podpis(A, "доска-клавиша", (0.5, 20.0), (9.5, 22.2)); podpis(A, "ось качания доски\n(кончики в боковинах)", c_[1:], (-11.2, 25.5)); podpis(A, "палка доски", (-4.2, 14.6), (-12.2, 18.2)); podpis(A, "кнопка", (-7.4, 11.3), (-12.4, 12.6)); podpis(A, "лента,\nверхняя ветвь", (1.8, 17.6), (9.5, 16.6)); podpis(A, "лента, нижняя ветвь", (1.5, 7.4), (8.3, 8.6)); podpis(A, "держатель кнопки\n(заодно с основанием)", (-9.6, 5.5), (-10.2, 2.6)); podpis(A, "тележка и доска соседней дорожки", (9.0, 19.0), (6.0, 30.5))
    C.set_title("В. То же в момент щелчка: доска повернулась на 2,5°", fontsize=16); C.annotate("", xy=(0.3, 24.2), xytext=(0.3, 31.5), arrowprops=dict(arrowstyle="-|>", color="#b01818", lw=4, mutation_scale=28), zorder=23); C.text(1.2, 29.6, "палец: посередине тележки\nнужно около 2,9 Н", color="#b01818", fontsize=13.5, va="center", zorder=23, bbox=dict(fc="white", ec="none", pad=1.2)); C.annotate("", xy=(-7.6, 12.0), xytext=(-3.0, 12.0), arrowprops=dict(arrowstyle="-|>", color="#b01818", lw=3.4, mutation_scale=22), zorder=23); C.text(-2.6, 10.6, "палка идёт назад\nна 0,25 мм — щелчок", color="#b01818", fontsize=13, va="top", zorder=23, bbox=dict(fc="white", ec="none", pad=1.2)); razmer(C, (-13.2, c_[2]), (-13.2, P["Z_KN"]), "5,75", sm=(1.3, 0)); C.plot([-14, c_[1]], [c_[2]] * 2, color="#b01818", lw=0.8, ls=":"); C.plot([-14, -6], [P["Z_KN"]] * 2, color="#b01818", lw=0.8, ls=":"); razmer(C, (c_[1], 26.2), (0.3, 26.2), "4,9", sm=(-0.2, 1.2))
    B.set_title("Б. Разрез через винт тележки (плоскость x = 0)", fontsize=16); podpis(B, "винт М2 × 5: стягивает планку\nи оба ушка ленты", (4.6, 21.8), (9.4, 30.0)); podpis(B, "планка", (3.0, 20.8), (12.4, 25.4)); podpis(B, "ушко Б с бобышкой", (6.2, 19.0), (9.4, 16.4)); podpis(B, "ушко А", (5.6, 17.6), (9.4, 13.6)); podpis(B, "зуб тележки заходит\nпод доску — не снимается вверх", (-5.3, 19.4), (-9.6, 27.0)); podpis(B, "прорезь под отвёртку", (4.6, 23.6), (-3.0, 31.2))
    for n in IM:
        m = M[n]
        if n.startswith(("doska2", "telezhka2", "planka2", "vint_tel2")): continue
        zalit(D, m, "y", 0.0, svetlee(CV[n]))
    D.set_xlim(-36, 36); D.set_ylim(-8, 36); D.set_aspect("equal"); D.axhspan(-2, 0, color="#d9d9d9", zorder=0, alpha=0.35); D.set_title("Г. Поперёк грифа по оси ленты (плоскость y = 0)", fontsize=16); D.set_xlabel("поперёк грифа x, мм"); D.set_ylabel("z, мм"); razmer(D, (-26, -5), (26, -5), "ширина под рукой 52"); razmer(D, (-21.1, 27.4), (21.1, 27.4), "ход тележки ±21 мм", sm=(0, 1.3)); razmer(D, (32, -2), (32, 24), "26", sm=(1.8, 0)); D.plot([4, 33], [24, 24], color="#b01818", lw=0.8, ls=":")
    podpis(D, "ролик", (-20.2, 15.5), (-15.5, 31.5)); podpis(D, "венец на моторе", (20.2, 14.5), (16.0, 31.5)); podpis(D, "боковина с окном\nпод конец ленты", (-25.2, 19.2), (-30.0, 30.0)); podpis(D, "лента", (8.0, 7.4), (8.0, 11.6)); podpis(D, "доска", (-12.0, 19.8), (-9.0, 23.8)); podpis(D, "тележка", (2.4, 22.8), (10.5, 25.2))
    for a in (A, B, C, D): a.tick_params(labelsize=11); a.grid(alpha=0.18)
    fig.suptitle("Как устроен узел: тележка едет по доске, доска — клавиша", fontsize=21, fontweight="bold"); fig.tight_layout(rect=(0, 0, 1, 0.985)); fig.savefig(os.path.join(KART, "03_razrezy_uzla.png")); plt.close(fig)
    # габариты платформы на четыре тележки: блок и такой же, повёрнутый на 180° вокруг (0, 21)
    fig, ax = plt.subplots(2, 1, figsize=(19, 15), dpi=100, gridspec_kw=dict(height_ratios=[1.25, 0.8])); V, G = ax; GR = (("osnovanie",), ("salazki",), ("motor", "perehodnik"), ("shtyk", "platforma_B", "val_B"), ("stolbik", "rolik"), ("zvezd", "venec", "vtulka"), ("lenta", "ushko"), ("bokovina",), ("doska",), ("telezhka",))
    def proekciya(a, m, mt, cvet, z, al=1.0):
        vs, cs = [], []
        for p in m.transform(mt).project().to_polygons(): p = np.asarray(p); vs += list(p) + [p[0]]; cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
        a.add_patch(PathPatch(Path(vs, cs), facecolor=cvet, edgecolor="#222", lw=0.7, zorder=z, alpha=al))
    SV = [[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0]]                                                                          # вид сверху: вдоль грифа — вправо
    for pol in (0, 1):
        for z, g in enumerate(GR):
            for n in IM:
                if not n.startswith(g): continue
                m = M[n] if not pol else M[n].rotate([0, 0, 180.0]).translate([0, 42.0, 0]); proekciya(V, m, SV, svetlee(CV[n]), z + 2); proekciya(G, m, [[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], svetlee(CV[n]), z + 2)
    V.add_patch(plt.Rectangle((-95, -26), 250, 52, fc="#ececec", ec="#777", zorder=0)); V.set_xlim(-66, 108); V.set_ylim(-52, 56); V.set_title("Сверху: четыре тележки, по две с каждой стороны от середины. Вторая половина — те же детали, повёрнутые на 180°", fontsize=15.5)
    for i in range(4): V.text(14 * i, 0.0, str(i + 1), ha="center", va="center", fontsize=17, fontweight="bold", zorder=30, color="white", bbox=dict(boxstyle="circle,pad=0.2", fc="#286ec8", ec="white"))
    razmer(V, (-50.45, 44), (92.45, 44), "длина платформы 143", sm=(0, 2.4)); razmer(V, (-8, 37.5), (50, 37.5), "область пальцев 58", sm=(0, 2.4)); razmer(V, (0, -31), (14, -31), "14", sm=(0, -2.6)); razmer(V, (14, -31), (28, -31), "14", sm=(0, -2.6)); razmer(V, (28, -31), (42, -31), "14", sm=(0, -2.6)); razmer(V, (-60, -26), (-60, 26), "52", sm=(-2.6, 0)); razmer(V, (99, -33.7), (99, 33.7), "67", sm=(3, 0)); V.text(21, -43, "Ход каждой тележки — поперёк грифа, ±21 мм (на рисунке вверх-вниз)", ha="center", fontsize=14, color="#b01818")
    G.add_patch(plt.Rectangle((-95, -2), 250, 2, fc="#bdbdbd", ec="#555", zorder=1)); G.set_xlim(-66, 108); G.set_ylim(-22, 40); G.set_title("Сбоку: плита грифа 2 мм, рука обхватывает её снизу под тележками", fontsize=15.5); razmer(G, (21, -2), (21, 24), "26", sm=(2.6, 0)); G.add_patch(plt.Rectangle((-8, -13), 58, 10.5, fc="#fff2cc", ec="#c9a227", zorder=1)); G.text(21, -8, "здесь ладонь — под плитой должно быть пусто", ha="center", va="center", fontsize=13.5); G.annotate("", xy=(105, -17.5), xytext=(60, -17.5), arrowprops=dict(arrowstyle="<->", color="#b01818", lw=2)); G.text(82, -14.8, "платформа ездит вдоль грифа, 174 мм", ha="center", fontsize=13.5, color="#b01818")
    for a in (V, G): a.set_aspect("equal"); a.grid(alpha=0.15); a.set_xlabel("вдоль грифа, мм (слева порожек, справа дека)")
    fig.tight_layout(); fig.savefig(os.path.join(KART, "05_gabarity.png")); plt.close(fig)
    # 3D
    D3 = os.path.join(OUT, "3d"); shutil.rmtree(D3, ignore_errors=True); os.makedirs(os.path.join(D3, "stl")); os.makedirs(os.path.join(D3, "step")); scn = trimesh.Scene(); st = []
    PECH = {f[:-4] for f in os.listdir(os.path.join(H, "stl_blok2")) if f.endswith(".stl")}; POKUP = {"motor_A", "motor_B", "knopka1", "knopka2", "shtok1", "shtok2"}
    for i, n in enumerate(IM):
        t = trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=False); g = t.copy(); g.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=n, baseColorFactor=[*(int(255 * c) for c in CV[n]), 255], metallicFactor=0.0, roughnessFactor=0.7)); scn.add_geometry(g, node_name=n, geom_name=n)
        if n in PECH: shutil.copyfile(os.path.join(H, "stl_blok2", n + ".stl"), os.path.join(D3, "stl", n + ".stl"))
        elif n.startswith("ushko"): continue
        else: t.export(os.path.join(D3, "stl", "pokupnoe_" + n + ".stl"))
        b = t.bounds; st.append("| `%s` | %s | %s | %.1f × %.1f × %.1f | x %.1f…%.1f, y %.1f…%.1f, z %.1f…%.1f |" % (("" if n in PECH else "pokupnoe_") + n + ".stl", NZ[n], "печатная" if n in PECH else "покупное", *(b[1] - b[0]), b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]))
    scn.export(os.path.join(D3, "blok_na_dve_telezhki.glb"))
    sys.argv = [sys.argv[0], koren]; import blok2_1_detali as bd; from build123d import export_step
    kp = bd.kp
    for nm, t in (("osnovanie", bd.osnovanie()), ("doska", kp.nazhat(bd.doska(), -kp.A0)), ("telezhka", bd.telezhka2(0.0)), ("planka", bd.planka2(0.0)), ("bokovina_levaya", bd.bokovina2(-1))): export_step(t, os.path.join(D3, "step", nm + ".step"))
    open(os.path.join(D3, "SPISOK.md"), "w", encoding="utf-8", newline="\n").write("# Детали блока на две тележки\n\nВсе STL лежат так, как стоят в блоке (общие координаты, мм). `blok_na_dve_telezhki.glb` — весь блок одним файлом, имена узлов те же. В папке `step` — точные тела пяти деталей, которые\nчертили для этого блока сами. Цифра 1 или 2 в имени — дорожка; А и Б — моторы. Лента показана уже согнутой, печатается плоской.\n\n| Файл | Что это | Печатная или покупное | Размер, мм | Где стоит |\n|---|---|---|---|---|\n" + "\n".join(st) + "\n")
    gr = lambda q: round(math.degrees(q), 2)
    json.dump({"единицы": "мм, градусы, ньютоны", "дорожки": "дорожка 1: y = 0; дорожка 2 — она же, повёрнутая на 180 градусов вокруг (x 0, y 7)",
               "ось качания доски": {"y": P["Y_OS"], "z": P["Z_OS"]}, "ось штока кнопки, z": round(P["Z_KN"], 2), "плечо от оси качания до кнопки": round(P["PLECHO"], 2), "середина верха тележки, y": round((P["TY0"] + P["TY1"]) / 2, 2), "верх тележки, z": P["Z_VERH"],
               "наклон доски в покое от ровного (перёд приподнят)": gr(P["A0"]), "поворот от покоя до щелчка": gr(P["TH"]), "поворот от покоя до упора кнопки": gr(P["TH_M"]),
               "кончик доски, диаметр": round(2 * P["R_KON"], 2), "дырка в боковине, диаметр": P["D_SCH"], "балка доски вдоль оси, диаметр": round(2 * P["R_BAL"], 2), "торцы доски, x": P["X_PLECH"], "концы кончиков, x": P["X_KC"],
               "оси венца и ролика": {"x": [-20.2, 20.2], "z": 12.5}, "лента": {"толщина": 0.4, "ширина": 5.0, "шаг отверстий": 4.05, "зубьев на венце": 8, "радиус под лентой": 4.94}, "ход тележки, x": [-21.1, 21.1], "ширина под рукой, x": [-26.0, 26.0],
               "сила до щелчка по расчёту, Н (место пальца y — сила)": {"-2.0": "нет до 6 Н", "-1.0": 4.23, "0.3": 2.85, "2.0": 1.97, "3.5": 1.91, "5.0": 1.35, "6.2": 1.23}, "усилие самой кнопки, Н (не измерено)": 1.6}, open(os.path.join(D3, "param.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for a, b in (("blok2_sborka_shagi.png", "06_sborka_po_shagam.png"), ("blok2_sborka.gif", "blok2_sborka.gif"), ("blok2_sborka.mp4", "blok2_sborka.mp4"), ("blok2_mujoco.png", "07_sila_shchelchka.png"), ("sborka_blender.png", "01_vsya_gitara.png"), ("shema2_razrezy.png", "08_grif_i_tolkatel.png")): shutil.copyfile(os.path.join(H, "img", a), os.path.join(KART, b))
    print("картинки и 3D готовы: STL %d, печатных %d" % (len(os.listdir(os.path.join(D3, "stl"))), len(PECH)))


if __name__ == "__main__":
    if bpy: render()
    elif sys.argv[1] == "podpisi": podpisi()
    else: ostalnoe(sys.argv[1])
