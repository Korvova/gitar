# -*- coding: utf-8 -*-
# ПРОВЕРКА БЛОКА НА ДВЕ ТЕЛЕЖКИ (blok2_1_detali.py): врезания деталей, ход досок и тележек, зазоры, люфты доски в дырках щёчек, путь сборки, печать.
# Вход: stl_blok2/blok2.npz, stl_blok2/param.json (ось качания и углы). Выход: текст.   Запуск: python blok2_3_proverka.py
import os, sys, json, math, numpy as np, manifold3d as m3, trimesh
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]; NZ = {n: str(z) for n, z in zip(IM, Z["nazv"])}
P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
def gab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
G = {n: gab(M[n]) for n in IM}; EPS = 0.004
UZ = {"1": (0.0, -1), "2": (14.0, 1)}
def os_uzla(u): ya, r = UZ[u]; return (0.0, ya + (P["Y_OS"] if r < 0 else -P["Y_OS"]), P["Z_OS"])            # ось качания доски узла в осях блока
def nazhat(m, u, th):
    """повернуть вокруг оси качания доски узла u на th рад: плюс — передним краем вниз"""
    c = os_uzla(u); zn = -1.0 if UZ[u][1] < 0 else 1.0; return m.translate([-c[0], -c[1], -c[2]]).rotate([zn * math.degrees(th), 0, 0]).translate(list(c))
def per(a, b): return (a ^ b).volume()
plohoe = 0

print("=== 1. ВРЕЗАНИЯ В СОБРАННОМ БЛОКЕ (покой): пары с пересечением больше 0,02 мм3")
ZADUMANO = (("vint", ""), ("", "vint"), ("doska", "shtok"), ("stolbik", "osnovanie"), ("lenta", "zvezdochka"), ("lenta", "venec"), ("lenta", "rolik"), ("lenta", "ushko"), ("ushko", "ushko"), ("shtyk", "zvezdochka"), ("val_B", "venec"),
            ("knopka", "osnovanie"), ("motor", ""), ("perehodnik", ""), ("salazki", "osnovanie"), ("lenta", "shtyk"), ("lenta", "val_B"), ("lenta", "vtulka"))
for i, a in enumerate(IM):
    for b in IM[i + 1:]:
        if np.any(G[a][0] > G[b][1]) or np.any(G[b][0] > G[a][1]): continue
        v = per(M[a], M[b])
        if v < 0.02: continue
        zad = any((a.startswith(x) and (y == "" or b.startswith(y))) or (b.startswith(x) and (y == "" or a.startswith(y))) for x, y in ZADUMANO if x) or any(x == "" and (a.startswith(y) or b.startswith(y)) for x, y in ZADUMANO)
        if not zad: plohoe += 1
        print("   %-18s × %-18s %8.3f мм3%s" % (a, b, v, "   (так задумано: резьба, посадка, натяг)" if zad else "   <-- ПЛОХО"))

print("\n=== 1а. ШИРИНА ПОД РУКОЙ: что выступает за x ±26,0 (всё, кроме моторов у порожка)")
for n in IM:
    m = M[n] ^ m3.Manifold.cube([200.0, 60.0, 60.0]).translate([-100.0, -8.9, -10.0])
    if m.volume() < 1e-6: continue
    lo, hi = gab(m); w = max(-lo[0], hi[0])
    if w > 26.0 + 1e-3: plohoe += 1; print("   %-18s выступает на %.2f мм   <-- ПЛОХО" % (n, w - 26.0))
    elif n.startswith(("doska", "vinty_bok")): print("   %-18s до грани грифа %.2f мм" % (n, 26.0 - w))
print("   остальное — в пределах 52 мм")

print("\n=== 2. ХОД: доска с тележкой в покое, на щелчке, на упоре кнопки и в худшем случае; тележка у обоих краёв хода и посередине")
print("   ось качания y %.2f, z %.2f; плечо до кнопки %.2f, до середины верха тележки %.2f; покой %.2f° от ровного, до щелчка %.2f°, до упора кнопки %.2f°, худший случай %.2f°"
      % (P["Y_OS"], P["Z_OS"], P["PLECHO"], (P["TY0"] + P["TY1"]) / 2 - P["Y_OS"], -math.degrees(P["A0"]), math.degrees(P["TH"]), math.degrees(P["TH_M"]), math.degrees(P["TH_K"])))
