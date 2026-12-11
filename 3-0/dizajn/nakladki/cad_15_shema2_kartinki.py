# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 15 (11.12.2026): картинки схемы 2 — гриф-плита, толкатель под ней, мотор привода над толкателем, платформа сверху.
# Вход: stl_nakladki/ (cad_4), stl_shema2/ (cad_14), stl_platforma/blok_lenta_x2_korpus.npz (платформа условно: два блока klepka2, пол 1 мм, центральная балка,
#       углы кронштейнов срезаны под кожухи — platforma_6_ugly.py).
# Выход: img/shema2_razrezy.png, img/shema2_vid.png.   Запуск: python cad_15_shema2_kartinki.py  (venv .venv-b123d)
import os, sys, numpy as np, trimesh, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_shema2_param as S; IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
Z = {k: np.load(os.path.join(H, "stl_" + k, "detali.npz"), allow_pickle=False) for k in ("nakladki", "shema2")}; IM = {k: [str(x) for x in Z[k]["imena"]] for k in Z}; PREF = {"nakladki": "detal", "shema2": "shema2"}
PLF = np.load(os.path.join(H, "stl_platforma", "blok_lenta_x2_korpus.npz"), allow_pickle=False); IMP = [str(x) for x in PLF["imena"]]
VYD = " — выдвинут"; PER = S.Y_VDV - S.TL                        # передний торец толкателя во вдвинутом положении
CV = (("Бок", (0.42, 0.47, 0.56)), ("Бут", (0.78, 0.62, 0.38)), ("Дно", (0.20, 0.21, 0.24)), ("Короб", (0.80, 0.81, 0.84)), ("Мотор", (0.36, 0.38, 0.44)), ("Салазки", (0.95, 0.58, 0.18)), ("Шестерня", (0.85, 0.18, 0.18)),
      ("Толкатель 1", (0.20, 0.47, 0.85)), ("Толкатель 2", (0.33, 0.62, 0.93)), ("Крышка", (0.72, 0.85, 0.98)), ("Место", (0.62, 0.86, 0.66)), ("Гриф", (0.13, 0.13, 0.15)), ("Кожух", (0.30, 0.34, 0.42)), ("Низ кожуха", (0.24, 0.27, 0.34)))


def cvet(nm): return next((c for k, c in CV if nm.startswith(k)), (0.7, 0.7, 0.7))


def plat_sdvig(vyd): return np.array([0.0, (PER - (S.HOD if vyd else 0.0)) + S.PLAT_POD - S.PLAT_Y1_NPZ, 0.0])      # платформа: край у деки — на PLAT_POD дальше переднего торца толкателя


ST = {k: [trimesh.load(os.path.join(H, "stl_" + k, "%s_%02d.stl" % (PREF[k], i))) for i in range(len(IM[k]))] for k in Z}
PM = [trimesh.Trimesh(PLF["v%d" % i], PLF["f%d" % i], process=True) for i in range(len(IMP))]


def nabor(vyd):
    """список (имя, сетка, цвет) для положения толкателя: детали деки, схемы 2 и платформа"""
    zam = {nm[:-len(VYD)] for nm in IM["shema2"] if nm.endswith(VYD)}; r = [(nm, m, cvet(nm)) for nm, m in zip(IM["nakladki"], ST["nakladki"])]
    for nm, m in zip(IM["shema2"], ST["shema2"]):
        if (nm.endswith(VYD) and vyd) or (not nm.endswith(VYD) and not (vyd and nm in zam)): r.append((nm, m, cvet(nm)))
    d = plat_sdvig(vyd)
    for i, m in enumerate(PM): q = m.copy(); q.apply_translation(d); r.append(("платформа: " + IMP[i], q, tuple(PLF["cveta"][i][:3])))
    return r


def sech(ax, nab, origin, normal, osi, filtr=None, alfa=1.0):
    for nm, m, c in nab:
        if filtr is not None and not filtr(nm): continue
        try:
            sec = m.section(plane_origin=origin, plane_normal=normal)
            if sec is None: continue
            pl, T = sec.to_planar()
        except Exception: continue
        for pg in pl.polygons_full:
            for ring, fc in [(pg.exterior, c)] + [(h, "white") for h in pg.interiors]:
                xy = np.array(ring.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(q[:, osi], closed=True, facecolor=fc, edgecolor="k", lw=0.5, alpha=alfa))


def podpis(ax, txt, t, g, fs=12.5): ax.annotate(txt, t, g, fontsize=fs, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.95), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0))


