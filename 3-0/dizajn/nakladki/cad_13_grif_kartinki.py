# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 13 (11.12.2026): картинки грифа.
# Вход: stl_nakladki/ (cad_4), stl_privod/ (cad_10), stl_grif/ (cad_12). Выход: img/grif_obshij.png, img/grif_lego.png, img/grif_koren.png.
# Запуск: python cad_13_grif_kartinki.py  (venv .venv-b123d: numpy, trimesh, shapely, pyvista, matplotlib, pillow)
import os, sys, numpy as np, trimesh, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cad_privod_param as PR, cad_grif_param as GP; IMG = os.path.join(H, "img"); os.makedirs(IMG, exist_ok=True)
Z = {k: np.load(os.path.join(H, "stl_" + k, "detali.npz"), allow_pickle=False) for k in ("nakladki", "privod", "grif")}; IM = {k: [str(x) for x in Z[k]["imena"]] for k in Z}; PREF = {"nakladki": "detal", "privod": "privod", "grif": "grif"}
HOD = float(Z["grif"]["par"][3])            # рабочий ход блока тележек по грифу
CV = (("Бок", (0.42, 0.47, 0.56)), ("Бут", (0.78, 0.62, 0.38)), ("Дно", (0.20, 0.21, 0.24)), ("Короб", (0.80, 0.81, 0.84)), ("Мотор", (0.36, 0.38, 0.44)), ("Стол", (0.95, 0.58, 0.18)), ("Скоба", (0.98, 0.82, 0.30)),
      ("Шестерня", (0.85, 0.18, 0.18)), ("Толкатель", (0.20, 0.47, 0.85)), ("Крышка", (0.60, 0.78, 0.96)), ("Шлейф", (0.12, 0.62, 0.32)), ("Место", (0.62, 0.86, 0.66)),
      ("Подложка грифа 1", (0.55, 0.36, 0.62)), ("Подложка грифа 2", (0.36, 0.62, 0.58)), ("Плита", (0.13, 0.13, 0.15)), ("Блок", (0.90, 0.52, 0.30)))


def cvet(nm): return next((c for k, c in CV if nm.startswith(k)), (0.7, 0.7, 0.7))


def setka(k, i): return pv.PolyData(Z[k]["v%d" % i], np.column_stack([np.full(len(Z[k]["f%d" % i]), 3), Z[k]["f%d" % i]]).ravel())


def rebra(k, i):
    n = Z[k]["rn%d" % i]; r = Z[k]["r%d" % i]; k0 = np.concatenate([[0], np.cumsum(n)[:-1]]); pd = pv.PolyData(r); pd.lines = np.concatenate([np.concatenate([[m], np.arange(a, a + m)]) for a, m in zip(k0, n)]); return pd


def shrift(r):
    for f in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try: return ImageFont.truetype(f, r)
        except Exception: pass
    return ImageFont.load_default()


def snimok(kladi, pos, foc, up, massh, size):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background("white"); kladi(p)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); im = p.screenshot(return_img=True); p.close(); return Image.fromarray(im)


def list_(kadry, legenda, name, shir):
    f1, f2 = shrift(34), shrift(26); L = Image.new("RGB", (shir, sum(k.size[1] for _, k in kadry)), "white"); d = ImageDraw.Draw(L); y = 0
    for ttl, k in kadry:
        L.paste(k, (0, y)); d.text((30, y + 22), ttl, fill=(0, 0, 0), font=f1); y += k.size[1]
    for j, nm in enumerate(legenda):
        d.rectangle([shir - 560, 95 + 40 * j, shir - 530, 125 + 40 * j], fill=tuple(int(255 * v) for v in cvet(nm)), outline=(0, 0, 0)); d.text((shir - 515, 93 + 40 * j), nm, fill=(0, 0, 0), font=f2)
    L.save(os.path.join(IMG, name))


def klad(p, k, nm, sdvig=(0, 0, 0), obrez=None, prozr=1.0):
    """положить деталь в кадр: сдвиг, обрезка по y, рёбра (у плиты светлые — это и есть нарисованные лады и струны)"""
    i = IM[k].index(nm); m = setka(k, i); r = rebra(k, i)
    if obrez is not None: m = m.clip_box([-999, 999, obrez[0], obrez[1], -999, 999], invert=False).extract_surface(algorithm="dataset_surface"); r = r.clip_box([-999, 999, obrez[0], obrez[1], -999, 999], invert=False)
    if any(sdvig): m = m.translate(sdvig, inplace=False); r = r.translate(sdvig, inplace=False)
    p.add_mesh(m, color=cvet(nm), opacity=prozr, smooth_shading=False)
    if r.n_points: p.add_mesh(r, color=(0.86, 0.84, 0.74) if nm.startswith("Плита") else (0.12, 0.12, 0.12), line_width=1.6 if nm.startswith("Плита") else 1.0)