POZY = (("покой", 0.0), ("приподнята на 1,2°", -math.radians(1.2)), ("щелчок", P["TH"]), ("упор кнопки", P["TH_M"]), ("худший случай", P["TH_K"]))
for u in UZ:
    nepodv = [n for n in IM if n not in ("doska" + u, "telezhka" + u, "shtok" + u)]
    for pz, th in POZY:
        d = nazhat(M["doska" + u], u, th); r = []
        for n in nepodv:
            if n.startswith(("planka", "vint_tel", "ushko", "lenta")) and n.endswith(u): continue
            v = per(d, M[n])
            if v > EPS: r.append("%s %.3f" % (n, v))
        ok = not r or (pz != "покой" and all(x.startswith(("knopka",)) for x in r)); plohoe += not ok
        print("   доска %s, %-18s: %s" % (u, pz, ("задевает " + ", ".join(r) + ("" if ok else "   <-- ПЛОХО")) if r else "ничего не задевает"))
        for xt in (-21.1, 0.0, 21.1):
            t = nazhat(M["telezhka" + u].translate([xt, 0, 0]), u, th); r = []
            for n in nepodv:
                if n.endswith(u) and n.startswith(("planka", "vint_tel", "ushko", "lenta")):
                    v = per(t, M[n].translate([xt, 0, 0]) if not n.startswith("lenta") else M[n])
                else: v = per(t, M[n])
                if v > EPS: r.append("%s %.3f" % (n, v))
            upor = pz == "худший случай" and all(x.startswith(("planka", "vint_tel", "bokovina", "stolbik_per", "lenta")) for x in r)            # на худшем случае тележка по замыслу ложится на планку и на пластину боковины
            ok = not r or upor; plohoe += not ok
            if r: print("      тележка %s на x %+5.1f, %-18s: %s%s" % (u, xt, pz, ", ".join(r), "   (упор по замыслу)" if upor else "   <-- ПЛОХО"))
    print("   (тележка %s: где строк нет — ничего не задевает)" % u)
    for pz, th in POZY[::4] + POZY[2:3]:                                                                  # самые узкие места: меньше 0,4 мм
        d = nazhat(M["doska" + u], u, th); r = sorted((round(d.min_gap(M[n], 1.0), 2), n) for n in nepodv if not (n.startswith(("planka", "vint_tel", "ushko", "knopka")) and n.endswith(u)))
        print("   зазоры доски %s (%s): %s" % (u, pz, ", ".join("%s %.2f" % (n, g) for g, n in r if g < 0.4) or "везде больше 0,4 мм"))
        for xt in (-21.1, 21.1):
            t = nazhat(M["telezhka" + u].translate([xt, 0, 0]), u, th); r = sorted((round(t.min_gap(M[n].translate([xt, 0, 0]) if n.endswith(u) and n.startswith(("planka", "vint_tel", "ushko")) else M[n], 1.0), 2), n) for n in nepodv)
            print("      тележка %s на x %+5.1f (%s): %s" % (u, xt, pz, ", ".join("%s %.2f" % (n, g) for g, n in r if g < 0.4) or "везде больше 0,4 мм"))

print("\n=== 3. ЛЮФТЫ ДОСКИ В ДЫРКАХ ЩЁЧЕК (тележка, планка и винт сняты): сколько доска идёт до упора")
def hod(dv, fixed, d, tmax=3.0):
    t = 0.0; d = np.asarray(d, float)
    while t < tmax:
        if any(per(dv.translate(list(d * (t + 0.01))), f) > per(dv, f) + EPS for f in fixed): return t
        t += 0.01
    return tmax