N0, N1 = nabor(False), nabor(True); xm = 19.28                    # ось моторов платформы
fig = plt.figure(figsize=(18, 21)); gs = fig.add_gridspec(4, 2, height_ratios=[1.25, 0.8, 0.8, 1.25]); a1 = fig.add_subplot(gs[0, :]); a2 = fig.add_subplot(gs[1, :]); a3 = fig.add_subplot(gs[2, :]); a4 = fig.add_subplot(gs[3, 0]); a5 = fig.add_subplot(gs[3, 1])
# --- привод в деке: разрез вдоль через ось мотора
sech(a1, N0, [S.XA, 0, 0], [1, 0, 0], [1, 2], lambda nm: not nm.startswith("платформа"))
podpis(a1, "гриф: плита 2 мм, в коробе\nрасширена и держит мотор", (520, -1.0), (505, 31)); podpis(a1, "мотор привода стоит на плите,\nвал вниз", (S.YM, 9), (S.YM + 58, 31)); podpis(a1, "шестерня в пазу\nтолкателя", (S.YM, -6), (S.YM - 6, -32))
podpis(a1, "толкатель под плитой:\nпаз с рейкой открыт вверх", (640, -6), (668, -32)); podpis(a1, "салазки привода", (575, -17), (590, -32)); podpis(a1, "окно в пятке", (482, -8), (452, -27)); podpis(a1, "упор толкателя", (S.Y_VDV - 2, -1.0), (S.Y_VDV + 22, -30))
podpis(a1, "место под платы\nи шлейф", (700, 8), (742, 31)); podpis(a1, "стык двух частей\nтолкателя", (S.Y_VDV - S.STYK - 12, -8.5), (S.Y_VDV - S.STYK - 30, -34))
a1.set_xlim(425, 850); a1.set_ylim(-46, 40); a1.set_aspect("equal"); a1.grid(alpha=0.25); a1.set_ylabel("высота, мм (0 — верх плиты грифа)"); a1.set_title("Привод в деке, разрез вдоль через ось мотора (x = %.0f): толкатель вдвинут" % S.XA, fontsize=14)
# --- вся гитара сбоку: платформа у деки и у порожка
for a, nab, vyd, ttl in ((a2, N0, False, "Платформа у деки (толкатель вдвинут)"), (a3, N1, True, "Платформа у порожка: толкатель выдвинут на %.0f мм" % S.HOD)):
    sech(a, nab, [xm, 0, 0], [1, 0, 0], [1, 2], lambda nm: nm.startswith("платформа"), 0.45); sech(a, nab, [4.0, 0, 0], [1, 0, 0], [1, 2])                # x = 4: тележки платформы и сплошная стенка толкателя между каналом и пазом
    pk = (PER - (S.HOD if vyd else 0.0)) + S.PLAT_POD; pn = pk - S.PLAT_L; a.set_xlim(110, 860); a.set_ylim(-48, 42); a.set_aspect("equal"); a.grid(alpha=0.25); a.set_ylabel("высота, мм"); a.set_title(ttl, fontsize=14)
    podpis(a, "низ кожуха у деки —\nконец толкателя", (pk - 14, S.Z_TN + 3), (pk + 62, -36)); podpis(a, "низ кожуха —\nвыступ под руку", (pn + 14, S.Z_TN + 3), (pn - 52, -36)); podpis(a, "кожухи моторов", (pn + 16, S.KOZH_Z - 1), (pn - 48, 36))
    podpis(a, "рука держит здесь:\nпод тележками только\nпол платформы и гриф", (0.5 * (pk + pn), -1.0), (0.5 * (pk + pn), -31))
