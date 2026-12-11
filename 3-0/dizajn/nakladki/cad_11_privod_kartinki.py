# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 11 (11.12.2026): картинки привода толкателя.
# Вход: stl_nakladki/ (cad_4_nakladki.py) и stl_privod/ (cad_10_privod.py). Выход: img/privod_poperek.png, img/privod_vdol.png, img/privod_vid.png.
# Запуск: python cad_11_privod_kartinki.py  (venv .venv-b123d: numpy, trimesh, shapely, pyvista, matplotlib)
import os, sys, numpy as np, trimesh, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_privod_param as PR; IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
A = np.load(os.path.join(H, "stl_nakladki", "detali.npz"), allow_pickle=False); B = np.load(os.path.join(H, "stl_privod", "detali.npz"), allow_pickle=False)
IMA = [str(x) for x in A["imena"]]; IMB = [str(x) for x in B["imena"]]; XA, YA, ZP, TH, HOD, YVYD, YVDV, ZPOL, ZKR, XI = [float(v) for v in B["par"]]
CV = (("Бок", (0.42, 0.47, 0.56)), ("Бут", (0.78, 0.62, 0.38)), ("Дно", (0.20, 0.21, 0.24)), ("Короб", (0.80, 0.81, 0.84)), ("Мотор", (0.36, 0.38, 0.44)), ("Стол", (0.95, 0.58, 0.18)), ("Скоба", (0.98, 0.82, 0.30)),
      ("Шестерня", (0.85, 0.18, 0.18)), ("Толкатель", (0.20, 0.47, 0.85)), ("Крышка", (0.60, 0.78, 0.96)), ("Шлейф", (0.12, 0.62, 0.32)), ("Место", (0.62, 0.86, 0.66)))


def cvet(nm): return next((c for k, c in CV if nm.startswith(k)), (0.7, 0.7, 0.7))


SA = [(nm, trimesh.load(os.path.join(H, "stl_nakladki", "detal_%02d.stl" % i))) for i, nm in enumerate(IMA)]; SB = [(nm, trimesh.load(os.path.join(H, "stl_privod", "privod_%02d.stl" % i))) for i, nm in enumerate(IMB)]
VYD = " — выдвинут"; zam = {nm[:-len(VYD)] for nm, _ in SB if nm.endswith(VYD)}
VDV = [q for q in SB if not q[0].endswith(VYD)]; VYDV = [q for q in SB if q[0].endswith(VYD) or q[0] not in zam]          # два набора: толкатель вдвинут и выдвинут


def sech(ax, nabor, origin, normal, osi):
    """сечение набора (имя, сетка) плоскостью; osi — какие две координаты откладывать"""
    for nm, m in nabor:
        sec = m.section(plane_origin=origin, plane_normal=normal)
        if sec is None: continue
        pl, T = sec.to_planar()
        for pg in pl.polygons_full:
            for ring, fc in [(pg.exterior, cvet(nm))] + [(h, "white") for h in pg.interiors]:
                xy = np.array(ring.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(q[:, osi], closed=True, facecolor=fc, edgecolor="k", lw=0.6))


def podpis(ax, txt, tochka, gde, **kw):
    ax.annotate(txt, tochka, gde, fontsize=kw.pop("fs", 12), ha=kw.pop("ha", "center"), va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.95), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0), **kw)


