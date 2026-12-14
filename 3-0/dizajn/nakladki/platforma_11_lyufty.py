# -*- coding: utf-8 -*-
# ЛЮФТЫ ДОСКИ-КЛАВИШИ (14.12.2026). Вопрос владельца: «Доска-клавиша норм будет стоять? она не будет хлюпка, не сорвётся, не будет дёргаться,
# крутиться? По факту в идеале мы должны вставить, закрутить, и она должна только щёлкаться, а не болтаться хлюпко».
# Считает, на сколько доска может сдвинуться или повернуться из покоя, пока не упрётся в неподвижные детали (держатель со столбиками, обе
# боковины, втулка, болт, корпус кнопки; шток кнопки — пружина, считается отдельно):
#   вариант 1 — блок как он есть (platforma_10_kreplenie.py): опора — одна кромка, упоров в торцах нет;
#   вариант 2 — ПРЕДЛОЖЕНИЕ, в блок не внесено: у доски зацеп — ступенька вдоль всей задней нижней кромки, от задней грани до оси качания;
#               опора боковины — тот же один наклон, задний срез прямой от самой кромки, с подрезом; у опор на держателях срез чуть дальше.
# Вывод 14.12: в варианте 1 доску вперёд держит только буртик втулки у язычка — он ниже оси кнопки, а кнопка толкает доску именно вперёд;
# при нажатии доска едет по кромке вместо поворота. В плане она свободно поворачивается. В варианте 2 оба люфта уходят в ноль.
# В рабочей папке ничего не меняет, кроме картинки, если она задана (вид сбоку: «сейчас» и «с зацепом»).
# Запуск: python platforma_11_lyufty.py <папка nakladki> <корень копии репозитория> <папка для временных stl> [<картинка.png> [kartinka]]
#         (последнее слово — только перерисовать картинку по уже готовым stl)
import os, sys, math, numpy as np
NAKL, ROOT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; PNG = sys.argv[4] if len(sys.argv) > 4 else None; os.makedirs(OUT, exist_ok=True)
ARGV = list(sys.argv); sys.argv = [sys.argv[0], ROOT]; sys.path.insert(0, NAKL); sys.dont_write_bytecode = True
import platforma_10_kreplenie as p10
from build123d import *
import trimesh, manifold3d as m3
kp, bl, mk = p10.kp, p10.bl, p10.mk
H_ZAC, PODREZ, OTST = 0.9, 8.0, 0.15          # зацеп: высота; подрез заднего среза опоры на боковине, град; отступ заднего среза опор на держателях
C = (0.0, kp.Y_OS, kp.Z0)                     # точка на оси качания
X_OPL, X_OPP = -(kp.X_OP0 + kp.X_D) / 2, (kp.X_OP0 + kp.X_D) / 2   # середины опор на боковинах


def mf(b, name):
    """build123d → manifold (через stl)"""
    p = os.path.join(OUT, name + ".stl"); export_stl(b, p, tolerance=0.004, angular_tolerance=0.05)
    t = trimesh.load(p, process=True)
    m = m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    assert m.status() == m3.Error.NoError and abs(m.volume() - b.volume) < 0.01 * b.volume + 0.02, (name, m.status(), m.volume(), b.volume)
    return m


def pov(m, os_, grad, c):
    """поворот вокруг оси x, y или z, проходящей через точку c"""
    r = {"x": [grad, 0, 0], "y": [0, grad, 0], "z": [0, 0, grad]}[os_]
    return m.translate([-c[0], -c[1], -c[2]]).rotate(r).translate(list(c))


def hod(K, dvig, fixed, tmax, n=60, eps=2e-3):
    """Свободный ход: до какого t доска, сдвинутая на dvig(K, t), не врезается ни в одну неподвижную деталь глубже, чем в исходном положении."""
    base = {nm: (K ^ f).volume() for nm, f in fixed}
    def bad(t):
        k = dvig(K, t)
        for nm, f in fixed:
            if (k ^ f).volume() > base[nm] + eps: return nm
        return None
    lo, hi, who = 0.0, None, None
    for i in range(1, n + 1):
        t = tmax * i / n; w = bad(t)
        if w: hi, who = t, w; break
        lo = t
    if hi is None: return tmax, None
    for _ in range(16):
        mid = (lo + hi) / 2; w = bad(mid)
        if w: hi, who = mid, w
        else: lo = mid
    return lo, who