for u in UZ:
    fixed = [M[n] for n in IM if n.startswith(("bokovina", "osnovanie", "stolbik", "val_B", "shtyk", "rolik", "zvezd", "venec", "vtulka"))]; zn = 1 if UZ[u][1] < 0 else -1
    d = M["doska" + u]; print("   доска %s: вверх %.2f мм; вниз %.2f; назад %.2f; вперёд %.2f; вбок %.2f и %.2f" % ((u,) + tuple(hod(d, fixed, v) for v in ((0, 0, 1), (0, 0, -1), (0, -zn, 0), (0, zn, 0), (1, 0, 0), (-1, 0, 0)))))
    print("   доска %s без боковин лежит на опорах основания на %.2f мм ниже рабочего места; фаски кончика и дырки ловят до 0,5 мм" % (u, hod(d, [M["osnovanie"]], (0, 0, -1))))

print("\n=== 4. ПУТЬ СБОРКИ: деталь вынимается по прямой, кто мешает (сборка — то же движение назад)")
def put(dvig, d, L, krome=(), nazv=""):
    d = np.asarray(d, float); Pm = m3.Manifold.compose([M[n] for n in dvig]) if len(dvig) > 1 else M[dvig[0]]; res = {}; baza = {q: per(Pm, M[q]) for q in IM if q not in dvig and q not in krome}
    for s in np.concatenate([np.arange(0.05, min(L, 2.0) + 0.001, 0.05), np.arange(2.25, L + 0.01, 0.25)]):
        T = Pm.translate(list(d * s))
        for q in baza:
            if q in res: continue
            if per(T, M[q]) > baza[q] + EPS: res[q] = float(s)
    return res
def otchet(tekst, r, zhdem=()):
    global plohoe
    ne = {q: s for q, s in r.items() if not q.startswith(zhdem)} if zhdem else r; plohoe += bool(ne)
    print("   %-78s %s" % (tekst + ":", ("свободно" if not r else "держат (так и надо): " + ", ".join("%s через %.2f" % (q, s) for q, s in sorted(r.items(), key=lambda t: t[1])[:4])) if not ne else "МЕШАЮТ: " + ", ".join("%s через %.2f мм" % (q, s) for q, s in sorted(ne.items(), key=lambda t: t[1])[:5]) + "   <-- ПЛОХО"))
GIB = tuple(n for n in IM if n.startswith("lenta"))
POZZHE = tuple(n for n in IM if n.startswith(("bokovina", "vinty_bok", "doska", "telezhka", "planka", "vint_tel", "ushko")))            # ставится после моторов и звёздочек
BOK = ("bokovina_L", "bokovina_P", "vinty_bok_L", "vinty_bok_P")
for bk, sx in (("L", -1), ("P", 1)):
    otchet("боковина %s вбок наружу; ДОСКИ, тележки, ленты стоят (винты боковины сняты)" % bk, put(["bokovina_" + bk], (sx, 0, 0), 8.0, krome=("vinty_bok_" + bk,) + GIB))
for u in UZ:
    for xt in (0.0, 21.1, -21.1):
        sob = {n: M[n] for n in ("telezhka" + u, "planka" + u)}
        for n in sob: M[n] = sob[n].translate([xt, 0, 0])
        otchet("доска %s с тележкой (x %+.1f) и планкой вверх; боковины и винт тележки сняты" % (u, xt), put(["doska" + u, "telezhka" + u, "planka" + u], (0, 0, 1), 10.0, krome=("vint_tel" + u,) + BOK + GIB + (() if xt == 0.0 else ("ushko_A" + u, "ushko_B" + u))))
        for n in sob: M[n] = sob[n]
    otchet("доска %s вверх, когда боковины стоят" % u, put(["doska" + u, "telezhka" + u], (0, 0, 1), 3.0, krome=("planka" + u, "vint_tel" + u) + GIB), zhdem=("bokovina",))
    sx, bk, gde = (1, "P", "правую") if UZ[u][1] < 0 else (-1, "L", "левую"); tri = ["doska" + u, "telezhka" + u, "planka" + u]; kr = ("vint_tel" + u, "bokovina_" + bk, "vinty_bok_" + bk) + GIB           # замена одной доски: снимается только одна боковина
    otchet("доска %s: снять только %s боковину, сдвинуть доску на 1,6 мм вбок" % (u, gde), put(["doska" + u], (sx, 0, 0), 1.6, krome=kr + ("telezhka" + u, "planka" + u)))
    sob = {n: M[n] for n in tri}; M["doska" + u] = sob["doska" + u].translate([sx * 1.6, 0, 0]); otchet("   … и вынуть вверх вместе с тележкой", put(tri, (0, 0, 1), 10.0, krome=kr))
    for n in sob: M[n] = sob[n]
    otchet("тележка %s с доски вверх (рядом только доска)" % u, put(["telezhka" + u], (0, 0, 1), 3.0, krome=tuple(n for n in IM if n != "doska" + u)), zhdem=("doska",))
    otchet("тележка %s с доски вбок, с торца, мимо кончика балки (рядом только доска)" % u, put(["telezhka" + u], (1, 0, 0), 30.0, krome=tuple(n for n in IM if n != "doska" + u)))
    otchet("винт тележки %s вверх" % u, put(["vint_tel" + u], (0, 0, 1), 12.0, krome=("ushko_A" + u, "ushko_B" + u, "planka" + u)))