# ---------------------------------------------------------------- поперёк деки, через ось мотора
fig, ax = plt.subplots(figsize=(16, 9.2)); sech(ax, SA + VDV, [0, YA, 0], [0, 1, 0], [0, 2])
podpis(ax, "мотор из вики: LDO 36STH17\n(круглый NEMA 14, Ø36,5 × 17,5)", (XA + 6, -16), (74, -37)); podpis(ax, "стол привода", (-18, ZP - 2.8), (-76, -13)); podpis(ax, "шестерня m1 z12\nна валу мотора", (XA - 3, ZP + 3), (72, 33))
podpis(ax, "рейка m1 в пазу толкателя", (XA + 7.2, ZP + 3), (78, 8)); podpis(ax, "канал проводов %.1f × %.1f мм\n(40 проводов занимают четверть)" % (PR.KAN_X[1] - PR.KAN_X[0], PR.KAN_Z - PR.KR_T), (-10, ZP + 5), (-76, 34)); podpis(ax, "толкатель 52 × 10", (-25, ZP + 9), (-80, 16))
podpis(ax, "скоба: держит толкатель\nс боков и сверху", (8, ZP + TH + 2), (10, 36)); podpis(ax, "короб", (-36.6, -12), (-80, -30)); podpis(ax, "крышка канала", (-4, ZP + 0.6), (-78, 2))
podpis(ax, "карман под мотор\nв дне короба", (XA - 10, ZPOL - 1.5), (20, -41))
ax.set_xlim(-104, 104); ax.set_ylim(-46, 42); ax.set_aspect("equal"); ax.set_xlabel("поперёк деки, мм"); ax.set_ylabel("высота, мм (0 — верх плиты грифа)"); ax.grid(alpha=0.25)
ax.set_title("Привод толкателя, разрез поперёк деки через ось мотора (y = %.0f)" % YA, fontsize=15); plt.tight_layout(); plt.savefig(os.path.join(IMG, "privod_poperek.png"), dpi=100); plt.close()
# ---------------------------------------------------------------- вдоль деки: через ось мотора и через канал проводов, два положения
xk = -10.0; fig, ax = plt.subplots(3, 1, figsize=(17, 12.0))
sech(ax[0], SA + VDV, [XA, 0, 0], [1, 0, 0], [1, 2]); sech(ax[1], SA + VDV, [xk, 0, 0], [1, 0, 0], [1, 2]); sech(ax[2], SA + VYDV, [xk, 0, 0], [1, 0, 0], [1, 2])
podpis(ax[0], "мотор", (YA, -15), (YA - 28, -37)); podpis(ax[0], "шестерня", (YA, ZP + 3), (YA + 6, 36)); podpis(ax[0], "рейка в пазу, 300 мм", (680, ZP + 3), (700, 36)); podpis(ax[0], "упор толкателя", (YVDV - 1.5, ZP - 1.5), (YVDV - 30, -37))
podpis(ax[0], "место под платы", (700, ZPOL + 8), (700, -37)); podpis(ax[0], "окно в пятке", (482, ZP + 5), (470, 36))
podpis(ax[1], "канал проводов", (640, ZP + 5), (640, 36)); podpis(ax[1], "петля шлейфа", (YVDV + 13, -8), (YVDV - 40, -37)); podpis(ax[1], "неподвижный конец шлейфа — к платам", (600, ZPOL + 1), (610, -37))
podpis(ax[2], "петля уехала на %.0f мм" % (HOD / 2), (YVDV + 13 - HOD / 2, -8), (YVDV + 13 - HOD / 2, 36)); podpis(ax[2], "задний торец толкателя упёрся в стол", (YVYD - 1.5, ZP - 1.5), (YVYD + 60, -37))
for a, t in zip(ax, ("Разрез вдоль деки через ось мотора (x = %.0f): толкатель вдвинут" % XA, "Разрез через канал проводов (x = %.0f): толкатель вдвинут, шлейф лежит на дне короба шпилькой" % xk, "Тот же разрез: толкатель выдвинут на %.0f мм" % HOD)):
    a.set_xlim(YVYD - 356 - 12, 888); a.set_ylim(-46, 42); a.set_aspect("equal"); a.set_ylabel("высота, мм"); a.grid(alpha=0.25); a.set_title(t, fontsize=14)
ax[2].set_xlabel("вдоль деки, мм (гриф слева, хвост справа)"); plt.tight_layout(); plt.savefig(os.path.join(IMG, "privod_vdol.png"), dpi=90); plt.close()
# ---------------------------------------------------------------- объёмные виды (подписи — через PIL: в шрифте VTK нет кириллицы)
def setka(Z, i): return pv.PolyData(Z["v%d" % i], np.column_stack([np.full(len(Z["f%d" % i]), 3), Z["f%d" % i]]).ravel())


def rebra(Z, i):
    n = Z["rn%d" % i]; r = Z["r%d" % i]; k0 = np.concatenate([[0], np.cumsum(n)[:-1]]); cells = np.concatenate([np.concatenate([[m], np.arange(a, a + m)]) for a, m in zip(k0, n)]); pd = pv.PolyData(r); pd.lines = cells; return pd