def lyufty(imya, K, fixed, sht):
    """K — доска в покое; fixed — [(имя, manifold)]; sht — шток кнопки (пружина, в жёсткие упоры не входит)"""
    print("\n=== %s ===" % imya); R = {}
    D = (("вперёд, к деке", lambda k, t: k.translate([0, t, 0]), 2.0, "мм", 1.0),
         ("назад (без штока кнопки)", lambda k, t: k.translate([0, -t, 0]), 2.5, "мм", 1.0),
         ("вбок влево", lambda k, t: k.translate([-t, 0, 0]), 1.5, "мм", 1.0),
         ("вбок вправо", lambda k, t: k.translate([t, 0, 0]), 1.5, "мм", 1.0),
         ("вверх вся", lambda k, t: k.translate([0, 0, t]), 2.0, "мм", 1.0),
         ("правый конец вверх (левый лежит)", lambda k, t: pov(k, "y", -t, (X_OPL, 0, kp.Z0)), 4.0, "мм на правом конце", math.radians(1) * (kp.X_D - X_OPL)),
         ("левый конец вверх (правый лежит)", lambda k, t: pov(k, "y", t, (X_OPP, 0, kp.Z0)), 4.0, "мм на левом конце", math.radians(1) * (kp.X_D + X_OPP)),
         ("в плане: правый конец вперёд", lambda k, t: pov(k, "z", t, C), 6.0, "мм на концах", math.radians(1) * kp.X_D),
         ("в плане: левый конец вперёд", lambda k, t: pov(k, "z", -t, C), 6.0, "мм на концах", math.radians(1) * kp.X_D),
         ("передний край вверх от покоя", lambda k, t: pov(k, "x", t, C), 8.0, "мм на переднем крае", math.radians(1) * (kp.Y_P - kp.Y_OS)))
    for nm, dv, tmax, ed, k_mm in D:
        t, who = hod(K, dv, fixed, tmax); R[nm] = (t * k_mm, who)
        print("   %-36s %5.2f %s%s — %s" % (nm, t * k_mm, ed, "" if ed == "мм" else " (%.2f°)" % t, ("упор: " + who) if who else "упора нет в пределах расчёта"))
    t, who = hod(K, lambda k, t: k.translate([0, -t, 0]), [("шток кнопки", sht)], 1.0); print("   %-36s %5.2f мм — дальше шток кнопки (пружина)" % ("назад до штока кнопки", t))
    return R


def gde(K, dvig, t, f):
    """где именно упёрлось: габарит пересечения при ходе чуть дальше упора"""
    bb = (dvig(K, t) ^ f).bounding_box(); return bb                                                     # (x0, y0, z0, x1, y1, z1)


def klavisha2():
    """Вариант 2: доска с зацепом — ступенька вдоль всей задней нижней кромки, от задней грани до оси качания."""
    return p10.klavisha() + kp.kub(-kp.X_D, kp.X_D, kp.Y_Z, kp.Y_OS, kp.Z0 - H_ZAC, kp.Z0 + 0.01)


def srez(x0, x1, zn):
    """что срезать у опоры на боковине: всё позади прямого заднего среза, идущего от кромки (ось качания) вниз с подрезом PODREZ"""
    k = math.tan(math.radians(PODREZ))
    return kp.prizma([(kp.Y_GR - 0.5, zn), (kp.Y_OS + (kp.Z0 - zn) * k, zn), (kp.Y_OS, kp.Z0), (kp.Y_OS, kp.Z0 + 0.5), (kp.Y_GR - 0.5, kp.Z0 + 0.5)], min(x0, x1) - 0.05, max(x0, x1) + 0.05)


def bokovina2(s):
    """Вариант 2: боковина как в p10.bokovina, но задний срез опоры прямой, от самой кромки: за него заходит зацеп доски."""
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, bl.Y_A + 0.3, bl.Y_B - 0.3, kp.Z_POL, bl.Z_BK)
    for _, ya, r in bl.UZLY:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D
        plus = kp.kub(x0, x1, kp.Y_GR, kp.Y_P, bl.Z_BK, bl.Z_BD) + p10.naklon(x0, x1, bl.Z_BD, kp.Y_P) + kp.kub(x0, x1, kp.Y_P - 0.01, bl.OK_Y1 + p10.Y_MOST, bl.OK_Z1, p10.Z_MOST)
        plus = plus - srez(x0, x1, bl.Z_BK - 0.2)
        minus = kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), bl.OK_Y0, bl.OK_Y1, bl.OK_Z0, bl.OK_Z1)
        b = b + bl.na_mesto(plus, ya, r) - bl.na_mesto(minus, ya, r)
    return b


def podrezka(x0, x1): return kp.kub(x0 - 0.05, x1 + 0.05, kp.Y_GR - 0.5, kp.Y_OS + OTST, kp.Z_ST + 0.001, kp.Z0 + 0.5)     # опоры на держателях: задний срез на OTST дальше кромки — мимо зацепа


