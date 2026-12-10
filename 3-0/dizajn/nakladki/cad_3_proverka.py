# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 3: сверка с лепной декой и картинки «лепная дека / CAD-модель» в одних ракурсах.
# Вход: deka_polnaya.npz, stl_cad/deka_setka.npz, deka_grani.npz и rebra.npz (их пишет cad_2_freecad.py). Выход: img/cad_*.png, cad_proverka.txt.
# Запуск: python cad_3_proverka.py
import os, numpy as np, trimesh, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img")
dd = np.load(os.path.join(H, "deka_polnaya.npz")); deka = trimesh.Trimesh(dd["v"], dd["f"], process=False); cc = np.load(os.path.join(H, "stl_cad", "deka_setka.npz")); cad = trimesh.Trimesh(cc["v"], cc["f"], process=True)
rb = np.load(os.path.join(H, "stl_cad", "rebra.npz")); REBRA = [rb[k] for k in rb.files]; gg = np.load(os.path.join(H, "stl_cad", "deka_grani.npz"))
# грани CAD-тела по отдельности: внутри грани свет плавный, на рёбрах — излом (как в CAD)
GR = pv.PolyData(gg["v"], np.column_stack([np.full(len(gg["f"]), 3), gg["f"]]).ravel()).compute_normals(cell_normals=False, point_normals=True, split_vertices=False, consistent_normals=False, auto_orient_normals=False)
LEP = pv.wrap(deka).compute_normals(cell_normals=False, point_normals=True, split_vertices=False)
# ---- сверка: точки поверхности лепной деки (без тоннеля под гриф и без отверстий) — на каком расстоянии от CAD-тела
fc, fa = deka.triangles_center, deka.area_faces; tn = (np.abs(fc[:, 0]) < 26.75) & (fc[:, 2] > -4.2) & (fc[:, 2] < 13.2) & (fc[:, 1] < 808.5) & (fc[:, 1] > 470.5); k = np.nonzero(~tn)[0]
rng = np.random.default_rng(3); vyb = rng.choice(k, size=40000, replace=False, p=fa[k] / fa[k].sum()); d = trimesh.proximity.closest_point(cad, fc[vyb])[1]; vn = cad.contains(fc[vyb]); zn = np.where(vn, -d, d)      # минус — CAD-тело больше деки (точка деки внутри него)
otv = d > 4.0; d, zn, pt = d[~otv], zn[~otv], fc[vyb][~otv]                                              # стенки отверстий лепной деки (в модели отверстий нет)
txt = ["CAD-модель деки против лепной деки (%d точек поверхности; ещё %d точек на стенках отверстий не считаются):" % (len(d), int(otv.sum())), "  в среднем %.2f мм; половина точек ближе %.2f мм, 90 %% — ближе %.2f мм, 99 %% — ближе %.2f мм, самое большое %.2f мм" % (d.mean(), np.median(d), np.percentile(d, 90), np.percentile(d, 99), d.max()),
       "  CAD-тело выступает за деку самое большое на %.2f мм, врезается в неё самое большое на %.2f мм" % (-zn.min(), zn.max()), "  объём CAD-тела %.0f см³; лепная дека вместе с тоннелем под гриф %.0f см³" % (cad.volume / 1000, abs(deka.volume) / 1000 + 53.2 * 338.0 * 17.2 / 1000)]
j = np.argsort(-d)[:400]; kl = {}
for i in j: key = (int(pt[i][0] // 40) * 40, int(pt[i][1] // 40) * 40, "верх" if pt[i][2] > 0 else "низ"); kl[key] = max(kl.get(key, 0.0), d[i])
txt.append("  где расходится сильнее всего: " + "; ".join("x %d…%d, y %d…%d, %s — до %.1f мм" % (a, a + 40, b, b + 40, c, v) for (a, b, c), v in sorted(kl.items(), key=lambda q: -q[1])[:5]))
open(os.path.join(H, "cad_proverka.txt"), "w", encoding="utf-8").write("\n".join(txt) + "\n"); print("\n".join(txt))
CVET = (0.55, 0.57, 0.61)


def kadr(pd, name, pos, foc, up, massh, size, rebra=False):
    """одним светлым цветом, как глиняный макет: так форму и переходы видно лучше, чем на чёрном"""
    p = pv.Plotter(off_screen=True, window_size=size, lighting="three lights"); p.set_background((0.93, 0.93, 0.94)); p.add_mesh(pd, color=CVET, smooth_shading=True, specular=0.7, specular_power=28, ambient=0.2, diffuse=0.85)
    if rebra:
        for r in REBRA:
            if len(r) > 1: p.add_mesh(pv.lines_from_points(r), color=(0.05, 0.05, 0.06), line_width=2.0)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); p.show(screenshot=os.path.join(IMG, name)); p.close()


VIDY = {"sboku": ((-1500, 675, 230), (0, 675, -8), (0, 0, 1), 92.0, (2000, 760)), "hvost34": ((-650, 1650, 420), (0, 680, -8), (0, 0, 1), 165.0, (1800, 1150)), "sverhu": ((0, 675, 1500), (0, 675, 0), (0, -1, 0), 215.0, (1250, 1700)),
        "pered34": ((-700, -250, 420), (0, 690, -8), (0, 0, 1), 170.0, (1800, 1150)), "plecho": ((-900, 420, 520), (-70, 690, 5), (0, 0, 1), 120.0, (1800, 1150)), "snizu34": ((-650, 1450, -560), (0, 680, -5), (0, 0, -1), 175.0, (1800, 1150))}
try: fnt = ImageFont.truetype("arial.ttf", 34)
except Exception: fnt = ImageFont.load_default()
for nm, (pos, foc, up, ms, sz) in VIDY.items():
    kadr(LEP, "cad_%s_lepnaya.png" % nm, pos, foc, up, ms, sz); kadr(GR, "cad_%s_cad.png" % nm, pos, foc, up, ms, sz); kadr(GR, "cad_%s_cad_linii.png" % nm, pos, foc, up, ms, sz, rebra=True)
    a, b = Image.open(os.path.join(IMG, "cad_%s_lepnaya.png" % nm)), Image.open(os.path.join(IMG, "cad_%s_cad.png" % nm)); vert = nm in ("sboku",); W = a.width if vert else a.width * 2 + 10; Hh = a.height * 2 + 10 if vert else a.height
    im = Image.new("RGB", (W, Hh), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (0, a.height + 10) if vert else (a.width + 10, 0)); dr = ImageDraw.Draw(im)
    dr.text((24, 18), "лепная дека (сетка)", fill=(40, 40, 45), font=fnt); dr.text((24, a.height + 28) if vert else (a.width + 34, 18), "CAD-модель", fill=(40, 40, 45), font=fnt); im.save(os.path.join(IMG, "cad_sravnenie_%s.png" % nm)); print("кадр", nm)