def shrift(r):
    for f in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(f, r)
        except Exception: pass
    return ImageFont.load_default()


def snimok(kladi, pos, foc, up, massh, size):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background("white"); kladi(p)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); im = p.screenshot(return_img=True); p.close(); return Image.fromarray(im)


def list_(kadry, legenda, name, shir):
    """сложить кадры столбиком, над каждым — подпись, справа сверху — легенда цветов"""
    f1, f2 = shrift(34), shrift(26); hh = sum(k.size[1] for _, k in kadry); L = Image.new("RGB", (shir, hh), "white"); d = ImageDraw.Draw(L); y = 0
    for ttl, k in kadry:
        L.paste(k, (0, y)); d.text((30, y + 22), ttl, fill=(0, 0, 0), font=f1); y += k.size[1]
    for j, nm in enumerate(legenda):
        c = tuple(int(255 * v) for v in cvet(nm)); d.rectangle([shir - 470, 95 + 40 * j, shir - 440, 125 + 40 * j], fill=c, outline=(0, 0, 0)); d.text((shir - 425, 93 + 40 * j), nm, fill=(0, 0, 0), font=f2)
    L.save(os.path.join(IMG, name))


def vid(nab):
    def kladi(p):
        for i, nm in enumerate(IMA):
            if nm.startswith(("Бут", "Бок")): continue
            p.add_mesh(setka(A, i), color=cvet(nm), opacity=0.30 if nm.startswith("Короб") else 1.0, smooth_shading=False); p.add_mesh(rebra(A, i), color=(0.15, 0.15, 0.15), line_width=1.0)
        for nm, _ in nab:
            i = IMB.index(nm); p.add_mesh(setka(B, i), color=cvet(nm), opacity=0.55 if nm.startswith("Место") else 1.0, smooth_shading=False); p.add_mesh(rebra(B, i), color=(0.1, 0.1, 0.1), line_width=1.0)
    return snimok(kladi, (-560, 800, 400), (0, 545, -5), (0, 0, 1), 185.0, (2200, 1050))


list_([("Толкатель вдвинут (крышка-«бутылка» и боковые блоки сняты, короб показан прозрачным)", vid(VDV)), ("Толкатель выдвинут на %.0f мм: петля шлейфа прокатилась на %.0f мм" % (HOD, HOD / 2), vid(VYDV))],
      ["Короб", "Дно", "Толкатель", "Скоба толкателя", "Стол привода", "Шлейф (условно)", "Место под платы"], "privod_vid.png", 2200)
# кассета привода в разобранном виде: сверху и снизу (толкатель показан куском у кассеты)
RAZN = (("Мотор", -48.0), ("Стол", 0.0), ("Шестерня", 26.0), ("Крышка", 46.0), ("Толкатель", 62.0), ("Скоба", 100.0))    # на сколько поднята каждая деталь в разобранном виде


def kasseta(p):
    for nm, _ in VDV:
        dz = next((v for k, v in RAZN if nm.startswith(k)), None)
        if dz is None: continue
        m = setka(B, IMB.index(nm))
        if nm.startswith(("Толкатель", "Крышка")): m = m.clip_box([-99, 99, YA - 62, YA + 62, -99, 99], invert=False).extract_surface(algorithm="dataset_surface")
        m = m.translate((0, 0, dz), inplace=False); p.add_mesh(m, color=cvet(nm), smooth_shading=False); p.add_mesh(m.extract_feature_edges(feature_angle=35.0, boundary_edges=True, non_manifold_edges=False, manifold_edges=False), color=(0.1, 0.1, 0.1), line_width=1.2)


list_([("Кассета привода в разобранном виде, сверху (толкатель показан куском)", snimok(kasseta, (-330, YA - 300, 190), (0, YA, 26), (0, 0, 1), 112.0, (2200, 1500))),
       ("То же снизу: рейка в пазу толкателя и канал проводов", snimok(kasseta, (-330, YA - 300, -150), (0, YA, 26), (0, 0, 1), 112.0, (2200, 1500)))],
      ["Скоба толкателя", "Толкатель", "Крышка канала", "Шестерня", "Стол привода", "Мотор NEMA 14"], "privod_kasseta.png", 2200)
print("картинки: img/privod_poperek.png, privod_vdol.png, privod_vid.png, privod_kasseta.png")