def derzhatel_kraj2():
    x0 = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35
    return p10.derzhatel_kraj() - podrezka(x0, x0 + 2.5)


def derzhatel_para2(): return p10.derzhatel_para() - podrezka(2.0, 8.0) - kp.B_(podrezka(2.0, 8.0))


def proverka2(kl0, dk, dp, bL, bP, vt, bt, kn, a_vverh):
    """вариант 2: пересечения доски во всех положениях и тележки у краёв хода"""
    print("\n--- вариант 2: пересечения ---"); plohoe = 0
    pozy = (("передний край поднят до упора", -kp.A0 - a_vverh), ("в покое", -kp.A0), ("доска ровно", 0.0), ("щелчок", kp.TH - kp.A0), ("упор кнопки", kp.TH_M - kp.A0), ("худший случай", kp.TH_K - kp.A0))
    for imya, d in (("держатель крайнего узла", dk), ("держатель пары", dp)):
        for pz, th in pozy:
            kl = kp.nazhat(kl0, th)
            for im2, b in ((imya, d), ("боковина левая", bL), ("боковина правая", bP), ("втулка", vt), ("болт", bt), ("корпус кнопки", kn)):
                v = kp.per(kl, b); ok = v < 5e-3; plohoe += not ok
                if not ok: print("   доска (%s) — %-26s пересечение %.3f мм3   <-- ПЛОХО" % (pz, im2, v))
    for xc in (-21.1, 21.1):
        tv = bl.telezhka_n(xc)
        for pz, t, kl in (("висит, доска в покое", tv, kp.nazhat(kl0, -kp.A0)), ("висит, край доски поднят до упора", tv, kp.nazhat(kl0, -kp.A0 - a_vverh)),
                          ("нажата, худший случай", kp.nazhat(Pos(0, 0, -kp.ZAZ_T) * tv, kp.TH_K - kp.A0), kp.nazhat(kl0, kp.TH_K - kp.A0))):
            for im2, b in (("боковина левая", bL), ("боковина правая", bP), ("держатель крайнего узла", dk), ("держатель пары", dp)):
                v = kp.per(t, b); r = t.distance_to(b); ok = v < 5e-3; plohoe += not ok
                if not ok or r < 0.25: print("   тележка x = %+.1f (%s) — %-24s пересечение %.3f мм3, зазор %.2f мм%s" % (xc, pz, im2, v, r, "" if ok else "   <-- ПЛОХО"))
            if "в покое" in pz:
                v = kp.per(t, kl); r = t.distance_to(kl); ok = v < 5e-3; plohoe += not ok
                print("   тележка x = %+.1f (%s) — доска с зацепом: пересечение %.3f мм3, зазор %.2f мм%s" % (xc, pz, v, r, "" if ok else "   <-- ПЛОХО"))
            elif "поднят" in pz:
                print("   тележка x = %+.1f, висящая на ленте, сама не даёт переднему краю доски подняться: до неё %.2f мм (так и в варианте 1)" % (xc, bl.telezhka_n(xc).distance_to(kp.nazhat(kl0, -kp.A0))))
    print("   ИТОГ варианта 2: плохих мест %d" % plohoe); return plohoe


def sechenie(put, x):
    """сечение stl плоскостью x = const → список замкнутых ломаных (y, z)"""
    m = trimesh.load(put, process=True); s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    return [] if s is None else [np.asarray(d)[:, 1:3] for d in s.discrete if len(d) > 2]


