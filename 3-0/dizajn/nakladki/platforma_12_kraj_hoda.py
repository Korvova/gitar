# -*- coding: utf-8 -*-
# ЩЕЛЧОК У КРАЁВ ХОДА (14.12.2026). Владелец: «надо смотреть, когда тележки в крайних положениях над роликом и роликом с зубцами, — там проходит
# клик? … ты рассчитываешь ровно, например, 0,2 мм, и всё сходится, но в жизни всякие люфты и прочее, и получится, что упирается». Потом: «может,
# чтобы у краёв тележка щёлкала, её как-то подрезать края — или из-за чего, во что упирается, что мешает щелчку? или может поднять на 1–2 мм вообще
# над шестерёнкой тележку с балкой».
# ВАРИАНТ А (как в блоке сейчас): тележка привинчена к концам ленты (ушкам). При нажатии она опускается на доску и наклоняется вместе с ней, винт
#   и концы ленты идут вниз вместе с тележкой. Посреди хода лента под ними просто провисает. У краёв хода конец ленты лежит на ролике (x −20,2)
#   и на звёздочке (x +20,2) и вниз не идёт. Скрипт считает, какую долю нажатия конец ленты может пройти вниз, пока не упрётся (конец ленты считается
#   жёстким — оценка сверху: на печати лента и ушки гнутся).
# ВАРИАНТ Б (домашний, blok.telezhka_f, 12.12: «плавающая тележка»): винт только скрепляет ушки ленты, тележка надета на головку винта и ходит
#   по ней вверх-вниз; низ её толстой стенки поднят над ушками на 1,2 мм. Лента при нажатии не движется. В покое тележка лежит на доске.
#   Считается, если дан корень копии репозитория (нужны модули provodka).
# Запуск: python platforma_12_kraj_hoda.py [koren=<корень копии репозитория>] [rolik=<stl ролика в осях первого узла>] [png=<картинка>]
#         (картинка — разрез у ролика, варианты А и Б рядом; рисуется, если дан koren; bez_a=1 — не пересчитывать вариант А)
import os, sys, math, numpy as np, manifold3d as m3
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import cad_shema2_param as SP2
K = SP2.KLAV; Z = np.load(os.path.join(H, "stl_platforma", SP2.PLAT_ISH), allow_pickle=True); IM = [str(s) for s in Z["imena"]]
DOP = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
if "rolik" in DOP:
    import trimesh; t = trimesh.load(DOP["rolik"], process=True); M["rolik1"] = mf(t.vertices, t.faces); print("ролик первого узла подменён:", os.path.basename(DOP["rolik"]))
TEL, VINT, USHKI = "telezhka1", "vint_telezhki1", ("lenta_flazhok_A1", "lenta_flazhok_B1")
NE = (TEL, VINT) + USHKI + ("klavisha1", "lenta1")                                                        # лента гибкая; доска ставится в позу отдельно
ST = [n for n in IM if n not in NE and not n.startswith(("provod", "zhgut"))]; BB = {n: M[n].bounding_box() for n in ST}
C = (0.0, K["Y_OS"], K["Z0"]); Y_V = 4.6
def pov(m, grad): return m.translate([-C[0], -C[1], -C[2]]).rotate([grad, 0, 0]).translate(list(C))     # +grad — передний край вверх
POZY = (("щелчок", K["TH"] - K["A0"]), ("упор кнопки", K["TH_M"] - K["A0"]))
XS = (-21.1, -20.2, -19.0, -18.0, -17.0, -16.0, -15.0, -12.0, 0.0, 12.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.2, 21.1)
op = lambda y, th: K["ZAZ_T"] + (y - K["Y_OS"]) * th                                                      # на сколько опускается точка тележки на данном y


def poza(m, th, s=1.0):
    """тележка А: доля s нажатия — опустилась на s·ZAZ_T и повёрнута вместе с доской на s·th от ровного"""
    return pov(m.translate([0, 0, -s * K["ZAZ_T"]]), -math.degrees(s * th))


def obemy(det, st=ST):
    """объёмы пересечения деталей {имя: тело} с неподвижными"""
    r = {}
    for n, m in det.items():
        b = m.bounding_box()
        for q in st:
            c = BB[q] if q in BB else M[q].bounding_box()
            if b[0] > c[3] or c[0] > b[3] or b[1] > c[4] or c[1] > b[4] or b[2] > c[5] or c[2] > b[5]: continue
            v = (m ^ M[q]).volume()
            if v > 1e-4: r[(n, q)] = v
    return r