otchet("мотор Б с платформой и валом назад, к порожку (венец 2, втулка и винт сняты; досок и боковин ещё нет)", put(["val_B", "platforma_B", "vint_vala", "motor_B", "perehodnik_B", "vint_motora_B", "salazki_B"], (0, -1, 0), 30.0, krome=("venec2", "vint_venca2", "vtulka_B", "vinty_salazok_A", "vinty_salazok_B") + GIB + POZZHE))
otchet("мотор А со штыком назад (венец 1 и винт сняты; досок и боковин ещё нет)", put(["shtyk_platforma_A", "motor_A", "perehodnik_A", "vint_motora_A", "salazki_A"], (0, -1, 0), 12.0, krome=("zvezdochka1", "vint_zvezdochki1", "vinty_salazok_A", "vinty_salazok_B") + GIB + POZZHE))
otchet("венец 2 со втулкой с вала вперёд (винт снят; досок и боковин ещё нет)", put(["venec2", "vtulka_B"], (0, 1, 0), 8.0, krome=("vint_venca2",) + GIB + POZZHE))
otchet("вал из платформы Б вперёд (на столе, винт вала снят)", put(["val_B"], (0, 1, 0), 6.0, krome=tuple(n for n in IM if n != "platforma_B")))
otchet("венец 1 со штыка вперёд (винт снят; досок и боковин ещё нет)", put(["zvezdochka1"], (0, 1, 0), 5.0, krome=("vint_zvezdochki1",) + GIB + POZZHE))
for u in UZ:
    otchet("задний столбик %s вместе с роликом вверх, мимо переднего (вал Б, ленты, боковины, доски сняты)" % u, put(["stolbik_zad" + u, "rolik" + u], (0, 0, 1), 12.0, krome=tuple(q for q in IM if q.startswith(("val_B", "vtulka", "bokovina", "vint", "doska", "telezhka", "planka", "ushko", "venec", "zvezd", "shtyk"))) + GIB))
def otvertka(n, d, L=60.0, D=3.2, krome=()):
    d = np.asarray(d, float); lo, hi = G[n]; c = (lo + hi) / 2; k = int(np.argmax(np.abs(d))); t0 = (hi[k] if d[k] > 0 else lo[k]) + 0.3 * d[k]; cyl = m3.Manifold.cylinder(L, D / 2, D / 2, 32)
    if k == 1: cyl = cyl.rotate([-90.0 if d[1] > 0 else 90.0, 0, 0])
    if k == 0: cyl = cyl.rotate([0, 90.0 if d[0] > 0 else -90.0, 0])
    if k == 2 and d[2] < 0: cyl = cyl.rotate([180.0, 0, 0])
    pp = c.copy(); pp[k] = t0; cyl = cyl.translate(list(pp)); res = {}
    for q in IM:
        if q == n or q in krome: continue
        x = cyl ^ M[q]
        if x.volume() > EPS: ql, qh = gab(x); res[q] = float((ql[k] - t0) if d[k] > 0 else (t0 - qh[k]))
    return res
