# платформа lenta_blok2: высоты и винты; разрез «как понял» — гриф 2 мм, толкатель под ним, платформа сверху
import sys, os, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
Z = np.load(sys.argv[1], allow_pickle=False); out = sys.argv[2]; IM = [str(x) for x in Z["imena"]]; CV = Z["cveta"]
for i, nm in enumerate(IM):
    if nm.startswith("стол "): continue
    v = Z["v%d" % i]
    if any(k in nm for k in ("пол", "палуба", "тележка:", "кронштейн моторов", "винты кронштейна", "мотор GB1806, ближняя", "лента")): print("%-46s x %6.2f…%6.2f  y %6.2f…%6.2f  z %6.2f…%6.2f" % (nm[:46], *[c for k in range(3) for c in (v[:, k].min(), v[:, k].max())]))
i = next(k for k, nm in enumerate(IM) if nm.startswith("винты кронштейна")); v = Z["v%d" % i]; m = trimesh.Trimesh(v, Z["f%d" % i], process=True)
for c in m.split(only_watertight=False): print("  винт кронштейна: центр x %.1f, y %.1f, z %.1f; длина по x %.1f" % (*c.bounds.mean(0), c.extents[0]))
# ---- разрез поперёк грифа через ближнюю тележку (y блока 23), в координатах гитары: z = 0 — верх плиты грифа, низ пола блока на плите
ZPL = 2.5; TP = 5.0; ZAZ = 0.3; fig, ax = plt.subplots(figsize=(15, 9.5)); yb = 23.0
for i, nm in enumerate(IM):
    if nm.startswith("стол "): continue
    m = trimesh.Trimesh(Z["v%d" % i], Z["f%d" % i], process=True); sec = m.section(plane_origin=[0, yb, 0], plane_normal=[0, 1, 0])
    if sec is None: continue
    try: pl, T = sec.to_planar()
    except Exception: continue
    for pg in pl.polygons_full:
        xy = np.array(pg.exterior.coords); q = trimesh.transformations.transform_points(np.column_stack([xy, np.zeros(len(xy))]), T); ax.add_patch(MPoly(np.column_stack([q[:, 0], q[:, 2] + ZPL]), closed=True, facecolor=tuple(CV[i][:3]), edgecolor="k", lw=0.6))
ax.add_patch(Rectangle((-26, -2.0), 52, 2.0, facecolor=(0.13, 0.13, 0.15), edgecolor="k", lw=0.8))                                   # плита грифа 52 × 2 (неподвижная)
ax.add_patch(Rectangle((-26, -2.0 - ZAZ - TP), 52, TP, facecolor=(0.20, 0.47, 0.85), edgecolor="k", lw=0.8))                        # толкатель под плитой
ax.add_patch(Rectangle((-22, -2.0 - ZAZ - TP + 1.2), 30, TP - 2.4, facecolor="white", edgecolor="k", lw=0.6))                       # канал проводов в толкателе
for s in (-1, 1): ax.add_patch(Rectangle((26.3 if s > 0 else -29.3, -2.0 - ZAZ - TP), 3.0, TP + ZAZ + 2.0 + 6.0, facecolor=(0.95, 0.58, 0.18), edgecolor="k", lw=0.8))   # щёчки: связывают толкатель с платформой в обход плиты
zp = 19.4 + ZPL; zn = -2.0 - ZAZ - TP
def razmer(x, z0, z1, txt, ha="left"):
    ax.annotate("", (x, z0), (x, z1), arrowprops=dict(arrowstyle="<->", color="k", lw=1.2)); ax.text(x + (1.2 if ha == "left" else -1.2), 0.5 * (z0 + z1), txt, fontsize=13, ha=ha, va="center", bbox=dict(fc="white", ec="0.6", alpha=0.95))
def podpis(txt, t, g): ax.annotate(txt, t, g, fontsize=13, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.5", alpha=0.95), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.0))
razmer(36, 0.0, zp, "площадка пальца\n%.1f мм над грифом" % zp); razmer(62, zn, zp, "обхват руки\n%.1f мм" % (zp - zn)); razmer(-36, zn, zn + TP, "толкатель\n%.0f мм" % TP, "right")
podpis("гриф: плита 52 × 2,\nнеподвижная", (-12, -1.0), (-52, 9)); podpis("толкатель под грифом,\nвнутри провода", (-5, zn + 2.5), (-50, -14)); podpis("щёчка в обход плиты:\nсвязывает толкатель\nс платформой", (27.8, -4.0), (72, -15))
podpis("тележка с площадкой\nпод палец", (0, zp - 2), (-48, 30)); podpis("платформа\n(блок lenta_blok2)", (-20, 6), (-56, 20))
ax.axhline(zp, color="0.5", lw=0.6, ls="--"); ax.set_xlim(-80, 98); ax.set_ylim(-20, 52); ax.set_aspect("equal"); ax.grid(alpha=0.25); ax.set_xlabel("поперёк грифа, мм"); ax.set_ylabel("высота, мм (0 — верх плиты грифа)")
ax.set_title("Как я понял: гриф — тонкая плита, толкатель под ней толкает платформу с тележками (разрез через тележку)", fontsize=14); plt.tight_layout(); plt.savefig(out, dpi=100); plt.close(); print("картинка:", os.path.basename(out))