def variant_A():
    print("\nВАРИАНТ А — тележка привинчена к концам ленты (как в блоке сейчас)")
    for pz, th in POZY:
        nado = op(Y_V, th); print("  %s: у винта тележка должна опуститься на %.2f мм, у оси ленты на %.2f мм" % (pz, nado, op(0.0, th))); ploho = []
        for xc in XS:
            g0 = {n: M[n].translate([xc, 0, 0]) for n in (TEL, VINT) + USHKI}; baza = obemy(g0)             # в покое конец ленты лежит на барабане — это не врезание
            def meshaet(s):
                r = obemy({n: poza(m, th, s) for n, m in g0.items()}); return {k: v for k, v in r.items() if v > baza.get(k, 0.0) + 0.01}
            r1 = meshaet(1.0)
            if not r1: print("     x = %+5.1f  свободно" % xc); continue
            lo, hi = 0.0, 1.0
            for _ in range(12):
                mid = (lo + hi) / 2
                if meshaet(mid): hi = mid
                else: lo = mid
            ploho.append(xc); kto = sorted(r1.items(), key=lambda t: -t[1])[:3]
            print("     x = %+5.1f  УПИРАЕТСЯ: до упора проходит %.2f мм из %.2f (не хватает %.2f) — %s" % (xc, lo * nado, nado, (1 - lo) * nado, "; ".join("%s в %s" % (a, b) for (a, b), _ in kto)))
        lv = [x for x in ploho if x < 0]; pr = [x for x in ploho if x > 0]
        print("     итог: у ролика упирается при x ≤ %s, у звёздочки при x ≥ %s" % (("%.1f" % max(lv)) if lv else "—", ("%.1f" % min(pr)) if pr else "—"))


def variant_B(koren):
    sys.dont_write_bytecode = True; prv = os.path.join(koren, "3-0", "dizajn", "provodka"); sys.path.insert(0, prv)
    import klavisha_proba as kp, blok as bl
    from build123d import export_stl
    import trimesh, tempfile
    def iz(b):
        p = os.path.join(tempfile.gettempdir(), "_kraj_hoda.stl"); export_stl(b, p, tolerance=0.004, angular_tolerance=0.05); t = trimesh.load(p, process=True); return mf(t.vertices, t.faces)
    print("\nВАРИАНТ Б — плавающая тележка (домашний blok.telezhka_f): надета на головку винта, лента при нажатии стоит на месте")
    print("  низ толстой стенки тележки над ушком ленты %.2f мм; карман под головку винта Ø%.1f; над головкой до потолка кармана %.2f мм; винт: головка до %.2f, кончик %.2f"
          % (bl.Z_FN - (bl.Z_LN + 0.4 + 0.8), 2 * bl.R_KAR, bl.Z_KAR - kp.ZAZ_T - bl.Z_VGF, bl.Z_VGF, bl.Z_VGF - bl.V_L))
    tel0, vin0 = iz(bl.telezhka_f(0.0, -kp.ZAZ_T)), iz(bl.vint_f(0.0)); pozy = (("в покое (лежит на доске)", -kp.A0),) + POZY + (("худший случай", kp.TH_K - kp.A0),); ploho = 0; upor = 0.0
    for pz, th in pozy:
        mind = []
        for xc in XS:
            t = pov(tel0.translate([xc, 0, 0]), -math.degrees(th)); nep = {n: M[n].translate([xc, 0, 0]) for n in USHKI}; nep["vint"] = vin0.translate([xc, 0, 0])
            r = obemy({"тележка": t}); r = {k: v for k, v in r.items() if v > 0.01}
            for n, m in nep.items():
                v = (t ^ m).volume()
                if n == "vint" and pz == "худший случай": upor = max(upor, v); continue                              # за ходом кнопки потолок кармана ложится на головку винта — это упор, он бережёт кнопку
                if v > 0.02: r[("тележка", n)] = v
            kl = pov(M["klavisha1"], -math.degrees(th + K["A0"])); v = (t ^ kl).volume()
            if v > 0.03: r[("тележка", "доска")] = v
            if r: ploho += 1; mind.append("x = %+.1f: %s" % (xc, "; ".join("%s в %s %.2f мм3" % (a, b, v) for (a, b), v in sorted(r.items(), key=lambda q: -q[1])[:3])))
        print("  %-26s %s" % (pz + ":", "свободно по всему ходу, от x −21,1 до +21,1" if not mind else "ВРЕЗАЕТСЯ — " + " | ".join(mind)))
    for xc in (-21.1, 0.0, 21.1):                                                                          # винт Б и ушки стоят на месте: против неподвижного
        r = obemy({"vint": vin0.translate([xc, 0, 0])}); r = {k: v for k, v in r.items() if v > 0.01 and not k[1].startswith("lenta_flazhok")}
        if r: ploho += 1; print("  винт Б, x = %+.1f: %s" % (xc, "; ".join("в %s %.2f мм3" % (b, v) for (_, b), v in r.items())))
    print("  в худшем случае (кнопка короче на 0,3 мм) потолок кармана тележки ложится на головку винта (перекрытие %.2f мм3) — это задуманный упор" % upor)
    print("  ИТОГ варианта Б: %s" % ("щелчок проходит по всему ходу, пересечений нет" if not ploho else "есть замечания: %d" % ploho))
    return tel0, vin0