print("   подход отвёртки Ø3,2 (60 мм) к винтам:")
for n, d, kr, tx in (("vint_tel1", (0, 0, 1), (), "винт тележки 1 — сверху"), ("vint_tel2", (0, 0, 1), (), "винт тележки 2 — сверху"), ("vint_zvezdochki1", (0, 1, 0), GIB, "винт венца 1 — вдоль вала, со стороны деки"),
                     ("vint_venca2", (0, 1, 0), GIB, "винт венца 2 — вдоль вала, со стороны деки")):
    r = otvertka(n, d, krome=kr); plohoe += bool(r); print("      %-46s %s" % (tx + ":", "свободно" if not r else "МЕШАЮТ: " + ", ".join("%s в %.1f мм" % (q, s) for q, s in sorted(r.items(), key=lambda t: t[1])[:4]) + "   <-- ПЛОХО"))
for bk, sx in (("L", -1), ("P", 1)):
    for b in M["vinty_bok_" + bk].decompose():
        lo, hi = gab(b); c = (lo + hi) / 2; cyl = m3.Manifold.cylinder(60.0, 1.6, 1.6, 32).rotate([0, 90.0 * sx, 0]).translate([hi[0] + 0.3 if sx > 0 else lo[0] - 0.3, c[1], c[2]]); r = [q for q in IM if (cyl ^ M[q]).volume() > EPS]
        plohoe += bool(r); print("      винт боковины %s (y %.1f, z %.1f) — сбоку: %s" % (bk, c[1], c[2], "свободно" if not r else "МЕШАЮТ " + ", ".join(r) + "   <-- ПЛОХО"))

print("\n=== 5. ПЕЧАТЬ БЕЗ ПОДДЕРЖЕК: в задуманном положении грани круче 46° к вертикали, не на столе; участки уже 1,5 мм перекрываются мостиком")
import networkx as nx
a0 = P["A0"]; PECH = (("osnovanie", (0, 0, -1), "полом на стол"), ("doska1", (0, -math.sin(a0), math.cos(a0)), "лицом вниз"), ("telezhka1", (0, -math.cos(a0), -math.sin(a0)), "на задней грани"), ("planka1", (0, 0, -1), "плашмя"),
            ("bokovina_L", (1, 0, 0), "внутрен. стороной"), ("bokovina_P", (-1, 0, 0), "внутрен. стороной"), ("platforma_B", (0, -1, 0), "диском на стол"), ("val_B", (0, 0, -1), "лёжа, лыской вниз"), ("vtulka_B", (0, 1, 0), "стенкой на стол"), ("venec2", (0, -1, 0), "зубьями на стол"), ("shtyk_platforma_A", (0, -1, 0), "диском на стол"),
            ("stolbik_zad1", (0, -1, 0), "трубкой вверх"), ("stolbik_zad2", (0, 1, 0), "трубкой вверх"))
for imya, vniz, kak in PECH:
    me = M[imya].to_mesh(); t = trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3].astype(float), np.asarray(me.tri_verts), process=False); d = np.array(vniz, float); d /= np.linalg.norm(d); h = t.vertices @ d; stol = h.max(); k = t.face_normals @ d
    na = (np.abs((t.triangles_center @ d) - stol) < 0.03) & (k > 0.995); nav = (k > 0.72) & ~na; idx = np.where(nav)[0]; g = nx.Graph(); g.add_nodes_from(idx.tolist()); g.add_edges_from(t.face_adjacency[np.isin(t.face_adjacency, idx).all(axis=1)].tolist())
    e1 = np.cross(d, [1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0.0, 1.0, 0.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); uch = []
    for comp in nx.connected_components(g):
        c = list(comp); pts = t.triangles[c].reshape(-1, 3); ar = float(t.area_faces[c].sum())
        if ar >= 0.05: uch.append((ar, float(np.ptp(pts @ e1)), float(np.ptp(pts @ e2)), float((stol - pts @ d).min()), pts.mean(0)))
    bol = sorted([x for x in uch if min(x[1], x[2]) > 1.5], key=lambda q: -q[0])
    print("   %-13s %-20s высота %5.1f, на столе %6.1f мм2; потолков %d, шире 1,5 мм: %s" % (imya, kak, np.ptp(h), float(t.area_faces[na].sum()), len(uch),
          "; ".join("%.1f × %.1f на высоте %.1f (около x %.1f y %.1f z %.1f)" % (x[1], x[2], x[3], *x[4]) for x in bol[:4]) or "нет — печатается без поддержек"))
print("\nИТОГ: плохих мест %d" % plohoe)