podpis(a2, "порожек", (S.Y_POR, 0.5), (S.Y_POR + 45, 30)); podpis(a2, "место под пятку\nс телефоном", (S.Y_KONEC + 6, -2.5), (S.Y_KONEC + 45, -30)); a3.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)")
# --- поперёк: через мотор привода в деке и через тележку платформы
sech(a4, N0, [0, S.YM, 0], [0, 1, 0], [0, 2])
podpis(a4, "мотор NEMA 14", (S.XA + 8, 9), (66, 33)); podpis(a4, "плита грифа\n(корень 65 мм)", (-20, -1.0), (-70, 12)); podpis(a4, "рейка", (S.X_REJ + 1.5, -7), (70, -8)); podpis(a4, "шестерня", (S.XA - 3, -6), (70, 6))
podpis(a4, "канал проводов\n%.1f × %.1f мм" % (S.KAN_X[1] - S.KAN_X[0], S.TH - S.KAN_DNO - S.KR_T), (-10, -8), (-72, -10)); podpis(a4, "салазки", (-29.5, -10), (-72, -27)); podpis(a4, "короб", (-36.6, -22), (-74, -38))
a4.set_xlim(-98, 98); a4.set_ylim(-46, 40); a4.set_aspect("equal"); a4.grid(alpha=0.25); a4.set_xlabel("поперёк деки, мм"); a4.set_ylabel("высота, мм"); a4.set_title("Поперёк деки через мотор привода (y = %.0f)" % S.YM, fontsize=14)
yt = float(np.median(PM[next(i for i, nm in enumerate(IMP) if nm.startswith("telezhka1"))].vertices[:, 1])) + plat_sdvig(False)[1]; sech(a5, N0, [0, yt, 0], [0, 1, 0], [0, 2])
zp = max(m.vertices[:, 2].max() for nm, m in zip(IMP, PM) if nm.startswith("telezhka")); a5.annotate("", (40, -S.PL_T), (40, zp), arrowprops=dict(arrowstyle="<->", color="k", lw=1.2)); a5.text(60, 12, "от низа грифа:\nпалец лежит на %.1f мм,\nверх бортиков\nтележки %.1f мм" % (zp + S.PL_T - 2.5, zp + S.PL_T), fontsize=12.5, ha="center", va="center", bbox=dict(fc="white", ec="0.6", alpha=0.95))
podpis(a5, "гриф 52 × 2", (-18, -1.0), (-62, -12)); podpis(a5, "под тележками толкателя нет", (0, -4.5), (0, -24)); podpis(a5, "тележка", (0, zp - 2), (-58, 30))
a5.set_xlim(-98, 98); a5.set_ylim(-46, 40); a5.set_aspect("equal"); a5.grid(alpha=0.25); a5.set_xlabel("поперёк грифа, мм"); a5.set_title("Поперёк грифа через тележку платформы", fontsize=14)
plt.tight_layout(); plt.savefig(os.path.join(IMG, "shema2_razrezy.png"), dpi=88); plt.close()


# ---------------------------------------------------------------- объёмные виды
def shrift(r):
    for f in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(f, r)
        except Exception: pass
    return ImageFont.load_default()


def setka(k, i): return pv.PolyData(Z[k]["v%d" % i], np.column_stack([np.full(len(Z[k]["f%d" % i]), 3), Z[k]["f%d" % i]]).ravel())


def rebra(k, i):
    n = Z[k]["rn%d" % i]; r = Z[k]["r%d" % i]; k0 = np.concatenate([[0], np.cumsum(n)[:-1]]); pd = pv.PolyData(r); pd.lines = np.concatenate([np.concatenate([[m], np.arange(a, a + m)]) for a, m in zip(k0, n)]); return pd


def kadr(vyd, pos, foc, massh, size, bez=()):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background("white"); zam = {nm[:-len(VYD)] for nm in IM["shema2"] if nm.endswith(VYD)}
    for i, nm in enumerate(IM["nakladki"]):
        if nm.startswith(bez): continue
        p.add_mesh(setka("nakladki", i), color=cvet(nm), smooth_shading=False); p.add_mesh(rebra("nakladki", i), color=(0.12, 0.12, 0.12), line_width=1.0)
    for i, nm in enumerate(IM["shema2"]):
        if not ((nm.endswith(VYD) and vyd) or (not nm.endswith(VYD) and not (vyd and nm in zam))) or nm.startswith("Место"): continue
        p.add_mesh(setka("shema2", i), color=cvet(nm), smooth_shading=False); p.add_mesh(rebra("shema2", i), color=(0.86, 0.84, 0.74) if nm.startswith("Гриф") else (0.12, 0.12, 0.12), line_width=1.4 if nm.startswith("Гриф") else 1.0)
    d = plat_sdvig(vyd)
    for i in range(len(IMP)): p.add_mesh(pv.PolyData(PLF["v%d" % i] + d, np.column_stack([np.full(len(PLF["f%d" % i]), 3), PLF["f%d" % i]]).ravel()), color=tuple(PLF["cveta"][i][:3]), smooth_shading=False)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = (0, 0, 1); p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); im = p.screenshot(return_img=True); p.close(); return Image.fromarray(im)


kadry = [("Платформа у деки", kadr(False, (-560, 60, 470), (0, 500, -8), 232.0, (2400, 1150))), ("Платформа у порожка: толкатель выдвинут на %.0f мм и идёт под грифом" % S.HOD, kadr(True, (-560, 60, 470), (0, 500, -8), 232.0, (2400, 1150))),
         ("Снизу: под грифом только толкатель у деки и низ кожуха у порожка", kadr(True, (-520, 20, -420), (0, 400, 0), 170.0, (2400, 1150)))]
f1 = shrift(34); L = Image.new("RGB", (2400, sum(k.size[1] for _, k in kadry)), "white"); d = ImageDraw.Draw(L); y = 0
for ttl, k in kadry: L.paste(k, (0, y)); d.text((30, y + 22), ttl, fill=(0, 0, 0), font=f1); y += k.size[1]
L.save(os.path.join(IMG, "shema2_vid.png")); print("картинки: img/shema2_razrezy.png, shema2_vid.png")