def kartinka(png, th_sryv):
    """Вид сбоку, два варианта: торец доски на опоре боковины (сечение по боковине) и за ним палка доски с кнопкой (сечение по кнопке)."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, FancyArrowPatch, Rectangle
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axs = plt.subplots(1, 2, figsize=(16.0, 8.2)); S = lambda n: os.path.join(OUT, n + ".stl"); ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",")
    def zal(ax, put, x, col, z=2, al=1.0, ec="k", lw=0.8, okno=None):
        for p in sechenie(put, x):
            pa = Polygon(p, closed=True, fc=col, ec=ec, lw=lw, alpha=al, zorder=z); ax.add_patch(pa)
            if okno: pa.set_clip_path(Rectangle((okno[0], okno[2]), okno[1] - okno[0], okno[3] - okno[2], transform=ax.transData))
    def kontur(ax, put, x, th, c0, col):
        co, si = math.cos(th), math.sin(th)                                                              # поворот передним краем вниз вокруг c0
        for p in sechenie(put, x):
            q = p - np.asarray(c0); q = np.c_[q[:, 0] * co + q[:, 1] * si, -q[:, 0] * si + q[:, 1] * co] + np.asarray(c0)
            ax.plot(np.r_[q[:, 0], q[:1, 0]], np.r_[q[:, 1], q[:1, 1]], "--", color=col, lw=1.8, zorder=7)
    def strelka(ax, a, b, col, lw=3.0): ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=22, color=col, lw=lw, zorder=8))
    def tekst(ax, s_, xy, col="k", fs=12.5, k=None):
        ax.text(xy[0], xy[1], s_, color=col, fontsize=fs, ha="center", va="center", zorder=10, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=0.8, alpha=0.96))
        if k: ax.plot([k[0][0], k[1][0]], [k[0][1], k[1][1]], color=col, lw=1.0, zorder=9)
    xs, xb = kp.XK, (kp.X_OP0 + kp.X_D) / 2; ysh, zkn = kp.Y_SH, kp.Z_KN; KR, ZE, SE = "#c0392b", "#1b7a35", "#555555"
    for ax, var, zag in ((axs[0], "1", "Сейчас: доска лежит на кромке, вперёд её ничто не держит"), (axs[1], "2", "Предлагаю: у доски снизу зацеп за кромку опоры")):
        zal(ax, S("dk" + var), xs, "#e6d2a8", z=1, al=0.9, ec="#8a6d3b", okno=(-12.5, -5.2, 10.3, 17.3)); zal(ax, S("kn"), xs, "#aab2bd", z=2); zal(ax, S("sht"), xs, "#e8a838", z=3)
        zal(ax, S("K" + var), xs, "#9fd3a8", z=3, al=0.9, ec="#4d8a5a")                                    # палка доски (за торцом)
        zal(ax, S("bP" + var), xb, "#8d93a6", z=4, okno=(-6.5, 5.5, 16.9, 20)); zal(ax, S("K" + var), xb, "#3f9a55", z=5)
        ax.plot([kp.Y_OS], [kp.Z0], "o", color="k", ms=6, zorder=9)
        strelka(ax, (0.3, 24.3), (0.3, 21.75), "#1f4fbf"); tekst(ax, "палец давит", (0.3, 24.7), "#1f4fbf")
        strelka(ax, (ysh - 2.3, zkn), (ysh + 0.05, zkn), KR)
        tekst(ax, "кнопка в ответ толкает\nдоску вперёд", (-9.3, 17.6), KR, k=((-8.6, 16.9), (ysh - 1.3, zkn + 0.2)))
        tekst(ax, "кнопка", (-8.0, 12.2), SE, 11.5); tekst(ax, "палка\nдоски", (-3.9, 11.5), SE, 11.0); tekst(ax, "опора\n(боковина)", (2.0, 17.55), SE, 11.0)
        ax.set_xlim(-12.5, 5.5); ax.set_ylim(10.3, 25.5); ax.set_aspect("equal"); ax.set_title(zag, fontsize=15); ax.grid(alpha=0.2)
        ax.set_xlabel("вдоль грифа, мм (порожек слева, дека справа)", fontsize=11); ax.set_ylabel("высота, мм", fontsize=11)
    a = axs[0]; kontur(a, S("K1"), xb, th_sryv, (ysh, zkn), KR); strelka(a, (-3.6, 22.0), (-1.2, 22.0), KR, 2.2)
    tekst(a, "доска едет вперёд по кромке, а не давит\nна кнопку: щелчок вялый или его нет", (0.3, 14.5), KR)
    tekst(a, "за кромкой всего %s мм доски:\nчуть съехала — соскочила" % ru(kp.Y_OS - kp.Y_Z), (-8.6, 21.9), KR, k=((-6.6, 21.2), (kp.Y_OS - 0.2, kp.Z0 + 0.05)))
    a = axs[1]; kontur(a, S("K2"), xb, kp.TH, (kp.Y_OS, kp.Z0), ZE)
    tekst(a, "зацеп упёрся в опору: доска не едет,\nтолько качается — щелчок", (0.2, 14.5), ZE)
    tekst(a, "зацеп %s × %s мм\nвдоль всей кромки доски" % (ru(kp.Y_OS - kp.Y_Z), ru(H_ZAC)), (-8.6, 21.9), ZE, k=((-6.9, 21.2), (kp.Y_OS - 0.2, kp.Z0 - 0.5)))
    plt.tight_layout(); plt.savefig(png, dpi=110); plt.close(); print("картинка:", png)


if __name__ == "__main__":
    _t = m3.Manifold.cube([1, 1, 1]).translate([10, 10, 0]); _b = lambda m: m.bounding_box()                # знаки поворотов: +x — передний край вверх, −y — правый конец вверх, +z — правый конец вперёд
    assert _b(pov(_t, "x", 5, (0, 0, 0)))[5] > 1.5 and _b(pov(_t, "y", -5, (0, 0, 0)))[5] > 1.5 and _b(pov(_t, "z", 5, (0, 0, 0)))[4] > 11.5, "знаки поворотов"
    if len(ARGV) > 5: kartinka(PNG, (kp.Y_OS - kp.Y_Z) / kp.H_PL); sys.exit(0)
    vt, bt = mk.vtulka(), mk.bolt(); kn, sht = kp.knopka()
    V = {"1": (p10.klavisha(), p10.derzhatel_kraj(), p10.derzhatel_para(), p10.bokovina(-1), p10.bokovina(1)), "2": (klavisha2(), derzhatel_kraj2(), derzhatel_para2(), bokovina2(-1), bokovina2(1))}
    Mvt, Mbt, Mkn, Msht = mf(vt, "vt"), mf(bt, "bt"), mf(kn, "kn"), mf(sht, "sht")
    print("числа: ось качания y %.2f, z %.2f; ось кнопки z %.2f (плечо %.1f); палец давит через ступеньку тележки y %.1f…%.1f, плечо %.2f; чтобы доска качалась, а не ехала, опора должна дать вперёд-назад %.2f от силы пальца"
          % (kp.Y_OS, kp.Z0, kp.Z_KN, kp.H_PL, kp.ST_Y0, kp.ST_Y1, (kp.ST_Y0 + kp.ST_Y1) / 2 - kp.Y_OS, ((kp.ST_Y0 + kp.ST_Y1) / 2 - kp.Y_OS) / kp.H_PL))
    print("за кромкой опоры лежит %.2f мм доски; губы столбиков на высоте %.1f…%.1f, буртик втулки на %.1f — ниже оси кнопки %.2f" % (kp.Y_OS - kp.Y_Z, mk.NAP_Z1, mk.NAP_ZT, mk.Z3, kp.Z_KN))
    RES = {}
    for var in ("1", "2"):
        kl0, dk, dp, bL, bP = V[var]; K = mf(kp.nazhat(kl0, -kp.A0), "K" + var); Mdk, MbL, MbP = mf(dk, "dk" + var), mf(bL, "bL" + var), mf(bP, "bP" + var)
        fixed = [("держатель (опора, столбики)", Mdk), ("боковина левая", MbL), ("боковина правая", MbP), ("втулка", Mvt), ("болт", Mbt), ("корпус кнопки", Mkn)]
        RES[var] = lyufty("ВАРИАНТ %s, крайний узел: %s" % (var, "как сейчас в блоке" if var == "1" else "доска с зацепом %.1f × %.1f мм" % (kp.Y_OS - kp.Y_Z, H_ZAC)), K, fixed, Msht)
        if var == "1":
            t, who = RES[var]["вперёд, к деке"]; bb = gde(K, lambda k, t: k.translate([0, t, 0]), t + 0.05, dict(fixed)[who])
            print("   где упёрлось при ходе вперёд (%s): x %.1f…%.1f, z %.1f…%.1f; ось кнопки на z %.2f — упор ниже неё" % (who, bb[0], bb[3], bb[2], bb[5], kp.Z_KN))
            t2, _ = hod(K, lambda k, t: k.translate([0, t, 0]), [("столбики", Mdk)], 2.0, eps=0.02); print("   до губ столбиков вперёд %.2f мм (язычок посередине паза)" % t2)
    a_vv = math.radians(RES["2"]["передний край вверх от покоя"][0] / (math.radians(1) * (kp.Y_P - kp.Y_OS)))
    plohoe = proverka2(*V["2"], vt, bt, kn, a_vv)
    for nm in ("правый конец вверх (левый лежит)", "левый конец вверх (правый лежит)"):                    # подъём ограничивает втулка (вариант 1): в варианте 2 раньше срабатывает касание наклонённого зацепа о кромку, оно не упор
        L = RES["1"][nm][0] * (X_OPP - X_OPL) / ((kp.X_D - X_OPL) if nm.startswith("правый") else (kp.X_D + X_OPP))
        print("   зацеп %.1f мм: «%s» — у дальней опоры доска поднимается на %.2f мм (держит втулка), в зацеплении остаётся %.2f мм" % (H_ZAC, nm, L, H_ZAC - L))
    if PNG: kartinka(PNG, (kp.Y_OS - kp.Y_Z) / kp.H_PL)