def kartinka(png, telB, vinB, xc=-20.2):
    """Разрез поперёк хода у ролика (по оси винта тележки): слева тележка привинчена к концу ленты, справа плавающая."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, trimesh
    from matplotlib.patches import Polygon, FancyArrowPatch
    plt.rcParams["font.family"] = "DejaVu Sans"
    def tm(m): q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=True)
    def sech(m, x):
        s_ = tm(m).section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]); return [] if s_ is None else [np.asarray(d)[:, 1:3] for d in s_.discrete if len(d) > 2]
    def zal(ax, m, col, z=2, al=1.0, x=None):
        for p in sech(m, xc if x is None else x): ax.add_patch(Polygon(p, closed=True, fc=col, ec="k", lw=0.8, alpha=al, zorder=z))
    def strelka(ax, a, b, col, lw=3.0): ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=20, color=col, lw=lw, zorder=8))
    def tekst(ax, s_, xy, col="k", fs=12.0, k=None):
        ax.text(xy[0], xy[1], s_, color=col, fontsize=fs, ha="center", va="center", zorder=10, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.8, alpha=0.96))
        if k: ax.plot([k[0][0], k[1][0]], [k[0][1], k[1][1]], color=col, lw=1.0, zorder=9)
    fig, axs = plt.subplots(1, 2, figsize=(16.0, 7.6)); KR, ZE, SE = "#c0392b", "#1b7a35", "#555555"; sd = lambda n: M[n].translate([xc, 0, 0]); th0 = math.degrees(K["A0"])
    for ax, var, zag in ((axs[0], "А", "Сейчас: тележка привинчена к концу ленты"), (axs[1], "Б", "Предлагаю: плавающая тележка (твой домашний вариант Б)")):
        zal(ax, M["rolik1"], "#b9bdc6", 1); zal(ax, M["stolbik_rolika1"], "#d9c59a", 1, 0.8); zal(ax, M["stolbik_pered1"], "#d9c59a", 1, 0.8); zal(ax, M["klavisha1"], "#3f9a55", 3, x=xc)
        for n in USHKI: zal(ax, sd(n), "#c8763a", 4)
        if var == "А": zal(ax, sd(VINT), "#d5d7dc", 5); zal(ax, sd(TEL), "#b08a52", 3, 0.85)
        else: zal(ax, vinB.translate([xc, 0, 0]), "#d5d7dc", 5); zal(ax, pov(telB.translate([xc, 0, 0]), th0), "#b08a52", 3, 0.85)
        strelka(ax, (3.0, 25.7), (3.0, 23.2), "#1f4fbf"); tekst(ax, "палец давит", (3.0, 26.1), "#1f4fbf")
        tekst(ax, "ролик", (-6.3, 14.2), SE, 11.5, k=((-5.4, 14.6), (-1.6, 16.9))); tekst(ax, "доска-клавиша", (-6.6, 25.6), SE, 11.5, k=((-5.6, 25.1), (-2.0, 20.6)))
        ax.set_xlim(-9.5, 10.5); ax.set_ylim(12.6, 26.8); ax.set_aspect("equal"); ax.set_title(zag, fontsize=15); ax.grid(alpha=0.2)
        ax.set_xlabel("вдоль грифа, мм; разрез у ролика, тележка у края хода (x = %s)" % ("%.1f" % xc).replace(".", ","), fontsize=11); ax.set_ylabel("высота, мм", fontsize=11)
    a = axs[0]; tekst(a, "конец ленты лежит на ролике\nи вниз не идёт", (5.6, 14.9), KR, k=((4.2, 15.6), (1.6, 17.55)))
    tekst(a, "тележка привинчена к концу ленты:\nей надо вниз на %s мм, а некуда" % ("%.2f" % op(Y_V, K["TH"] - K["A0"])).replace(".", ","), (-3.4, 23.9), KR, k=((-0.6, 23.3), (3.6, 21.6)))
    a = axs[1]; tekst(a, "конец ленты и винт стоят на месте", (5.4, 14.9), SE, k=((4.4, 15.5), (2.4, 17.6)))
    tekst(a, "тележка надета на головку винта\nи ходит по ней вниз; под ней\nдо ленты 1,2 мм", (-3.4, 23.9), ZE, k=((-0.2, 23.2), (4.6, 21.9)))
    plt.tight_layout(); plt.savefig(png, dpi=110); plt.close(); print("картинка:", png)


if __name__ == "__main__":
    for n in ("rolik1", "zvezdochka1", "stolbik_rolika1", "stolbik_pered1", "shtyk_platforma_A"):
        if n in M: b = M[n].bounding_box(); print("   %-18s x %6.2f…%6.2f, y %5.2f…%5.2f, z %5.2f…%5.2f" % (n, b[0], b[3], b[1], b[4], b[2], b[5]))
    if "bez_a" not in DOP: variant_A()
    if "koren" in DOP:
        telB, vinB = variant_B(DOP["koren"])
        if "png" in DOP: kartinka(DOP["png"], telB, vinB)
