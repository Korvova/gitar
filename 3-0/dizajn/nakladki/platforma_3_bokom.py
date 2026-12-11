# -*- coding: utf-8 -*-
# Платформа klepka7 (моторы лежат на боку, 4 тележки на тросах) на тонком грифе: высоты и место толкателя.
# Слова владельца 11.12: «моторы не плашмя, а боком… моторы так стоят и немного выпирают»; «толкатель будет только под началом платформы, чтобы под
# тележками и грифом было минимальное расстояние, чтобы руке удобно было обхватить; там же будет обхватывать рука и двигать пальцами тележку».
# Вход: npz собранного блока (сетки из gitar_maket/asm_a, оси: x поперёк грифа, y вдоль, z вверх, низ дна z = 0). Выход: картинка.
# Запуск: python platforma_3_bokom.py <блок.npz> <картинка.png> ["название блока"]
import sys, os, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
Z = np.load(sys.argv[1], allow_pickle=False); out = sys.argv[2]; NAZV = sys.argv[3] if len(sys.argv) > 3 else "klepka7"; IM = [str(x) for x in Z["imena"]]; CV = Z["cveta"]
M = [trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=True) for i in range(len(IM))]; vse = np.vstack([m.vertices for m in M]); Y0, Y1 = vse[:, 1].min(), vse[:, 1].max()
PL_T, TOLK_T, ZAZ = 2.0, 10.0, 0.3                      # плита грифа; толкатель под началом платформы (там руки нет — толщина свободная); зазор
tel = [i for i, nm in enumerate(IM) if nm.startswith("tel") or "tel" in nm.split("_")[0]]; zp = max(M[i].vertices[:, 2].max() for i in tel) if tel else vse[:, 2].max()
mot = [i for i, nm in enumerate(IM) if "mot" in nm.lower()]; ym = np.vstack([M[i].vertices for i in mot])[:, 1] if mot else np.array([Y0, Y1])
yt = np.vstack([M[i].vertices for i in tel])[:, 1] if tel else np.array([Y0, Y1]); xm = np.abs(np.vstack([M[i].vertices for i in mot])[:, 0]).max() if mot else 0.0
ymz = ym[ym > yt.max()]; ykon = float(ymz.min()) - 6.0 if len(ymz) else Y1 - 40.0          # где кончается зона тележек и начинается пара моторов у деки (с запасом на переходники)
print("габарит: x ±%.1f, y %.2f…%.2f (%.1f), верх %.2f; площадка пальца z = %.2f; тележки y %.1f…%.1f; моторы до |x| = %.1f; зона моторов у деки от y = %.1f" % (np.abs(vse[:, 0]).max(), Y0, Y1, Y1 - Y0, vse[:, 2].max(), zp, yt.min(), yt.max(), xm, ykon))


def sech(ax, origin, normal, osi, alfa=1.0, tolko=None):
    for i, m in enumerate(M):
        if tolko is not None and not tolko(IM[i]): continue
        try:
            sec = m.section(plane_origin=origin, plane_normal=normal)
            if sec is None: continue
            pl, T = sec.to_planar()
        except Exception: continue
        for pg in pl.polygons_full:
            xy = np.array(pg.exterior.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(q[:, osi], closed=True, facecolor=tuple(CV[i][:3]), edgecolor="k", lw=0.5, alpha=alfa))


def razmer(ax, a, b, txt, gde, vert=True):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color="k", lw=1.2)); ax.text(gde[0], gde[1], txt, fontsize=12.5, ha="center", va="center", bbox=dict(fc="white", ec="0.6", alpha=0.95))


def podpis(ax, txt, t, g): ax.annotate(txt, t, g, fontsize=12.5, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.95), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0))