# ---------------------------------------------------------------- гитара целиком: блок тележек у деки и у порожка
def gitara(vyd):
    def kladi(p):
        for nm in IM["nakladki"]: klad(p, "nakladki", nm)
        for nm in ("Толкатель",): klad(p, "privod", nm, (0, -vyd, 0))
        for nm in IM["grif"]: klad(p, "grif", nm, (0, -vyd, 0) if nm.startswith("Блок") else (0, 0, 0))
    return snimok(kladi, (-560, 60, 470), (0, 500, -8), (0, 0, 1), 232.0, (2400, 1180))


list_([("Гриф как у классической гитары: 325 мм от порожка до деки, XII лад у края деки. Блок тележек у деки", gitara(0.0)), ("Блок тележек у порожка: толкатель выдвинут на %.0f мм и едет по плите грифа" % HOD, gitara(HOD))],
      ["Плита грифа (лады и струны)", "Подложка грифа 1 (к деке)", "Подложка грифа 2 (к порожку)", "Толкатель", "Блок тележек (условно)"], "grif_obshij.png", 2400)
# ---------------------------------------------------------------- стык подложки «как лего»: части раздвинуты, плита приподнята
OB = (GP.NAHL_Y[0] - 105.0, GP.NAHL_Y[1] + 75.0)


def lego(p):
    for nm in IM["grif"]:
        if nm.startswith("Блок"): continue
        sd = (0, -55.0, 0) if "к порожку" in nm else (0, 0, 0)
        if nm.startswith("Плита"): sd = (0, -55.0 if "порожек" in nm else 0.0, 30.0)
        klad(p, "grif", nm, sd, OB)


list_([("Подложка грифа из двух частей «как лего»: шипы на нижнем языке, два винта снизу; плита с ладами приподнята", snimok(lego, (-330, 40, 250), (0, 322, 0), (0, 0, 1), 112.0, (2400, 1250))),
       ("То же снизу: гнёзда под шипы в верхнем языке и шипы плиты", snimok(lego, (-330, 40, -230), (0, 322, 6), (0, 0, 1), 112.0, (2400, 1250)))],
      ["Плита грифа (лады и струны)", "Подложка грифа 1 (к деке)", "Подложка грифа 2 (к порожку)"], "grif_lego.png", 2400)
# ---------------------------------------------------------------- разрез вдоль деки через хвостовик грифа
ST = [(nm, trimesh.load(os.path.join(H, "stl_" + k, "%s_%02d.stl" % (PREF[k], i)))) for k in ("nakladki", "privod", "grif") for i, nm in enumerate(IM[k]) if " — выдвинут" not in nm and not nm.startswith(("Блок", "Шлейф", "Место"))]
xs = float(GP.HV_VINT[0][0]); fig, ax = plt.subplots(figsize=(17, 8.6))
for nm, m in ST:
    sec = m.section(plane_origin=[xs, 0, 0], plane_normal=[1, 0, 0])
    if sec is None: continue
    pl, T = sec.to_planar()
    for pg in pl.polygons_full:
        for ring, fc in [(pg.exterior, cvet(nm))] + [(h, "white") for h in pg.interiors]:
            xy = np.array(ring.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(q[:, [1, 2]], closed=True, facecolor=fc, edgecolor="k", lw=0.6))


def podpis(txt, tochka, gde): ax.annotate(txt, tochka, gde, fontsize=13, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.95), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0))


podpis("плита грифа\nс ладами и струнами", (440, -1.0), (425, 24)); podpis("подложка грифа", (438, -9), (420, -36)); podpis("корень грифа\nв окне пятки", (482, -9), (474, -39)); podpis("хвостовик грифа\nпод столом привода", (540, -11), (548, -39))
podpis("два винта М3×8\nсквозь стол в хвостовик", (GP.HV_VINT[0][1], -4.0), (512, 33)); podpis("стол привода", (562, -2.5), (592, 33)); podpis("толкатель едет\nпо плите грифа", (462, 5), (462, 40)); podpis("дно короба", (600, -23), (612, -39))
ax.set_xlim(400, 625); ax.set_ylim(-46, 46); ax.set_aspect("equal"); ax.set_xlabel("вдоль деки, мм (гриф слева)"); ax.set_ylabel("высота, мм (0 — верх плиты грифа)"); ax.grid(alpha=0.25)
ax.set_title("Вход грифа в деку: разрез вдоль через хвостовик (x = %.1f)" % xs, fontsize=15); plt.tight_layout(); plt.savefig(os.path.join(IMG, "grif_koren.png"), dpi=100); plt.close()
print("картинки: img/grif_obshij.png, grif_lego.png, grif_koren.png")
