# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ, шаг 6: картинки. Снимки из FreeCAD (img/gl_fc_*.png, их сохраняет вид FreeCAD) обрезаются по полям;
# «разобранный» вид и «глиняный» вид одним цветом рисуются здесь из stl_gladkie/ (pyvista, без окна).
# Запуск: python gladkie_6_kartinki.py
import os, numpy as np, pyvista as pv, trimesh
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "stl_gladkie"); IMG = os.path.join(H, "img")
for fn in sorted(os.listdir(IMG)):                                              # обрезать белые поля у снимков FreeCAD
    if not (fn.startswith("gl_fc_") and fn.endswith(".png")): continue
    im = Image.open(os.path.join(IMG, fn)).convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if bb and (bb[2] - bb[0] < im.size[0] - 80 or bb[3] - bb[1] < im.size[1] - 80):
        p = 40; im.crop((max(0, bb[0] - p), max(0, bb[1] - p), min(im.size[0], bb[2] + p), min(im.size[1], bb[3] + p))).save(os.path.join(IMG, fn)); print("обрезан", fn)
CV = {"Verhnyaya": (0.95, 0.55, 0.15), "Nizhnyaya": (0.20, 0.72, 0.35), "Bokovaya": (0.25, 0.50, 0.95), "Zadnyaya_kryshka": (0.80, 0.25, 0.30), "Dno": (0.75, 0.70, 0.30), "Vstavka": (0.30, 0.30, 0.33)}
SDV = {"Verhnyaya": (-22, -8, 45), "Nizhnyaya": (-22, 10, 45), "Bokovaya": (-75, 0, 0), "Zadnyaya_kryshka": (0, 75, 0), "Dno": (0, 0, -75), "Vstavka": (0, 0, 85)}    # куда отодвинуть деталь на «разобранном» виде (сторона кнопок)
ms = {f[:-4]: trimesh.load(os.path.join(S, f)) for f in sorted(os.listdir(S)) if f.endswith(".stl")}


def kadr(name, pos, foc, up, massh, razobr=False, odin=None, size=(2000, 1350), fon="white"):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background(fon)
    for k, m in ms.items():
        kk = next(q for q in CV if k.startswith(q)); c = CV[kk] if not k.endswith("_zerk") else tuple(min(1.0, x * 0.75 + 0.2) for x in CV[kk]); s = np.array(SDV[kk], float) * (1 if razobr else 0)
        if k.endswith("_zerk"): s[0] = -s[0]
        pd = pv.wrap(m).translate(s, inplace=False); p.add_mesh(pd, color=c if odin is None else odin, smooth_shading=True, split_sharp_edges=True, feature_angle=35, specular=0.6, specular_power=40, ambient=0.22, diffuse=0.8)
    p.camera.position = pos; p.camera.focal_point = foc; p.camera.up = up; p.camera.parallel_projection = True; p.camera.parallel_scale = massh; p.enable_anti_aliasing("ssaa"); p.show(screenshot=os.path.join(IMG, name)); p.close(); print("кадр", name)


kadr("gl_razobrano.png", (-800, 1750, 760), (0, 690, 0), (0, 0, 1), 330.0, razobr=True)
kadr("gl_glina_hvost.png", (-650, 1650, 420), (0, 680, -8), (0, 0, 1), 215.0, odin=(0.74, 0.75, 0.78), fon=(0.93, 0.93, 0.94))     # одним цветом, как «глиняный» макет кузова: видна гладкость формы
kadr("gl_glina_pered.png", (620, -330, 430), (0, 690, -8), (0, 0, 1), 215.0, odin=(0.74, 0.75, 0.78), fon=(0.93, 0.93, 0.94))