fig, ax = plt.subplots(2, 1, figsize=(17, 13.5), gridspec_kw=dict(height_ratios=[1.0, 1.15]))
# --- вид сбоку: разрез вдоль грифа по оси (тележки) и, бледнее, по оси моторов
a = ax[0]; xmot = float(np.vstack([M[i].vertices for i in mot])[:, 0].max() - 11.0) if mot else 20.0
sech(a, [xmot, 0, 0], [1, 0, 0], [1, 2], 0.45); sech(a, [0.0, 0, 0], [1, 0, 0], [1, 2])
a.add_patch(Rectangle((Y0 - 190, -PL_T), (Y1 - Y0) + 250, PL_T, facecolor=(0.13, 0.13, 0.15), edgecolor="k", lw=0.8))                            # плита грифа
a.add_patch(Rectangle((ykon, -PL_T - ZAZ - TOLK_T), (Y1 - ykon) + 60, TOLK_T, facecolor=(0.20, 0.47, 0.85), edgecolor="k", lw=0.8))             # толкатель: только под началом платформы и дальше в деку
a.axvline(Y1 + 19, color="0.3", lw=1.0, ls="--"); a.text(Y1 + 21, 38, "край деки", fontsize=12.5, ha="left", va="center")
razmer(a, (Y0 - 14, -PL_T), (Y0 - 14, zp), "от низа грифа\nдо пальца\n%.1f мм" % (zp + PL_T), (Y0 - 42, 12))
razmer(a, (yt.min(), 34), (yt.max(), 34), "зона тележек %.0f мм:\nрука обхватывает здесь" % (yt.max() - yt.min()), (0.5 * (yt.min() + yt.max()), 43), False)
razmer(a, (Y0, -27), (Y1, -27), "платформа %.0f мм" % (Y1 - Y0), (0.5 * (Y0 + Y1), -32), False)
podpis(a, "гриф: плита 2 мм,\nнеподвижная", (Y0 - 80, -1.0), (Y0 - 95, -17)); podpis(a, "толкатель — только под\nначалом платформы", (ykon + 30, -PL_T - ZAZ - 6), (ykon + 62, -27))
podpis(a, "моторы лежат на боку,\nпо паре с каждого края", (float(ym.min()) + 10, 13), (Y0 - 70, 36)); podpis(a, "под тележками — только\nпол платформы и гриф", (0.5 * (yt.min() + yt.max()), -1.0), (0.5 * (yt.min() + yt.max()) - 5, -14))
a.set_xlim(Y0 - 150, Y1 + 80); a.set_ylim(-37, 50); a.set_aspect("equal"); a.grid(alpha=0.25); a.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)"); a.set_ylabel("высота, мм (0 — верх плиты грифа)")
a.set_title("Платформа (%s) на тонком грифе, вид сбоку (разрез по оси; моторы показаны бледнее)" % NAZV, fontsize=14)
# --- поперёк грифа: слева через тележку, справа через моторы у деки
b = ax[1]; yc = float(np.median(M[tel[0]].vertices[:, 1])) if tel else 0.0; ymo = float(ymz.min() + 10.0) if len(ymz) else Y1 - 25.0; dx = 105.0
for sd, ysec in ((-dx, yc), (dx, ymo)):
    for i, m in enumerate(M):
        try:
            sec = m.section(plane_origin=[0, ysec, 0], plane_normal=[0, 1, 0])
            if sec is None: continue
            pl, T = sec.to_planar()
        except Exception: continue
        for pg in pl.polygons_full:
            xy = np.array(pg.exterior.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); b.add_patch(MPoly(np.column_stack([q[:, 0] + sd, q[:, 2]]), closed=True, facecolor=tuple(CV[i][:3]), edgecolor="k", lw=0.5))
    b.add_patch(Rectangle((sd - 26, -PL_T), 52, PL_T, facecolor=(0.13, 0.13, 0.15), edgecolor="k", lw=0.8))
b.add_patch(Rectangle((dx - 26, -PL_T - ZAZ - TOLK_T), 52, TOLK_T, facecolor=(0.20, 0.47, 0.85), edgecolor="k", lw=0.8))
razmer(b, (-dx + 44, -PL_T), (-dx + 44, zp), "обхват руки\n%.1f мм" % (zp + PL_T), (-dx + 66, 12)); razmer(b, (-dx - 26, -9), (-dx + 26, -9), "гриф 52 мм", (-dx, -14), False)
wd = float(np.abs(M[next(i for i, nm in enumerate(IM) if "dno" in nm.lower())].vertices[:, 0]).max()) if any("dno" in nm.lower() for nm in IM) else 34.5
razmer(b, (dx - xm, 33), (dx + xm, 33), "по моторам %.0f мм: выступают\nза гриф на %.0f мм с каждой стороны" % (2 * xm, xm - 26), (dx, 42), False)
podpis(b, "сейчас дно модели здесь %.0f мм —\nпод рукой сузить до 52" % (2 * wd), (-dx - wd + 2, 1.2), (-dx - 62, 24)); podpis(b, "толкатель под началом\nплатформы", (dx - 10, -PL_T - ZAZ - 5), (dx - 70, -15))
b.text(-dx, 50, "через тележку: здесь держит рука", fontsize=13.5, ha="center", weight="bold"); b.text(dx, 50, "через моторы у деки: здесь толкатель", fontsize=13.5, ha="center", weight="bold")
b.set_xlim(-dx - 100, dx + 85); b.set_ylim(-22, 55); b.set_aspect("equal"); b.grid(alpha=0.25); b.set_xlabel("поперёк грифа, мм"); b.set_ylabel("высота, мм")
plt.tight_layout(); plt.savefig(out, dpi=95); plt.close(); print("картинка:", os.path.basename(out))
