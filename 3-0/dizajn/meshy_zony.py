# -*- coding: utf-8 -*-
# ЗОНЫ ДЕКИ: где на лице и на тыле плоские панели (вставка, тыльная плита), а где лепные крылья.
# Рёбра у сетки Meshy скруглённые, по углам она не делится, поэтому делю по картинке «сверху»: плоско / не плоско;
# связные плоские области — это панели, канавки между ними работают как границы.
# Вход — подготовленная дека ref/deka_<вариант>.stl (её делает meshy_podgotovka.py; координаты гитары, мм).
# Запуск (обычный python с trimesh, scipy, PIL):  python meshy_zony.py futur|monolit   →  ref/zony_<вариант>.npz, ref/_zony_<вариант>_lico.png, _tyl.png
import os, sys, numpy as np, trimesh
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, "ref"); VAR = sys.argv[1]
R, X0, X1, YA, YB = 3.0, -150.0, 150.0, 465.0, 905.0                      # пикселей на мм; поле карты
m = trimesh.load(os.path.join(REF, "deka_%s.stl" % VAR), force="mesh", process=True)
C, N = m.triangles_center, m.face_normals; print("дека «%s»: граней %d; габариты %s" % (VAR, len(C), np.round(m.bounds, 1).tolist()))
W, Hh = int((X1 - X0) * R), int((YB - YA) * R); gx, gy = np.meshgrid(X1 - (np.arange(W) + 0.5) / R, YA + (np.arange(Hh) + 0.5) / R)      # на картинке вправо — к −x, вниз — к хвосту (как вид спереди)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12); out = {}


def storona(znak, name):
    sel = (N[:, 2] * znak > 0.25); tr = cKDTree(C[sel][:, :2]); d, i = tr.query(np.column_stack([gx.ravel(), gy.ravel()])); vn = (d < 1.2).reshape(Hh, W)
    z = C[sel][i, 2].reshape(Hh, W); naklon = np.degrees(np.arccos(np.clip(N[sel][i, 2] * znak, -1, 1))).reshape(Hh, W)
    plosko = vn & (naklon < 3.5); plosko = ndimage.binary_erosion(plosko, iterations=1); lab, n = ndimage.label(plosko)
    pl = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1)) / R / R; por = np.argsort(-pl)[:10]; print("==", name, ": плоских областей", n)
    img = np.zeros((Hh, W, 3), np.uint8); img[vn] = (70, 70, 74); img[vn & (naklon >= 3.5)] = (120, 120, 126); img[vn & (naklon >= 12)] = (200, 200, 205)
    cv = [(220, 90, 60), (60, 150, 230), (80, 200, 90), (240, 190, 40), (180, 90, 220), (240, 130, 40), (60, 200, 190), (230, 100, 170), (150, 150, 60), (100, 100, 220)]
    for k, r in enumerate(por):
        ms = lab == r + 1; img[ms] = cv[k]; yy, xx = np.nonzero(ms)
        print("  %d: %7.0f мм²  z %.2f ± %.2f  x %.0f…%.0f  y %.0f…%.0f" % (k, pl[r], z[ms].mean(), z[ms].std(), gx[0, xx.max()], gx[0, xx.min()], gy[yy.min(), 0], gy[yy.max(), 0]))
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    for xm in range(int(X0), int(X1) + 1, 10):
        px = (X1 - xm) * R; dr.line([(px, 0), (px, Hh)], fill=(255, 255, 0) if xm % 50 == 0 else (60, 90, 60), width=1)
        if xm % 20 == 0: dr.text((px + 2, 2), str(xm), fill=(255, 255, 0), font=f)
    for ym in range(int(YA) + 5, int(YB), 10):
        py = (ym - YA) * R; dr.line([(0, py), (W, py)], fill=(255, 255, 0) if ym % 50 == 0 else (60, 90, 60), width=1)
        if ym % 20 == 0: dr.text((2, py + 2), str(ym), fill=(255, 255, 0), font=f)
    im.save(os.path.join(REF, "_zony_%s_%s.png" % (VAR, name))); out["lab_" + name] = lab.astype(np.int32); out["por_" + name] = (por + 1).astype(np.int32)
    # расстояние до границы главной панели, мм (внутри плюс, снаружи минус): по нему материал режется ровной линией, а не зубцами по треугольникам
    k_r, k_s = (5, 3) if znak > 0 else (36, 34)        # на лице край идёт по канавкам — закрываем только рябь; на тыле закрываем и заливы от ряби у кромки
    mk = ndimage.binary_erosion(ndimage.binary_dilation(lab == por[0] + 1, iterations=k_r), iterations=k_s); mk = ndimage.binary_fill_holes(ndimage.median_filter(mk.astype(np.uint8), size=11) > 0)
    out["sd_" + name] = ndimage.gaussian_filter((ndimage.distance_transform_edt(mk) - ndimage.distance_transform_edt(~mk)) / R, 2.5).astype(np.float32)


storona(+1, "lico"); storona(-1, "tyl")
np.savez_compressed(os.path.join(REF, "zony_%s.npz" % VAR), X0=X0, X1=X1, YA=YA, YB=YB, R=R, **out); print("ok")
